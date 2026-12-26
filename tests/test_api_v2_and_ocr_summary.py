# -*- coding: utf-8 -*-
"""Tests for UED Calculate api_v2, upgraded schedule_ocr, and ocr_summary."""
import io
import unittest

import api_v2
import ocr_summary
import schedule_ocr
from app import app, limiter


class OcrSummaryTests(unittest.TestCase):
    def test_cpa_summary_never_fabricates_courses(self):
        lines = [
            "Học kỳ: 2 - Năm học: 2025 - 2026",
            "Điểm trung bình học kỳ hệ 4: 3,20",
            "Điểm trung bình học kỳ hệ 10: 7,85",
            "Điểm trung bình tích lũy hệ 4: 3,14",
            "Số tín chỉ tích lũy: 85",
            "Số tín chỉ nợ: 3",
            "Xếp loại: Khá",
        ]
        res = ocr_summary.parse_cpa_summary([{"text": l, "x": 10, "y": i * 20, "conf": 0.92} for i, l in enumerate(lines)], lines)
        self.assertEqual(res["kind"], "summary")
        self.assertNotIn("courses", res)
        self.assertEqual(res["summary"]["gpa_4"], 3.2)
        self.assertEqual(res["summary"]["gpa_10"], 7.85)
        self.assertEqual(res["summary"]["cpa_4"], 3.14)
        self.assertEqual(res["summary"]["accumulated_credits"], 85)
        self.assertEqual(res["summary"]["failed_credits"], 3)
        self.assertEqual(res["summary"]["classification"], "Khá")
        self.assertEqual(res["term"]["nam_hoc"], "2025-2026")
        self.assertEqual(res["term"]["hoc_ky"], "2")
        self.assertTrue(res["needs_confirmation"])

    def test_component_scores_extraction(self):
        lines = [
            "Mã học phần: 31241014",
            "Số tín chỉ: 3",
            "Điểm chuyên cần: 9.0",
            "Điểm bộ phận: 8.0",
            "Điểm giữa kỳ: 7.5",
            "Điểm cuối kỳ: 8.5",
            "Điểm học phần: 8.2",
            "Điểm chữ: B+",
        ]
        res = ocr_summary.parse_component_scores([], lines)
        self.assertEqual(res["summary"]["bp"], 8.0)
        self.assertEqual(res["summary"]["gk"], 7.5)
        self.assertEqual(res["summary"]["ck"], 8.5)
        self.assertEqual(res["summary"]["diem_10"], 8.2)
        self.assertEqual(res["summary"]["diem_chu"], "B+")


class EnhancedScheduleOcrTests(unittest.TestCase):
    def test_mobile_inline_weeks_and_periods(self):
        words = [
            {"text": "Thứ 4", "x": 40, "y": 80, "conf": 0.9},
            {"text": "31241014", "x": 140, "y": 80, "conf": 0.95},
            {"text": "Cấu trúc dữ liệu", "x": 280, "y": 80, "conf": 0.9},
            {"text": "TC-207", "x": 440, "y": 80, "conf": 0.9},
            {"text": "Tiết: 1-3", "x": 540, "y": 80, "conf": 0.88},
            {"text": "Tuần: 2, 3, 4, 6, 7, 8, 10", "x": 700, "y": 80, "conf": 0.88},
        ]
        parsed = schedule_ocr.parse_timetable(words)
        self.assertEqual(len(parsed["rows"]), 1)
        row = parsed["rows"][0]
        self.assertEqual(row["thu"], 4)
        self.assertEqual(row["phong"], "TC-207")
        self.assertEqual(row["tiet"], [1, 2, 3])
        self.assertEqual(row["tuan"], [2, 3, 4, 6, 7, 8, 10])
        self.assertGreaterEqual(row["confidence"], 80)

    def test_conflict_detection_respects_disjoint_weeks(self):
        classes = [
            {"id": "a", "name": "Môn A", "weekday": 2, "startTime": "07:00", "endTime": "08:45", "studyWeeks": [1, 3, 5]},
            {"id": "b", "name": "Môn B", "weekday": 2, "startTime": "07:55", "endTime": "09:40", "studyWeeks": [2, 4, 6]},
            {"id": "c", "name": "Môn C", "weekday": 2, "startTime": "07:55", "endTime": "09:40", "studyWeeks": [3, 4]},
        ]
        conflicts = api_v2.detect_timetable_conflicts(classes)
        pairs = {(c["aId"], c["bId"]) for c in conflicts}
        self.assertNotIn(("a", "b"), pairs)  # disjoint weeks -> no conflict
        self.assertIn(("a", "c"), pairs)
        self.assertIn(("b", "c"), pairs)


