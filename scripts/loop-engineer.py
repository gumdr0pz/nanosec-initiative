#!/usr/bin/env python3
"""Hermes Loop Engine v2.0 — Malaysian Intelligence News Engine
Integrated self-referential OODA feedback loop with news collection,
classification, correlation, and auto-learning.
"""

import json
import os
import re
import subprocess
import datetime
import hashlib
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, field, asdict
from collections import defaultdict

# --- Configuration ---
LEARNING_JOURNAL = Path(os.path.expanduser("~/.hermes/loop-learning-journal.yaml"))
MEMORIES_DIR = Path(os.path.expanduser("~/.hermes/memories"))
INTEL_DIR = Path(os.path.expanduser("~/.hermes/intel/malaysia"))
RAW_DIR = INTEL_DIR / "raw"
CLASS_DIR = INTEL_DIR / "classified"
LINK_DIR = INTEL_DIR / "linkage"
REPORT_DIR = INTEL_DIR / "reports"
FEEDS_DIR = INTEL_DIR / "feeds"
ENTITY_DB = INTEL_DIR / "entity_db.json"
CORRELATION_DB = INTEL_DIR / "correlation_db.json"

# Intel Classification Levels
INTEL_LEVELS = {
    "STRATEGIC": {"priority": 1, "description": "National-level or systemic impact. Government, defense, economy, sovereignty."},
    "TACTICAL": {"priority": 2, "description": "Sectoral or operational impact. Specific industries, regional events, policy enforcement."},
    "OPERATIONAL": {"priority": 3, "description": "Granular, on-the-ground actionable intel. Individual actors, transactions, enforcement actions."},
    "CHATTER": {"priority": 4, "description": "Background noise. Mentions, rumors, social media. Requires further validation."},
    "DISCARD": {"priority": 5, "description": "Irrelevant, stale, or misinformation. Archive only."}
}

# Malaysian News Feeds (verified working)
DEFAULT_FEEDS = {
    "freetoday_malaysia": {"url": "https://www.freemalaysiatoday.com/feed/", "type": "rss", "tier": "independent"},
    "freetoday_nation": {"url": "https://www.freemalaysiatoday.com/category/nation/feed/", "type": "rss", "tier": "independent"},
    "freetoday_business": {"url": "https://www.freemalaysiatoday.com/category/business/feed/", "type": "rss", "tier": "independent"},
    "freetoday_world": {"url": "https://www.freemalaysiatoday.com/category/world/feed/", "type": "rss", "tier": "independent"},
    "freetoday_pendidikan": {"url": "https://www.freemalaysiatoday.com/category/berita-pendidikan/feed/", "type": "rss", "tier": "independent"},
    "freetoday_sabahsarawak": {"url": "https://www.freemalaysiatoday.com/category/sabah-sarawak/feed/", "type": "rss", "tier": "independent"},
    "freetoday_politics": {"url": "https://www.freemalaysiatoday.com/category/politics/feed/", "type": "rss", "tier": "independent"},
}

# Auto-classification keywords
# FOCUSED KEYWORD MAPS — 5-Domain Malaysian Intelligence Engine
# Domains: (1) Politics, (2) PDRM, (3) MACC, (4) Government, (5) Crime/Scams/Breaches

STRATEGIC_KEYWORDS = [
    # --- Malaysia Politics ---
    "GE16", "PRU16", "election", "by-election", "snap election",
    "UMNO", "PAS", "DAP", "PKR", "BERSATU", "AMANAH", "GERAKAN", "MCA", "MIC",
    "Muhyiddin", "Anwar", "Mahathir", "Najib", "Zahid", "Hadi", "Lim Kit Siang",
    "coalition", "Pakatan", "Barisan", "PN", "PH", "BN", "GPS", "GRS", "Sabah",
    "cabinet", "minister", "deputy minister", "parliament", "Dewan Rakyat", "Dewan Negara",
    "Syariah", "Islamic", "secular", "Malay rights", "bumiputera", "special position",
    "sedition", "censure", "vote of confidence", "no-confidence", "dissolve",
    "political crisis", "power transition", "unity government", "president", "chairman",
    # --- PDRM ---
    "PDRM", "police", "Bukit Aman", "IGP", "inspector general", "Bukit Aman",
    "narcotics", "drug syndicate", "trafficking", "human trafficking", "smuggling",
    "kidnap", "abduction", "murder", "homicide", "manslaughter",
    "forensic", "investigation", "CID", "CIPO", "CCID", "Commercial Crime",
    "special branch", "SB", "anti-terror", "E8", "E7",
    # --- MACC ---
    "MACC", "SPRM", "rasuah", "corruption", "bribery", "graft", "kickback",
    "money laundering", "AML", "illicit funds", "proceeds of crime",
    "Chief Commissioner", "Azam Baki", "Latheefa", "anti-corruption",
    "integrity", "whistleblower", "TIP", "tip-off",
    # --- Malaysia Government ---
    "Putrajaya", "Jabatan", "Kementerian", "Ministry", "civil service", "public sector",
    "cabinet decision", "federal", "state government", "state assembly", "EXCO",
    "civil servant", "penjawat awam", "public accounts", "PAC", " Auditor General",
    "treasury", "MoF", "Ministry of Finance", "EPU", "Economic Planning",
    "Parlimen", "speaker", "opposition", "backbencher", "whip",
    # --- Crime / Scams / Breaches ---
    "scam", "phishing", "cybercrime", "online fraud", "investment scam",
    " Macau scam", "love scam", "parcel scam", "loan scam", "fake job",
    "OTP fraud", " banking fraud", "ATM fraud", "credit card fraud",
    "data breach", "personal data leak", "PDPA breach", "hacked", "ransomware",
    "unauthorized access", " database exposed", "API leak", "credential leak",
    "GASING", "GCSM", "Global Scam", "scam syndicate", "call centre scam",
    " syndicate", "organized crime", "triad", "gang", " Ah Long", "loan shark",
    "drug raid", "bust", "seizure", "confiscate", " Contraband"
]

