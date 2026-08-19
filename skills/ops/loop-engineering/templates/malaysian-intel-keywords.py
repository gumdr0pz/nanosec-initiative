#!/usr/bin/env python3
"""
Domain-focused keyword templates for Malaysian intelligence classification.
Copy and modify per mission requirements.
"""

# --- 5-Domain Malaysian Intelligence Keywords ---
# Domains: politics | pdrm | macc | government | crime_scams

STRATEGIC_KEYWORDS = [
    # --- Malaysia Politics ---
    "GE16", "PRU16", "election", "by-election", "snap election",
    "UMNO", "PAS", "DAP", "PKR", "BERSATU", "AMANAH", "GERAKAN", "MCA", "MIC",
    "Muhyiddin", "Anwar", "Mahathir", "Najib", "Zahid", "Hadi", "Khairy", "Shafie",
    "Lim Kit Siang", "Rafizi", "Saifuddin", "Nga Kor Ming", "Fadhlina",
    "coalition", "Pakatan", "Barisan", "PN", "PH", "BN", "GPS", "GRS",
    "cabinet", "minister", "deputy minister", "parliament", "Dewan Rakyat", "Dewan Negara",
    "Syariah", "Islamic", "secular", "Malay rights", "bumiputera", "special position",
    "sedition", "censure", "vote of confidence", "no-confidence", "dissolve",
    "political crisis", "power transition", "unity government",
    # --- PDRM ---
    "PDRM", "police", "Bukit Aman", "IGP", "inspector general",
    "narcotics", "drug syndicate", "trafficking", "human trafficking", "smuggling",
    "kidnap", "abduction", "murder", "homicide", "manslaughter",
    "CID", "CIPO", "CCID", "Commercial Crime", "special branch", "SB", "anti-terror",
    # --- MACC ---
    "MACC", "SPRM", "rasuah", "corruption", "bribery", "graft", "kickback",
    "money laundering", "AML", "illicit funds", "proceeds of crime",
    "Chief Commissioner", "Azam Baki", "anti-corruption", "integrity", "whistleblower",
    # --- Government ---
    "Putrajaya", "Jabatan", "Kementerian", "Ministry", "civil service", "public sector",
    "cabinet decision", "federal", "state government", "state assembly", "EXCO",
    "public accounts", "PAC", "Auditor General", "treasury", "MoF", "EPU",
    "Parlimen", "speaker", "opposition", "backbencher", "whip",
    # --- Crime / Scams / Breaches ---
    "scam", "phishing", "cybercrime", "online fraud", "investment scam",
    "Macau scam", "love scam", "parcel scam", "loan scam", "fake job",
    "OTP fraud", "banking fraud", "data breach", "hacked", "ransomware",
    "unauthorized access", "credential leak", "GASING", "GCSM", "Global Scam",
    "syndicate", "organized crime", "triad", "gang", "Ah Long", "loan shark",
    "drug raid", "bust", "seizure", "contraband"
]

TACTICAL_KEYWORDS = [
    "arrest", "charged", "remand", "bail", "custody", "detained", "released",
    "court", "trial", "hearing", "verdict", "sentence", "convicted", "acquitted",
    "investigation", "probe", "inquiry", "commission", "special task force",
    "white paper", "blueprint", "manifesto", "budget", "allocation",
    "nation", "state", "district", "mukim", "kampung", "constituency", "MP", "ADUN",
    "nomination", "campaign", "rally", "ceramah", "candidate", "incumbent",
    "party election", "division", "branch", "supreme council", "central committee",
    "sweep", "dragnet", "ops", "operation", "roadblock", "patrol",
    "surveillance", "interception", "wiretap", "undercover", "sting",
    "forensic report", "DNA", "ballistics", "autopsy", "coroner", "inquest",
    "cybersecurity", "CERT", "MyCERT", "NC4", "digital forensics",
    "chain of custody", "evidence", "exhibit"
]

OPERATIONAL_KEYWORDS = [
    "suspect", "accused", "defendant", "witness", "complainant", "victim",
    "individual", "named", "identified", "sought", "wanted", "manhunt",
    "transaction", "bank account", "wire transfer", "remittance", "hawala",
    "property", "asset", "seized", "frozen", "confiscated", "forfeited",
    "charge sheet", "FIR", "report", "complaint", "tip",
    "agent", "officer", "detective", "investigator", "prosecutor", "judge",
    "case", "docket", "file", "reference", "appeal", "judicial review",
    "breach", "exposure", "leak", "dump", "database", "server", "cloud",
    "IP address", "domain", "URL", "hash", "Bitcoin", "cryptocurrency", "wallet",
    "Tinder scam", "Facebook scam", "WhatsApp scam", "Telegram scam", "Instagram scam"
]

CHATTER_KEYWORDS = [
    "viral", "trending", "social media", "netizen", "controversy",
    "slammed", "bashed", "outrage", "uproar", "condemn", "criticise",
    "rumour", "alleged", "claimed", "speculated",
    "leaked audio", "leaked video", "screenshot", "exposed",
    "boycott", "petition", "protest", "demonstration",
    "poll", "survey", "approval rating", "popularity"
]

