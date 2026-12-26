# -*- coding: utf-8 -*-
"""OCR parsers for GPA/CPA summary screenshots and course component scores.

IMPORTANT:
- A summary screenshot (only GPA/CPA/credits totals) NEVER fabricates course rows.
- Every field carries confidence + needs_confirmation so users confirm before saving.
"""
from __future__ import annotations

import re

from utils import normalize


def _num_from(text: str) -> float | None:
    if text is None:
        return None
    m = re.search(r"(\d{1,3}(?:[.,]\d{1,3})?)", str(text))
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", "."))
    except ValueError:
        return None


def _term_from_text(folded: str) -> dict | None:
    hk = re.search(r"h\w{0,3}c\s*k[yi]\w*\s*[:\-]?\s*(he|\d)", folded)
    nam = re.search(r"n\w{0,3}m\s*h\w{0,3}c\s*[:\-]?\s*(20\d{2})\s*[-–]?\s*(20\d{2})", folded)
    if not hk and not nam:
        return None
    hoc_ky = None
    nam_hoc = None
    if hk:
        ky = hk.group(1)
        if ky in ("1", "2", "he"):
            hoc_ky = ky
    if nam:
        y1, y2 = int(nam.group(1)), int(nam.group(2))
        if y2 == y1 + 1:
            nam_hoc = f"{y1}-{y2}"
    if hoc_ky or nam_hoc:
        return {"hoc_ky": hoc_ky, "nam_hoc": nam_hoc}
    return None


def _extract_classification(folded: str) -> str | None:
    for label, pattern in (
        ("Xuất sắc", r"xuat\s*sac"),
        ("Giỏi", r"\bgioi\b"),
        ("Khá", r"\bkha\b"),
        ("Trung bình", r"trung\s*binh(?!\s*hoc|\s*tich|\s*chung)"),
        ("Yếu", r"\byeu\b"),
        ("Kém", r"\bkem\b"),
    ):
        if re.search(r"xep\s*loai\D{0,18}" + pattern, folded):
            return label
    return None