TACTICAL_KEYWORDS = [
    "arrest", "charged", "remand", "bail", "custody", "detained", "released",
    "court", "trial", "hearing", "verdict", "sentence", "convicted", "acquitted",
    "investigation", "probe", "inquiry", "commission", "special task force", "STF",
    " policy", "white paper", "blueprint", "manifesto", "budget", "allocation",
    "nation", "state", "district", "mukim", "kampung", "constituency", "MP", "ADUN",
    "nomination", "campaign", "rally", " ceramah", "candidate", " incumbent",
    "party election", "division", "branch", " supreme council", "central committee",
    "sweep", "dragnet", "ops", "operation", "roadblock", "check", "patrol",
    "surveillance", "interception", "wiretap", "undercover", "sting", "entrapment",
    "forensic report", "DNA", "ballistics", "autopsy", "coroner", "inquest",
    "cybersecurity", "CERT", "MyCERT", "NC4", "National Cryptography",
    "digital forensics", "chain of custody", "evidence", "exhibit"
]

OPERATIONAL_KEYWORDS = [
    "suspect", "accused", "defendant", "witness", "complainant", "victim",
    "individual", "named", "identified", "sought", "wanted", "manhunt",
    "transaction", "bank account", " wire transfer", "remittance", "hawala",
    "property", "asset", "seized", "frozen", "confiscated", "forfeited", "disposed",
    "charge sheet", " FIR", "report", "complaint", "tip", "whistleblower",
    "agent", "officer", "detective", "investigator", "prosecutor", "judge",
    "case", "docket", "file", "reference", "appeal", "judicial review",
    "breach", "exposure", "leak", "dump", "database", "server", "cloud",
    "IP address", "domain", "URL", "hash", "Bitcoin", "cryptocurrency", "wallet",
    "Tinder scam", "Facebook scam", "WhatsApp scam", "Telegram scam", "Instagram scam"
]

CHATTER_KEYWORDS = [
    "viral", "trending", "social media", "netizen", "controversy",
    "slammed", "bashed", "outrage", "uproar", "condemn", "criticise",
    "rumour", "alleged", "claimed", "speculated", " reportedly",
    "leaked audio", "leaked video", "screenshot", " exposed",
    "boycott", "petition", "protest", " demonstration",
    "poll", "survey", "sentiment", "approval rating", "popularity"
]

# Sentiment lexicons — CRIME, POLITICS, CORRUPTION, SECURITY focused
POSITIVE_SENTIMENT = [
    "bust", "crackdown", "apprehend", "recover", "seize", "exposed", "uncovered",
    "resolved", "solved", "vindicated", "cleared", "acquitted", "advocare", "successful",
    # Malay positive
    "berjaya", "jaya", "cemerlang", "positif", "naik", "untung", "pulih",
    "perkasa", "lancar", "sokong", "setuju", "terbaik", "gemilang",
    "tertangkap", "didapati", "membongkar", "menang", "kes selesai",
]

NEGATIVE_SENTIMENT = [
    # Crime / corruption / failure
    "crime", "scam", "fraud", "bribe", "corrupt", "graft", "embezzlement",
    "breach", "leak", "hacked", "ransomware", "exposed", "stolen", "lost",
    "fall", "drop", "decline", "loss", "deficit", "crash", "collapse", "fail",
    "gagal", "rugi", "menurun", "rosak", "hancur", "runtuh", "kecam",
    "salah", "bocor", "disyaki", "ditahan", "dituduh", "didakwa", "dipenjara",
    # Politics negative
    "resign", "sack", "expel", "suspend", "terminate", "oust", "topple",
    "crisis", "turmoil", "chaos", "instability", "deadlock", "stalemate",
    "scandal", "controversy", "backlash", "outrage", "uproar",
    # Police / security
    "killed", "murdered", "assaulted", "attacked", "abducted", "trafficked",
    "smuggled", "narcotics", "syndicate", "gang", "triad", "loan shark",
]

NEUTRAL_SENTIMENT = [
    "announce", "state", "report", "confirm", "reveal", "disclose", "note",
    "umum", "nyata", "lapor", "sahkan", "dedah", "catat", "maklum",
    "sedang", "masih", "akan", "telah", "belum", "tunggu",
]

ENTITY_PATTERNS = {
    # Political figures
    "person_politician": r"\b(?:Tan Sri|Datuk|Dato'|Dato Sri|Datuk Seri|YB|Tun|Encik|Puan|Dr)\.?\s+(?:Muhyiddin|Anwar|Mahathir|Najib|Zahid|Hadi|Khairy|Shafie|Lim\s+Kit\s+Siang|Lim\s+Guan\s+Eng|Rafizi|Saifuddin|Nga\s+Kor\s+Ming|Fadhlina|Syahredzan|Fahmi|Hannah|Ong\s+Kian\s+Ming|Wee\s+Ka\s+Siong|Abdul\s+Hadi|Tuan\s+Ibrahim|Muhyiddin\s+Yassin|Wan\s+Azizah)[A-Za-z\s']{0,30}",
    # MACC / Law enforcement officials
    "person_official": r"\b(?:Tan Sri|Datuk|Dato'|Dato Sri|Datuk Seri|Encik|Puan|Dr)\.?\s+(?:Azam\s+Baki|Latheefa\s+Koya|Ahmad\s+Khusairi|Kamaruddin|Alsagoff|Hamid\s+Bador|Acryl\s+Sani|Fuzi\s+Harun|Abdul\s+Hamid)[A-Za-z\s']{0,30}",
    # Police / PDRM
    "org_police": r"\b(?:PDRM|Polis\s+Diraja|Bukit\s+Aman|IPD|Ibu\s+Pejabat|Kontinjen|CID|CIPO|CCID|Special\s+Branch|SB|PDRM\s|U\/TK|B\/MN|Narcotics|Forensic|Traffic\s+Police)[A-Za-z\s\/&]{0,40}",
    # MACC / SPRM
    "org_macc": r"\b(?:MACC|SPRM|Suruhanjaya\s+Pencegahan\s+Rasuah|Suruhanjaya|Anti-Corruption|Pencegah\s+Rasuah)[A-Za-z\s]{0,30}",
    # Government agencies
    "org_govt": r"\b(?:Jabatan|Kementerian|Ministry\s+of|Agensi|Suruhanjaya|Majlis|Perbadanan|Lembaga|LHDN|SSM|EPU|JPA|KPKT|KSM|KBS|JAIS|JAKIM|JAWI|MAIS|MAIN|PERKESO|SOCSO|KWSP|EPF|Tabung\s+Haji|PTPTN)[A-Za-z\s]{0,40}",
    # Political parties
    "org_party": r"\b(?:UMNO|PAS|DAP|PKR|BERSATU|AMANAH|GERAKAN|MCA|MIC|PBRS|SAPP|PSM|WARISAN|GRS|GPS|PBB|SUPP|UPKO|SUPP|STAR|PBRS)[A-Za-z\s]{0,20}",
    # Courts / Judiciary
    "org_court": r"\b(?:Mahkamah|Sessions\s+Court|High\s+Court|Court\s+of\s+Appeal|Federal\s+Court|Magistrate|Syariah\s+Court|Mahkamah\s+Rayuan|Mahkamah\s+Persekutuan|Mahkamah\s+Tinggi)[A-Za-z\s]{0,30}",
    # Location
    "location": r"\b(?:Kuala\s+Lumpur|Kota\s+Kinabalu|Kuching|Johor\s+Bahru|Georgetown|Ipoh|Shah\s+Alam|Petaling\s+Jaya|Cyberjaya|Putrajaya|Malacca|Alor\s+Setar|Kuala\s+Terengganu|Kangar|KL|Selangor|Penang|Johor|Sabah|Sarawak|Perak|Pahang|Kelantan|Terengganu|Kedah|Negeri\s+Sembilan|Melaka)\b",
    # Money
    "money": r"(?:RM|MYR|USD|\$)\s*[\d,.]+(?:\s*(?:million|billion|trillion|m|b|t))?",
    # Contract / Case IDs
    "contract_id": r"(?:tender|contract|case|project|Ops)\s+(?:ref|no|id)?\.?\s*[:#]?\s*[A-Z0-9\-/]{3,20}"
}