class ApiV2Tests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        limiter.reset()

    def test_semesters_and_catalog(self):
        r1 = self.client.get("/api/academic/semesters")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(len(r1.get_json()["regulations"]), 3)

        r2 = self.client.get("/api/academic/courses?q=giai+tich&limit=5")
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(len(r2.get_json()["courses"]) >= 1)

    def test_credit_weighted_multi_semester_cpa(self):
        # Sem 1: 2 credits of A (4.0) -> GPA 4.00
        # Sem 2: 6 credits of B (3.0) -> GPA 3.00
        # Weighted CPA = (2*4 + 6*3) / 8 = 26/8 = 3.25 (NOT simple mean 3.50!)
        courses = [
            {"ten_mon": "Môn A", "tin_chi": 2, "diem_he_4": "A", "nam_hoc": "2024-2025", "hoc_ky": "1"},
            {"ten_mon": "Môn B", "tin_chi": 6, "diem_he_4": "B", "nam_hoc": "2024-2025", "hoc_ky": "2"},
            {"ten_mon": "Môn C", "tin_chi": 4, "diem_he_4": "D", "nam_hoc": "2025-2026", "hoc_ky": "1"},
        ]
        res = self.client.post("/api/academic/grades/calculate", json={
            "cohort": "K2024",
            "courses": courses,
            "selected_semester_ids": ["2024-2025__hk1", "2024-2025__hk2"],
        })
        self.assertEqual(res.status_code, 200)
        body = res.get_json()
        self.assertEqual(body["rule"], "qd1586")
        self.assertEqual(body["scoped"]["cpa"], 3.25)
        self.assertNotEqual(body["scoped"]["cpa"], 3.5)
        # Overall includes Môn C (4 cr * 1.0 = 4) -> (26+4)/12 = 2.50
        self.assertEqual(body["overall"]["cumulative"]["gpa"], 2.5)

    def test_cohort_qd1473_difference(self):
        courses = [
            {"ten_mon": "Môn 1", "tin_chi": 3, "diem_10": 8.1, "nam_hoc": "2020-2021", "hoc_ky": "1"},
        ]
        r_old = self.client.post("/api/academic/grades/calculate", json={"cohort": "K2020", "courses": courses}).get_json()
        r_new = self.client.post("/api/academic/grades/calculate", json={"cohort": "K2023", "courses": courses}).get_json()
        self.assertEqual(r_old["rule"], "qd1473")
        self.assertEqual(r_old["overall"]["cumulative"]["gpa"], 3.0)  # 8.1 -> B under 1473
        self.assertEqual(r_new["rule"], "qd1586")
        self.assertEqual(r_new["overall"]["cumulative"]["gpa"], 3.5)  # 8.1 -> B+ under 1586

    def test_four_simulation_modes(self):
        r1 = self.client.post("/api/academic/grades/simulate", json={
            "mode": "target_cpa", "current_cpa": 3.14, "current_credits": 25,
            "remaining_credits": 14, "target_cpa": 3.20,
        }).get_json()
        self.assertTrue(r1["feasible"])
        self.assertAlmostEqual(r1["required_gpa"], 3.31, places=1)

        r2 = self.client.post("/api/academic/grades/simulate", json={
            "mode": "single_course",
            "courses": [
                {"ten_mon": "Toán", "tin_chi": 3, "diem_he_4": "C", "nam_hoc": "2025-2026", "hoc_ky": "1"},
                {"ten_mon": "Tin", "tin_chi": 3, "diem_he_4": "B", "nam_hoc": "2025-2026", "hoc_ky": "1"},
            ],
            "overrides": [{"index": 0, "letterGrade": "A"}],
        }).get_json()
        self.assertEqual(r2["before_cpa"], 2.5)
        self.assertEqual(r2["after_cpa"], 3.5)
        self.assertEqual(r2["delta_cpa"], 1.0)

        r3 = self.client.post("/api/academic/grades/simulate", json={
            "mode": "graduation", "current_cpa": 3.1, "accumulated_credits": 80,
            "program_credits": 130, "retake_credits": 8, "target_classification": "Giỏi",
        }).get_json()
        self.assertTrue(r3["retake_downgrade_warning"])

        r4 = self.client.post("/api/academic/grades/simulate", json={
            "mode": "improvement",
            "courses": [{"ten_mon": "Xác suất", "tin_chi": 3, "diem_he_4": "D", "nam_hoc": "2025-2026", "hoc_ky": "1"}],
            "target_letter": "A",
        }).get_json()
        self.assertTrue(r4["success"])

    def test_crud_isolation_and_ics_export(self):
        created = self.client.post("/api/reminders", json={"title": "Nộp bài tập", "dueDate": "2026-12-30"}, headers={"X-Client-Id": "u1"})
        self.assertEqual(created.status_code, 201)
        rid = created.get_json()["item"]["reminderId"]
        self.assertEqual(len(self.client.get("/api/reminders", headers={"X-Client-Id": "u1"}).get_json()["items"]), 1)
        self.assertEqual(len(self.client.get("/api/reminders", headers={"X-Client-Id": "u2"}).get_json()["items"]), 0)
        self.assertEqual(self.client.delete(f"/api/reminders/{rid}", headers={"X-Client-Id": "u1"}).status_code, 200)

        ics = self.client.post("/api/calendar/ics", json={
            "week_start": "2026-08-17",
            "classes": [{"id": "c1", "name": "Java", "day": 2, "start": "07:00", "end": "08:45", "weeks": [2, 5], "room": "TC-207"}],
        })
        self.assertEqual(ics.status_code, 200)
        text = ics.data.decode("utf-8")
        self.assertIn("BEGIN:VCALENDAR", text)
        self.assertIn("SUMMARY:Java", text)
        self.assertIn("20260824T070000", text)  # week 2 monday
        self.assertIn("20260914T070000", text)  # week 5 monday
        self.assertNotIn("20260831T070000", text)  # week 3 excluded!

    def test_ocr_endpoints_exist_and_return_json(self):
        # Mock runner so this test is fast and deterministic
        import os
        import ocr_queue
        prev = ocr_queue.queue._runner

        def _fake(path, mode):
            try:
                if path and os.path.exists(path):
                    os.remove(path)
            except OSError:
                pass
            return {"success": True, "mode": mode, "rows": []}

        ocr_queue.queue.set_runner(_fake)
        try:
            for ep in ("/api/ocr/timetable", "/api/ocr/examination", "/api/ocr/transcript", "/api/ocr/cpa", "/api/ocr/grade-summary"):
                resp = self.client.post(ep, data={"file_anh": (io.BytesIO(b"fake"), "x.png")}, content_type="multipart/form-data")
                self.assertEqual(resp.status_code, 200, ep)
                self.assertTrue(resp.get_json()["success"])
        finally:
            ocr_queue.queue.set_runner(prev)


if __name__ == "__main__":
    unittest.main()
