#!/usr/bin/env python3
"""
Update WooCommerce products from content/products.json.

Writes a per-product snapshot of the OLD values to backups/ before any change,
then PUTs the new values. Yoast SEO meta is written via meta_data keys
(_yoast_wpseo_title, _yoast_wpseo_metadesc, _yoast_wpseo_focuskw).

Usage:
    python scripts/woo_update.py --dry-run
    python scripts/woo_update.py --apply
    python scripts/woo_update.py --apply --only jameson,hennessy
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

YOAST_TITLE = "_yoast_wpseo_title"
YOAST_DESC = "_yoast_wpseo_metadesc"
YOAST_FOCUS = "_yoast_wpseo_focuskw"
# Yoast Premium only
YOAST_SYNONYMS = "_yoast_wpseo_keywordsynonyms"
YOAST_RELATED = "_yoast_wpseo_focuskeywords"


def wc_get(path):
    r = requests.get(f"{API}{path}", auth=(KEY, SECRET), timeout=30)
    r.raise_for_status()
    return r.json()


def wc_put(path, payload):
    r = requests.put(f"{API}{path}", auth=(KEY, SECRET), json=payload, timeout=30)
    r.raise_for_status()
    return r.json()


def find_product(row):
    """Resolve product by ID, sku, or fuzzy name search."""
    if row.get("product_id"):
        return wc_get(f"/products/{row['product_id']}")
    if row.get("sku"):
        hits = wc_get(f"/products?sku={row['sku']}")
        if hits:
            return hits[0]
    if row.get("match_name"):
        hits = wc_get(f"/products?search={requests.utils.quote(row['match_name'])}&per_page=5")
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            raise RuntimeError(
                f"Ambiguous match for '{row['match_name']}': {[(h['id'], h['name']) for h in hits]}"
            )
    raise RuntimeError(f"No product resolved for row: {row}")


def build_meta_patch(existing_meta, updates):
    """Preserve existing meta_data; upsert the Yoast keys."""
    keep = [m for m in existing_meta if m["key"] not in updates]
    merged = keep + [{"key": k, "value": v} for k, v in updates.items() if v]
    return merged


def process(row, apply_changes, log):
    prod = find_product(row)
    pid = prod["id"]
    before = {
        "id": pid,
        "name": prod["name"],
        "slug": prod["slug"],
        "description": prod["description"],
        "short_description": prod["short_description"],
        "meta_data": prod.get("meta_data", []),
    }

    yoast = {}
    if row.get("meta_title"):
        yoast[YOAST_TITLE] = row["meta_title"]
    if row.get("meta_description"):
        yoast[YOAST_DESC] = row["meta_description"]
    if row.get("focus_keyword"):
        yoast[YOAST_FOCUS] = row["focus_keyword"]

    # Yoast Premium: synonyms + related keyphrases.
    # Stored by Yoast as JSON-encoded strings in the meta_data values.
    if row.get("synonyms"):
        yoast[YOAST_SYNONYMS] = json.dumps(row["synonyms"])
    secondary = row.get("secondary_keywords") or []
    if secondary:
        yoast[YOAST_RELATED] = json.dumps(
            [{"keyword": kw, "score": ""} for kw in secondary]
        )

    payload = {}
    if row.get("new_title"):
        payload["name"] = row["new_title"]
    if row.get("new_description"):
        payload["description"] = row["new_description"]
    if row.get("new_short_description"):
        payload["short_description"] = row["new_short_description"]
    if yoast:
        payload["meta_data"] = build_meta_patch(before["meta_data"], yoast)

    log["products"].append({
        "id": pid,
        "before": before,
        "payload": payload,
        "applied": False,
    })

    if not apply_changes:
        print(f"[DRY-RUN] would update {pid}: {prod['name']!r} -> {payload.get('name', '(unchanged)')}")
        return

    updated = wc_put(f"/products/{pid}", payload)
    log["products"][-1]["applied"] = True
    log["products"][-1]["after"] = {
        "name": updated["name"],
        "slug": updated["slug"],
    }
    print(f"[OK] updated {pid}: {updated['name']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "content" / "products.json"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--only", help="Comma-separated substrings of match_name to filter")
    args = ap.parse_args()

    if args.apply == args.dry_run:
        print("Pass exactly one of --dry-run or --apply", file=sys.stderr)
        sys.exit(2)

    with open(args.input, encoding="utf-8") as f:
        rows = json.load(f)

    if args.only:
        filters = [s.strip().lower() for s in args.only.split(",") if s.strip()]
        rows = [r for r in rows if any(f in (r.get("match_name") or "").lower() for f in filters)]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_dir = ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    (ROOT / "backups").mkdir(exist_ok=True)

    log = {"timestamp": stamp, "mode": "apply" if args.apply else "dry-run", "products": []}

    for row in rows:
        try:
            process(row, args.apply, log)
        except Exception as e:
            log["products"].append({"error": str(e), "row": row})
            print(f"[ERR] {row.get('match_name')}: {e}", file=sys.stderr)

    log_path = log_dir / f"update-{log['mode']}-{stamp}.json"
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False))
    backup_path = ROOT / "backups" / f"before-update-{stamp}.json"
    backup_path.write_text(json.dumps(
        [p["before"] for p in log["products"] if "before" in p], indent=2, ensure_ascii=False
    ))
    print(f"\nLog:    {log_path}")
    print(f"Backup: {backup_path}")


if __name__ == "__main__":
    main()
