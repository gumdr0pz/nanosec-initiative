# SPA / Canva / Wix Site Extraction Reference

## Problem
Many Malaysian small-agency websites are built with Canva Sites, Wix, or lightweight SPA builders. `web_extract` and `browser_navigate` often fail on these because:
- Canva exports as a `__canva_website_bootstrap__` JSON payload with no semantic HTML.
- `browser_navigate` requires Chrome/headless browser which may not be installed (`agent-browser install` needed).
- Cloudflare or cookie walls block automated extraction.

## Fallback Stack (ordered by speed)

### 1. Curl + sed strip (fastest, catches Canva text)
```bash
curl -sL "https://TARGET" | sed 's/<[^>]*>//g' | tr -s '\n' | head -150
```
- Works on Canva exports because the JSON payload contains un-escaped text strings mixed with JS.
- `sed 's/<[^>]*>//g'` brutally strips all HTML tags, surfacing raw text.
- `tr -s '\n'` collapses blank lines.

### 2. grep for known patterns inside raw HTML
Canva sites embed text within font-family/style JSON. Search for:
```bash
curl -sL "https://TARGET" | grep -oP '"text":"\K[^"]+' | head -50
```
This extracts all `"text":"..."` fields from the Canva JSON payload.

### 3. Info-ad / meta-description harvest
When the site is 404 or empty, the `description` field in Google/search results often contains the richest available copy:
```bash
web_search query='site:TARGET OR "TARGET" services pricing about'
```
Then read `description` fields from search results — often richer than the site itself for single-page builders.

## Applied Cases
- `socialyana.co` — Canva export, full bio and client claims recovered via `sed` strip of curl'd HTML.
- `socialyana.co/thestrategy` — Same approach; e-book pricing and founder bio surfaces from unescaped JSON text fields.
- `socialyana.co/results` — Meta-description only source for tagline "cheapest in town".

## Authoritative Note
Canva Sites do not expose semantic DOM in a way that `curl -s` or `web_extract` can parse cleanly without JavaScript execution. The `sed` strip is a crude but effective workaround. The text is there — just entangled in Bootstrap JSON. The key insight is that Canva stores text in `"text":"..."` key-value pairs, so a regex-first strip can recover 80–90% of declarative site text without a headless browser.