# --- Domain Detection Keywords ---
DOMAIN_KEYWORDS = {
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

# --- Sentiment Lexicons (Security/Crime Focused) ---
POSITIVE_SENTIMENT = [
    "bust", "crackdown", "apprehend", "recover", "seize", "exposed", "uncovered",
    "resolved", "solved", "vindicated", "cleared", "acquitted",
    "berjaya", "jaya", "cemerlang", "positif", "naik", "untung", "pulih",
    "perkasa", "lancar", "sokong", "setuju", "terbaik", "gemilang",
    "tertangkap", "didapati", "membongkar", "menang", "kes selesai"
]

NEGATIVE_SENTIMENT = [
    "crime", "scam", "fraud", "bribe", "corrupt", "graft", "embezzlement",
    "breach", "leak", "hacked", "ransomware", "stolen", "lost",
    "fall", "drop", "decline", "loss", "deficit", "crash", "collapse", "fail",
    "gagal", "rugi", "menurun", "rosak", "hancur", "runtuh", "kecam",
    "salah", "bocor", "disyaki", "ditahan", "dituduh", "didakwa", "dipenjara",
    "resign", "sack", "expel", "suspend", "terminate", "oust", "topple",
    "crisis", "turmoil", "chaos", "instability", "deadlock", "stalemate",
    "scandal", "controversy", "backlash", "outrage", "uproar",
    "killed", "murdered", "assaulted", "attacked", "abducted", "trafficked",
    "narcotics", "syndicate", "gang", "triad", "loan shark"
]

NEUTRAL_SENTIMENT = [
    "announce", "state", "report", "confirm", "reveal", "disclose", "note",
    "umum", "nyata", "lapor", "sahkan", "dedah", "catat", "maklum",
    "sedang", "masih", "akan", "telah", "belum", "tunggu"
]

# --- Entity Regex Patterns (Focused) ---
ENTITY_PATTERNS = {
    "person_politician": r"\b(?:Tan Sri|Datuk|Dato'|Dato Sri|Datuk Seri|YB|Tun|Encik|Puan|Dr)\.?\s+(?:Muhyiddin|Anwar|Mahathir|Najib|Zahid|Hadi|Khairy|Shafie|Lim Kit Siang|Lim Guan Eng|Rafizi|Saifuddin|Nga Kor Ming|Fadhlina|Syahredzan|Fahmi|Hannah|Ong Kian Ming|Wee Ka Siong|Abdul Hadi|Tuan Ibrahim|Wan Azizah)[A-Za-z\s']{0,30}",
    "person_official": r"\b(?:Tan Sri|Datuk|Dato'|Dato Sri|Datuk Seri|Encik|Puan|Dr)\.?\s+(?:Azam Baki|Latheefa Koya|Ahmad Khusairi|Kamaruddin|Alsagoff|Hamid Bador|Acryl Sani|Fuzi Harun|Abdul Hamid)[A-Za-z\s']{0,30}",
    "org_police": r"\b(?:PDRM|Polis Diraja|Bukit Aman|IPD|Ibu Pejabat|Kontinjen|CID|CIPO|CCID|Special Branch|SB|Narcotics|Forensic|Traffic Police)[A-Za-z\s/&]{0,40}",
    "org_macc": r"\b(?:MACC|SPRM|Suruhanjaya Pencegahan Rasuah|Anti-Corruption)[A-Za-z\s]{0,30}",
    "org_govt": r"\b(?:Jabatan|Kementerian|Ministry of|Agensi|Suruhanjaya|Majlis|Perbadanan|Lembaga|LHDN|SSM|EPU|JPA|KPKT|KSM|KBS|JAIS|JAKIM|JAWI|MAIS|MAIN|PERKESO|SOCSO|KWSP|EPF|Tabung Haji|PTPTN)[A-Za-z\s]{0,40}",
    "org_party": r"\b(?:UMNO|PAS|DAP|PKR|BERSATU|AMANAH|GERAKAN|MCA|MIC|PBRS|SAPP|PSM|WARISAN|GRS|GPS|PBB|SUPP|UPKO|STAR)[A-Za-z\s]{0,20}",
    "org_court": r"\b(?:Mahkamah|Sessions Court|High Court|Court of Appeal|Federal Court|Magistrate|Syariah Court)[A-Za-z\s]{0,30}",
    "location": r"\b(?:Kuala Lumpur|Kota Kinabalu|Kuching|Johor Bahru|Georgetown|Ipoh|Shah Alam|Petaling Jaya|Cyberjaya|Putrajaya|Malacca|Alor Setar|Kuala Terengganu|Kangar|KL|Selangor|Penang|Johor|Sabah|Sarawak|Perak|Pahang|Kelantan|Terengganu|Kedah|Negeri Sembilan|Melaka)\b",
    "money": r"(?:RM|MYR|USD|\$)\s*[\d,.]+(?:\s*(?:million|billion|trillion|m|b|t))?",
    "contract_id": r"(?:tender|contract|case|project|Ops)\s+(?:ref|no|id)?\.?\s*[:#]?\s*[A-Z0-9\-/]{3,20}"
}

# --- Temporal Velocity Thresholds ---
VELOCITY_SPIKING = 3.0
VELOCITY_RISING = 1.5
VELOCITY_DECLINING_ACCEL = -0.3

if __name__ == "__main__":
    print(f"STRATEGIC keywords: {len(STRATEGIC_KEYWORDS)}")
    print(f"TACTICAL keywords: {len(TACTICAL_KEYWORDS)}")
    print(f"OPERATIONAL keywords: {len(OPERATIONAL_KEYWORDS)}")
    print(f"CHATTER keywords: {len(CHATTER_KEYWORDS)}")
    print(f"Domain map: {len(DOMAIN_KEYWORDS)} domains")
    print(f"Positive sentiment: {len(POSITIVE_SENTIMENT)}")
    print(f"Negative sentiment: {len(NEGATIVE_SENTIMENT)}")
    print(f"Entity types: {len(ENTITY_PATTERNS)}")
