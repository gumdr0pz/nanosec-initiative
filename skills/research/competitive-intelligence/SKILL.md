---
name: competitive-intelligence
description: |
  End-to-end competitive intelligence workflows: vendor scouting, pricing tiers, entity dossiers,
  platform architecture briefs, sovereign institution research, and web-extraction fallback
  tactics. Produces structured markdown intel with Admiralty confidence ratings and optional
  Codeberg repo filing.
category: research
tags: [osint, competitive-intelligence, pricing, vendor-research, entity-dossier, intelligence-platforms, sovereign-funds, web-extraction]
triggers:
  - "competitive intelligence"
  - "vendor research"
  - "pricing comparison"
  - "create a dossier about"
  - "intelligence platform"
  - "sovereign fund architecture"
  - "scrape this site"
  - "web extraction failed"
---

# Competitive Intelligence

Class-level skill for end-to-end competitive intelligence workflows: vendor scouting, pricing research, entity dossiers, platform architecture briefs, sovereign institution landscapes, and web-extraction fallback tactics.

## Quick Decision Guide

| What the user wants | Which subsection to use |
|---------------------|-------------------------|
| "Build a dossier on company X" | [Entity Dossier] |
| "Compare pricing for tools in category Y" | [Vendor & Pricing Intelligence] |
| "What tools do the IC / defense use for Z?" | [Intelligence Platform Research] |
| "How many sovereign/waqf funds exist?" | [Sovereign Institution Research] |
| "grade a competitor's URL-list intel dump" | [Assessing Competitor Intel Products] |
| "web_extract returned nothing" / SPA site | [Web Extraction Fallbacks] |

---

# Assessing Competitor Intel Products

When a competitor or allied unit hands you an "intelligence product" that is really a **list of URLs**
(social-media posts, share links, articles) with little analytical overlay, grade it before you respond.

## The Content-Opacity Test
Direct-fetch a sample of the URLs (one per platform) with a desktop User-Agent and inspect the
static response body. Social platforms (Facebook, Threads, Instagram, TikTok) render client-side
and/or block non-logged-in fetches — a URL alone carries **zero self-describing content**.

If ~100% of URLs are non-self-describing, the product is a **raw link inventory**: it transfers
the burden of analysis to the client (they must manually open every link, several behind login).
That opacity is itself the finding and often the strongest competitive counter.

**Do not claim the posts say nothing** — claim the URLs don't say anything without click-through.
The failing is the deliverable, not the underlying content.

Full technique, platform-specific signatures, curl recipe, and grading in
`references/content-opacity-test.md`.

## From opacity to counter
Map each missing analytical layer in the competitor product to a module in your own:
narrative classification, crossover/legitimacy chain, authenticity/bot-share, actor profiling,
Admiralty grading, recommended action. **Exhibit the competitor's document, don't attack it** —
their ceiling becomes your sales asset ("47 URLs, 48 pages, zero 'so what'").

---

# Web Extraction Fallbacks

When `web_extract`, `browser_navigate`, or Firecrawl fail, escalate through this structured fallback stack to maximize data recovery.

## Escalation Ladder

### Step 1: `browser_navigate` + `browser_vision`
- Navigate the URL
- If stalled at "Just a moment..." (Cloudflare), use `browser_vision annotate=true`
- Click cookie-consent dismissals, press Escape to close modals
- Run `document.body.innerText` via `browser_console`

### Step 2: Jina AI static-text proxy
```bash
curl -s "https://r.jina.ai/http://URL"
```
Returns clean markdown without JS execution. Use `http://` (not `https://`) to dodge TLS errors on misconfigured sites.

### Step 3: `curl` + local parsing
```bash
# Strip HTML tags brutally for Canva/Wix/SPA JSON payloads
curl -sL "https://TARGET" | sed 's/<[^>]*>//g' | tr -s '\n' | head -150

# Extract `"text":"..."` pairs from Canva bootstrap JSON
curl -sL "https://TARGET" | grep -oP '"text":"\K[^"]+' | head -50
```

### Step 4: Search metadata fallback
When the site is 404 or empty, the Google search `description` field often contains richer copy than the page itself.

### Step 5: Report honest failure
Never fabricate. Report what was tried and what blocked each method.

## Named Patterns

### Telegram Public Channels
- **Endpoint:** `https://t.me/s/<channelname>` (static widgetized version)
- `t.me/<channelname>` is a JS SPA that injects timelines dynamically
- Limitation: channels with web preview disabled return HTTP 200 but zero message elements
- See `scripts/telegram-channel-scraper.py`

### start.me / Cloudflare
- `https://r.jina.ai/http://start.me/p/...` bypasses Cloudflare challenge

### Malaysian Government .my Sites
- TLS errors common — force `http://` inside Jina AI
- Cookie walls — use `browser_click` then snapshot

### Canva / Wix / SPA Export Sites
- No semantic DOM; content is inside `__canva_website_bootstrap__` JSON
- Regex extraction is the only reliable method without JS execution

---

# Entity Dossier

End-to-end single-target competitive intelligence: build a full dossier on a company, person, or entity from open sources.

## Workflow (Non-Negotiable Sequence)

### Phase 1 — Burst Recon (Parallel)
1. Entity identity search (domain + social handles)
2. Founder/leadership OSINT
3. Service/pricing discovery
4. Client portfolio claims
5. Competitive landscape (top 5–10 similar entities)
6. Industry macro trends

> **Parallelism rule:** Fire all searches together. Do not wait for one to finish before the next.

### Phase 2 — Direct Extraction
7. Scrape core pages via `curl -sL | strip HTML` when web_extract/browser_navigate fail
8. Inspect page source for JSON metadata, Open Graph, embedded client rosters