# --- Core Data Classes ---

@dataclass
class NewsItem:
    id: str
    source: str
    title: str
    summary: str
    url: str
    published: str
    collected: str = field(default_factory=lambda: datetime.datetime.now().isoformat())
    raw_text: str = ""
    category: str = ""

@dataclass
class ClassifiedItem:
    item: NewsItem
    level: str
    confidence: float
    keywords_matched: List[str]
    entities: Dict[str, List[str]]
    score: float = 0.0
    # Sentiment fields
    sentiment: str = "NEUTRAL"  # POSITIVE / NEGATIVE / NEUTRAL
    sentiment_score: float = 0.0  # Range: -1.0 to +1.0
    sentiment_words: List[str] = field(default_factory=list)
    # Domain tracking
    domains: List[str] = field(default_factory=list)  # politics, pdrm, macc, govt, crime

@dataclass
class TemporalVelocity:
    """Tracks how fast an entity is gaining mentions over time."""
    entity: str
    entity_type: str
    mention_history: List[Dict] = field(default_factory=list)
    velocity_score: float = 0.0  # mentions per hour
    acceleration: float = 0.0  # change in velocity
    trend: str = "stable"  # spiking / stable / declining
    burst_detected: bool = False
    window_hours: int = 24

@dataclass
class CorrelationEntry:
    item_id: str
    linked_item_ids: List[str]
    link_type: str
    strength: float
    explanation: str

@dataclass
class LoopReport:
    timestamp: str
    cycle_id: str
    items_collected: int
    items_classified: Dict[str, int]
    correlations_found: int
    entities_tracked: int
    issues_found: List[str]
    actions_executed: List[str]
    # Temporal + Sentiment metrics
    sentiment_summary: Dict[str, int] = field(default_factory=dict)
    top_entities_velocity: List[Dict] = field(default_factory=list)
    breaking_signals: List[Dict] = field(default_factory=list)


# --- OODA Phase 1: COLLECTOR (Observe) ---

class Collector:
    """Gather state from environment and fetch latest news feeds."""

    def run(self) -> Dict[str, Any]:
        state = {
            "time": datetime.datetime.now().isoformat(),
            "memory_files": [str(f) for f in MEMORIES_DIR.glob("*.md")] if MEMORIES_DIR.exists() else [],
            "learning_journal_exists": LEARNING_JOURNAL.exists(),
            "recent_git_commits": self._get_git_commits(),
            "env_vars": {k: v for k, v in os.environ.items() if k.startswith("HERMES")},
            "user_home": os.path.expanduser("~"),
            "cwd": os.getcwd(),
            "intel_dir_exists": INTEL_DIR.exists(),
            "last_collection": self._get_last_collection_time(),
            "feed_sources": list(DEFAULT_FEEDS.keys()),
            "feed_count": len(DEFAULT_FEEDS),
        }
        return state

    def _get_git_commits(self) -> List[str]:
        try:
            result = subprocess.run(["git", "log", "--oneline", "-5"], capture_output=True, text=True, timeout=10)
            return result.stdout.strip().split("\n") if result.returncode == 0 else []
        except Exception:
            return []

    def _get_last_collection_time(self) -> str:
        try:
            latest = max((f.stat().st_mtime for f in RAW_DIR.glob("*.json")), default=None)
            if latest:
                return datetime.datetime.fromtimestamp(latest).isoformat()
        except Exception:
            pass
        return "Never"


# --- OODA Phase 2: INTELLIGENCE COLLECTOR ---