def parse_cpa_summary(words, lines=None) -> dict:
    """Parse GPA/CPA summary values from UED student portal screenshots.

    Returns { kind: 'summary', fields: {...}, term, warnings, needs_confirmation }.
    NEVER generates fake individual course rows.
    """
    if lines is None:
        raw_text = " ".join(str(w.get("text") or w.get("t") or "") for w in (words or []))
        lines = [raw_text]
    joined = "\n".join(str(ln or "") for ln in lines)
    folded = normalize(joined)
    # Keep raw digits with dots/commas by working on lowercase diacritic-stripped lines
    from utils import no_accent_vietnamese
    raw_lines = [no_accent_vietnamese(str(ln or "")).lower() for ln in lines]
    raw_blob = "\n".join(raw_lines)

    confs = [float(w["conf"]) * (100 if float(w["conf"]) <= 1 else 1) for w in (words or []) if w.get("conf") is not None]
    base_conf = int(round(sum(confs) / len(confs))) if confs else 74

    def find_value(patterns, min_v=0.0, max_v=10.0, is_int=False):
        for pat in patterns:
            for ln in raw_lines + [raw_blob]:
                m = re.search(pat, ln)
                if m:
                    v = _num_from(m.group(1))
                    if v is not None and min_v <= v <= max_v:
                        return int(round(v)) if is_int else round(v, 2)
        return None

    gpa_4 = find_value([
        r"(?:tb|trung binh)\s*(?:hoc ky|hk|chung hoc ky)\s*(?:he\s*4|\(4\))?[^\d]{0,16}([0-3][.,]\d{1,2}|4[.,]0{1,2})",
        r"gpa\s*(?:hoc ky|hk)?[^\d]{0,12}([0-3][.,]\d{1,2}|4[.,]0{1,2})",
    ], 0.0, 4.0)
    cpa_4 = find_value([
        r"(?:tb|trung binh)\s*tich luy\s*(?:he\s*4|\(4\))?[^\d]{0,16}([0-3][.,]\d{1,2}|4[.,]0{1,2})",
        r"cpa[^\d]{0,12}([0-3][.,]\d{1,2}|4[.,]0{1,2})",
    ], 0.0, 4.0)
    gpa_10 = find_value([
        r"(?:tb|trung binh)\s*(?:hoc ky|hk|chung hoc ky)\s*(?:he\s*10|\(10\))?[^\d]{0,16}(\d{1,2}[.,]\d{1,2})",
    ], 0.0, 10.0)
    # Prevent mistaking a 4-scale value for 10-scale when same line matches
    if gpa_10 is not None and gpa_4 is not None and abs(gpa_10 - gpa_4) < 0.001:
        gpa_10 = find_value([
            r"(?:tb|trung binh)\s*(?:hoc ky|hk)[^\d]{0,12}\d[.,]\d{1,2}[^\d]{1,10}(\d{1,2}[.,]\d{1,2})",
            r"he\s*10[^\d]{0,12}(\d{1,2}[.,]\d{1,2})",
        ], 4.01, 10.0)

    cpa_10 = find_value([
        r"(?:tb|trung binh)\s*tich luy\s*(?:he\s*10|\(10\))?[^\d]{0,16}(\d{1,2}[.,]\d{1,2})",
    ], 0.0, 10.0)
    if cpa_10 is not None and cpa_4 is not None and abs(cpa_10 - cpa_4) < 0.001:
        cpa_10 = find_value([
            r"(?:tb|trung binh)\s*tich luy[^\d]{0,12}\d[.,]\d{1,2}[^\d]{1,10}(\d{1,2}[.,]\d{1,2})",
        ], 4.01, 10.0)

    accumulated_credits = find_value([
        r"(?:so\s*)?(?:tin chi|tc)\s*(?:tich luy|da dat|dat)[^\d]{0,16}(\d{1,3})",
        r"tong\s*(?:so\s*)?(?:tc|tin chi)\s*tich luy[^\d]{0,16}(\d{1,3})",
    ], 0, 260, is_int=True)
    registered_credits = find_value([
        r"(?:so\s*)?(?:tin chi|tc)\s*(?:dang ky|hoc ky|dk)[^\d]{0,16}(\d{1,3})",
    ], 0, 260, is_int=True)
    failed_credits = find_value([
        r"(?:so\s*)?(?:tin chi|tc)\s*(?:no|khong dat|rot|chua dat)[^\d]{0,16}(\d{1,3})",
    ], 0, 150, is_int=True)

    # Also detect standalone decimal pairs if keywords were abbreviated
    classification = _extract_classification(folded)
    term = _term_from_text(folded)

    fields = {
        "gpa_4": {"value": gpa_4, "confidence": base_conf if gpa_4 is not None else 0, "needs_confirmation": True},
        "gpa_10": {"value": gpa_10, "confidence": base_conf if gpa_10 is not None else 0, "needs_confirmation": True},
        "cpa_4": {"value": cpa_4, "confidence": base_conf if cpa_4 is not None else 0, "needs_confirmation": True},
        "cpa_10": {"value": cpa_10, "confidence": base_conf if cpa_10 is not None else 0, "needs_confirmation": True},
        "accumulated_credits": {"value": accumulated_credits, "confidence": base_conf if accumulated_credits is not None else 0, "needs_confirmation": True},
        "registered_credits": {"value": registered_credits, "confidence": base_conf if registered_credits is not None else 0, "needs_confirmation": True},
        "failed_credits": {"value": failed_credits, "confidence": base_conf if failed_credits is not None else 0, "needs_confirmation": True},
        "classification": {"value": classification, "confidence": base_conf if classification else 0, "needs_confirmation": True},
    }

    found_any = any(item["value"] is not None for item in fields.values())
    warnings = []
    if not found_any:
        warnings.append("Chưa nhận diện rõ chỉ số GPA/CPA. Hãy nhập hoặc kiểm tra lại thủ công trước khi lưu.")
    else:
        warnings.append("Đây là dữ liệu tóm tắt từ ảnh chụp CPA/GPA — ứng dụng KHÔNG tự tạo môn học chi tiết từ ảnh này.")
    if not term or not term.get("nam_hoc") or not term.get("hoc_ky"):
        warnings.append("Không đọc đủ học kỳ/năm học trên ảnh; vui lòng chọn đúng học kỳ trước khi xác nhận.")

    return {
        "kind": "summary",
        "fields": fields,
        "summary": {k: v["value"] for k, v in fields.items()},
        "term": term,
        "confidence": base_conf if found_any else 0,
        "needs_confirmation": True,
        "warnings": warnings,
    }


