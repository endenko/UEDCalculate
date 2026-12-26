# -*- coding: utf-8 -*-
"""Dedicated OCR Quality Assurance Suite (Section 8 of UED Calculate Master Prompt).

Covers all 10 required screenshot conditions using synthetic images in a
temporary directory cleaned up automatically after each test:
1. Clear high-res screenshot (timetable & exam)
2. Low-resolution / slightly blurred screenshot
3. Cropped screenshot (missing table header row -> fallback parser + warning, no crash)
4. Multi-course screenshot (no silent row loss)
5. Small font screenshot
6. Vietnamese diacritics matched against UED SQLite catalog
7. Complex timetable grid (Tiết 1..10 + Tuần 1..12 columns)
8. Sparse week-number columns (2, 3, 4, 6, 7, 8, 10 — excludes 1, 5, 9!)
9. Alternative examination table layout (reordered columns + SBD + Giữa kỳ)
10. Alternative GPA/CPA summary layouts + blank/unreadable screenshot (0 fake courses)
"""
from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import app as flask_app
import ocr_summary
import schedule_ocr
from ocr import engines


def _load_font(size: int):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


class OcrQaSuiteTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="uedcalc_ocr_qa_")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _save_copy(self, name: str, image: Image.Image) -> str:
        path = os.path.join(self.tmpdir, name)
        image.save(path)
        return path

    def _draw_exam_table(self, path_name: str, rows, headers=None, title="Lịch thi Năm học: 2026-2027 Học kỳ: 1",
                         font_size=22, size=(1420, 320), blur=0.0, downscale=1.0, omit_header=False):
        img = Image.new("RGB", size, "white")
        draw = ImageDraw.Draw(img)
        font = _load_font(font_size)
        if title:
            draw.text((28, 16), title, fill="black", font=font)
        if headers is None:
            headers = [
                (28, "Stt"), (90, "Ma hoc phan"), (260, "Ten hoc phan"),
                (560, "Hinh thuc"), (720, "Gio"), (820, "Ngay thi"),
                (990, "Buoi"), (1100, "SBD"), (1210, "Phong"),
            ]
        y_hdr = 62
        if not omit_header:
            for x, lbl in headers:
                draw.text((x, y_hdr), lbl, fill="black", font=font)
        y_row = y_hdr + (48 if not omit_header else 10)
        for idx, values in enumerate(rows):
            for x, val in values:
                draw.text((x, y_row + idx * max(38, font_size + 18)), val, fill="black", font=font)
        if blur > 0:
            img = img.filter(ImageFilter.GaussianBlur(radius=blur))
        if downscale < 1.0:
            w, h = img.size
            img = img.resize((max(100, int(w * downscale)), max(60, int(h * downscale))), Image.Resampling.BILINEAR)
        return self._save_copy(path_name, img)

    def _draw_timetable_grid(self, path_name: str, course_rows, week_cols, period_cols,
                             title="Tuan 1 bat dau tu 17-08-2026", font_size=22):
        pitch = 40
        width = max(1420, 560 + len(period_cols) * pitch + len(week_cols) * pitch + 160)
        height = max(260, 140 + len(course_rows) * 60)
        img = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(img)
        font = _load_font(font_size)
        if title:
            draw.text((20, 12), title, fill="black", font=font)

        draw.text((20, 58), "Thu", fill="black", font=font)
        draw.text((100, 58), "Ma HP", fill="black", font=font)
        draw.text((225, 58), "Ten hoc phan", fill="black", font=font)
        draw.text((430, 58), "Phong", fill="black", font=font)

        px_start = 540
        p_xs = {}
        for i, p in enumerate(period_cols):
            x = px_start + i * pitch
            p_xs[p] = x
            draw.text((x, 58), str(p), fill="black", font=font)

        wx_start = px_start + len(period_cols) * pitch + 90
        w_xs = {}
        for i, w in enumerate(week_cols):
            x = wx_start + i * pitch
            w_xs[w] = x
            draw.text((x, 58), str(w), fill="black", font=font)

        for r_idx, cr in enumerate(course_rows):
            y = 112 + r_idx * 56
            draw.text((20, y), cr["thu"], fill="black", font=font)
            draw.text((100, y), cr["ma_hp"], fill="black", font=font)
            draw.text((225, y), cr["ten_mon"], fill="black", font=font)
            draw.text((430, y), cr["phong"], fill="black", font=font)
            for p in cr["tiet"]:
                draw.text((p_xs[p], y), "X", fill="black", font=font)
            for w in cr["tuan"]:
                draw.text((w_xs[w], y), "X", fill="black", font=font)
        return self._save_copy(path_name, img)

    def test_01_clear_high_res_exam_and_timetable(self):
        exam_path = self._draw_exam_table(
            "01_exam_clear.png",
            rows=[[
                (28, "1"), (90, "31231070"), (260, "Cau truc du lieu"),
                (560, "Thuc hanh"), (720, "07:30"), (820, "15-12-2026"),
                (990, "Sang"), (1100, "042"), (1210, "TC-207"),
            ]],
        )
        words = engines.rapid_words(exam_path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertTrue(parsed["rows"], words)
        row = parsed["rows"][0]
        self.assertEqual(row["ma_hp"], "31231070")
        self.assertEqual(row["gio"], "07:30")
        self.assertEqual(row["ngay"], "15-12-2026")
        self.assertEqual(row["iso_date"], "2026-12-15")
        self.assertIn("TC-207", row["phong"])

    def test_02_low_resolution_blurred_screenshot(self):
        path = self._draw_exam_table(
            "02_exam_lowres.png",
            rows=[[
                (28, "1"), (90, "31241014"), (260, "Lap trinh Java"),
                (560, "Tu luan"), (720, "13:30"), (820, "20-12-2026"),
                (990, "Chieu"), (1100, "105"), (1210, "B3-102"),
            ]],
            blur=0.6,
            downscale=0.65,
        )
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertTrue(parsed["rows"], words)
        row = parsed["rows"][0]
        self.assertEqual(row["gio"], "13:30")
        self.assertEqual(row["ngay"], "20-12-2026")
        self.assertIn("confidence", row)

    def test_03_cropped_missing_header_fallback(self):
        path = self._draw_exam_table(
            "03_exam_cropped.png",
            title="",
            omit_header=True,
            rows=[[
                (28, "31231070"), (200, "Cau truc du lieu"),
                (520, "09:00"), (660, "18-12-2026"), (880, "D5-104"),
            ]],
        )
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertTrue(parsed["warnings"], "Expected warning when table header is cropped")
        self.assertTrue(parsed["rows"], words)
        self.assertEqual(parsed["rows"][0]["ngay"], "18-12-2026")
        self.assertEqual(parsed["rows"][0]["gio"], "09:00")

    def test_04_multi_course_no_silent_loss(self):
        rows = [
            [(28, "1"), (90, "31231070"), (260, "Cau truc du lieu"), (560, "Tu luan"), (720, "07:30"), (820, "10-12-2026"), (990, "Sang"), (1100, "011"), (1210, "D5-104")],
            [(28, "2"), (90, "31241014"), (260, "Lap trinh Java"), (560, "Thuc hanh"), (720, "13:30"), (820, "12-12-2026"), (990, "Chieu"), (1100, "022"), (1210, "TC-207")],
            [(28, "3"), (90, "00101216"), (260, "Tieng Anh II"), (560, "Trac nghiem"), (720, "08:00"), (820, "14-12-2026"), (990, "Sang"), (1100, "033"), (1210, "D5-404")],
        ]
        path = self._draw_exam_table("04_exam_multi.png", rows=rows, size=(1420, 360))
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertEqual(len(parsed["rows"]), 3, parsed["rows"])
        dates = [r["ngay"] for r in parsed["rows"]]
        self.assertEqual(dates, ["10-12-2026", "12-12-2026", "14-12-2026"])

    def test_05_small_font_screenshot(self):
        path = self._draw_exam_table(
            "05_exam_small_font.png",
            font_size=15,
            size=(1420, 260),
            rows=[[
                (28, "1"), (90, "31231070"), (260, "Cau truc du lieu"),
                (560, "Tu luan"), (720, "15:00"), (820, "22-12-2026"),
                (990, "Chieu"), (1100, "077"), (1210, "A1-202"),
            ]],
        )
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertTrue(parsed["rows"], words)
        self.assertEqual(parsed["rows"][0]["ngay"], "22-12-2026")
        self.assertEqual(parsed["rows"][0]["gio"], "15:00")

    def test_06_vietnamese_diacritics_catalog_match(self):
        sample_rows = [
            {"ma_hp": "", "ten_mon": "Cau truc du lieu va giai thuat", "thu": 4, "tiet": [1, 2, 3], "tuan": [2, 3], "phong": "TC-207"},
            {"ma_hp": "", "ten_mon": "Xac suat thong ke", "thu": 3, "tiet": [4, 5], "tuan": [2, 4], "phong": "D3-101"},
            {"ma_hp": "", "ten_mon": "Tu tuong Ho Chi Minh", "thu": 5, "tiet": [1, 2], "tuan": [1, 2], "phong": "D3-301"},
        ]
        matched = schedule_ocr.attach_catalog(sample_rows)
        self.assertIn("Cấu trúc dữ liệu", matched[0]["ten_mon"])
        self.assertEqual(matched[0]["match"], "ten")
        self.assertIn("Xác suất", matched[1]["ten_mon"])
        self.assertIn("Tư tưởng Hồ Chí Minh", matched[2]["ten_mon"])

    def test_07_complex_timetable_grid_parser(self):
        # Section 8.7: Dense 10-period (1..10) x 15-week (1..15) grid using merged OCR boxes with real widths
        def w(text, x1, x2, y, conf=0.92):
            return {"text": text, "x": (x1 + x2) / 2.0, "y": y, "w": x2 - x1, "conf": conf}

        words = [
            w("Tuan 1 bat dau tu 17-08-2026", 20, 320, 20),
            w("Thu", 20, 70, 60), w("Ma HP", 90, 170, 60), w("Ten hoc phan", 190, 340, 60), w("Phong", 360, 430, 60),
            # 10 periods (x1=460..x2=760) + 15 weeks (x1=800..x2=1280)
            w("1 2 3 4 5 6 7 8 9 10", 460, 760, 60),
            w("1 2 3 4 5 6 7 8 9 10 11 12 13 14 15", 800, 1280, 60),
        ]
        # Compute exact char-proportional center X helper matching _explode
        def hdr_x(line, x1, x2, target_tok):
            import re
            for m in re.finditer(r"\S+", line):
                if m.group(0) == target_tok:
                    return x1 + ((m.start() + m.end()) / 2.0 / len(line)) * (x2 - x1)
            raise ValueError(target_tok)

        p_line = "1 2 3 4 5 6 7 8 9 10"
        w_line = "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15"
        # Row 1: Thu 4, 31231070, CTDL, TC-207, tiet=[1,2,3], tuan=[2,3,4,6,7,8,10]
        words += [w("Thu 4", 20, 75, 110), w("31231070", 90, 175, 110), w("CTDL", 190, 260, 110), w("TC-207", 360, 435, 110)]
        for p in (1, 2, 3):
            cx = hdr_x(p_line, 460, 760, str(p))
            words.append(w("x", cx - 6, cx + 6, 110))
        for wk in (2, 3, 4, 6, 7, 8, 10):
            cx = hdr_x(w_line, 800, 1280, str(wk))
            words.append(w("x", cx - 6, cx + 6, 110))
        # Row 2: Thu 6, 31241014, Java, D5-404, tiet=[6,7,8], tuan=[1,3,5,7,9]
        words += [w("Thu 6", 20, 75, 160), w("31241014", 90, 175, 160), w("Java", 190, 250, 160), w("D5-404", 360, 435, 160)]
        for p in (6, 7, 8):
            cx = hdr_x(p_line, 460, 760, str(p))
            words.append(w("x", cx - 6, cx + 6, 160))
        for wk in (1, 3, 5, 7, 9):
            cx = hdr_x(w_line, 800, 1280, str(wk))
            words.append(w("x", cx - 6, cx + 6, 160))

        parsed = schedule_ocr.parse_timetable(words)
        self.assertEqual(len(parsed["rows"]), 2, parsed["rows"])
        r1 = next(r for r in parsed["rows"] if r["ma_hp"] == "31231070")
        self.assertEqual(r1["thu"], 4)
        self.assertEqual(r1["tiet"], [1, 2, 3])
        self.assertEqual(r1["tuan"], [2, 3, 4, 6, 7, 8, 10])
        for absent in (1, 5, 9, 11, 12, 13, 14, 15):
            self.assertNotIn(absent, r1["tuan"])
        r2 = next(r for r in parsed["rows"] if r["ma_hp"] == "31241014")
        self.assertEqual(r2["tiet"], [6, 7, 8])
        self.assertEqual(r2["tuan"], [1, 3, 5, 7, 9])

    def test_08_real_image_sparse_week_columns(self):
        # Section 8.8: Realistic 1120px-wide image matching portal column gap between Phong and Tiet 1
        img = Image.new("RGB", (1120, 200), "white")
        draw = ImageDraw.Draw(img)
        font = _load_font(20)
        draw.text((20, 12), "Tuan 1 bat dau tu 17-08-2026", fill="black", font=font)
        draw.text((20, 56), "Thu", fill="black", font=font)
        draw.text((100, 56), "Ma", fill="black", font=font)
        draw.text((220, 56), "Ten", fill="black", font=font)
        draw.text((320, 56), "Phong", fill="black", font=font)

        period_cols = [1, 2, 3, 4]
        week_cols = [1, 2, 3, 5, 6, 8, 10]
        p_xs = {}
        for i, p in enumerate(period_cols):
            x = 480 + i * 40
            p_xs[p] = x
            draw.text((x, 56), str(p), fill="black", font=font)
        w_xs = {}
        for i, wk in enumerate(week_cols):
            x = 730 + i * 46
            w_xs[wk] = x
            draw.text((x, 56), str(wk), fill="black", font=font)

        y = 112
        draw.text((20, y), "Thu 4", fill="black", font=font)
        draw.text((100, y), "31231070", fill="black", font=font)
        draw.text((220, y), "CTDL", fill="black", font=font)
        draw.text((320, y), "TC-207", fill="black", font=font)
        for p in (1, 2, 3):
            draw.text((p_xs[p], y), "x", fill="black", font=font)
        for wk in (2, 3, 6, 10):
            draw.text((w_xs[wk], y), "x", fill="black", font=font)

        path = self._save_copy("08_sparse_weeks.png", img)
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_timetable(words)
        self.assertTrue(parsed["rows"], words)
        row = parsed["rows"][0]
        self.assertEqual(row["ma_hp"], "31231070")
        self.assertEqual(row["tiet"], [1, 2, 3])
        self.assertEqual(row["tuan"], [2, 3, 6, 10], f"Got {row['tuan']} from {words}")
        for absent in (1, 5, 8):
            self.assertNotIn(absent, row["tuan"])

    def test_09_alternative_reordered_exam_layout(self):
        # Reordered columns: Ngay | Gio | Phong | Ma HP | Ten mon | SBD
        headers = [
            (28, "Ngay thi"), (190, "Gio thi"), (310, "Phong thi"),
            (460, "Ma hoc phan"), (640, "Ten hoc phan"), (980, "SBD"),
            (1080, "Hinh thuc"),
        ]
        rows = [[
            (28, "28-12-2026"), (190, "08:30"), (310, "D9-301"),
            (460, "31231070"), (640, "Cau truc du lieu"), (980, "128"),
            (1080, "Trac nghiem"),
        ]]
        path = self._draw_exam_table(
            "09_exam_reordered.png",
            title="Lich thi Giua ky - Nam hoc 2026-2027 - Hoc ky 1",
            headers=headers,
            rows=rows,
            size=(1320, 260),
        )
        words = engines.rapid_words(path)
        parsed = schedule_ocr.parse_exam(words)
        self.assertTrue(parsed["rows"], words)
        row = parsed["rows"][0]
        self.assertEqual(row["ky_thi"], "Giữa kỳ")
        self.assertEqual(row["ngay"], "28-12-2026")
        self.assertEqual(row["gio"], "08:30")
        self.assertEqual(row["sbd"], "128")
        self.assertIn("D9-301", row["phong"])

    def test_10_alternative_cpa_summary_and_blank_unreadable_image(self):
        # Layout A: abbreviated GPA/CPA labels
        lines_a = [
            "Hoc ky 2 - Nam hoc 2025 - 2026",
            "GPA HK: 3.45",
            "CPA: 3.18",
            "Tong so TC tich luy: 92",
            "TC no: 0",
            "Xep loai: Kha",
        ]
        res_a = ocr_summary.parse_cpa_summary(
            [{"text": l, "x": 10, "y": i * 20, "conf": 0.9} for i, l in enumerate(lines_a)],
            lines_a,
        )
        self.assertEqual(res_a["kind"], "summary")
        self.assertEqual(res_a["summary"]["gpa_4"], 3.45)
        self.assertEqual(res_a["summary"]["cpa_4"], 3.18)
        self.assertEqual(res_a["summary"]["accumulated_credits"], 92)
        self.assertNotIn("courses", res_a)
        self.assertTrue(res_a["needs_confirmation"])

        # Blank/unreadable image -> zero confidence, warning, no fabricated data
        blank_img = Image.new("RGB", (600, 300), "white")
        blank_path = os.path.join(self.tmpdir, "10_blank.png")
        blank_img.save(blank_path)
        res_blank = flask_app._run_ocr_file(blank_path, "cpa")
        self.assertTrue(res_blank["success"])
        self.assertEqual(res_blank["kind"], "summary")
        self.assertEqual(res_blank["confidence"], 0)
        self.assertTrue(res_blank["needs_confirmation"])
        self.assertTrue(res_blank["warnings"])
        self.assertIsNone(res_blank["summary"]["cpa_4"])
        self.assertEqual(res_blank["rows"], [])


if __name__ == "__main__":
    unittest.main()