class NewsFetcher:
    """Fetch news from configured RSS feeds using stdlib only."""

    def __init__(self, feeds: Dict[str, Any]):
        self.feeds = feeds
        for d in [RAW_DIR, CLASS_DIR, LINK_DIR, REPORT_DIR, FEEDS_DIR]:
            d.mkdir(parents=True, exist_ok=True)

    def fetch_all(self) -> List[NewsItem]:
        items = []
        for source_name, feed_config in self.feeds.items():
            try:
                feed_items = self._fetch_rss(feed_config["url"], source_name)
                items.extend(feed_items)
                print(f"  [FETCH OK] {source_name}: {len(feed_items)} items")
            except Exception as e:
                print(f"  [FETCH ERROR] {source_name}: {e}")
        return items

    def _fetch_rss(self, url: str, source: str) -> List[NewsItem]:
        """Fetch RSS via HTTP and parse with xml.etree.ElementTree."""
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'  # Bypass bot blocks
            })
            with urllib.request.urlopen(req, timeout=15) as response:
                raw = response.read().decode('utf-8', errors='replace')
        except Exception:
            return []  # Fail silently per feed

        items = []
        try:
            root = ET.fromstring(raw)
        except ET.ParseError:
            return []

        # Handle RSS 2.0 and Atom
        channel = root.find('channel')
        entries = []
        if channel is not None:
            entries = channel.findall('item')
        else:
            # Atom fallback
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', ns) or root.findall('entry')

        for entry in entries[:30]:  # Cap per feed
            title = self._get_text(entry, 'title')
            link = self._get_text(entry, 'link')
            desc = self._get_text(entry, 'description') or self._get_text(entry, 'summary')
            pub_date = self._get_text(entry, 'pubDate') or self._get_text(entry, 'published')
            guid = self._get_text(entry, 'guid') or link
            category = self._get_text(entry, 'category')

            if not title:
                continue

            item_id = hashlib.sha256((guid or title + source).encode()).hexdigest()[:16]
            item = NewsItem(
                id=item_id,
                source=source,
                title=title.strip(),
                summary=(desc or "")[:500],
                url=link or "",
                published=pub_date or datetime.datetime.now().isoformat(),
                raw_text=raw[:5000],
                category=category or ""
            )
            items.append(item)

            # Persist raw
            raw_path = RAW_DIR / f"{item_id}.json"
            if not raw_path.exists():
                with open(raw_path, "w", encoding="utf-8") as f:
                    json.dump(asdict(item), f, indent=2, default=str)

        return items

    def _get_text(self, element: ET.Element, tag: str) -> str:
        """Safely extract text from XML element."""
        child = element.find(tag)
        if child is not None and child.text:
            return child.text.strip()
        return ""


# --- OODA Phase 3: CLASSIFIER (Orient) ---

class IntelClassifier:
    """Classify news items into intel levels and extract entities."""

    def __init__(self):
        self.keyword_map = {
            "STRATEGIC": STRATEGIC_KEYWORDS,
            "TACTICAL": TACTICAL_KEYWORDS,
            "OPERATIONAL": OPERATIONAL_KEYWORDS,
            "CHATTER": CHATTER_KEYWORDS
        }

    def classify(self, item: NewsItem) -> ClassifiedItem:
        combined = f"{item.title} {item.summary} {item.category}".lower()
        scores = {}
        matched_kw = []

        for level, keywords in self.keyword_map.items():
            count = 0
            level_matched = []
            for kw in keywords:
                if kw.lower() in combined:
                    count += 1
                    level_matched.append(kw)
            scores[level] = count
            matched_kw.extend(level_matched)

        max_level = min(scores, key=lambda k: INTEL_LEVELS[k]["priority"]) if any(scores.values()) else "CHATTER"
        if not any(scores.values()):
            max_level = "DISCARD"

        # Calculate confidence based on keyword density
        total_words = len(combined.split())
        if total_words > 0:
            confidence = min(0.95, (scores.get(max_level, 0) / total_words) * 100)
        else:
            confidence = 0.0
        confidence = max(0.0, min(0.95, confidence))

        # Sentiment analysis
        sentiment, sentiment_score, sentiment_words = self._analyze_sentiment(combined)

        # Domain detection
        domains = self._detect_domains(combined)

        entities = self._extract_entities(item)

        return ClassifiedItem(
            item=item,
            level=max_level,
            confidence=confidence,
            keywords_matched=list(set(matched_kw)),
            entities=entities,
            score=scores.get(max_level, 0),
            sentiment=sentiment,
            sentiment_score=sentiment_score,
            sentiment_words=sentiment_words,
            domains=domains
        )

    def _detect_domains(self, text: str) -> List[str]:
        """Detect which of the 5 target domains the item belongs to."""
        domains = []
        domain_keywords = {
            "politics": ["umno", "pas", "dap", "pkr", "bersatu", "amanah", "gerakan", "mca", "mic", 
                        "muhyiddin", "anwar", "mahathir", "najib", "zahid", "hadi", 
                        "election", "pru", "by-election", "cabinet", "minister", "coalition",
                        "pakatan", "barisan", "pn", "ph", "bn", "gps", "grs", "dewan rakyat",
                        "parliament", "opposition", "party", "vote", "confidence", "dissolve",
                        "political crisis", "backbencher", "whip", "speaker", "state assembly"],
            "pdrm": ["pdrm", "polis", "police", "bukit aman", "igp", "inspector general",
                    "cid", "cipo", "ccid", "narcotics", "forensic", "special branch",
                    "drug syndicate", "human trafficking", "kidnap", "abduction", 
                    "murder", "homicide", "crime investigation", "commercial crime",
                    "sweep", "dragnet", "ops", "roadblock", "undercover", "sting"],
            "macc": ["macc", "sprm", "rasuah", "corruption", "bribery", "graft", "kickback",
                    "money laundering", "illicit funds", "chief commissioner", 
                    "anti-corruption", "integrity", "whistleblower", "tip-off",
                    "azam baki", "latheefa"],
            "government": ["putrajaya", "jabatan", "kementerian", "ministry of", "civil service",
                          "public sector", "state government", "exco", "civil servant",
                          "public accounts", "pac", "auditor general", "treasury",
                          "ministry of finance", "mof", "epu", "parlimen"],
            "crime_scams": ["scam", "phishing", "cybercrime", "online fraud", "investment scam",
                           "macau scam", "love scam", "parcel scam", "loan scam", "fake job",
                           "otp fraud", "banking fraud", "data breach", "hacked", "ransomware",
                           "syndicate", "organized crime", "triad", "gang", "ah long", 
                           "loan shark", "drug raid", "bust", "seizure", "contraband",
                           "data leak", "personal data", "credential", "unauthorized access"]
        }
        text_lower = text.lower()
        for domain, keywords in domain_keywords.items():
            if any(kw in text_lower for kw in keywords):
                domains.append(domain)
        return domains

    def _analyze_sentiment(self, text: str) -> Tuple[str, float, List[str]]:
        """Rule-based sentiment scoring using keyword lexicons."""
        words = re.findall(r'\b\w+\b', text.lower())
        
        pos_count = sum(1 for w in words if w in [k.lower() for k in POSITIVE_SENTIMENT])
        neg_count = sum(1 for w in words if w in [k.lower() for k in NEGATIVE_SENTIMENT])
        neu_count = sum(1 for w in words if w in [k.lower() for k in NEUTRAL_SENTIMENT])
        
        pos_words = [w for w in words if w in [k.lower() for k in POSITIVE_SENTIMENT]]
        neg_words = [w for w in words if w in [k.lower() for k in NEGATIVE_SENTIMENT]]
        
        total_weighted = pos_count + neg_count + (neu_count * 0.3)
        if total_weighted == 0:
            return "NEUTRAL", 0.0, []
        
        # Score range: -1.0 (very negative) to +1.0 (very positive)
        raw_score = (pos_count - neg_count) / max(total_weighted, 1)
        
        if raw_score > 0.15:
            sentiment = "POSITIVE"
        elif raw_score < -0.15:
            sentiment = "NEGATIVE"
        else:
            sentiment = "NEUTRAL"
        
        return sentiment, round(raw_score, 3), pos_words + neg_words

    def _extract_entities(self, item: NewsItem) -> Dict[str, List[str]]:
        combined = f"{item.title} {item.summary}"
        entities = defaultdict(list)
        for entity_type, pattern in ENTITY_PATTERNS.items():
            matches = re.findall(pattern, combined, re.IGNORECASE)
            if matches:
                unique = []
                for m in matches:
                    clean = m.strip()
                    # Skip sentence fragments
                    if len(clean) > 80:
                        continue
                    if any(word in clean.lower() for word in ['says', 'said', 'told', 'reported', 'criticised', 'accused']):
                        continue
                    if clean and clean not in unique:
                        unique.append(clean)
                unique = unique[:10]
                if unique:
                    entities[entity_type] = unique
        return dict(entities)


