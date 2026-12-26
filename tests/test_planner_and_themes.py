# -*- coding: utf-8 -*-
"""Tests for Smart Credit Planner API & 6-palette Theme Engine."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import unittest

os.environ.setdefault("OCR_LIGHT", "1")
import app as app_mod


class PlannerAndThemesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app_mod.app.test_client()

    def test_planner_recommend_with_real_program(self):
        progs = self.client.get("/api/programs").get_json()
        self.assertTrue(progs and isinstance(progs, list))
        nganh = progs[0]["nganh"]

        sample_courses = [
            {"ma_hp": "FAIL0001", "ten_mon": "Mon Bi Truot", "tin_chi": 3, "diem_10": 2.5, "diem_he_4": "F", "lan": 1},
            {"ma_hp": "LOW00001", "ten_mon": "Mon Diem Thap", "tin_chi": 4, "diem_10": 4.5, "diem_he_4": "D", "lan": 1},
            {"ma_hp": "GOOD0001", "ten_mon": "Mon Diem Tot", "tin_chi": 3, "diem_10": 8.6, "diem_he_4": "A", "lan": 1},
        ]
        r = self.client.post(
            "/api/academic/planner/recommend",
            json={
                "nganh": nganh,
                "cohort": "K2024",
                "target_credits": 18,
                "include_summer": True,
                "courses": sample_courses,
            },
        )
        self.assertEqual(r.status_code, 200)
        body = r.get_json()
        self.assertTrue(body["success"])
        recs = body["recommendations"]
        self.assertEqual(len(recs["retake_failed"]), 1)
        self.assertEqual(recs["retake_failed"][0]["ma_hp"], "FAIL0001")
        self.assertEqual(len(recs["gpa_boost_candidates"]), 1)
        self.assertGreater(recs["gpa_boost_candidates"][0]["cpa_gain"], 0)

        sched = body["auto_schedule"]
        self.assertGreaterEqual(len(sched), 1)
        for sem in sched:
            if sem["is_summer"]:
                self.assertLessEqual(sem["credits"], 9)
            else:
                self.assertLessEqual(sem["credits"], 24)
        # Retake failed course must be scheduled in first semester
        first_codes = {c["ma_hp"] for c in sched[0]["courses"]}
        self.assertIn("FAIL0001", first_codes)

    def test_theme_engine_palettes_via_node(self):
        if not shutil.which("node"):
            self.skipTest("Node.js not available")
        script = r"""
import('./static/app/theme.js').then((m) => {
  console.log(JSON.stringify({
    ids: m.THEME_PALETTES.map((p) => p.id),
    custom: m.deriveCustomPalette('#FF3366'),
  }));
});
"""
        out = subprocess.check_output(["node", "--input-type=module", "-e", script], text=True, encoding="utf-8")
        data = json.loads(out)
        self.assertEqual(data["ids"], ["ued_blue", "pink", "yellow", "mint", "purple", "coral"])
        self.assertEqual(data["custom"]["primary"], "#FF3366")
        self.assertTrue(data["custom"]["deep"].startswith("#"))
        self.assertTrue(data["custom"]["bright"].startswith("#"))
        self.assertTrue(data["custom"]["light"].startswith("#"))

    def test_new_static_assets_and_manifest(self):
        for url in ("/static/app/theme.js", "/static/app/views/credit-planner.js"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
        mf = json.loads(self.client.get("/manifest.webmanifest").get_data(as_text=True))
        urls = {s.get("url") for s in mf.get("shortcuts", [])}
        self.assertIn("/#planner", urls)


if __name__ == "__main__":
    unittest.main()
