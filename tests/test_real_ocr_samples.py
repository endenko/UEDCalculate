# -*- coding: utf-8 -*-
"""Real-image OCR regression tests across all UED screenshot types.

Uses app.test_client() so fixture/upload files are NEVER deleted in place.
"""
from __future__ import annotations

import io
import os
import unittest

os.environ.setdefault("OCR_LIGHT", "1")

import app as app_mod


def _post_image(client, url: str, path: str, data: dict | None = None):
    with open(path, "rb") as fh:
        payload = {"file_anh": (io.BytesIO(fh.read()), os.path.basename(path))}
    if data:
        payload.update(data)
    return client.post(url, data=payload, content_type="multipart/form-data")


class RealOcrSamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app_mod.app.test_client()
        cls._prev_limiter_enabled = getattr(app_mod.limiter, "enabled", True)
        app_mod.limiter.enabled = False

    @classmethod
    def tearDownClass(cls):
        app_mod.limiter.enabled = cls._prev_limiter_enabled

    def test_portal_hk2_2024_cpa_summary(self):
        path = os.path.join("tests", "fixtures", "portal_hk2_2024.png")
        resp = _post_image(self.client, "/api/ocr/cpa", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertEqual(body["kind"], "summary")
        self.assertTrue(body["needs_confirmation"])
        self.assertEqual(body.get("rows"), [])
        s = body["summary"]
        self.assertEqual(s["gpa_10"], 8.67)
        self.assertEqual(s["gpa_4"], 3.81)
        self.assertEqual(s["cpa_10"], 8.20)
        self.assertEqual(s["cpa_4"], 3.46)
        self.assertEqual(s["accumulated_credits"], 74)
        self.assertEqual(s["registered_credits"], 22)
        self.assertEqual(s["drl_semester"], 90)
        self.assertEqual(body["term"], {"hoc_ky": "2", "nam_hoc": "2024-2025"})

    def test_portal_hk2_2024_transcript_and_term(self):
        path = os.path.join("tests", "fixtures", "portal_hk2_2024.png")
        resp = _post_image(self.client, "/api/ocr/transcript", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertGreaterEqual(len(body["rows"]), 8)
        self.assertEqual(body["term"], {"hoc_ky": "2", "nam_hoc": "2024-2025"})
        coded = [r for r in body["rows"] if r.get("ma_hp") and len(str(r["ma_hp"])) == 8]
        self.assertGreaterEqual(len(coded), 8)

    def test_portal_hk2_2024_grade_summary_no_header_10_false_positive(self):
        path = os.path.join("tests", "fixtures", "portal_hk2_2024.png")
        resp = _post_image(self.client, "/api/ocr/grade-summary", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertNotEqual(body["summary"].get("diem_10"), 10.0)

    def test_auto_detect_timetable(self):
        path = os.path.join("tests", "fixtures", "thoi-khoa-bieu.png")
        resp = _post_image(self.client, "/api/ocr/auto", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertTrue(body["autoDetected"])
        self.assertEqual(body["detectedMode"], "timetable")
        self.assertGreaterEqual(len(body["rows"]), 1)
        row = body["rows"][0]
        self.assertEqual(row["tiet"], [1, 2])
        self.assertEqual(row["tuan"], [1, 5])

    def test_auto_detect_exam(self):
        path = os.path.join("tests", "fixtures", "lich-thi.png")
        resp = _post_image(self.client, "/api/ocr/auto", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertTrue(body["autoDetected"])
        self.assertEqual(body["detectedMode"], "exam")
        self.assertGreaterEqual(len(body["rows"]), 1)
        row = body["rows"][0]
        self.assertEqual(row["phong"], "B3-102")
        self.assertEqual(row["iso_date"], "2026-12-07")

    def test_mode_mismatch_warning_when_exam_sent_to_timetable(self):
        path = os.path.join("tests", "fixtures", "lich-thi.png")
        resp = _post_image(self.client, "/api/ocr/timetable", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertTrue(body.get("modeMismatch"))
        self.assertEqual(body.get("detectedMode"), "exam")

    def test_real_upload_hk1_2025_cpa_if_present(self):
        path = os.path.join("uploads", "1e448062-f80f-4c5b-9bba-d1d1e48f9e20.jpg")
        if not os.path.exists(path):
            self.skipTest("Optional local upload sample not present")
        resp = _post_image(self.client, "/api/ocr/cpa", path)
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        s = body["summary"]
        self.assertEqual(body["term"], {"hoc_ky": "1", "nam_hoc": "2025-2026"})
        self.assertEqual(s["gpa_10"], 8.55)
        self.assertEqual(s["gpa_4"], 3.74)
        self.assertEqual(s["cpa_4"], 3.74)
        self.assertEqual(s["accumulated_credits"], 13)
        self.assertEqual(s["drl_semester"], 92)

    def test_synthetic_handwriting_source_mode_if_present(self):
        path = os.path.join("uploads", "synthetic_handwriting.png")
        if not os.path.exists(path):
            self.skipTest("Optional local upload sample not present")
        resp = _post_image(self.client, "/api/ocr/transcript", path, {"source_mode": "handwriting"})
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["success"], body)
        self.assertGreaterEqual(len(body["rows"]), 8)


if __name__ == "__main__":
    unittest.main()
