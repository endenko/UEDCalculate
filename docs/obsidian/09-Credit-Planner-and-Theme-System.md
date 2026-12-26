---
title: Smart Credit Planner, Course Recommender & Theme System
date: 2026-12-26
tags:
  - uedcalculate
  - credit-planner
  - recommender
  - themes
  - indexeddb-v5
aliases:
  - Credit Planner
  - Theme System
---

# Smart Credit Planner, Course Recommender & Theme System

> [!abstract] Overview
> Major personalization & academic planning upgrade delivering **Smart Credit Planning & Course Recommendations (`#planner`)** backed by real UED CTĐT curriculum data (`roadmap.py`), plus **Light / Dark / System** modes with **6 curated color palettes + custom hex picker** (`static/app/theme.js`).

## 1. Credit Planner & Course Recommender (`POST /api/academic/planner/recommend`)

Priority order used by the deterministic credit-balanced bin-packer:
1. **`P1` Học lại (Retake Failed)**: `F` courses not yet passed in any subsequent attempt.
2. **`P2` Trễ lộ trình (Overdue Required)**: mandatory CTĐT courses from earlier semesters (`hoc_ky < next_sem_no`).
3. **`P3` Đúng lộ trình (Upcoming Required)**: mandatory CTĐT courses ordered by `hoc_ky`.
4. **`P4` Cải thiện kéo CPA (`D / D+ / C`)**: ranked descending by projected CPA gain if retaken to `A`.
5. **`P5` Tự chọn (Electives)**: fills up to `tu_chon_toi_thieu - elective_done_credits`.

- Supports presets: **Nhẹ (15 TC)**, **Chuẩn (18 TC)**, **Tăng tốc (22 TC)**, custom slider **`12–24 TC`**, and optional **Học kỳ Hè (`≤ 9 TC`)**.
- Stored offline in **IndexedDB v5 `credit_plans`** (`planId: 'main'`), with `←`/`→` buttons to move courses across semesters and 1-click **"Đưa Kỳ tới vào Bảng điểm"**.

## 2. Theme & 6 Color Palettes (`static/app/theme.js`)

| Palette ID | Display Name | Primary | Deep | Light Tint |
|---|---|---|---|---|
| `ued_blue` | Xanh UED | `#2455D6` | `#173E9B` | `#E8F0FF` |
| `pink` | Hồng Sakura | `#DB2777` | `#9D174D` | `#FCE7F3` |
| `yellow` | Vàng Hướng Dương | `#D97706` | `#92400E` | `#FEF3C7` |
| `mint` | Xanh Ngọc Mint | `#059669` | `#065F46` | `#D1FAE5` |
| `purple` | Tím Lavender | `#7C3AED` | `#5B21B6` | `#EDE9FE` |
| `coral` | Cam Hoàng Hôn | `#EA580C` | `#9A3412` | `#FFEDD5` |

- Supports **Sáng (`light`) / Tối (`dark`) / Theo máy (`system`)** + arbitrary **custom `#RRGGBB`** color derivation (`deriveCustomPalette`).
- Inline anti-flash script in `templates/index.html` reads `localStorage.getItem('uedcalc_theme_cache')` before first paint.

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[04-Test-Report-and-Deployment]] · [[08-Flashcards-Quick-Search-and-Registration]]