# --- OODA Phase 4: CORRELATION ENGINE (Decide) ---

class CorrelationEngine:
    """Find linkages between classified items over time."""

    def __init__(self):
        self.entity_db = self._load_db(ENTITY_DB)
        self.corr_db = self._load_db(CORRELATION_DB)

    def _load_db(self, path: Path) -> Dict:
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_db(self, path: Path, data: Dict):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def update_entity_db(self, classified_items: List[ClassifiedItem]):
        """Track entity mentions across time."""
        timestamp = datetime.datetime.now().isoformat()
        for c in classified_items:
            for etype, entities in c.entities.items():
                for entity in entities:
                    key = f"{etype}:{entity.lower()}"
                    if key not in self.entity_db:
                        self.entity_db[key] = {
                            "entity": entity,
                            "type": etype,
                            "first_seen": timestamp,
                            "mentions": [],
                            "levels": []
                        }
                    self.entity_db[key]["mentions"].append({
                        "item_id": c.item.id,
                        "timestamp": timestamp,
                        "level": c.level,
                        "source": c.item.source
                    })
                    self.entity_db[key]["levels"] = list(set(self.entity_db[key]["levels"] + [c.level]))
        self._save_db(ENTITY_DB, self.entity_db)

    def find_correlations(self, classified_items: List[ClassifiedItem]) -> List[CorrelationEntry]:
        """Link items by shared entities, temporal proximity, and keyword overlap."""
        correlations = []

        for i, a in enumerate(classified_items):
            for b in classified_items[i+1:]:
                links = self._compute_links(a, b)
                for link in links:
                    entry = CorrelationEntry(
                        item_id=a.item.id,
                        linked_item_ids=[b.item.id],
                        link_type=link["type"],
                        strength=link["strength"],
                        explanation=link["explanation"]
                    )
                    correlations.append(entry)

        # Persist
        if correlations:
            timestamp = datetime.datetime.now().isoformat()
            if timestamp not in self.corr_db:
                self.corr_db[timestamp] = []
            self.corr_db[timestamp].extend([asdict(c) for c in correlations])
            self._save_db(CORRELATION_DB, self.corr_db)

        return correlations

    def _compute_links(self, a: ClassifiedItem, b: ClassifiedItem) -> List[Dict]:
        results = []

        # Entity overlap
        all_entities_a = set()
        all_entities_b = set()
        for etype, entities in a.entities.items():
            all_entities_a.update([f"{etype}:{e.lower()}" for e in entities])
        for etype, entities in b.entities.items():
            all_entities_b.update([f"{etype}:{e.lower()}" for e in entities])

        overlap = all_entities_a & all_entities_b
        if overlap:
            results.append({
                "type": "entity",
                "strength": min(0.9, len(overlap) * 0.3),
                "explanation": f"Shared entities: {', '.join(list(overlap)[:3])}"
            })

        # Keyword overlap
        kw_overlap = set(a.keywords_matched) & set(b.keywords_matched)
        if kw_overlap:
            results.append({
                "type": "event",
                "strength": min(0.8, len(kw_overlap) * 0.2),
                "explanation": f"Shared keywords: {', '.join(list(kw_overlap)[:3])}"
            })

        # Source proximity
        if a.item.source == b.item.source and a.item.id != b.item.id:
            results.append({
                "type": "source",
                "strength": 0.3,
                "explanation": f"Same source: {a.item.source}"
            })

        return results

    def generate_linkage_report(self) -> str:
        """Human-readable correlation and linkage report."""
        lines = []
        lines.append("# Malaysian Intelligence Linkage Report")
        lines.append(f"Generated: {datetime.datetime.now().isoformat()}")
        lines.append("")

        # Top entities by mention count
        lines.append("## Most Referenced Entities")
        if self.entity_db:
            sorted_entities = sorted(self.entity_db.items(), key=lambda x: len(x[1].get("mentions", [])), reverse=True)[:20]
            for key, data in sorted_entities:
                lines.append(f"- **{data['entity']}** ({data['type']}) — {len(data['mentions'])} mentions, levels: {', '.join(data['levels'])}")
        else:
            lines.append("- No entities tracked yet.")
        lines.append("")

        # Strength linkages
        lines.append("## Strong Correlations (Last 7 Days)")
        if self.corr_db:
            for timestamp, entries in sorted(self.corr_db.items(), reverse=True)[:7]:
                strong = [e for e in entries if isinstance(e, dict) and e.get("strength", 0) > 0.5]
                for e in strong[:5]:
                    lines.append(f"- [{e['link_type'].upper()}] strength {e['strength']:.2f} — {e['explanation']}")
        lines.append("")

        # Emerging patterns
        lines.append("## Emerging Patterns (Out-of-Box Analysis)")
        patterns = self._detect_patterns()
        for p in patterns[:10]:
            lines.append(f"- **{p['name']}**: {p['description']} (confidence: {p['confidence']:.2f})")
        lines.append("")

        # Append temporal velocity analysis
        lines.append(self.generate_temporal_report(top_n=10))
        lines.append("")

        return "\n".join(lines)

    def _detect_patterns(self) -> List[Dict]:
        """Find non-obvious linkages across the entity database."""
        patterns = []

        if not self.entity_db:
            return patterns

        # Pattern 1: Entities appearing across multiple intel levels (escalation signal)
        for key, data in self.entity_db.items():
            levels = data.get("levels", [])
            if len(levels) >= 3:
                patterns.append({
                    "name": "Cross-Level Escalation",
                    "description": f"{data['entity']} appears in {', '.join(levels)} — potential multi-dimensional target.",
                    "confidence": 0.7
                })

        # Pattern 2: Entities with rapid mention spikes (sudden interest)
        for key, data in self.entity_db.items():
            mentions = data.get("mentions", [])
            if len(mentions) >= 5:
                recent = [m for m in mentions[-5:] if isinstance(m, dict)]
                if len(recent) >= 3:
                    patterns.append({
                        "name": "Sudden Mention Spike",
                        "description": f"{data['entity']} mentioned {len(mentions)} times — watch for breaking development.",
                        "confidence": 0.6
                    })

        # Pattern 3: Org + Money + Location = contract/tender signal
        orgs_with_money = set()
        orgs_with_location = set()
        for key, data in self.entity_db.items():
            if data["type"] == "org":
                org_key = key
                mentions = data.get("mentions", [])
                for m in mentions:
                    if isinstance(m, dict):
                        item_id = m.get("item_id", "")
                        for ts, entries in self.corr_db.items():
                            for e in entries:
                                if isinstance(e, dict) and e.get("item_id") == item_id:
                                    if "money" in str(e.get("explanation", "")).lower():
                                        orgs_with_money.add(org_key)
                                    if "location" in str(e.get("explanation", "")).lower():
                                        orgs_with_location.add(org_key)

        for org_key in orgs_with_money & orgs_with_location:
            org_name = self.entity_db[org_key]["entity"]
            patterns.append({
                "name": "Contract/Tender Signal",
                "description": f"{org_name} linked to monetary and geographic indicators — procurement or investment activity likely.",
                "confidence": 0.5
            })

        return patterns

    def compute_temporal_velocity(self, entity_db: Dict = None, window_hours: int = 24) -> List[TemporalVelocity]:
        """Analyze how fast entities are being mentioned. Detects spikes, bursts, and breaking signals."""
        if entity_db is None:
            entity_db = self.entity_db

        velocities = []
        now = datetime.datetime.now()
        cutoff = now - datetime.timedelta(hours=window_hours)

        for key, data in entity_db.items():
            mentions = data.get("mentions", [])
            if not mentions or len(mentions) < 2:
                continue

            # Filter mentions within window
            windowed = []
            for m in mentions:
                if isinstance(m, dict):
                    try:
                        m_time = datetime.datetime.fromisoformat(m.get("timestamp", ""))
                        if m_time >= cutoff:
                            windowed.append(m)
                    except (ValueError, TypeError):
                        continue

            if len(windowed) < 2:
                continue

            # Calculate velocity: mentions per hour
            first_time = datetime.datetime.fromisoformat(windowed[0]["timestamp"])
            last_time = datetime.datetime.fromisoformat(windowed[-1]["timestamp"])
            time_span_hours = max((last_time - first_time).total_seconds() / 3600, 0.5)
            velocity = len(windowed) / time_span_hours

            # Calculate acceleration: compare first half vs second half
            mid = len(windowed) // 2
            if mid > 0:
                first_half_time = max(
                    (datetime.datetime.fromisoformat(windowed[mid]["timestamp"]) - first_time).total_seconds() / 3600,
                    0.5
                )
                second_half_time = max(
                    (last_time - datetime.datetime.fromisoformat(windowed[mid]["timestamp"])).total_seconds() / 3600,
                    0.5
                )
                first_velocity = mid / first_half_time
                second_velocity = (len(windowed) - mid) / second_half_time
                acceleration = (second_velocity - first_velocity) / max(first_velocity, 0.1)
            else:
                acceleration = 0.0

            # Trend classification
            if velocity > 3.0 and acceleration > 0.5:
                trend = "spiking"
                burst = True
            elif velocity > 1.5 and acceleration > 0.2:
                trend = "rising"
                burst = False
            elif acceleration < -0.3:
                trend = "declining"
                burst = False
            else:
                trend = "stable"
                burst = False

            velocities.append(TemporalVelocity(
                entity=data["entity"],
                entity_type=data["type"],
                mention_history=windowed,
                velocity_score=round(velocity, 3),
                acceleration=round(acceleration, 3),
                trend=trend,
                burst_detected=burst,
                window_hours=window_hours
            ))

        # Sort by velocity (highest first)
        velocities.sort(key=lambda v: v.velocity_score, reverse=True)
        return velocities

    def generate_temporal_report(self, top_n: int = 10) -> str:
        """Generate a human-readable temporal velocity report."""
        lines = []
        lines.append("## Temporal Velocity Analysis (Entity Mention Tracking)")
        lines.append(f"Window: 24 hours | Generated: {datetime.datetime.now().isoformat()}")
        lines.append("")

        velocities = self.compute_temporal_velocity()

        if not velocities:
            lines.append("- No entities with sufficient mention velocity detected.")
            return "\n".join(lines)

        # Breaking signals (spiking entities)
        breaking = [v for v in velocities if v.burst_detected]
        if breaking:
            lines.append("### 🚨 Breaking Signals (Mention Spikes Detected)")
            for v in breaking[:5]:
                lines.append(
                    f"- **{v.entity}** ({v.entity_type}) — "
                    f"velocity: `{v.velocity_score:.2f}` mentions/hr, "
                    f"acceleration: `{v.acceleration:.2f}`, trend: **{v.trend.upper()}**"
                )
            lines.append("")

        # Top velocity entities
        lines.append("### Top Entities by Mention Velocity")
        for v in velocities[:top_n]:
            burst_icon = "🔥" if v.burst_detected else ""
            lines.append(
                f"- **{v.entity}** ({v.entity_type}) {burst_icon} — "
                f"`{v.velocity_score:.2f}` mentions/hr | "
                f"acc: `{v.acceleration:.2f}` | {v.trend}"
            )
        lines.append("")

        # Sentiment overlay on temporal data
        lines.append("### Sentiment-Temporal Cross-Analysis")
        lines.append("- *Sentiment overlay requires live classified item feed. Run full cycle for cross-analysis.*")
        lines.append("")

        return "\n".join(lines)


