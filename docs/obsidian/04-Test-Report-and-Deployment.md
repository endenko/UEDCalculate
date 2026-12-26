---
title: Test Report & Deployment
date: 2026-12-25
tags:
  - testing
  - deployment
  - qa
  - vercel
---

# Test Report & Deployment

## Automated Backend & OCR Suite (`pytest`)

- **Command**: `OCR_LIGHT=1 .venv/Scripts/python.exe -m pytest -q --ignore=tests/test_queue_gunicorn.py -k "not test_consumer_survives_fork"`
- **Scope**: 67 upstream tests + 10 API v2/summary tests (`test_api_v2_and_ocr_summary.py`) + 10 OCR QA conditions (`test_ocr_qa_suite.py`) + 2 JS↔Python exact calculation parity tests (`test_calc_parity.py`) + 8 real-image OCR regression tests (`test_real_ocr_samples.py`) + 2 Campus Map & Focus Lock tests (`test_campus_and_focus.py`) + 3 Credit Planner & Theme Engine tests (`test_planner_and_themes.py`) + 5 MongoDB Atlas migration tests (`test_mongodb_migration.py`).
- **Note**: `test_queue_gunicorn.py` and `test_consumer_survives_fork` are POSIX-only (`os.fork()` / `os.killpg()`) and skipped on Windows hosts.
- **Result**: **107/107 PASSED** (`83.66s`).

## Browser E2E Verification (Playwright Headless Edge)

### Local & Live Production (`https://uedcalculate.vercel.app`)

| Scenario | Verification | Result |
|---|---|---|
| 0. App Shell & PWA | Desktop `1440×900` & live HTTPS, manifest HTTP 200, Service Worker v4 active | PASS |
| Test 1. OCR Timetable | `thoi-khoa-bieu.png` → extracted `tuan='1,5'` → W1 visible, W2 empty, W5 visible | PASS |
| Test 2. OCR Exam | `lich-thi.png` → `2026-12-07`, `13:30`, `B3-102` → exam card & countdown | PASS |
| Test 3a. OCR CPA Summary | `cpa_summary_test.png` → `3.14` / `85 TC` → fabricated **0** fake courses | PASS |
| Test 3b. OCR Transcript | `portal_hk2_2024.png` → extracted `9` rows → CPA gauge updated | PASS |
| Test 4. Multi-Semester CPA | 2-sem weighted CPA `3,25` (NOT simple mean `3,50`); overall `2,50`; retake panel & advising card | PASS |
| Test 5. What-If Simulation | Override `t4_3` `D → A` → `3,50` (`+1,00`); Reset → IndexedDB still `D`; BP/GK/CK & Decimal server verify | PASS |
| Test 6. Offline Mode | Network disconnected → reload served by SW → IndexedDB records persisted | PASS |
| Live Calendar Sync Modal | `.ics` download + Webcal subscription URL / QR + Google OAuth status check | PASS |
| OCR Auto-Detect & Real Portal | `/api/ocr/auto` (`lich-thi.png` → `exam`, `B3-102`) & `/api/ocr/cpa` (`portal_hk2_2024.png` → `CPA 3.46`, `74 TC`, `ĐRL 90`) | PASS |
| Study Hub (`#study`) | Pomodoro log, Attendance 20% tracker, Tuition Estimator (15 TC = 7.200.000 đ) + reminder, Exam Prep 3-task plan | PASS |
| Offline QR Share Modal | Local `qrcode.js` summary cards on Timetable & Grades (zero upload) | PASS |
| IndexedDB v2 Reload | `study_sessions` & `attendance_logs` persisted across full page reload | PASS |
| Deep Focus 40-20 & Focus Lock | Default `40:00`, Focus Lock pill, Fullscreen overlay, ambient Web Audio, tab-switch guard | PASS |
| UED Campus Map & `room_notes` v3 | `A5-206` decoded (`Nhà Khuê Văn · Tầng 2 · Phòng 06`), SVG zone click, Dashboard→`TC-207` jump, note persisted | PASS |
| Flashcards v4, `Ctrl+K` & Settings | Batch import, flip, `50%` mastery persisted, topbar Focus Lock pill, `A5-206` quick search jump, `30m` class lead & test notif | PASS |
| Credit Planner v5 & 6 Color Themes | Dark+Pink `#DB2777`, Light+Yellow, custom `#14B8A6` persisted, auto-arrange failed/CTĐT, GPA-boost recs, `credit_plans` reload | PASS |
| Responsive Mobile | `390×844` viewport screenshots, zero horizontal overflow | PASS |
| Console / Page Errors | `0` page errors, `0` unexpected console errors | PASS |

## Visual Polish Fixes Applied After Screenshot Review

1. Fixed `.week-bar-strip` flex layout so all 18 week bars render on one single row at `390px` mobile width.
2. Updated `nearestLetter()` in `static/app/calc-engine.js` to prefer `A` over `A+` (since both equal `4.0`).
3. Adjusted SVG CPA gauge threshold labels (`2,5` / `3,2` / `3,6`) outward so they never overlap the white thumb marker dot.
4. Fixed mobile wrapping of the `Thiết lập học kỳ` checklist close button and compact segmented pill tabs.

## Knowledge Graph

- Re-indexed with **Graphify AST**: `94` code files, `2,051` nodes, `5,440` edges, `78` communities (`graphify-out/graph.json`).

## Deployment

- **GitHub Repository**: `https://github.com/endenko/UEDCalculate` (pushed separately without overwriting `endenko/CaculateGradeUED`).
- **Live Vercel URL**: `https://uedcalculate.vercel.app` (`READY`, Python 3.12 serverless with RapidOCR ONNX).
- **Live HTTPS Smoke Test Results**:
  - `GET /health` → `200 OK` (`rapidocr: true`, `queue_worker: true`, `status: "ok"`)
  - `GET /` → `200 OK` (`UED Calculate` app shell, `5,611` bytes)
  - `GET /manifest.webmanifest` & `GET /sw.js` → `200 OK`
  - `GET /api/academic/courses?q=cau+truc+du+lieu&limit=2` → `200 OK` (`31231070 — Cấu trúc dữ liệu và giải thuật`)
  - `POST /api/academic/grades/calculate` → `200 OK` (`scoped.cpa: 3.25`, `rule: "qd1586"`)
  - `POST /api/ocr/timetable` (`thoi-khoa-bieu.png`) → `200 OK` (`ma_hp: "31241014"`, `tiet: [1, 2]`, `tuan: [1, 5]`, `week_start: "2026-08-17"`, `confidence: 85`)

Linked notes: [[00-Index]] · [[01-Repository-Audit-and-Feature-Mapping]] · [[02-System-and-Data-Architecture]] · [[03-API-Contracts-and-Risks]] · [[06-OCR-Benchmark-and-Student-Features]] · [[07-Focus-Lock-and-UED-Campus-Map]] · [[08-Flashcards-Quick-Search-and-Registration]] · [[09-Credit-Planner-and-Theme-System]] · [[10-MongoDB-Atlas-Migration]]
