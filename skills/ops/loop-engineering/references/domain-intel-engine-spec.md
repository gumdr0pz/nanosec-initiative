# Domain-Specific Intelligence Engine Specification

Session: 2026-07-18 — Malaysian politics/PDRM/MACC/govt/crime focused retuning of the intel engine.

## Keyword Map Architecture

The engine now supports **5-domain keyword classification** in addition to the standard STRATEGIC->DISCARD intel levels.

### Domain Detection Method

`_detect_domains(text)` uses `domain_keywords` dict mapping each domain to specific trigger words. An item can hit **multiple domains simultaneously** (e.g., a BN-PN candidate article can match `politics` + `government` + `pdrm` if CID is mentioned).

```python
domain_keywords = {
    "politics": [
        "umno", "pas", "dap", "pkr", "bersatu", "amanah", "gerakan", "mca", "mic",
        "muhyiddin", "anwar", "mahathir", "najib", "zahid", "hadi",
        "election", "pru", "by-election", "cabinet", "minister", "coalition",
        "pakatan", "barisan", "pn", "ph", "bn", "gps", "grs",
        "dewan rakyat", "parliament", "opposition", "party",
        "political crisis", "backbencher", "whip", "speaker", "state assembly"
    ],
    "pdrm": [
        "pdrm", "polis", "police", "bukit aman", "igp", "inspector general",
        "cid", "cipo", "ccid", "narcotics", "forensic", "special branch",
        "drug syndicate", "human trafficking", "kidnap", "abduction",
        "crime investigation", "commercial crime",
        "sweep", "dragnet", "ops", "roadblock", "undercover", "sting"
    ],
    "macc": [
        "macc", "sprm", "rasuah", "corruption", "bribery", "graft", "kickback",
        "money laundering", "illicit funds", "chief commissioner",
        "anti-corruption", "integrity", "whistleblower", "tip-off"
    ],
    "government": [
        "putrajaya", "jabatan", "kementerian", "ministry of", "civil service",
        "public sector", "state government", "exco", "civil servant",
        "public accounts", "pac", "auditor general", "treasury",
        "ministry of finance", "mof", "epu", "parlimen"
    ],
    "crime_scams": [
        "scam", "phishing", "cybercrime", "online fraud", "investment scam",
        "macau scam", "love scam", "parcel scam", "loan scam", "fake job",
        "otp fraud", "banking fraud", "data breach", "hacked", "ransomware",
        "syndicate", "organized crime", "triad", "gang", "ah long",
        "data leak", "personal data", "credential", "unauthorized access"
    ]
}
```

## Entity Regex Patterns (Focused)

Entity extraction was retuned to **6 type-specific patterns** instead of 5 generic ones:

| Type | Pattern | Example Hits |
|------|---------|-------------|
| `person_politician` | Named politicians + honorifics | YB Zahid, Datuk Seri Anwar, Muhyiddin Yassin |
| `person_official` | MACC/PDRM officials | Tan Sri Azam Baki, Latheefa Koya |
| `org_police` | PDRM units/departments | Bukit Aman, CID, CCID, IPD |
| `org_macc` | Anti-corruption bodies | MACC, SPRM, Suruhanjaya Pencegahan Rasuah |
| `org_party` | Political parties | UMNO, PAS, DAP, PKR, BERSATU |
| `org_govt` | Government agencies | Kementerian, Jabatan, LHDN, PTPTN |
| `org_court` | Judiciary | Mahkamah, Sessions Court, Syariah Court |
| `location` | Malaysian locations | Selangor, Putrajaya, Shah Alam |
| `money` | Currency amounts | RM163.4m, $17.8b |
| `contract_id` | Case/project references | ops rescue, case ref |

### Fragmentation Problem (Partial Fix)

The old generic `org` pattern (`(?:Khazanah|Petronas|...)`) matched sentence fragments like `Umno chief Jalaluddin Al` — the entity name was clipped mid-sentence without the full name. The **fix**: use `\b(?:UMNO|PAS|DAP|...)(?:\s+[A-Z][a-z]+){0,3}` limit the trailing capture to 3 words maximum. Still imperfect — needs structured named entity recognition for Malaysian names.

## Sentiment Scoring (Crime/Security Focused)

The default positive sentiment lexicon (growth, profit, success) was **wrong for an intelligence engine**. Positivity here means **resolution of a case** — not market gain.

### Revised Positive Sentiment Lexicon

```python
POSITIVE_SENTIMENT = [
    "bust", "crackdown", "apprehend", "recover", "seize", "exposed", "uncovered",
    "resolved", "solved", "vindicated", "cleared", "acquitted",
    # Malay
    "tertangkap", "didapati", "membongkar", "menang", "kes selesai",
    "berjaya", "lancar", "terbaik"
]
```

### Revised Negative Sentiment Lexicon

```python
NEGATIVE_SENTIMENT = [
    # Crime
    "crime", "scam", "fraud", "bribe", "corrupt", "graft", "embezzlement",
    "breach", "leak", "hacked", "ransomware", "exposed", "stolen", "lost",
    # Politics
    "resign", "sack", "expel", "suspend", "terminate", "oust", "topple",
    "crisis", "turmoil", "chaos", "instability", "deadlock",
    # Security
    "killed", "murdered", "assaulted", "attacked", "abducted", "trafficked",
    "syndicate", "gang", "triad", "loan shark",
    # Malay
    "disyaki", "ditahan", "dituduh", "didakwa", "dipenjara",
    "gagal", "rosak", "hancur", "kecam"
]
```

## Classification Ratios (Reference)

| Feed Type | Configuration | Strategic Hit Rate | Observations |
|-----------|--------------|-------------------|-------------|
| Broad (default keywords) | 106 keyword STRATEGIC list | ~45-55% | Too broad; hits sports/entertainment |
| **Focused (5-domain)** | 108 keyword domain map | **80%** | Tuned for politics/govt/crime |
| Ultra-focused | Domain-only, no general keywords | ~85% | Risk: misses cross-domain signals |

## Temporal Velocity Thresholds

| Velocity (mentions/hr) | Classification | Action |
|------------------------|----------------|--------|
| >3.0 | spiking 🔥 | Burst detection triggered |
| 1.5–3.0 | rising | Flag for attention |
| 0.5–1.5 | stable | Normal background |
| <0.5 + acceleration < -0.3 | declining | Mention velocity dropping |

## Key Pitfall — Entity Mention Inflation

The entity velocity system is **vulnerable to feed re-fetch artifacting**. Every 7-minute cron cycle re-fetches the same RSS items. Without item-level deduplication, entity mention counts inflate. The current workaround is clearing entity_db.json on each major keyword retune. A proper fix would be:

```python
# In update_entity_db()
existing_ids = {m['item_id'] for m in data['mentions'] if isinstance(m, dict)}
if item_id in existing_ids:
    continue  # Skip duplicate
```

## Files

- Engine: `~/.hermes/scripts/loop-engineer.py`
- Cron config: `*/7 * * * *`
- Reports: `~/.hermes/intel/malaysia/reports/`
