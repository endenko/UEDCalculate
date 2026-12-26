---
title: MongoDB Atlas (PyMongo) Migration
date: 2026-12-26
tags:
  - uedcalculate
  - mongodb
  - pymongo
  - database
aliases:
  - MongoDB Atlas
  - PyMongo Migration
---

# MongoDB Atlas (PyMongo) Migration

> [!abstract] Overview
> Server-side database fully migrated from SQLite to **MongoDB Atlas (PyMongo)** across `db.py`, `seed_db.py`, `app.py`, `roadmap.py`, `api_v2.py`, and `calendar_feed.py`. Client-side student records remain **local-first in IndexedDB (`ued_calculate_db` v5)**.

## Collections & Indexes

| Collection | Unique Index | Secondary Indexes | Purpose |
|---|---|---|---|
| `hoc_phan` | `(ma_hp, nganh, ten_mon)` | `ten_mon`, `nganh`, `ma_hp`, `khoa` | Full UED CTĐT course catalog (68 programs) |
| `danh_muc_mon` | `ten_mon` | `ma_hp`, `khoa` | Deduplicated unique-subject view for fuzzy OCR matching |
| `calendar_feed` | `token` | — | Private `.ics` subscription feeds (`revoked: 0/1`) |
| `google_calendar` | `session_id` | — | Optional Google Calendar OAuth tokens & `calendar_id` |

## Environment Variables

- `MONGODB_URI` (or `MONGO_URI`): Atlas connection string (`mongodb+srv://...`).
- `MONGODB_DB_NAME`: database name (default: `ued_calculate`).
- `MONGODB_ALLOW_FALLBACK`: set `1` only if you want fallback when Atlas ping fails.

> [!tip] Zero-Crash Fallback
> When `MONGODB_URI` is not yet configured in the environment, `db.py` automatically uses an in-memory PyMongo-compatible adapter (`memory_mongo_fallback`) so local tests and preview deployments stay online without HTTP 500 errors.

## Seeding Atlas

```bash
python seed_db.py --uri "mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/?retryWrites=true&w=majority"
python seed_db.py --status
```

Linked notes: [[00-Index]] · [[02-System-and-Data-Architecture]] · [[04-Test-Report-and-Deployment]]
