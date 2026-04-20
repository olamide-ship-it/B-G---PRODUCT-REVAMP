# Notion Tracker — "B&G Product SEO Tracker"

Created automatically the first time `scripts/notion_sync.py` runs.
The database is created under whatever page you share with the Notion integration
(set via `NOTION_PARENT_PAGE_ID` in `.env`).

## Setup (one-time)

1. Go to https://www.notion.so/my-integrations → **New integration**.
   - Name: `B&G Product SEO`
   - Workspace: your workspace
   - Type: **Internal**
   - Capabilities: **Read**, **Insert**, **Update** content
2. Copy the "Internal Integration Token" (starts with `secret_...`) into `.env` as `NOTION_TOKEN`.
3. In Notion, create (or pick) a page to hold the tracker. Click **Share** → **Invite** → select the integration.
4. Copy that page's ID into `.env` as `NOTION_PARENT_PAGE_ID` (the 32-char hex in the URL).
5. Run: `python scripts/notion_sync.py --init`
   - This creates the database and saves its ID in `.notion_db_id` (gitignored).

## Database properties

| Property | Type | Purpose |
|---|---|---|
| Product | Title | Name of the product (post-update) |
| Status | Select | Pending / In Progress / Completed / Error |
| Product ID | Number | WooCommerce product ID |
| Before Title | Rich text | Title prior to the update |
| After Title | Rich text | New title pushed to Woo |
| Focus Keyword | Rich text | Yoast focus keyword |
| Meta Title | Rich text | Yoast SEO title |
| Meta Description | Rich text | Yoast meta description |
| SEO Changes | Multi-select | Which fields changed (Title, Description, Meta Title, etc.) |
| Notes | Rich text | Errors or manual notes |
| Last Updated | Date | Last sync timestamp |

## Sync flow

```
python scripts/woo_update.py --dry-run        # produces logs/update-dry-run-<ts>.json
python scripts/notion_sync.py --sync logs/update-dry-run-<ts>.json   # preview rows as Pending

# review in Notion, then:
python scripts/woo_update.py --apply          # produces logs/update-apply-<ts>.json
python scripts/notion_sync.py --sync logs/update-apply-<ts>.json     # flips rows to Completed
```

Rows are upserted by **Product title** — re-running the sync updates existing rows, not duplicates.
