---
title: API Contracts & Technical Risks
date: 2026-12-25
tags:
  - api
  - risks
  - security
---

# API Contracts & Technical Risks

## Structured Backend APIs (`api_v2.py` + `app.py`)

### OCR APIs (shared queue + rate limit)
All accept `multipart/form-data` with `file_anh` (and optional `keep_image`), preprocess via `ocr/prepare.py`, and return `{ success, jobType, engine, term, rows, summary, warnings }`:
- `POST /api/ocr/timetable` — Timetable screenshot (`studyWeeks`, periods, weekday, room, lecturer, confidence).
- `POST /api/ocr/examination` — Exam screenshot (`ngay`, `iso_date`, `gio`, `phong`, `sbd`, `hinh_thuc`, `ky_thi`, confidence).
- `POST /api/ocr/transcript` — Detailed transcript screenshot (`ma_hp`, `ten_mon`, `tin_chi`, `diem_10`, `diem_he_4`, `lan`, `course_status`, confidence).
- `POST /api/ocr/cpa` — GPA/CPA summary screenshot (`kind: "summary"`, NEVER fabricates course rows).
- `POST /api/ocr/grade-summary` — Course component scores (`chuyen_can`, `bp`, `gk`, `ck`, `diem_10`, `diem_chu`).

### Academic APIs
- `GET /api/academic/semesters` — Cohorts, UED regulation bands (`qd1473`, `qd1586`, `qd2025`), standard academic year/semester presets.
- `GET /api/academic/courses?q=&khoa=&nganh=&limit=&offset=` — Accent-insensitive + RapidFuzz catalog search.
- `POST /api/academic/grades/calculate` — Multi-semester credit-weighted `semester_gpa`, `scoped_cpa`, `overall_cpa`, retake analysis, downgrade warnings.
- `POST /api/academic/grades/simulate` — 4 modes: `target_cpa`, `single_course`, `graduation`, `improvement`.
- `POST /api/academic/roadmap` — UED program curriculum matching (`ke_hoach_dao_tao.json`).

### Schedule, Exam, Reminder & Export APIs
- `POST /api/timetable/conflicts` — Detects overlapping periods/times across overlapping `studyWeeks`.
- `POST /api/calendar/ics` — Stateless RFC 5545 `.ics` export preserving exact `studyWeeks` and exam/task alarms.
- `GET/POST /api/timetable`, `PUT/DELETE /api/timetable/<id>` — Client-isolated session REST adapter (frontend defaults to IndexedDB).
- `GET/POST /api/examinations`, `PUT/DELETE /api/examinations/<id>` — Client-isolated session REST adapter.
- `GET/POST /api/reminders`, `PUT/DELETE /api/reminders/<id>` — Client-isolated session REST adapter.
- Existing preserved endpoints: `/api/ocr/jobs`, `/api/process_ocr`, `/api/academics`, `/api/semester_options`, `/api/components`, `/api/drl`, `/api/advise`, `/api/roadmap`, `/api/programs`, `/api/lookup`, `/api/search_subject`, `/api/export.xlsx`, `/api/calendar/feed`, `/api/news`, `/health`.

## Technical Risks & Mitigations

> [!warning] Serverless Bundle & Memory Limits (Vercel Python)
> `requirements.txt` uses `rapidocr` (ONNX Runtime) instead of PyTorch/PaddlePaddle to stay under Vercel's serverless size limits. `.vercelignore` and `vercel.json` must exclude `uploads/**`, `tests/**`, `tools/**`, `docs/**`, `graphify-out/**`, `static/guide/**`, `.venv/**`, and `LocalOCR.py`. SQLite DB seeds automatically into `/tmp/grade.db` on cold start.

> [!caution] iOS Sandbox & Web Notification Limits
> - **No cross-app screen reading**: Only `<input type="file" accept="image/*">`, camera capture, and desktop drag-and-drop are used.
> - **iOS PWA notifications**: Background Web Push requires user installation to Home Screen (iOS 16.4+). App uses Service Worker local notification timer + in-app reminder banners + `.ics` calendar export alarms as reliable fallback.
> - **HEIC photos**: `pillow-heif` handles server-side HEIC decoding when available; friendly error guides iPhone users if JPEG conversion is needed.

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]]
