#!/usr/bin/env python3
"""
Sync the update run to a Notion database that tracks:
Product (title), Status, Before Title, After Title, Focus Keyword,
Meta Title, Meta Description, SEO Changes, Notes, Last Updated.

First run creates the database under NOTION_PARENT_PAGE_ID.
Subsequent runs upsert rows by Product title.

Usage:
    python scripts/notion_sync.py --init            # create the DB only
    python scripts/notion_sync.py --sync logs/update-apply-<timestamp>.json
    python scripts/notion_sync.py --sync logs/update-dry-run-<timestamp>.json
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
PARENT_PAGE_ID = os.environ["NOTION_PARENT_PAGE_ID"]
NOTION_VERSION = "2022-06-28"

DB_ID_FILE = ROOT / ".notion_db_id"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": NOTION_VERSION,
    "Content-Type": "application/json",
}


def api(method, path, **kwargs):
    r = requests.request(method, f"https://api.notion.com/v1{path}", headers=HEADERS, timeout=30, **kwargs)
    if not r.ok:
        print(f"Notion {method} {path} -> {r.status_code}: {r.text}", file=sys.stderr)
        r.raise_for_status()
    return r.json()


def create_database():
    payload = {
        "parent": {"type": "page_id", "page_id": PARENT_PAGE_ID},
        "title": [{"type": "text", "text": {"content": "B&G Product SEO Tracker"}}],
        "properties": {
            "Product": {"title": {}},
            "Status": {
                "select": {
                    "options": [
                        {"name": "Pending", "color": "gray"},
                        {"name": "In Progress", "color": "yellow"},
                        {"name": "Completed", "color": "green"},
                        {"name": "Error", "color": "red"},
                    ]
                }
            },
            "Product ID": {"number": {}},
            "Before Title": {"rich_text": {}},
            "After Title": {"rich_text": {}},
            "Focus Keyword": {"rich_text": {}},
            "Meta Title": {"rich_text": {}},
            "Meta Description": {"rich_text": {}},
            "SEO Changes": {"multi_select": {
                "options": [
                    {"name": "Title", "color": "blue"},
                    {"name": "Description", "color": "purple"},
                    {"name": "Short Description", "color": "pink"},
                    {"name": "Meta Title", "color": "orange"},
                    {"name": "Meta Description", "color": "brown"},
                    {"name": "Focus Keyword", "color": "green"},
                    {"name": "Synonyms", "color": "yellow"},
                    {"name": "Related Keyphrases", "color": "red"},
                ]
            }},
            "Notes": {"rich_text": {}},
            "Last Updated": {"date": {}},
        },
    }
    db = api("POST", "/databases", json=payload)
    DB_ID_FILE.write_text(db["id"])
    print(f"Created database {db['id']} -> recorded in {DB_ID_FILE}")
    return db["id"]


def get_or_create_db():
    if DB_ID_FILE.exists():
        return DB_ID_FILE.read_text().strip()
    return create_database()


def find_page(db_id, product_name):
    res = api("POST", f"/databases/{db_id}/query", json={
        "filter": {"property": "Product", "title": {"equals": product_name}},
        "page_size": 1,
    })
    return (res.get("results") or [None])[0]


def rt(text, limit=2000):
    if not text:
        return []
    return [{"type": "text", "text": {"content": text[:limit]}}]


def row_props(entry, now_iso):
    before = entry.get("before", {})
    after = entry.get("after", {})
    payload = entry.get("payload", {})
    applied = entry.get("applied", False)

    changes = []
    if "name" in payload: changes.append("Title")
    if "description" in payload: changes.append("Description")
    if "short_description" in payload: changes.append("Short Description")
    meta_keys = {m["key"]: m.get("value", "") for m in (payload.get("meta_data") or []) if isinstance(m, dict)}
    if "_yoast_wpseo_title" in meta_keys: changes.append("Meta Title")
    if "_yoast_wpseo_metadesc" in meta_keys: changes.append("Meta Description")
    if "_yoast_wpseo_focuskw" in meta_keys: changes.append("Focus Keyword")
    if "_yoast_wpseo_keywordsynonyms" in meta_keys: changes.append("Synonyms")
    if "_yoast_wpseo_focuskeywords" in meta_keys: changes.append("Related Keyphrases")

    status = "Completed" if applied else ("Error" if "error" in entry else "Pending")

    return {
        "Product": {"title": rt(after.get("name") or payload.get("name") or before.get("name") or "Unknown")},
        "Status": {"select": {"name": status}},
        "Product ID": {"number": entry.get("id")},
        "Before Title": {"rich_text": rt(before.get("name", ""))},
        "After Title": {"rich_text": rt(payload.get("name") or after.get("name", ""))},
        "Focus Keyword": {"rich_text": rt(meta_keys.get("_yoast_wpseo_focuskw", ""))},
        "Meta Title": {"rich_text": rt(meta_keys.get("_yoast_wpseo_title", ""))},
        "Meta Description": {"rich_text": rt(meta_keys.get("_yoast_wpseo_metadesc", ""))},
        "SEO Changes": {"multi_select": [{"name": c} for c in changes]},
        "Notes": {"rich_text": rt(entry.get("error", ""))},
        "Last Updated": {"date": {"start": now_iso}},
    }


def sync_log(log_path):
    db_id = get_or_create_db()
    log = json.loads(Path(log_path).read_text())
    now_iso = datetime.now(timezone.utc).isoformat()

    for entry in log["products"]:
        name = (entry.get("payload") or {}).get("name") or (entry.get("before") or {}).get("name") or "Unknown"
        existing = find_page(db_id, name)
        props = row_props(entry, now_iso)
        if existing:
            api("PATCH", f"/pages/{existing['id']}", json={"properties": props})
            print(f"[UPD] {name}")
        else:
            api("POST", "/pages", json={"parent": {"database_id": db_id}, "properties": props})
            print(f"[NEW] {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true", help="Only create the database")
    ap.add_argument("--sync", help="Path to logs/update-*.json to sync")
    args = ap.parse_args()

    if args.init:
        get_or_create_db()
        return
    if not args.sync:
        print("Pass --init or --sync <log-file>", file=sys.stderr)
        sys.exit(2)
    sync_log(args.sync)


if __name__ == "__main__":
    main()
