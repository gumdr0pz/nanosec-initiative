---
name: research-tools
description: |
  Research information gathering: search arXiv academic papers via API, monitor RSS/Atom feeds via blogwatcher,
  and query Polymarket prediction market prices for sentiment and probability data.
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, arXiv, Papers, Academic, RSS, Feeds, Prediction Markets, Polymarket, Information Gathering]
    related_skills: [llm-wiki, competitive-intelligence, research-paper-writing]
---

# Research Information Gathering Tools

Discover academic literature, monitor information feeds, and query prediction markets.
Use alongside `llm-wiki` (knowledge base), `competitive-intelligence` (entity research), and `research-paper-writing` (paper production).

---

## Section A: arXiv — Academic Paper Search

Search and retrieve academic papers from arXiv via free REST API. No API key.

### Quick reference
| Action | Command |
|--------|---------|
| Search | `curl "https://export.arxiv.org/api/query?search_query=all:QUERY&max_results=5"` |
| By ID | `curl "https://export.arxiv.org/api/query?id_list=2402.03300"` |
| Abstract (web) | `web_extract(urls=["https://arxiv.org/abs/2402.03300"])` |
| Full PDF | `web_extract(urls=["https://arxiv.org/pdf/2402.03300"])` |

### Clean search output
```bash
curl -s "https://export.arxiv.org/api/query?search_query=all:GRPO+reinforcement+learning&max_results=5&sortBy=submittedDate&sortOrder=descending" | python3 -c "
import sys, xml.etree.ElementTree as ET
ns = {'a': 'http://www.w3.org/2005/Atom'}
root = ET.parse(sys.stdin).getroot()
for i, entry in enumerate(root.findall('a:entry', ns)):
    title = entry.find('a:title', ns).text.strip().replace('\n', ' ')
    arxiv_id = entry.find('a:id', ns).text.strip().split('/abs/')[-1]
    published = entry.find('a:published', ns).text[:10]
    authors = ', '.join(a.find('a:name', ns).text for a in entry.findall('a:author', ns))
    summary = entry.find('a:summary', ns).text.strip()[:200]
    cats = ', '.join(c.get('term') for c in entry.findall('a:category', ns))
    print(f'{i+1}. [{arxiv_id}] {title}')
    print(f'   Authors: {authors} | Published: {published} | Categories: {cats}')
    print(f'   Abstract: {summary}...')
    print(f'   PDF: https://arxiv.org/pdf/{arxiv_id}')
    print()
"
```

### Query prefixes
| Prefix | Searches | Example |
|--------|----------|---------|
| `all:` | All fields | `all:transformer+attention` |
| `ti:` | Title | `ti:large+language+models` |
| `au:` | Author | `au:vaswani` |
| `abs:` | Abstract | `abs:reinforcement+learning` |
| `cat:` | Category | `cat:cs.AI` |

### Boolean & pagination
```bash
# AND
curl "...search_query=all:transformer+attention+mechanism"
# OR
curl "...search_query=all:GPT+OR+all:BERT"
# AND-NOT
curl "...search_query=all:language+model+ANDNOT+all:vision"
# Exact phrase
curl "...search_query=ti:\"chain+of+thought\""
# Latest 10 cs.AI papers
curl "...search_query=cat:cs.AI&sortBy=submittedDate&sortOrder=descending&max_results=10"
```

---

## Section B: Blogwatcher — RSS/Atom Feed Monitoring

Track blog and news feed updates via blogwatcher-cli.

### Install
```bash
go install github.com/JulienTant/blogwatcher-cli/cmd/blogwatcher-cli@latest
# Docker: docker run --rm -v blogwatcher-cli:/data ghcr.io/julientant/blogwatcher-cli
```

### Core commands
```bash
blogwatcher-cli add "My Blog" https://example.com           # add blog
blogwatcher-cli add "My Blog" https://example.com --feed-url https://example.com/feed.xml
blogwatcher-cli add "My Blog" https://example.com --scrape-selector "article h2 a"
blogwatcher-cli blogs                                        # list tracked
blogwatcher-cli scan                                         # scan all
blogwatcher-cli scan "My Blog"                              # scan one
blogwatcher-cli articles                                     # unread articles
blogwatcher-cli articles --all                              # all articles
blogwatcher-cli read 1                                       # mark read
blogwatcher-cli import subscriptions.opml                    # batch import
```

### Docker with persistence
```bash
docker run --rm -v blogwatcher-cli:/data -e BLOGWATCHER_DB=/data/blogwatcher-cli.db \
  ghcr.io/julientant/blogwatcher-cli scan
```

---

## Section C: Polymarket — Prediction Market Data

Query prediction market probabilities. All endpoints read-only, zero auth.

### Key concepts
| Term | Meaning |
|------|---------|
| **Event** | Contains one or more Markets (1:N) |
| **Market** | Binary outcome with Yes/No price (0.00–1.00) |
| **Price = Probability** | 0.65 → 65% likely |
| `outcomePrices` | JSON array `["0.80", "0.20"]` |
| `clobTokenIds` | Token IDs [Yes, No] for orderbook queries |
| `conditionId` | Hex string for price history |

### Three public APIs
1. `gamma-api.polymarket.com` — Discovery, search, browsing
2. `clob.polymarket.com` — Real-time prices, orderbooks, history
3. `data-api.polymarket.com` — Trades, open interest

### Quick query
```bash
# Search markets (replace QUERY)
curl -s "https://gamma-api.polymarket.com/events?search=QUERY&limit=5"
# Price history
curl -s "https://clob.polymarket.com/prices/history?market={conditionId}&interval=1d&limit=10"
```

### Presenting results
Format as: `"Will X happen?" — Yes: 65.2% ($1.2M volume)`

---

## Choosing a Tool

| Need | Tool |
|------|------|
| Academic paper search | arXiv API |
| Feed monitoring, blog tracking | Blogwatcher |
| Event probabilities, market sentiment | Polymarket |
| Entity/competitor deep research | `competitive-intelligence` (separate skill) |
| Citation tracking, paper writing | `research-paper-writing` (separate skill) |
| Organized knowledge base | `llm-wiki` (separate skill) |

---

## References
- `references/arxiv-categories.md` — complete arXiv category taxonomy
