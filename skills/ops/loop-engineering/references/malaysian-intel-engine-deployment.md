# Malaysian Intel Engine Deployment — Session Notes 2026-07-17

## Verified Working RSS Feeds (vs Dead)

| Feed | Status | URL |
|------|--------|-----|
| FMT — General | LIVE | `https://www.freemalaysiatoday.com/feed/` |
| FMT — Nation | LIVE | `https://www.freemalaysiatoday.com/category/nation/feed/` |
| FMT — Business | LIVE | `https://www.freemalaysiatoday.com/category/business/feed/` |
| FMT — World | LIVE | `https://www.freemalaysiatoday.com/category/world/feed/` |
| FMT — Pendidikan | EMPTY | `https://www.freemalaysiatoday.com/category/berita-pendidikan/feed/` |
| Bernama en/rss.php | DEAD (404) | — |
| NST /rss.xml | PAGES HTML (Next.JS) | — |
| The Edge /rss.xml | PAGES 404 SPA | — |
| Malaysiakini /feed | 403 Forbidden | — |
| Malay Mail /feed | 403 Forbidden | — |

## Hybrid stdlib RSS Parser Pattern

```python
import urllib.request
import xml.etree.ElementTree as ET

req = urllib.request.Request(
    url,
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
)
with urllib.request.urlopen(req, timeout=15) as response:
    raw = response.read().decode('utf-8', errors='replace')

root = ET.fromstring(raw)
channel = root.find('channel')
items = channel.findall('item') if channel else root.findall('entry')

def _get_text(element, tag):
    child = element.find(tag)
    return (child.text or "").strip() if child is not None else ""
```

## Sentiment Scoring Technique

Rule-based lexicon with English + Malay hybrid support:

```python
POSITIVE = ["boost", "growth", "rise", "berjaya", "pulih", "strengthen"]
NEGATIVE = ["fall", "drop", "decline", "gagal", "rugi", "crash", "probe"]

def _analyze_sentiment(text):
    words = re.findall(r'\b\w+\b', text.lower())
    pos = sum(1 for w in words if w in POSITIVE)
    neg = sum(1 for w in words if w in NEGATIVE)
    total = pos + neg
    if total == 0:
        return "NEUTRAL", 0.0, []
    score = (pos - neg) / max(total, 1)
    sentiment = "POSITIVE" if score > 0.15 else "NEGATIVE" if score < -0.15 else "NEUTRAL"
    return sentiment, round(score, 3), matched_words
```

## Entity Extraction — Regex + Post-Validation

Malaysian honorific regex is extremely greedy without post-validation:

```python
PATTERN = r"\b(?:Tan Sri|Datuk|Dato'|Datuk Seri|YB|Tun|Dr)...\s+[A-Z][a-zA-Z']{1,20}(?:\s+(?:bin|binti)\s+[A-Z][a-zA-Z']{1,20})?(?:\s+[A-Z][a-zA-Z']{1,20}){0,3}"

def _extract_entities(item):
    matches = re.findall(PATTERN, text, re.IGNORECASE)
    for m in matches:
        clean = m.strip()
        # CRITICAL: filter out sentence fragments
        if len(clean) > 80:
            continue
        if any(v in clean.lower() for v in ['says','said','told','reported','criticised']):
            continue
        # ...
```

**Before fix:** entities like "Putrajaya sepanjang tiga tahun lalu telah mengukuhkan asas ekonomi negara" were extracted as locations.

**After fix:** only proper noun phrases retained.

## Temporal Velocity Algorithm

```python
window_hours = 24
cutoff = now - timedelta(hours=window_hours)
windowed = [m for m in mentions if m_time >= cutoff]

time_span = max((last - first).total_seconds() / 3600, 0.5)
velocity = len(windowed) / time_span  # mentions per hour

# Acceleration: first half vs second half
mid = len(windowed) // 2
first_v = mid / first_half_time
second_v = (len - mid) / second_half_time
acceleration = (second_v - first_v) / max(first_v, 0.1)

# Trend
if velocity > 3.0 and acceleration > 0.5:
    trend = "spiking"; burst = True
elif velocity > 1.5 and acceleration > 0.2:
    trend = "rising"; burst = False
elif acceleration < -0.3:
    trend = "declining"
else:
    trend = "stable"
```

## Cron Deployment

```bash
*/7 * * * * cd /home/mtadmin && /usr/bin/python3 ~/.hermes/scripts/loop-engineer.py >> /tmp/loop-engineer.log 2>&1
```

## Directory Structure

```
~/.hermes/intel/malaysia/
├── raw/              # Per-item JSON (fetched from RSS)
├── classified/       # Per-item JSON with level, entities, sentiment
├── linkage/          # (reserved for future graph exports)
├── reports/          # Markdown linkage + temporal reports
├── feeds/            # (reserved)
├── entity_db.json    # Accumulated entity mention history
└── correlation_db.json  # Time-bucketed correlation entries
```

## Keyword Map for Malaysian Context

```python
STRATEGIC = ["MIDA", "khazanah", "minister", "cabinet", "parliament", "election",
             "defense", "BNM", "monetary", "ASEAN", "diplomatic", "constitution",
             "PM", "prime minister", "MOT", "MOF", "MITI", "MOH", "PDPA", "MCMC"]

TACTICAL = ["PLS", "Bursa", "sector", "regulation", "tender", "contract",
            "procurement", "FDI", "GST", "SST", "oil palm", "semiconductor", "EV"]

OPERATIONAL = ["arrest", "charged", "MACC", "police", "raid", "seizure",
               "bribery", "corruption", "fraud", "cybercrime", "remand", "custody"]

CHATTER = ["viral", "netizen", "complaint", "controversy", "boycott", "rumour"]
```

## 2026-07-17 First Run Results

- 120 items from 4 FMT feeds (30 each)
- 72 STRATEGIC / 48 DISCARD (40% discard — acceptable for political filter)
- 50 entities tracked
- 2,105 correlations
- 4 breaking signals detected (Selangor, Pahang, Putrajaya, $17.8b all spiking)
- Sentiment: 77 NEUTRAL, 12 POSITIVE, 7 NEGATIVE

## Self-Critique: Known Gaps

- Sentiment-temporal cross-analysis is a stub — needs entity-level sentiment aggregation
- DISCARD ratio could be reduced by adding more tactical keywords for business/economy
- Entity extraction still misses Malay-only titles (e.g., "PRU16: Undi PH atau Zahid PM")
- Correlation is O(N²) — will slow with >500 items; consider dedup by title similarity first