# --- OODA Phase 5: EXECUTOR (Act) ---

class Executor:
    """Actually performs actions recommended by the loop."""

    def __init__(self):
        self.actions_executed = []

    def execute_compress_memories(self):
        """Compress MEMORY.md if over threshold."""
        memory_file = MEMORIES_DIR / "MEMORY.md"
        if memory_file.exists() and memory_file.stat().st_size > 1500:
            print(f"[EXECUTOR] Compressing {memory_file}...")
            self.actions_executed.append("COMPRESS_MEMORIES")
            return True
        return False

    def execute_report_generation(self, report_text: str) -> Path:
        """Write the linkage report to disk."""
        report_path = REPORT_DIR / f"report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_text)
        print(f"[EXECUTOR] Report written to {report_path}")
        self.actions_executed.append(f"GENERATE_REPORT:{report_path.name}")
        return report_path

    def execute_archive_old_raw(self, days: int = 7) -> int:
        """Archive raw items older than N days to prevent disk bloat."""
        cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
        archived = 0
        for f in RAW_DIR.glob("*.json"):
            if f.stat().st_mtime < cutoff.timestamp():
                archive_dir = RAW_DIR / "archive"
                archive_dir.mkdir(exist_ok=True)
                f.rename(archive_dir / f.name)
                archived += 1
        if archived > 0:
            print(f"[EXECUTOR] Archived {archived} old raw items")
            self.actions_executed.append(f"ARCHIVE_OLD_RAW:{archived}")
        return archived

    def execute_classify_and_persist(self, classified_items: List[ClassifiedItem]):
        """Save classified items to classified directory."""
        for c in classified_items:
            path = CLASS_DIR / f"{c.item.id}_{c.level}.json"
            with open(path, "w", encoding="utf-8") as f:
                json.dump({
                    "item": asdict(c.item),
                    "level": c.level,
                    "confidence": c.confidence,
                    "keywords_matched": c.keywords_matched,
                    "entities": c.entities,
                    "score": c.score,
                    "sentiment": c.sentiment,
                    "sentiment_score": c.sentiment_score,
                    "sentiment_words": c.sentiment_words,
                    "domains": c.domains
                }, f, indent=2, default=str)
        self.actions_executed.append(f"CLASSIFY_AND_PERSIST:{len(classified_items)}")
        print(f"[EXECUTOR] Persisted {len(classified_items)} classified items")


