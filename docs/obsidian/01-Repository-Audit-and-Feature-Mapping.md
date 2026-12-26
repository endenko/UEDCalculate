---
title: Repository Audit & Feature Mapping
date: 2026-12-25
tags:
  - audit
  - uedcalculate
  - ued
---

# Repository Audit & Feature Mapping

Source baseline: `endenko/CaculateGradeUED` (`091f6c8`).
Knowledge graph indexed with **Graphify** (`graphify-out/graph.json`): **58 code files, 873 nodes, 1,937 edges, 33 communities** (0 import cycles).

## Core God Nodes (Graphify AST)

- `summarize()` in `regulations.py` (32 edges) — authoritative Decimal GPA/CPA/warning/graduation engine.
- `normalize()` in `utils.py` (26 edges) — accent-insensitive Vietnamese normalization.
- `_run_ocr_file()` in `app.py` (18 edges) — unified OCR runner behind `ocr_queue.OcrQueue`.
- `prepare_phone_image()` in `ocr/prepare.py` (16 edges) — EXIF, HEIC, perspective deskew, contrast.
- `parse_timetable()` in `schedule_ocr.py` (16 edges) — period/week `x`-mark coordinate parser.
- `cpa_outlook()` in `solver.py` (15 edges) — target GPA & graduation credit outlook solver.

## Feature Mapping Table

| Feature Area | Existing Source File(s) | Current Status | Reuse? | Required Modifications for UED Calculate |
|---|---|---|---|---|
| Flask App & Rate Limit | `app.py`, `gunicorn.conf.py` | Working | Reuse | Register `api_v2` Blueprint; preserve all legacy routes + add `/legacy` backup route. |
| UED Course Catalog | `db.py`, `data/hoc_phan_ued.csv`, `data/danh_muc_mon.csv` | Working (SQLite) | Reuse | Add paginated/filtered `/api/academic/courses` endpoint with faculty/major filters. |
| Academic Regulations | `regulations.py`, `docs/quy-che-nguon.md` | Working (`Decimal`) | Reuse | Reuse for multi-semester scoped CPA & cohort selection (`qd1473`, `qd1586`, `qd2025`). |
| What-If Grade Solver | `solver.py` | Working (`Decimal`) | Reuse | Expose all 4 simulation modes cleanly via `/api/academic/grades/simulate`. |
| Retake / Scholarship Advisor | `advising.py` | Working | Reuse | Wire into Improvement Simulator tab & academic warning banners. |
| CTĐT Roadmap & Progress | `roadmap.py`, `ke_hoach.py`, `data/ke_hoach_dao_tao.json` | Working (68 programs) | Reuse | Expose `/api/academic/roadmap` with semester breakdown & elective caps. |
| OCR Engines & Preprocess | `ocr/engines.py`, `ocr/prepare.py`, `ocr_queue.py`, `models/` | Working (RapidOCR ONNX + VietOCR/Paddle/Tesseract) | Reuse | Keep light ONNX mode for Vercel; add optional confidence metadata propagation. |
| Timetable & Exam OCR | `schedule_ocr.py` | Basic working | Extend | Add mobile text-week ranges (`1-8, 10`), broader rooms (`TC-207`, `Sân B`, `Online`), `sbd`, `ky_thi`, `iso_date`, row `confidence` & validation status. |
| Transcript / CPA Summary OCR | `app.py` (transcript only) | Partial | Extend | Create `ocr_summary.py` for GPA/CPA summary screenshots (`kind: "summary"`, never invent courses!) and component score tables. |
| Calendar Sync & ICS | `calendar_feed.py` | Working | Reuse | Add stateless `/api/calendar/ics` + conflict detection + client-side RFC 5545 generator. |
| Excel Export | `export_xlsx.py` | Working (stdlib) | Reuse | Keep `/api/export.xlsx` and expose cleanly in Settings & Grades view. |
| Newsfeed | `newsfeed.py` | Working | Reuse | Surface inside Settings / UED Info drawer so core dashboard stays focused. |
| Frontend & Storage | `templates/index.html`, `static/*.js` (`localStorage`) | Legacy desktop UI | Modernize | Build modular ES frontend (`static/app/*`) + `uedcalculate.css` matching reference mockups + 11-store `IndexedDB`. |
| PWA Shell | `static/manifest.webmanifest`, `static/sw.js` | Basic v2 | Upgrade | Upgrade to `UED Calculate` branding, precache all modular assets & icons, deduplicated notification reminders. |

See [[02-System-and-Data-Architecture]] for the IndexedDB schema and [[03-API-Contracts-and-Risks]] for endpoint contracts.
