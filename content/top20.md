# Top Products — SEO + Conversion Rewrites

**Audience:** Lagos / Nigeria buyers searching for authentic, imported spirits and wine with fast delivery.
**SEO pattern:** `[brand] [type] price in Lagos` / `buy [brand] nigeria` as primary; long-tail variants, size and age expressions as secondary.
**Copy structure:** Hook → Benefits → Use cases → CTA. Local triggers: owambe, Detty December, Lekki/VI/Ikoyi/Mainland, same-day delivery, sealed/original, WhatsApp.

> Note: you listed **15 products** under the "top 20" heading. The 5 remaining slots are open — add them to `content/products.json` in the same shape before we apply.

## Scorecard (what each rewrite aims at)

| Product | Focus keyword | Meta title chars | Meta desc chars |
|---|---|---:|---:|
| Casamigos | casamigos tequila lagos | 60 | 150 |
| Don Julio | don julio tequila lagos | 59 | 148 |
| Olmeca | olmeca tequila lagos | 54 | 134 |
| Sierra | sierra tequila lagos | 59 | 147 |
| Hennessy | hennessy cognac lagos | 55 | 146 |
| Martell | martell cognac lagos | 58 | 142 |
| Jameson | jameson whiskey lagos | 57 | 140 |
| Jack Daniel's | jack daniels whiskey lagos | 55 | 146 |
| Observatory | observatory whisky lagos | 50 | 148 |
| Glenfiddich | glenfiddich whisky lagos | 59 | 148 |
| Agor | agor wine lagos | 55 | 146 |
| Amabile Di Rosa | amabile di rosa lagos | 57 | 149 |
| Bella | bella sweet red wine lagos | 56 | 146 |
| Lamothe Parrot | lamothe parrot bordeaux lagos | 60 | 145 |
| Sandeman | sandeman port lagos | 54 | 148 |

> Machine-readable copy lives in `content/products.json`. Edit there, then run the update script.

## Yoast fields we write

- `_yoast_wpseo_title` → SEO title
- `_yoast_wpseo_metadesc` → meta description
- `_yoast_wpseo_focuskw` → focus keyword

Secondary keywords are included in the JSON for reference; writing them to Yoast requires Premium (keyword synonyms field). We are not pushing those unless you confirm you have Yoast Premium.

## What we intentionally DON'T change

- **Slugs** — changing slugs breaks existing backlinks and any ads pointing to product URLs. If you want a slug cleanup later, we do a redirect plan first.
- **Price, stock, images, categories** — out of scope for this pass.
- **SKU** — untouched.

## Risks

1. **Yoast meta keys**: Standard for Yoast Free. Yoast Premium sometimes stores fields differently — run the dry-run, apply to one product first, verify in the WP admin "Yoast SEO" panel.
2. **WP auth blockers**: Some hosts block Basic Auth over REST unless HTTPS and Application Passwords or WC keys are explicitly allowed. If 401s happen, verify the keys are Read/Write and HTTPS is used.
3. **Variable products**: Rewrites target the parent product. Variation-level descriptions are not modified.