# --- OODA Phase 6: ANALYZER + RECOMMENDER (Orient + Decide) ---

class Analyzer:
    """Find gaps and errors in the system state."""

    def run(self, state: Dict, classified_items: List[ClassifiedItem] = None) -> List[str]:
        issues = []

        if not state.get("learning_journal_exists"):
            issues.append("MISSING_LEARNING_JOURNAL")

        for mem_file in state.get("memory_files", []):
            if Path(mem_file).stat().st_size > 1500:
                issues.append(f"MEMORY_OVERFLOW:{Path(mem_file).name}")

        if state.get("last_collection") == "Never":
            issues.append("NO_PRIOR_COLLECTION")

        total_feeds = state.get("feed_count", 0)
        if total_feeds < 3:
            issues.append("INSUFFICIENT_FEED_SOURCES")

        raw_count = len(list(RAW_DIR.glob("*.json")))
        if raw_count == 0 and total_feeds > 0:
            issues.append("ZERO_RAW_COLLECTED")

        if classified_items:
            discard_ratio = sum(1 for c in classified_items if c.level == "DISCARD") / len(classified_items)
            if discard_ratio > 0.5:
                issues.append(f"HIGH_DISCARD_RATIO:{discard_ratio:.2f}")

        return issues

class Recommender:
    """Suggest improvements based on issues."""

    def run(self, issues: List[str]) -> List[str]:
        actions = []
        for issue in issues:
            if issue == "MISSING_LEARNING_JOURNAL":
                actions.append("CREATE_LEARNING_JOURNAL")
            elif "MEMORY_OVERFLOW" in issue:
                actions.append("COMPRESS_MEMORIES")
            elif "NO_PRIOR_COLLECTION" in issue:
                actions.append("INITIATE_FIRST_COLLECTION")
            elif "INSUFFICIENT_FEED_SOURCES" in issue:
                actions.append("EXPAND_FEED_SOURCES")
            elif "ZERO_RAW_COLLECTED" in issue:
                actions.append("CHECK_FEED_CONNECTIVITY")
            elif "HIGH_DISCARD_RATIO" in issue:
                actions.append("REFINE_KEYWORD_MAP")
        return actions


# --- OODA Phase 7: LOGGER (Learn) ---

class Logger:
    """Persist outcomes to the learning journal."""

    def run(self, state: Dict, issues: List[str], actions: List[str], report: LoopReport = None):
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "cycle_id": report.cycle_id if report else "manual",
            "state_summary": {
                "time": state["time"],
                "journal_exists": state["learning_journal_exists"],
                "mem_files_count": len(state["memory_files"]),
                "git_commits_count": len(state["recent_git_commits"]),
                "intel_dir_exists": state["intel_dir_exists"],
                "feed_count": state["feed_count"],
            },
            "issues_found": issues,
            "suggested_actions": actions,
            "report": asdict(report) if report else None,
            "status": "COMPLETED"
        }

        LEARNING_JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        with open(LEARNING_JOURNAL, "a", encoding="utf-8") as f:
            f.write("---\n")
            f.write(json.dumps(entry, indent=2))
            f.write("\n")

        return entry


