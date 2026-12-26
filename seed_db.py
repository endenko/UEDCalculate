# -*- coding: utf-8 -*-
"""Seed UED course catalog & CTĐT CSV files into MongoDB Atlas (PyMongo).

Usage:
  python seed_db.py                              # uses MONGODB_URI / MONGODB_DB_NAME (or local fallback)
  python seed_db.py --uri "mongodb+srv://..."    # explicit Atlas URI
  python seed_db.py --skip-if-seeded             # skip when danh_muc_mon already has docs
  python seed_db.py --status                     # print current database backend & counts
"""
from __future__ import annotations

import argparse
import json

import db


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed UED Calculate CSV data into MongoDB Atlas")
    parser.add_argument("--uri", default=None, help="MongoDB Atlas URI (defaults to MONGODB_URI env var)")
    parser.add_argument("--db", dest="db_name", default=None, help="Database name (defaults to MONGODB_DB_NAME or ued_calculate)")
    parser.add_argument("--skip-if-seeded", action="store_true", help="Do not overwrite if danh_muc_mon already contains documents")
    parser.add_argument("--status", action="store_true", help="Print database connection status and counts only")
    args = parser.parse_args()

    db.connect_mongo(uri=args.uri, db_name=args.db_name, force_reconnect=bool(args.uri or args.db_name))
    db.init_db()

    if args.status:
        info = {
            **db.db_status(),
            "stats": {
                "danh_muc_mon": db.get_collection("danh_muc_mon").count_documents({}),
                "hoc_phan": db.get_collection("hoc_phan").count_documents({}),
                "programs": len(db.list_programs()),
            },
        }
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return

    if args.skip_if_seeded and db.get_collection("danh_muc_mon").count_documents({}) > 0:
        print("[seed_db] Skipped: danh_muc_mon already seeded.", db.db_status())
        return

    total = db.seed_from_csv()
    print(f"[seed_db] Done: {total} unique subjects, {len(db.list_programs())} programs ({db.db_status()['backend']}).")


if __name__ == "__main__":
    main()
