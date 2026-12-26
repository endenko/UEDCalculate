---
title: System & Data Architecture
date: 2026-12-25
tags:
  - architecture
  - database
  - indexeddb
  - pwa
---

# System & Data Architecture

## High-Level Architecture

```mermaid
flowchart TB
    subgraph Client["Browser / PWA (Mobile-first)"]
        UI["UED Calculate Views (19 Screens)"]
        Editor["Canvas Image Crop / Rotate / Contrast"]
        Calc["calc-engine.js (Offline Decimal x10000)"]
        IDB[("IndexedDB: ued_calculate_db (11 stores)")]
        SW["Service Worker (uedcalculate-v3)"]
        UI --> Editor
        UI --> Calc
        UI --> IDB
        SW -.->|"Precache App Shell + Deduplicated Reminders"| UI
    end

    subgraph Backend["Flask Backend (Vercel Serverless / Docker)"]
        API["api_v2.py + app.py"]
        Queue["ocr_queue.OcrQueue"]
        OCR["ocr/engines.py + ocr/prepare.py + schedule_ocr.py + ocr_summary.py"]
        Core["regulations.py + solver.py + advising.py + roadmap.py"]
        SQLite[("SQLite Catalog (Read-only UED Data)")]
        API --> Queue --> OCR
        API --> Core
        OCR --> SQLite
        Core --> SQLite
    end

    Editor -->|"Multipart Image (Confirm Before Save)"| API
    UI -->|"Catalog, Roadmap, Verify Calc, Export"| API
```

## Local-First IndexedDB Schema (`ued_calculate_db`, v1)

| # | Object Store | Key Path | Indexes | Purpose |
|---|---|---|---|---|
| 1 | `student_profile` | `profileId` | — | Profile, cohort (`K2020..K2026`), regulation rule, program, target CPA, optional OCR `summarySnapshot`. |
| 2 | `academic_years` | `academicYearId` | `isCurrent` | Academic year ranges (`2024-2025`, `2025-2026`, `2026-2027`). |
| 3 | `semesters` | `semesterId` | `academicYearId`, `isCurrent` | HK1, HK2, Hè, Phụ, `weekStartDate`, `isCurrent`. |
| 4 | `courses` | `courseId` | `courseCode`, `courseName` | Cached/custom course metadata linked with UED catalog. |
| 5 | `student_courses` | `recordId` | `semesterId`, `courseCode`, `courseStatus` | Detailed grades, attempts (`attemptNumber`), `score10`, `letterGrade`, `gradePoint`, `source`. |
| 6 | `timetables` | `timetableId` | `semesterId`, `weekday` | Weekly schedule rows with exact `studyWeeks: int[]`, `periods: int[]`, `startTime`, `endTime`, `classroom`. |
| 7 | `examinations` | `examId` | `semesterId`, `examDate` | Exam entries with `sbd`, `examMethod`, `examType`, `classroom`, `status`, `reminderLeads`. |
| 8 | `ocr_jobs` | `ocrJobId` | `imageType`, `createdAt` | OCR audit log; `originalImage` stored ONLY if user opts in. |
| 9 | `reminders` | `reminderId` | `dueDate`, `isCompleted`, `category` | Assignments, group projects, deadlines, tuition, registration tasks. |
| 10 | `grade_simulations` | `simulationId` | `createdAt` | Saved What-If scenarios (never mutates `student_courses`). |
| 11 | `app_settings` | `settingId` | — | Theme, notification preferences, privacy flags, onboarding state. |

> [!important] Privacy & Legacy Migration
> Personal records NEVER leave the device unless the student explicitly triggers `.ics` subscription feed, Google Calendar sync, or JSON export. On first boot, `static/app/db.js` safely migrates any existing `localStorage` keys (`kanna_transcript_v2`, `ued_table2`, `ued_schedule_v1`, `ued_reminders_v1`, `ued_program`) without destroying them.

## Grade Calculation Rules

- **Cohort Mapping**:
  - `K2020` and earlier → `qd1473` (no `A+`/`B+`/`C+`/`D+`, best attempt counts in CPA, summer merges into HK2).
  - `K2021–K2024` → `qd1586` (QĐ 1586/QĐ-ĐHSP, `A+` from 9.5 = 4.0, failed retake uses latest attempt, passed improvement keeps highest).
  - `K2025+` → `qd2025` (grading bands per QĐ 1586; year standing 39/78/117 per QĐ 1498).
- **Exact Arithmetic**: Python `Decimal(..., ROUND_HALF_UP)` on backend; integer-scaled `×10000` math in `static/app/calc-engine.js` offline.

Linked notes: [[00-Index]] · [[01-Repository-Audit-and-Feature-Mapping]] · [[03-API-Contracts-and-Risks]]