def parse_component_scores(words, lines=None) -> dict:
    """Parse course component score detail screenshots (CC, BP/QT, GK, CK, Tổng kết)."""
    from utils import no_accent_vietnamese
    if lines is None:
        raw_text = " ".join(str(w.get("text") or w.get("t") or "") for w in (words or []))
        lines = [raw_text]
    raw_lines = [no_accent_vietnamese(str(ln or "")).lower() for ln in lines]
    blob = "\n".join(raw_lines)
    confs = [float(w["conf"]) * (100 if float(w["conf"]) <= 1 else 1) for w in (words or []) if w.get("conf") is not None]
    base_conf = int(round(sum(confs) / len(confs))) if confs else 72

    def grab(patterns):
        for pat in patterns:
            m = re.search(pat, blob)
            if m:
                v = _num_from(m.group(1))
                if v is not None and 0.0 <= v <= 10.0:
                    return round(v, 2)
        return None

    cc = grab([r"chuyen can[^\d]{0,12}(\d{1,2}(?:[.,]\d{1,2})?)"])
    bp = grab([r"(?:bo phan|qua trinh|diem bp|diem qt|thuong ky)[^\d]{0,12}(\d{1,2}(?:[.,]\d{1,2})?)"])
    gk = grab([r"(?:giua ky|diem gk)[^\d]{0,12}(\d{1,2}(?:[.,]\d{1,2})?)"])
    ck = grab([r"(?:cuoi ky|ket thuc|diem thi|diem ck)[^\d]{0,12}(\d{1,2}(?:[.,]\d{1,2})?)"])
    total = grab([r"(?:tong ket|diem hp|diem hoc phan|diem he 10)[^\d]{0,12}(\d{1,2}(?:[.,]\d{1,2})?)"])

    code_m = re.search(r"\b(\d{8})\b", blob)
    tc_m = re.search(r"(?:tin chi|so tc)[^\d]{0,10}([1-9]\d?)", blob)
    letter_m = re.search(r"(?:diem chu|xep loai)[^A-DFa-df]{0,12}([A-DF]\+?)(?![A-Za-z])", blob, re.IGNORECASE)

    # Also attempt tabular rows (if screenshot shows multiple courses' BP/GK/CK)
    rows = []
    for ln in lines:
        s = str(ln or "").strip()
        m = re.match(r"^(.+?)\s+(\d{1,2}(?:[.,]\d{1,2})?)\s+(\d{1,2}(?:[.,]\d{1,2})?)(?:\s+(\d{1,2}(?:[.,]\d{1,2})?))?$", s)
        if m and len(normalize(m.group(1))) >= 3:
            nums = [_num_from(g) for g in m.groups()[1:] if g is not None]
            if all(n is not None and 0 <= n <= 10 for n in nums):
                rows.append({
                    "ten_mon": m.group(1).strip(),
                    "bp": nums[0],
                    "gk": nums[1] if len(nums) > 1 else None,
                    "ck": nums[2] if len(nums) > 2 else None,
                    "confidence": base_conf,
                })

    summary = {
        "ma_hp": code_m.group(1) if code_m else "",
        "tin_chi": int(tc_m.group(1)) if tc_m else None,
        "chuyen_can": cc,
        "bp": bp,
        "gk": gk,
        "ck": ck,
        "diem_10": total,
        "diem_chu": letter_m.group(1).upper() if letter_m else None,
        "confidence": base_conf,
    }
    found = any(summary.get(k) is not None for k in ("chuyen_can", "bp", "gk", "ck", "diem_10")) or bool(rows)
    warnings = []
    if not found:
        warnings.append("Chưa tìm thấy cột điểm bộ phận/giữa kỳ/cuối kỳ. Hãy cắt sát khu vực điểm thành phần.")
    return {
        "kind": "grade_summary",
        "summary": summary,
        "rows": rows,
        "confidence": base_conf if found else 0,
        "needs_confirmation": True,
        "warnings": warnings,
    }


def annotate_transcript_rows(rows: list[dict], word_list: list[dict] | None = None) -> list[dict]:
    """Attach numeric confidence, validation status, and suggested course_status."""
    confs = []
    for w in word_list or []:
        c = w.get("conf")
        if c is not None:
            try:
                f = float(c)
                confs.append(f * 100 if f <= 1 else f)
            except (TypeError, ValueError):
                pass
    word_avg = int(round(sum(confs) / len(confs))) if confs else 76

    out = []
    for row in rows:
        item = dict(row)
        pct_raw = str(item.get("percentage") or "70").replace("%", "").strip()
        try:
            match_pct = float(pct_raw)
        except ValueError:
            match_pct = 70.0
        conf = int(round(max(10, min(99, 0.55 * word_avg + 0.45 * match_pct))))
        item["confidence"] = conf
        if item.get("in_progress"):
            item["course_status"] = "in_progress"
        elif str(item.get("diem_he_4") or "").upper() == "F":
            item["course_status"] = "failed"
        elif item.get("diem_he_4") or item.get("diem_10") is not None:
            item["course_status"] = "completed_suggested"  # User confirms before marking passed
        else:
            item["course_status"] = "unverified"
        if item.get("ma_hp") and match_pct >= 80:
            item["validation_status"] = "matched_code"
        elif match_pct >= 75:
            item["validation_status"] = "matched_name"
        else:
            item["validation_status"] = "needs_review"
        out.append(item)
    return out
