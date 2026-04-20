# Top Products — SEO + Conversion Rewrites

**Audience:** Lagos / Nigeria buyers searching for authentic, imported spirits and wine with fast delivery.
**SEO pattern:** `[brand] [type] price in Lagos` / `buy [brand] nigeria` as primary; long-tail variants, size and age expressions as secondary.
**Copy structure:** Hook → Benefits → Use cases → CTA. Local triggers: owambe, Detty December, Lekki/VI/Ikoyi/Mainland, same-day delivery, sealed/original, WhatsApp.

> Covers all **20 products**: 6 spirits, 4 whiskeys, 5 wines, plus Bols Vodka, Castillo Rum, Cîroc Vodka, Domino and Sweet Kiss.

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
| Bols Vodka | bols vodka lagos | 54 | 142 |
| Castillo | castillo rum lagos | 51 | 143 |
| Cîroc | ciroc vodka lagos | 60 | 140 |
| Domino | domino wine lagos | 51 | 140 |
| Sweet Kiss | sweet kiss wine lagos | 54 | 148 |

> Machine-readable copy lives in `content/products.json`. Edit there, then run the update script.

## Yoast fields we write

**Yoast (Free):**
- `_yoast_wpseo_title` → SEO title
- `_yoast_wpseo_metadesc` → meta description
- `_yoast_wpseo_focuskw` → focus keyword

**Yoast Premium (enabled — you confirmed):**
- `_yoast_wpseo_keywordsynonyms` → JSON list of synonyms for the focus keyphrase (from optional `synonyms` field in products.json)
- `_yoast_wpseo_focuskeywords` → JSON list of `{keyword, score}` for related keyphrases (from the existing `secondary_keywords` field)

> Premium verification: after applying to Casamigos, open the product in WP admin → Yoast SEO panel → confirm that the "Keyphrase synonyms" and "Related keyphrases" tabs are populated. If they are empty, Yoast may store them under a slightly different key on your version — flag it and we'll adjust.

## What we intentionally DON'T change

- **Slugs** — changing slugs breaks existing backlinks and any ads pointing to product URLs. If you want a slug cleanup later, we do a redirect plan first.
- **Price, stock, images, categories** — out of scope for this pass.
- **SKU** — untouched.

## Risks

1. **Yoast meta keys**: Standard for Yoast Free. Yoast Premium sometimes stores fields differently — run the dry-run, apply to one product first, verify in the WP admin "Yoast SEO" panel.
2. **WP auth blockers**: Some hosts block Basic Auth over REST unless HTTPS and Application Passwords or WC keys are explicitly allowed. If 401s happen, verify the keys are Read/Write and HTTPS is used.
3. **Variable products**: Rewrites target the parent product. Variation-level descriptions are not modified.
