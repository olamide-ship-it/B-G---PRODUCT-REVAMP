# B&G Product SEO Revamp

Toolkit to optimise WooCommerce product titles, descriptions and Yoast SEO meta
for the top products on **bottlesandglasses.com.ng**, plus sync a live
activity tracker into Notion.

> **Security:** all keys live in `.env` (gitignored). Never paste live keys into
> chat, commits, or PR descriptions. If they leak, revoke from
> `WooCommerce → Settings → Advanced → REST API` immediately.

## What's in here

```
content/
  products.json      # the source of truth for rewrites (edit this)
  top20.md           # human-readable notes + scorecard
notion/
  schema.md          # Notion DB design + setup steps
scripts/
  woo_fetch.py       # pull current products -> backups/
  woo_update.py      # dry-run or apply updates -> logs/ + backups/
  notion_sync.py     # create DB, sync run logs as rows
.env.example         # fill in -> .env
requirements.txt
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with your rotated keys
```

## Run order

```bash
# 1. Sanity-check connectivity and snapshot current products
python scripts/woo_fetch.py

# 2. Fetch only the target products (example)
python scripts/woo_fetch.py --search casamigos

# 3. Preview the update (no writes)
python scripts/woo_update.py --dry-run

# 4. (Optional) Create the Notion tracker and preview rows
python scripts/notion_sync.py --init
python scripts/notion_sync.py --sync logs/update-dry-run-<timestamp>.json

# 5. Apply to one product first, verify in WP admin
python scripts/woo_update.py --apply --only casamigos

# 6. Apply to the rest
python scripts/woo_update.py --apply

# 7. Sync the final run to Notion
python scripts/notion_sync.py --sync logs/update-apply-<timestamp>.json
```

## Safety features

- **Backups**: every run writes the product's pre-update state to `backups/`.
- **Dry-run**: mandatory-style flag — you must pass either `--dry-run` or `--apply`.
- **Logs**: `logs/update-*.json` records payload sent and response for each product.
- **Selective rollout**: `--only <substring>` to apply to specific products first.
- **Slugs untouched**: we do not change URL slugs (keeps backlinks & ads intact).

## What gets written

| Field | Where | Source |
|---|---|---|
| Product title (`name`) | WooCommerce product | `new_title` |
| Long description | WooCommerce product | `new_description` |
| Short description | WooCommerce product | `new_short_description` |
| Yoast SEO title | `meta_data._yoast_wpseo_title` | `meta_title` |
| Yoast meta description | `meta_data._yoast_wpseo_metadesc` | `meta_description` |
| Yoast focus keyword | `meta_data._yoast_wpseo_focuskw` | `focus_keyword` |
| Yoast Premium synonyms | `meta_data._yoast_wpseo_keywordsynonyms` | `synonyms` (optional) |
| Yoast Premium related keyphrases | `meta_data._yoast_wpseo_focuskeywords` | `secondary_keywords` |

Price, stock, images, categories, slug and SKU are **not** modified.

## Known limitations

- Cannot verify SERP/CTR lift from this toolkit — use Google Search Console + GA4.
- Yoast Premium may store some fields differently; apply to one product first and
  check the WP admin "Yoast SEO" tab.
- Variable products: parent-level copy only.
