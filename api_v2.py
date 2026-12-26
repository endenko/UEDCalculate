# -*- coding: utf-8 -*-
"""UED Calculate structured API v2 blueprint.

Reuses db.py, regulations.py, solver.py, advising.py, roadmap.py, schedule_ocr.py,
ocr_summary.py, calendar_feed.py, and ocr_queue.py without duplicating business logic.
"""
from __future__ import annotations

import secrets
import threading
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from flask import Blueprint, Response, jsonify, request

import advising
import calendar_feed
import db
import regulations
import roadmap
import solver

api_v2 = Blueprint("api_v2", __name__)

# Client-isolated in-memory store for REST contract endpoints (/api/timetable,
# /api/examinations, /api/reminders). Primary app storage is local IndexedDB on device;
# this adapter never mixes data across different client cookies.
_store_lock = threading.Lock()
_client_stores: dict[str, dict[str, dict[str, dict]]] = {}


def _d(v) -> Decimal:
    return Decimal(str(v))


def _r2(v: Decimal) -> float:
    return float(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _client_id() -> tuple[str, bool]:
    cid = request.headers.get("X-Client-Id") or request.cookies.get("uedcalc_cid") or ""
    if cid:
        return cid[:64], False
    return secrets.token_urlsafe(16), True


def _bucket(cid: str, kind: str) -> dict[str, dict]:
    with _store_lock:
        if len(_client_stores) > 256:
            oldest = next(iter(_client_stores))
            _client_stores.pop(oldest, None)
        return _client_stores.setdefault(cid, {}).setdefault(kind, {})


def _attach_cid(resp, cid: str, is_new: bool):
    if is_new:
        resp.set_cookie("uedcalc_cid", cid, httponly=True, samesite="Lax", max_age=30 * 24 * 3600)
    return resp


def _rule_for_cohort(cohort: str | None, explicit_rule: str | None) -> str:
    if explicit_rule in ("qd1473", "qd1586", "qd2025", "tt08"):
        return "qd1586" if explicit_rule == "tt08" else explicit_rule
    if cohort:
        digits = "".join(ch for ch in str(cohort) if ch.isdigit())
        if len(digits) >= 4:
            yr = int(digits[:4])
            if yr <= 2020:
                return "qd1473"
            if yr >= 2025:
                return "qd2025"
    return "qd1586"


def _term_id(course: dict) -> str:
    sid = str(course.get("semesterId") or course.get("semester_id") or "").strip()
    if sid:
        return sid
    nam = str(course.get("nam_hoc") or "").strip()
    ky = str(course.get("hoc_ky") or "").strip()
    if nam and ky:
        return f"{nam}__hk{ky}"
    return ""


def _normalize_course_input(course: dict) -> dict:
    c = dict(course or {})
    if "ten_mon" not in c and c.get("courseName"):
        c["ten_mon"] = c["courseName"]
    if "ma_hp" not in c and c.get("courseCode"):
        c["ma_hp"] = c["courseCode"]
    if "tin_chi" not in c and c.get("credits") is not None:
        c["tin_chi"] = c["credits"]
    if "diem_10" not in c and c.get("score10") not in (None, ""):
        c["diem_10"] = c["score10"]
    if "diem_he_4" not in c and c.get("letterGrade"):
        c["diem_he_4"] = c["letterGrade"]
    if "lan" not in c and c.get("attemptNumber"):
        c["lan"] = c["attemptNumber"]
    return c


# ========================================================
# Academic metadata & catalog
# ========================================================
@api_v2.route("/api/academic/semesters", methods=["GET"])
def academic_semesters():
    now_year = datetime.now().year
    academic_years = []
    for y in range(now_year - 3, now_year + 2):
        name = f"{y}-{y + 1}"
        academic_years.append({
            "academicYearId": f"ay-{name}",
            "name": name,
            "isCurrent": y == now_year,
            "semesters": [
                {"semesterId": f"{name}__hk1", "semesterName": "Học kỳ 1", "semesterType": "1"},
                {"semesterId": f"{name}__hk2", "semesterName": "Học kỳ 2", "semesterType": "2"},
                {"semesterId": f"{name}__hkhe", "semesterName": "Học kỳ hè", "semesterType": "he"},
            ],
        })
    regulations_info = [
        {
            "rule": "qd1473",
            "label": "QĐ 1473/QĐ-ĐHSP-ĐT (Khóa 2020 trở về trước)",
            "cohorts": ["K2018", "K2019", "K2020"],
            "bands": [{"letter": n, "min_score10": float(lo), "points": float(pts)} for n, lo, pts in regulations.BANDS_1473],
            "note": "Thang A/B/C/D/F (không có A+/B+/C+/D+). Điểm tích lũy lấy lần học cao nhất.",
        },
        {
            "rule": "qd1586",
            "label": "QĐ 1586/QĐ-ĐHSP (Khóa 2021–2024)",
            "cohorts": ["K2021", "K2022", "K2023", "K2024"],
            "bands": [{"letter": n, "min_score10": float(lo), "points": float(pts)} for n, lo, pts in regulations.BANDS_1586],
            "note": "Có bậc cộng A+/B+/C+/D+. Chưa đạt lấy lần học cuối; cải thiện lấy điểm cao nhất.",
        },
        {
            "rule": "qd2025",
            "label": "Khóa 2025+ (QĐ 1586 thang điểm · QĐ 1498 trình độ năm học)",
            "cohorts": ["K2025", "K2026"],
            "bands": [{"letter": n, "min_score10": float(lo), "points": float(pts)} for n, lo, pts in regulations.BANDS_1586],
            "note": "Thang điểm theo QĐ 1586; trình độ năm học 39/78/117 TC theo QĐ 1498.",
        },
    ]
    return jsonify({
        "success": True,
        "academic_years": academic_years,
        "regulations": regulations_info,
        "classifications": [
            {"label": name, "min": float(lo), "max": float(hi)}
            for name, lo, hi in regulations.HOC_LUC
        ],
    })


@api_v2.route("/api/academic/courses", methods=["GET"])
def academic_courses():
    q = (request.args.get("q") or "").strip()
    khoa = (request.args.get("khoa") or "").strip()
    nganh = (request.args.get("nganh") or "").strip()
    try:
        limit = max(1, min(int(request.args.get("limit") or 30), 100))
        offset = max(0, int(request.args.get("offset") or 0))
    except ValueError:
        limit, offset = 30, 0

    conn = db.get_db()
    try:
        if q:
            hits = db.search_subjects(q, limit=min(100, offset + limit), khoa=khoa or None)
            if nganh:
                allowed = {
                    r["ten_mon"]
                    for r in conn.execute("SELECT DISTINCT ten_mon FROM hoc_phan WHERE nganh=?", (nganh,)).fetchall()
                }
                hits = [h for h in hits if h["ten_mon"] in allowed]
            total = len(hits)
            items = hits[offset: offset + limit]
        else:
            where = ["nganh != 'Danh sách gốc (repo)'"]
            params = []
            if khoa:
                where.append("(khoa = ? OR khoa_cu = ?)")
                params.extend([khoa, khoa])
            if nganh:
                where.append("nganh = ?")
                params.append(nganh)
            sql_where = " AND ".join(where)
            total = conn.execute(
                f"SELECT COUNT(DISTINCT COALESCE(ma_hp, '') || '|' || ten_mon) FROM hoc_phan WHERE {sql_where}",
                params,
            ).fetchone()[0]
            rows = conn.execute(
                f"""SELECT ma_hp, ten_mon, MAX(tin_chi) AS tin_chi, MIN(khoa) AS khoa,
                           GROUP_CONCAT(DISTINCT nganh) AS nganhs
                    FROM hoc_phan
                    WHERE {sql_where}
                    GROUP BY COALESCE(ma_hp, ''), ten_mon
                    ORDER BY ten_mon
                    LIMIT ? OFFSET ?""",
                params + [limit, offset],
            ).fetchall()
            items = [{
                "ma_hp": r["ma_hp"] or "",
                "ten_mon": db.clean_course_name(r["ten_mon"]),
                "tin_chi": int(r["tin_chi"] or 0),
                "khoa": r["khoa"] or "",
                "programs": (r["nganhs"] or "").split(",")[:6] if r["nganhs"] else [],
            } for r in rows]
    finally:
        conn.close()

    return jsonify({
        "success": True,
        "total": total,
        "limit": limit,
        "offset": offset,
        "courses": items,
        "faculties": [f["khoa"] for f in db.stats()["faculties"]],
    })


# ========================================================
# Grade Calculation (GPA vs CPA, Multi-Semester Scope)
# ========================================================
@api_v2.route("/api/academic/grades/calculate", methods=["POST"])
def academic_grades_calculate():
    data = request.get_json(silent=True) or {}
    rule = _rule_for_cohort(data.get("cohort"), data.get("rule"))
    program_credits = data.get("program_credits") or 130
    courses = [_normalize_course_input(c) for c in (data.get("courses") or []) if isinstance(c, dict)]
    selected_ids = [str(x) for x in (data.get("selected_semester_ids") or []) if x]
    scope = data.get("scope") or "all"

    try:
        overall = regulations.summarize({
            "courses": courses,
            "rule": rule,
            "program_credits": program_credits,
            "discipline_canh_cao": bool(data.get("discipline_canh_cao")),
        })
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400

    scoped_courses = courses
    if selected_ids:
        selected_set = set(selected_ids)
        scoped_courses = [c for c in courses if _term_id(c) in selected_set]
    elif scope == "current" and overall["semesters"]:
        latest = overall["semesters"][-1]
        latest_id = f"{latest['nam_hoc']}__hk{latest['hoc_ky']}"
        scoped_courses = [c for c in courses if _term_id(c) == latest_id]

    scoped = None
    try:
        scoped_sum = regulations.summarize({
            "courses": scoped_courses,
            "rule": rule,
            "program_credits": program_credits,
            "discipline_canh_cao": bool(data.get("discipline_canh_cao")),
        })
        scoped = {
            "selected_semester_ids": selected_ids,
            "course_count": len(scoped_courses),
            "cpa": scoped_sum["cumulative"]["gpa"],
            "gpa_semester": scoped_sum["semesters"][0]["gpa"] if len(scoped_sum["semesters"]) == 1 else None,
            "credits_in_gpa": scoped_sum["cumulative"]["credits_in_gpa"],
            "passed_credits": scoped_sum["cumulative"]["passed_credits"],
            "pass_only_credits": scoped_sum["cumulative"]["pass_only_credits"],
            "debt_credits": scoped_sum["debt_credits"],
            "classification": scoped_sum["cumulative"]["hoc_luc"],
            "semesters": scoped_sum["semesters"],
        }
    except ValueError:
        scoped = None

    completed_courses = 0
    failed_courses = 0
    in_progress_courses = 0
    for c in courses:
        if c.get("in_progress") or c.get("courseStatus") == "in_progress":
            in_progress_courses += 1
        elif roadmap.course_passed(c):
            completed_courses += 1
        elif str(c.get("diem_he_4") or "").upper() == "F" or c.get("courseStatus") == "failed":
            failed_courses += 1

    return jsonify({
        "success": True,
        "rule": rule,
        "calculation_note": "CPA tích lũy luôn tính theo trọng số tín chỉ trên các học phần hợp lệ (không lấy trung bình cộng GPA các kỳ).",
        "counts": {
            "total": len(courses),
            "completed": completed_courses,
            "failed": failed_courses,
            "in_progress": in_progress_courses,
        },
        "overall": overall,
        "scoped": scoped,
    })


# ========================================================
# What-If GPA/CPA Simulation (4 Modes)
# ========================================================
def _nearest_letter(gpa_val: float, rule: str = "qd1586") -> str:
    bands = regulations.BANDS_1473 if rule == "qd1473" else regulations.BANDS_1586
    ordered = sorted(bands, key=lambda b: b[2])
    for name, _lo, pts in ordered:
        if float(pts) + 1e-9 >= gpa_val:
            return name
    return "A+"


@api_v2.route("/api/academic/grades/simulate", methods=["POST"])
def academic_grades_simulate():
    data = request.get_json(silent=True) or {}
    mode = (data.get("mode") or "target_cpa").strip().lower()
    rule = _rule_for_cohort(data.get("cohort"), data.get("rule"))
    weights = tuple(data.get("weights") or (0.2, 0.3, 0.5))

    if mode == "target_cpa":
        current_cpa = _d(data.get("current_cpa") or 0)
        current_credits = _d(data.get("current_credits") or 0)
        remaining_credits = _d(data.get("remaining_credits") or 0)
        target_cpa = _d(data.get("target_cpa") or 3.20)
        if remaining_credits <= 0:
            return jsonify({"success": False, "error": "Số tín chỉ còn lại/chưa có điểm phải lớn hơn 0."}), 400
        needed = (target_cpa * (current_credits + remaining_credits) - current_cpa * current_credits) / remaining_credits
        needed_f = _r2(needed)
        feasible = needed <= Decimal("4.00")
        already_reached = needed <= Decimal("0.00")
        options = []
        if data.get("courses_variable"):
            try:
                options = solver.semester_options(data["courses_variable"], float(target_cpa), weights, limit=5)
            except Exception:
                options = []
        return jsonify({
            "success": True,
            "mode": mode,
            "current_cpa": _r2(current_cpa),
            "current_credits": float(current_credits),
            "remaining_credits": float(remaining_credits),
            "target_cpa": _r2(target_cpa),
            "required_gpa": max(0.0, needed_f),
            "raw_required_gpa": needed_f,
            "equivalent_letter": _nearest_letter(max(0.0, needed_f), rule) if feasible else None,
            "feasible": feasible,
            "already_reached": already_reached,
            "status": (
                "already_reached" if already_reached
                else ("achievable" if needed <= Decimal("3.6") else ("hard" if feasible else "impossible"))
            ),
            "options": options,
        })

    if mode == "single_course":
        base_courses = [_normalize_course_input(c) for c in (data.get("courses") or []) if isinstance(c, dict)]
        overrides = data.get("overrides") or []
        sim_courses = [dict(c) for c in base_courses]
        for ov in overrides:
            idx = ov.get("index")
            name = ov.get("ten_mon") or ov.get("courseName")
            target = None
            if isinstance(idx, int) and 0 <= idx < len(sim_courses):
                target = sim_courses[idx]
            elif name:
                for c in sim_courses:
                    if str(c.get("ten_mon") or "").strip().lower() == str(name).strip().lower():
                        target = c
                        break
                if target is None:
                    target = _normalize_course_input(ov)
                    sim_courses.append(target)
            if target is not None:
                if ov.get("letterGrade") or ov.get("diem_he_4"):
                    target["diem_he_4"] = ov.get("letterGrade") or ov.get("diem_he_4")
                    target["diem_10"] = None
                elif ov.get("score10") not in (None, "") or ov.get("diem_10") not in (None, ""):
                    target["diem_10"] = ov.get("score10") if ov.get("score10") not in (None, "") else ov.get("diem_10")
        before = regulations.summarize({"courses": base_courses, "rule": rule, "program_credits": data.get("program_credits") or 130})
        after = regulations.summarize({"courses": sim_courses, "rule": rule, "program_credits": data.get("program_credits") or 130})
        b_gpa = before["cumulative"]["gpa"] or 0.0
        a_gpa = after["cumulative"]["gpa"] or 0.0
        return jsonify({
            "success": True,
            "mode": mode,
            "before_cpa": before["cumulative"]["gpa"],
            "after_cpa": after["cumulative"]["gpa"],
            "delta_cpa": round(a_gpa - b_gpa, 2),
            "before_classification": before["cumulative"]["hoc_luc"],
            "after_classification": after["cumulative"]["hoc_luc"],
            "credits_after": after["cumulative"]["credits_in_gpa"],
        })

    if mode == "graduation":
        current_cpa = _d(data.get("current_cpa") or 0)
        accumulated = _d(data.get("accumulated_credits") or 0)
        program_credits = _d(data.get("program_credits") or 130)
        retake_credits = _d(data.get("retake_credits") or 0)
        target_label = data.get("target_classification") or "Giỏi"
        target_map = {"Trung bình": Decimal("2.00"), "Khá": Decimal("2.50"), "Giỏi": Decimal("3.20"), "Xuất sắc": Decimal("3.60")}
        target_gpa = _d(data.get("target_cpa")) if data.get("target_cpa") is not None else target_map.get(target_label, Decimal("3.20"))
        remaining = max(Decimal("0"), program_credits - accumulated)
        downgraded = retake_credits > (program_credits * Decimal("0.05"))

        if remaining > 0:
            needed = (target_gpa * (accumulated + remaining) - current_cpa * accumulated) / remaining
            best_case = (current_cpa * accumulated + Decimal("4.00") * remaining) / (accumulated + remaining)
            realistic_rate = min(Decimal("3.60"), max(Decimal("2.50"), current_cpa))
            realistic_case = (current_cpa * accumulated + realistic_rate * remaining) / (accumulated + remaining)
        else:
            needed = Decimal("0")
            best_case = current_cpa
            realistic_case = current_cpa

        return jsonify({
            "success": True,
            "mode": mode,
            "current_cpa": _r2(current_cpa),
            "accumulated_credits": float(accumulated),
            "program_credits": float(program_credits),
            "remaining_credits": float(remaining),
            "target_classification": target_label,
            "target_cpa": _r2(target_gpa),
            "required_gpa": max(0.0, _r2(needed)) if remaining > 0 else None,
            "feasible": (needed <= Decimal("4.00")) if remaining > 0 else (current_cpa >= target_gpa),
            "retake_downgrade_warning": downgraded,
            "five_percent_limit": float((program_credits * Decimal("0.05")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)),
            "scenarios": {
                "best_case": {"cpa": _r2(best_case), "classification": regulations.hang_tot_nghiep(_r2(best_case))},
                "realistic": {"cpa": _r2(realistic_case), "classification": regulations.hang_tot_nghiep(_r2(realistic_case))},
                "minimum_required": {"gpa_needed": max(0.0, _r2(needed)) if remaining > 0 else None},
            },
        })

    if mode == "improvement":
        courses = [_normalize_course_input(c) for c in (data.get("courses") or []) if isinstance(c, dict)]
        target_letter = (data.get("target_letter") or "A").upper()
        report = advising.retake_suggestions(courses, target=target_letter, top_n=int(data.get("top_n") or 10))
        return jsonify({"success": True, "mode": mode, **report})

    return jsonify({"success": False, "error": f"Chế độ mô phỏng không hợp lệ: {mode}"}), 400


@api_v2.route("/api/academic/roadmap", methods=["POST"])
def academic_roadmap():
    data = request.get_json(silent=True) or {}
    nganh = (data.get("nganh") or "").strip()
    if not nganh:
        return jsonify({"success": True, "programs": roadmap.list_programs()})
    courses = [_normalize_course_input(c) for c in (data.get("courses") or []) if isinstance(c, dict)]
    return jsonify({"success": True, **roadmap.build_roadmap(nganh, courses)})


# ========================================================
# Conflict detection & stateless ICS export
# ========================================================
def _to_minutes(hhmm: str) -> int | None:
    try:
        h, m = str(hhmm or "").split(":")
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def detect_timetable_conflicts(classes: list[dict]) -> list[dict]:
    conflicts = []
    for i in range(len(classes)):
        a = classes[i]
        da = int(a.get("weekday") or a.get("day") or a.get("thu") or 0)
        sa = _to_minutes(a.get("startTime") or a.get("start"))
        ea = _to_minutes(a.get("endTime") or a.get("end"))
        wa = set(int(w) for w in (a.get("studyWeeks") or a.get("weeks") or a.get("tuan") or []))
        if not da or sa is None or ea is None:
            continue
        for j in range(i + 1, len(classes)):
            b = classes[j]
            db_ = int(b.get("weekday") or b.get("day") or b.get("thu") or 0)
            if db_ != da:
                continue
            sb = _to_minutes(b.get("startTime") or b.get("start"))
            eb = _to_minutes(b.get("endTime") or b.get("end"))
            if sb is None or eb is None:
                continue
            if max(sa, sb) < min(ea, eb):
                wb = set(int(w) for w in (b.get("studyWeeks") or b.get("weeks") or b.get("tuan") or []))
                shared_weeks = sorted(wa & wb) if (wa and wb) else []
                if (wa and wb) and not shared_weeks:
                    continue
                conflicts.append({
                    "type": "time_overlap",
                    "weekday": da,
                    "aId": a.get("timetableId") or a.get("id"),
                    "bId": b.get("timetableId") or b.get("id"),
                    "aName": a.get("courseName") or a.get("name") or a.get("ten_mon") or "",
                    "bName": b.get("courseName") or b.get("name") or b.get("ten_mon") or "",
                    "sharedWeeks": shared_weeks,
                    "sameRoom": bool(
                        (a.get("classroom") or a.get("room") or "").strip().lower()
                        and (a.get("classroom") or a.get("room") or "").strip().lower()
                        == (b.get("classroom") or b.get("room") or "").strip().lower()
                    ),
                })
    return conflicts


@api_v2.route("/api/timetable/conflicts", methods=["POST"])
def api_timetable_conflicts():
    data = request.get_json(silent=True) or {}
    items = data.get("classes") or data.get("items") or []
    return jsonify({"success": True, "conflicts": detect_timetable_conflicts(items)})


@api_v2.route("/api/calendar/ics", methods=["POST"])
def api_calendar_ics_export():
    data = request.get_json(silent=True) or {}
    schedule = data.get("schedule") or data
    ics_text = calendar_feed.build_ics(schedule)
    return Response(
        ics_text,
        mimetype="text/calendar; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="ued-calculate-schedule.ics"'},
    )


# ========================================================
# Client-isolated REST adapters (timetable / exams / reminders)
# ========================================================
def _register_crud(kind: str, base_path: str, id_field: str):
    @api_v2.route(base_path, methods=["GET"], endpoint=f"list_{kind}")
    def _list():
        cid, is_new = _client_id()
        store = _bucket(cid, kind)
        sem = request.args.get("semesterId")
        items = list(store.values())
        if sem:
            items = [x for x in items if str(x.get("semesterId") or "") == sem]
        resp = jsonify({"success": True, "items": items})
        return _attach_cid(resp, cid, is_new)

    @api_v2.route(base_path, methods=["POST"], endpoint=f"create_{kind}")
    def _create():
        cid, is_new = _client_id()
        payload = request.get_json(silent=True) or {}
        item_id = str(payload.get(id_field) or payload.get("id") or secrets.token_urlsafe(8))
        now = datetime.utcnow().isoformat(timespec="seconds") + "Z"
        record = dict(payload, **{id_field: item_id, "createdAt": payload.get("createdAt") or now, "updatedAt": now})
        _bucket(cid, kind)[item_id] = record
        resp = jsonify({"success": True, "item": record})
        resp.status_code = 201
        return _attach_cid(resp, cid, is_new)

    @api_v2.route(f"{base_path}/<item_id>", methods=["PUT"], endpoint=f"update_{kind}")
    def _update(item_id):
        cid, is_new = _client_id()
        store = _bucket(cid, kind)
        if item_id not in store:
            return _attach_cid(jsonify({"success": False, "error": "Không tìm thấy bản ghi"}), cid, is_new), 404
        payload = request.get_json(silent=True) or {}
        now = datetime.utcnow().isoformat(timespec="seconds") + "Z"
        updated = dict(store[item_id], **payload, **{id_field: item_id, "updatedAt": now})
        store[item_id] = updated
        return _attach_cid(jsonify({"success": True, "item": updated}), cid, is_new)

    @api_v2.route(f"{base_path}/<item_id>", methods=["DELETE"], endpoint=f"delete_{kind}")
    def _delete(item_id):
        cid, is_new = _client_id()
        store = _bucket(cid, kind)
        existed = store.pop(item_id, None) is not None
        if not existed:
            return _attach_cid(jsonify({"success": False, "error": "Không tìm thấy bản ghi"}), cid, is_new), 404
        return _attach_cid(jsonify({"success": True, "deleted": item_id}), cid, is_new)


_register_crud("timetable", "/api/timetable", "timetableId")
_register_crud("examinations", "/api/examinations", "examId")
_register_crud("reminders", "/api/reminders", "reminderId")
