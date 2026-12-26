---
title: OCR Benchmark & Student Feature Expansion
date: 2026-12-26
tags:
  - uedcalculate
  - ocr
  - benchmark
  - student-features
  - indexeddb-v2
aliases:
  - OCR Benchmark
  - Study Hub
---

# OCR Benchmark & Student Feature Expansion

> [!summary] Key Upgrades Delivered
> 1. **Smart Auto-Detect OCR (`/api/ocr/auto`)** — single-pass OCR classification across 5 screenshot types with mode-mismatch hints and 1-click re-scan switching.
> 2. **Latin Extended & Portal Footer Fixes (`ocr_summary.py`, `app.py`)** — fixed RapidOCR diacritics (`lüy`, `Näm`, `Töng sō`, `tlic Ilty`, `h4 4`) and header `10.0` false positives; added `drl_semester` / `drl_cumulative` extraction.
> 3. **Batch Multi-Image OCR Queue** — upload 2–6 screenshots at once with per-item review status (never auto-saving unconfirmed records).
> 4. **IndexedDB v2 (`ued_calculate_db`)** — added `study_sessions` and `attendance_logs` stores (backward-compatible with v1 JSON backups).
> 5. **Study Hub (`#study`)** — Pomodoro & study streak logger, UED 20% attendance / cấm thi tracker, credit-based tuition estimator (NĐ 116 vs ngoài Sư phạm), and smart exam-readiness cluster detector with 1-click T-7/T-3/T-1 revision task generator.
> 6. **Offline QR Share Cards** — Timetable week summary & Grades CPA summary rendered locally via `qrcode.js` without uploading student data.

## Real-Image OCR Benchmark (Before vs After)

| Sample Image | Endpoint | Before Fix | After Fix |
|---|---|---|---|
| `tests/fixtures/portal_hk2_2024.png` | `/api/ocr/cpa` | Missing `cpa_4`, `cpa_10`, `accumulated_credits`, `drl_semester` | **GPA 8.67 / 3.81, CPA 8.20 / 3.46, 74 TC, ĐRL 90, HK2 2024–2025** |
| `tests/fixtures/portal_hk2_2024.png` | `/api/ocr/transcript` | 9 rows, `term` ok | **9 rows (9/9 coded), `term` HK2 2024–2025** |
| `tests/fixtures/portal_hk2_2024.png` | `/api/ocr/grade-summary` | False-positive `diem_10 = 10.0` from header `"Diêm HP hê 10"` | **Clean (`diem_10 != 10.0`)** |
| `uploads/1e448062-...jpg` | `/api/ocr/cpa` | `term=None`, only `gpa_10=8.55` | **HK1 2025–2026, GPA 8.55 / 3.74, CPA 3.74, 13 TC, ĐRL 92** |
| `tests/fixtures/thoi-khoa-bieu.png` | `/api/ocr/auto` | Not available | **Auto-detected `timetable` · `tiet=[1,2]`, `tuan=[1,5]`** |
| `tests/fixtures/lich-thi.png` | `/api/ocr/auto` | Not available | **Auto-detected `exam` · `B3-102`, `2026-12-07`** |
| `tests/fixtures/lich-thi.png` | `/api/ocr/timetable` | Silent empty/wrong parse | **`modeMismatch=True`, suggests `exam`** |
| `uploads/synthetic_handwriting.png` | `/api/ocr/transcript` (`source_mode=handwriting`) | Not exposed in UI | **>= 8 courses extracted via UI source-mode chips** |

## Single-Pass `/api/ocr/auto` Flow

```mermaid
flowchart LR
    U[Screenshot Upload] --> P[EXIF / Phone Prep]
    P --> R[RapidOCR ONNX<br/>single pass]
    R --> D[detect_screenshot_type]
    D -->|timetable| T[parse_timetable]
    D -->|exam| E[parse_exam]
    D -->|transcript| TR[parse_computer + term]
    D -->|cpa| C[parse_cpa_summary<br/>zero fake rows]
    D -->|grade_summary| G[parse_component_scores]
    T & E & TR & C & G --> RV[Editable Review UI<br/>Confirm before save]
    RV --> IDB[(IndexedDB v2)]
```

## IndexedDB v2 New Object Stores

- **`study_sessions`** (`keyPath: sessionId`, indexes: `courseCode`, `completedAt`)
  - Tracks Pomodoro / self-study focus duration, subject, mode, and date for daily totals and streak analytics.
- **`attendance_logs`** (`keyPath: attendanceId`, indexes: `semesterId`, `courseKey`)
  - Stores `totalPeriods`, `maxAllowedPeriods = floor(totalPeriods * 0.20)`, and timestamped `absences[]` entries to alert students approaching UED's 20% exam-ban threshold.

> [!tip] Token-Saving Workflow
> This iteration used **Serena MCP** for targeted Python symbol lookups (`_run_ocr_file`, `_dispatch_sync_ocr`, `extract_term`), **Graphify AST** to orient god nodes and community structure, and **Obsidian** notes to persist decisions cleanly across sessions.

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[03-API-Contracts-and-Risks]] · [[04-Test-Report-and-Deployment]]