### Phase 3 — Synthesis & Verification
9. **Client verification matrix:**
   - **A1–A2**: Corroborated by 3rd-party press, job postings, case studies
   - **B1–B2**: Plausible but single-source
   - **C3**: Unverified; treat as reputation signal only
10. **Pricing benchmark**: Map entity against 3-tier spectrum (budget / mid / premium)
11. **Digital footprint audit**: Website infra, social handles, payment gateways, analytics stack
12. **Gap analysis**: Missing capabilities vs industry norm

### Phase 4 — Deliverable
13. Write structured Markdown dossier with BLUF summary and appendices
14. Optional: push to Codeberg repo

## Pitfalls
- **Auth blockers**: If repo push fails, probe with `curl -I` immediately — one-line ask for fresh token
- **Canva/Wix sites**: Use the curl+sed fallback above; never retry a failed tool blindly
- **Pricing not published**: Search for `site:linkedin.com "<entity>" pricing` and benchmark via comparison
- **Client claims unverified**: Document as C3 single-source with a note on plausibility

---

# Vendor & Pricing Intelligence

Scout vendors, extract pricing tiers, and compile tiered competitive briefs.

## Workflow
1. **Scope** — confirm count and domain (e.g., 3 AI tools)
2. **Source hunt** — web_search for pricing pages, aggregators (capterra, hostadvice), gov contract PDFs
3. **Live extraction** — `browser_navigate` + `browser_console` for JS-rendered pricing pages
4. **Handle no-public-pricing** — note "Contact sales" — never fabricate
5. **Currency conversion** — fetch live USD/MYR from xe.com or bnm.gov.my; record rate + date
6. **Compile tiered table** — Free / Entry / Pro / Enterprise; monthly + yearly in both currencies
7. **Source & confidence** — Admiralty-style reliability rating per claim

## Output Format
Lead with BLUF tables. Preferred columns:
| Tier | Tool | Type | Monthly USD | Yearly USD | Monthly MYR | Yearly MYR |

Add a "Conversion Basis" footer with rate + date.

## Pitfalls
- **SearXNG search-only backends**: fallback to browser or Jina AI
- **Pricing pages require cookie consent**: accept via `browser_click`
- **EUR/GBP traps**: convert through USD as anchor, not directly to MYR
- **Cloudflare blocks**: use `https://r.jina.ai/http://URL` as static-text fallback
- **Curated link-aggregate pages**: extract is often just outline; iterate child URLs individually

---

# Intelligence Platform Research

Research structured briefs on intelligence platforms, tools, and systems used by governments, defense, and law enforcement.

## Disambiguation
Intelligence disciplines map to different platform types:

| Discipline | Platform Type | Key Sub-questions |
|------------|---------------|-------------------|
| **HUMINT** | Source mgmt + case mgmt + reporting | Source registry, CI risk, payment tracking |
| **OSINT** | Social monitoring + scraping + dark web | Coverage, API limits, data freshness |
| **SIGINT** | Collection + traffic + cryptanalysis | Focus on contractor ecosystem (classified core) |
| **GEOINT** | Imagery + geospatial + satellite | COTS providers, NGA partnerships |
| **All-Source** | Fusion platforms + entity resolution | Palantir-type, i2-type, custom-built |

## Workflow
1. **Parallel search angles**: government doctrine, vendor landscape, pricing/contracts, architecture papers, academic research
2. **Requirements extraction**: build a matrix from doctrine (FM 2-22, DoD 5200.37, JP 2-0)
3. **Competitive landscape**: map vendors with public/gov pricing, contract references, strengths, limitations
4. **Architecture blueprint**: layered diagram from Presentation to Case & Source to Analytics to Collection
5. **Deliverable**: structured brief with BLUF tables

---

# Sovereign Institution Research

Research the global landscape, governance architecture, and competitive positioning of sovereign institutions (SWFs, waqf funds, national banks, development funds).

## Workflow
1. **Disambiguation & scoping** — user's term may map to multiple institution types; search all angles in parallel
2. **Multi-source architecture extraction** — peer-reviewed papers, regulatory frameworks, annual reports, multilateral reports
3. **Governance stack modeling** — layered table: Policy to Coordination to Banking/Investment to Capital Market to Compliance/Oversight
4. **Count & competitive matrix** — all scales: macro SWF, in-jurisdiction model, micro/retail, academic, adjacent analogs
5. **Barrier & gap analysis** — why the institution type doesn't exist at the desired scale
6. **Dossier to files**: `01-landscape.md`, `02-blueprint.md`, `03-competitive-intel.md`, `README.md`

## Pitfalls
- **Ambiguous terms** (e.g., "waqf bank") — present disambiguation explicitly
- **Academic model vs deployed institution** — flag conceptual vs operational in every row
- **Push-to-create fails on Codeberg** — Forgejo default blocks it; always create remote repo first (UI or API)

---

## Additional References

| File | Contents |
|------|----------|
| `references/external-scraping/osint-vendor-pricing-2026-06-14.md` | Snapshot of OSINT/GSU vendor pricing (Maltego, Babel Street, PimEyes, Talkwalker) with MYR conversions |
| `references/external-scraping/session-2026-06-15-verified-bypasses.md` | Verified SPA anti-detection tactics and session notes |
| `references/external-scraping/sovereign-fund-research-session-2026-06-15.md` | Sovereign fund research session notes |
| `references/external-scraping/spa-canva-extraction.md` | Canva/Wix SPA bootstrap extraction via regex |
| `references/external-scraping/telegram-spa-scraping.md` | Telegram public-channel static scraping (`/s/` endpoint) |
| `references/content-opacity-test.md` | Grading a competitor's URL-list intel product via direct-fetch opacity test (platform signatures, curl recipe, Admiralty grading) |

