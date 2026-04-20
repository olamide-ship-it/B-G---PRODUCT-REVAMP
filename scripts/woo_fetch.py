#!/usr/bin/env python3
"""
Fetch WooCommerce products and write a JSON snapshot to backups/.

Usage:
    python scripts/woo_fetch.py                 # fetch all products (paged)
    python scripts/woo_fetch.py --search jameson
    python scripts/woo_fetch.py --ids 123,456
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

STORE = os.environ["WC_STORE_URL"].rstrip("/")
KEY = os.environ["WC_CONSUMER_KEY"]
SECRET = os.environ["WC_CONSUMER_SECRET"]
API = f"{STORE}/wp-json/wc/v3"


def get(path, params=None):
    r = requests.get(f"{API}{path}", auth=(KEY, SECRET), params=params or {}, timeout=30)
    r.raise_for_status()
    return r


def fetch_all(search=None, ids=None):
    products = []
    if ids:
        for pid in ids:
            products.append(get(f"/products/{pid}").json())
        return products

    page = 1
    while True:
        params = {"per_page": 100, "page": page}
        if search:
            params["search"] = search
        r = get("/products", params=params)
        batch = r.json()
        if not batch:
            break
        products.extend(batch)
        total_pages = int(r.headers.get("X-WP-TotalPages", "1"))
        if page >= total_pages:
            break
        page += 1
    return products


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--search", help="Search term (name match)")
    ap.add_argument("--ids", help="Comma-separated product IDs")
    args = ap.parse_args()

    ids = [int(x) for x in args.ids.split(",")] if args.ids else None
    products = fetch_all(search=args.search, ids=ids)

    out_dir = ROOT / "backups"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = out_dir / f"products-{stamp}.json"
    out.write_text(json.dumps(products, indent=2, ensure_ascii=False))

    print(f"Fetched {len(products)} products -> {out}")
    for p in products:
        print(f"  {p['id']:>6}  {p['name']}")


if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as e:
        print(f"HTTP {e.response.status_code}: {e.response.text[:500]}", file=sys.stderr)
        sys.exit(1)
