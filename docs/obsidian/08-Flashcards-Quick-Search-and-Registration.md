---
title: Flashcards, Global Quick Search & Roadmap Registration
date: 2026-12-26
tags:
  - uedcalculate
  - flashcards
  - quick-search
  - roadmap
  - indexeddb-v4
aliases:
  - Flashcards
  - Ctrl+K Search
---

# Flashcards, Global Quick Search & Roadmap Registration

> [!abstract] Overview
> Final student productivity upgrade bringing **IndexedDB v4 (`flashcards`)**, **Global Quick Search (`Ctrl+K`)**, live **Focus Lock topbar pill**, **mobile quick nav + pre-class alert lead selector**, and **1-click Roadmap course registration**.

## New Capabilities

1. **Flashcards Ôn thi (`#study` Tab 5 — `flashcards` store v4)**
   - Flip-card player with course deck filter, **Đã thuộc / Chưa nhớ** tracking, mastery percentage bar, shuffle, unmastered-only filter, single-card creation, and batch import (`Câu hỏi | Đáp án`).
2. **Global Quick Search (`Ctrl+K` / Topbar Search Button)**
   - Instant accent-insensitive search across all app screens, saved courses, timetable classes, exams, reminders, flashcards, AND live `decodeUedRoom()` lookup (`A5-206`, `TC-207`, `Thư viện` → jumps straight to `#campus`).
3. **Live Topbar Focus Lock Indicator**
   - `#topbarFocusPill` appears globally on the topbar whenever `40/20` Focus Lock is active so students always know non-urgent notifications are muted and can tap to return to the timer.
4. **Settings Mobile Quick Nav & Alert Controls (`static/app/views/settings.js`)**
   - Added 1-tap cards for **Tự học 40-20 & Thẻ nhớ** and **Bản đồ & Phòng học UED**.
   - Selectable pre-class reminder leads (`15m` / `30m` / `1h`) + **Gửi thử** notification test button.
5. **1-Click Course Registration from CTĐT Roadmap (`static/app/views/roadmap.js`)**
   - Shows live registered credits in the current semester (warns when `> 24 TC`) and adds any remaining `chua_hoc` course into `student_courses` (`status: 'in_progress'`, duplicate-safe) with 1 click.
6. **PWA Shortcuts & SW v9**
   - `manifest.webmanifest` adds `Tự học 40-20` (`/#study`) and `Bản đồ UED` (`/#campus`).
   - Service Worker bumped to `ued-calculate-static-v9`.

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[04-Test-Report-and-Deployment]] · [[07-Focus-Lock-and-UED-Campus-Map]]
