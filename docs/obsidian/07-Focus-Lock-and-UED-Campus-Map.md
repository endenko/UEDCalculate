---
title: Deep Focus 40-20, Focus Lock & UED Campus Map
date: 2026-12-26
tags:
  - uedcalculate
  - focus-lock
  - pomodoro
  - campus-map
  - indexeddb-v3
aliases:
  - Focus Lock
  - Campus Map
  - Room Decoder
---

# Deep Focus 40-20, Focus Lock & UED Campus Map

> [!abstract] Overview
> Upgrade batch delivering distraction-free studying (**40-20 default**, auto work↔break cycle, **Focus Lock DND**, fullscreen overlay + Wake Lock + tab-switch distraction guard, offline Web Audio ambient noise) alongside an **offline-first UED Campus Map & Room Decoder** (`459 Tôn Đức Thắng`, `16.06165, 108.15912`) and **pre-class room notifications**.

## 1. UED Campus Map & Room Decoder (`static/app/ued-campus.js`)

| Zone Code | Building / Area | Symbolic Name / Alias | Typical Rooms |
|---|---|---|---|
| `CỔNG` | Cổng chính 459 Tôn Đức Thắng | Bãi xe SV & trục chính | — |
| `A` | Khu nhà A (A1–A5) | Nhà Khuê Văn & Hội trường A5 | `A5-206`, `Hội trường A5` |
| `B` | Khu nhà B (B1–B3) | Giảng đường & Hành chính (Đào tạo, CTSV) | `B3-102` |
| `C` | Khu nhà C (C1–C3) | Tòa nhà Khai Trí & Giảng đường Khai Tâm | `C2-301`, khu thí nghiệm |
| `D` | Khu nhà D (D3 / D5 / D9) | Đoàn Kết · Sắc Màu · Cân Bằng | `D5-404`, `D9-301` |
| `TV` | Thư viện & Trung tâm Học liệu | Tự học & tra cứu học thuật | `Thư viện` |
| `TC` | Khu Thực hành Tin học (TC) | Trung tâm Thí nghiệm & Không gian Sáng tạo | `TC-207` |
| `TDTT` | Nhà tập TDTT & Sân thể chất | Sân A, Sân B, Sân bóng, Pickleball, GDQP | `Sân B` |
| `KTX` | Ký túc xá & Căn tin SV | Nội trú & ăn uống | `KTX` |

- **Offline-first SVG map**: works without internet; highlights searched/clicked buildings in `#FFE45C`, shows student's saved classes/exams in that building, and links to Google Maps / OpenStreetMap when online.
- **No fabricated floor numbers**: `decodeUedRoom()` only extracts `floor` / `roomNo` when input matches `[Khu]-[3-digit]`.
- **IndexedDB v3 `room_notes`**: `keyPath: roomKey`, index `buildingId` — saves personal room notes locally (`"Cầu thang phải, ổ cắm hàng cuối"`).

## 2. Focus Lock & Pre-Class Room Alert Pipeline

```mermaid
flowchart TD
    S[Study Hub 40/20 Timer] -->|Start work phase| FL[setFocusLock true, until, allowUrgent]
    FL --> T[ui.js toast muted<br/>except errors/urgent]
    FL --> SW[Service Worker v8<br/>focusLockUntil state]
    TT[Timetable + Exams + studyWeeks] --> SYNC[syncServiceWorkerReminders]
    SYNC -->|Enrich with decodeUedRoom| SW
    SW -->|urgent: true<br/>class 15p / exam| NOTIF[Show Notification → /#campus]
    SW -->|non-urgent while locked| HOLD[Defer until unlock]
```

## 3. Deep Focus Study Hub Upgrades (`static/app/views/study-hub.js`)

- Presets: **40/20 Học sâu** (default), **25/5 Pomodoro**, **45/15 Chuẩn tiết**, **50/10 Deep Work**, and **Tùy chỉnh**.
- Automatic work↔break cycle with break stretch tip + daily cycle goal progress bar (`4 vòng/ngày`).
- **Fullscreen Focus overlay** + `navigator.wakeLock` (graceful fallback) + `visibilitychange` distraction tracker (`focusScore = max(0, 100 - distractions * 10)`).
- **Offline Ambient Sound**: Web Audio API synthesized `Tiếng mưa nhẹ`, `Sóng nâu (Brown Noise)`, and `Âm nền thư viện` (zero external MP3 assets).

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[04-Test-Report-and-Deployment]] · [[06-OCR-Benchmark-and-Student-Features]]