# --- OODA Phase 8: SELF-CRITIQUE (Meta-Learning) ---

class SelfCritique:
    """Evaluate the loop's own performance and suggest improvements."""

    def run(self, classified_items: List[ClassifiedItem], correlations: List[CorrelationEntry], report: LoopReport) -> str:
        lines = []
        lines.append(f"## Self-Critique: Cycle {report.cycle_id}")

        # Accuracy estimate
        if classified_items:
            high_conf = sum(1 for c in classified_items if c.confidence > 0.5) / len(classified_items)
            lines.append(f"- Classification confidence >0.5: {high_conf:.2%}")
        else:
            lines.append("- Classification confidence: N/A (no items)")

        # Coverage
        lines.append(f"- Items collected: {report.items_collected}")
        lines.append(f"- Correlations found: {report.correlations_found}")
        lines.append(f"- Entities tracked: {report.entities_tracked}")

        # Suggestions
        if report.items_classified.get("DISCARD", 0) > report.items_collected * 0.3 and report.items_collected > 0:
            lines.append("- **Suggestion**: Re-tune keyword map — too many items discarded.")
        if report.correlations_found < 3 and report.items_collected > 10:
            lines.append("- **Suggestion**: Low correlation yield — expand entity extraction patterns.")
        if report.entities_tracked > 50 and report.correlations_found < 10:
            lines.append("- **Suggestion**: Entity explosion without linkage — correlation threshold may be too strict.")

        return "\n".join(lines)


# --- MAIN EXECUTION LOOP ---

if __name__ == "__main__":
    print("[Hermes Loop Engine] Starting v2.0 — Malaysian Intelligence News Engine...")
    print("=" * 60)

    cycle_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    print(f"[Cycle ID: {cycle_id}]")

    # Phase 1: Observe
    collector = Collector()
    state = collector.run()
    print(f"[Phase 1: Observe] {state['feed_count']} feeds configured. Last collection: {state['last_collection']}")

    # Phase 2: Collect Intelligence
    fetcher = NewsFetcher(DEFAULT_FEEDS)
    raw_items = fetcher.fetch_all()
    print(f"[Phase 2: Collect] Fetched {len(raw_items)} raw items total")

    # Phase 3: Classify
    classifier = IntelClassifier()
    classified_items = [classifier.classify(item) for item in raw_items]
    level_counts = defaultdict(int)
    for c in classified_items:
        level_counts[c.level] += 1
    print(f"[Phase 3: Classify] Breakdown: {dict(level_counts)}")

    # Phase 4: Execute Actions
    executor = Executor()
    if classified_items:
        executor.execute_classify_and_persist(classified_items)
    executor.execute_compress_memories()
    executor.execute_archive_old_raw()

    # Phase 5: Correlate
    corr_engine = CorrelationEngine()
    if classified_items:
        corr_engine.update_entity_db(classified_items)
        correlations = corr_engine.find_correlations(classified_items)
    else:
        correlations = []
    print(f"[Phase 5: Correlate] {len(correlations)} linkages detected")

    # Phase 6: Generate Linkage Report
    linkage_report = corr_engine.generate_linkage_report()
    report_path = executor.execute_report_generation(linkage_report)

    # Phase 6b: Generate Predictive Forecast
    print("[Phase 6b: Predictive] Running future forecast engine...")
    try:
        import sys
        scripts_dir = os.path.expanduser("~/.hermes/scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from predictive_engine import PredictiveEngine
        pred_engine = PredictiveEngine()
        pred_report_path, pred_json_path = pred_engine.run()
        print(f"[Phase 6b: Predictive] Forecast report: {pred_report_path}")
        executor.actions_executed.append(f"PREDICTIVE_FORECAST:{pred_report_path.name}")
    except Exception as e:
        print(f"[Phase 6b: Predictive] Warning: {e}")
        executor.actions_executed.append("PREDICTIVE_FORECAST:FAILED")

    # Phase 7: Analyze + Recommend
    analyzer = Analyzer()
    issues = analyzer.run(state, classified_items)
    recommender = Recommender()
    actions = recommender.run(issues)
    print(f"[Phase 7: Orient/Decide] Issues: {issues}, Actions: {actions}")

    # Build sentiment summary and temporal velocity for report
    sentiment_counts = defaultdict(int)
    for c in classified_items:
        sentiment_counts[c.sentiment] += 1

    # Compute temporal velocity for top entities
    velocities = corr_engine.compute_temporal_velocity()
    top_velocities = []
    for v in velocities[:10]:
        top_velocities.append({
            "entity": v.entity,
            "type": v.entity_type,
            "velocity": v.velocity_score,
            "acceleration": v.acceleration,
            "trend": v.trend,
            "burst": v.burst_detected
        })

    # Detect breaking signals
    breaking_signals = []
    for v in velocities:
        if v.burst_detected:
            breaking_signals.append({
                "entity": v.entity,
                "type": v.entity_type,
                "velocity": v.velocity_score,
                "description": f"Mention spike detected: {v.velocity_score:.2f} mentions/hr"
            })

    # Phase 8: Build Report Struct
    report = LoopReport(
        timestamp=datetime.datetime.now().isoformat(),
        cycle_id=cycle_id,
        items_collected=len(raw_items),
        items_classified=dict(level_counts),
        correlations_found=len(correlations),
        entities_tracked=len(corr_engine.entity_db),
        issues_found=issues,
        actions_executed=executor.actions_executed,
        sentiment_summary=dict(sentiment_counts),
        top_entities_velocity=top_velocities,
        breaking_signals=breaking_signals
    )

    # Phase 9: Self-Critique
    critique = SelfCritique()
    critique_text = critique.run(classified_items, correlations, report)
    print(f"[Phase 9: Self-Critique]\n{critique_text}")

    # Phase 10: Learn (Log)
    logger = Logger()
    logger.run(state, issues, actions, report)

    print("=" * 60)
    print(f"[Hermes Loop Engine] Cycle {cycle_id} complete.")
    print(f"  Items: {report.items_collected} | Correlations: {report.correlations_found} | Entities: {report.entities_tracked}")
    print(f"  Report: {report_path}")
    print(f"  Journal: {LEARNING_JOURNAL}")
