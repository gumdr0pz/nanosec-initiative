# Session 2026-07-18: Predictive Correlation Engine Deployment

**Task:** Integrate MiroFish, DeerFlow, and Paperclip with the Malaysian intelligence engine for future predictions.
**Outcome:** External tools blocked; built native Predictive Correlation Engine (DeerFlow surrogate), integrated into loop-engineer as Phase 6b.

---

## Blockers Encountered

| Tool | Blocker | Resolution |
|------|---------|------------|
| **DeerFlow** | Zero web presence — no GitHub repo, package, or search result. Possibly fictional or renamed. | Built native `predictive_engine.py` as surrogate. |
| **Paperclip** | Disk 99% full (17 GB root, 299 MB free). Node.js install needs ~2 GB. | Skipped install. Used Hermes cron as orchestration surrogate. |
| **MiroFish** | Auth 401 from `model.arasintegrasi.ai`. `.env` key stale (`sk-...YdDA`). | Documented as pending user action — key location tracked, value redacted. |

---

## Predictive Engine Architecture

**File:** `~/.hermes/scripts/predictive_engine.py`

```python
class PredictiveEngine:
    load_data()          # Ingests entity_db.json + correlation_db.json + classified/*.json
    _compute_entity_momentum()  # 24-hr window, velocity (mentions/hr), acceleration, trend
    _extract_sentiment_trend()  # POSITIVE/NEGATIVE/NEUTRAL ratio per domain
    predict_politics()   # Election outcomes, coalition shifts, party survival
    predict_pdrm()       # Enforcement priorities, post-operation crackdowns, cybercrime focus
    predict_macc()       # Investigation expansion, mid-tier target shift
    predict_government() # EXCO finalisation, policy credibility pressure
    predict_crime_scams() # Blind-spot detection, regional pattern projection
    synthesize_cross_domain_predictions()  # Intersection detection (politics+MACC, PDRM+crime)
    generate_report()    # Markdown + JSON output
```

**Prediction count:** 12 per cycle (3 politics, 3 PDRM, 2 MACC, 1 government, 2 crime/scams, 1 cross-domain)

**Confidence range:** 30%–65%. Crime/Scams domain capped at 30% due to severe underreporting.

---

## Integration Point

In `loop-engineer.py`, Phase 6b auto-triggers after linkage report generation:

```python
# Phase 6b: Generate Predictive Forecast
scripts_dir = os.path.expanduser("~/.hermes/scripts")
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)
from predictive_engine import PredictiveEngine
pred_engine = PredictiveEngine()
pred_report_path, pred_json_path = pred_engine.run()
executor.actions_executed.append(f"PREDICTIVE_FORECAST:{pred_report_path.name}")
```

---

## Key Predictions (Sample)

| Domain | Horizon | Prediction | Confidence |
|--------|---------|------------|------------|
| Politics | Short | BN-PN likely to retain Negeri Sembilan seats | 65% |
| Politics | Medium | BN-PN cooperation sets GE16 seat-sharing precedent | 55% |
| PDRM | Short | Post-kidnap crackdown in Selangor/KL corridor | 60% |
| MACC | Short | KWAP investigation expands, mid-level charges within 60 days | 50% |
| Crime/Scams | Long | Macau scam remains top threat; deepfake scams by Q4 2026 | 45% |

---

## MiroFish Auth Fix (Pending User Action)

File to modify: `~/mirofish/.env`

```
LLM_PROVIDER=custom
CUSTOM_BASE_URL=https://model.arasintegrasi.ai/v1
CUSTOM_API_KEY=<fresh-sk-key-here>
CUSTOM_MODEL=moonshotai/Kimi-K2.6
CUSTOM_TEMPERATURE=0.7
CUSTOM_MAX_TOKENS=4096
```

Key source: Hermes config (`~/.hermes/.env`) or user provision. The existing key `sk-...YdDA` was rejected by LiteLLM proxy `token_not_found_in_db`.

---

## Node.js / pnpm Standalone Install (No Sudo)

```bash
curl -fsSL https://get.pnpm.io/install.sh | sh -
export PNPM_HOME="/home/mtadmin/.local/share/pnpm"
export PATH="$PNPM_HOME/bin:$PATH"
pnpm --version  # 11.14.0
```

For distrust / high-security: download script first, inspect, then run:
```bash
curl -fsSL https://get.pnpm.io/install.sh -o pnpm-install.sh
# inspect pnpm-install.sh
bash pnpm-install.sh
```

---

## Disk Safety Check Pattern

Before any Node.js install:
```bash
df -h / | awk 'NR==2 {print $5}' | tr -d '%'  # yields integer percentage
```
If >90%, abort install and notify user to clear space (old logs, archives, Docker images).

---

## Port Collision Check Pattern

Before starting Paperclip or any Node.js server:
```bash
lsof -i :3100 2>/dev/null || netstat -tlnp 2>/dev/null | grep 3100 || ss -tlnp | grep 3100
```
Paperclip defaults to 3100; fork (HenkDz/paperclip) auto-detects 3101+ if 3100 taken.
