---
skill_name: ail-framework
category: research
description: Tight integration with the AIL (Analysis Information Leak) framework — run leak monitoring, submit pastes, create crypto-wallet trackers, and query items directly from Hermes.
author: Aura (auto-generated)
version: 1.0.0
---

# ail-framework Skill

Tight wrapper around the AIL (Analysis Information Leak) framework for Hermes Agent.
Enables native intelligence workflows: leak detection, paste submission, tracker management,
and real-time item querying without leaving the agent context.

## Prerequisites

- AIL framework installed (clone from https://github.com/ail-project/ail-framework)
- Redis services (3 instances: cache 6379, log 6380, mixer 6381)
- Python 3 with `redis` package in the active venv

## Install

```bash
# 1. Clone AIL
cd ~ && git clone https://github.com/ail-project/ail-framework.git

# 2. Redis — build from source if not available via package manager
cd /tmp && curl -sL https://download.redis.io/redis-stable.tar.gz | tar xz
cd redis-stable && make -j$(nproc)
cp src/redis-server src/redis-cli ~/.local/bin/

# 3. Python deps
pip install redis beautifulsoup4 html2text requests zmq pyzmq flask

# 4. Launch AIL Redis + core (use provided configs in AIL configs/)
bin/launch_redis.sh  # or manual per configs/6379.conf, 6380.conf, 6381.conf
LAUNCH.sh -l  # start AIL modules + Flask server
```

## Configuration

Set environment variables before using:

```bash
export AIL_HOME=/home/mtadmin/ail-framework
export AIL_VENV=/home/mtadmin/.local/ail-venv
```

Or pass directly to wrapper:
```python
from scripts.ail_wrapper import AILClient
ail = AILClient(ail_home='/home/mtadmin/ail-framework')
```

## Usage

### Check Service Health
```bash
python3 scripts/ail_wrapper.py --check
```

### Submit Content for Analysis
```bash
python3 scripts/ail_wrapper.py --submit-paste /tmp/dump.txt
```

### Track Crypto Wallets
```bash
python3 scripts/ail_wrapper.py --track-wallets "0xabc...,bc1q..."
```

### Search Historical Items
```bash
python3 scripts/ail_wrapper.py --retro "ransomware" --days 7
```

### Query Items by Date
```bash
python3 scripts/ail_wrapper.py --query-items "2026-06-15" --tracker wallet
```

## API Reference

### `AILClient(ail_home, redis_host)`
Constructor. `ail_home` defaults to `$AIL_HOME` or `/home/mtadmin/ail-framework`.

### `check_server()`
Returns dict with Redis service status (alive, version, db_size) per port.

### `submit_paste(content, tags=None)`
Writes content to AIL's PASTES dir for pickup by the feeder pipeline. Returns path and hash.

### `query_items(date, tracker=None, limit=50)`
Reads item metadata from AIL's Redis log queues. Returns structured item list.

### `track_crypto_wallets(wallet_list, label)`
Creates a regex tracker config under `bin/trackers/` for AIL's Bitcoin/Keys modules to hit on.

### `retro_search(keyword, days_back=7)`
Scans Redis log history for `keyword` across past N days. Returns matches with item data.

### `run_cli(script_name, *args)`
Executes any AIL bin/ script (e.g., `'Keys'`, `'Bitcoin'`, `'CveModule'`) and captures stdout.

## Workflows

### Leak Alert → Telegram
```python
ail = AILClient()
results = ail.query_items(date='today', tracker='credentials')
if results['count'] > 0:
    send_message(target='telegram', message=f"[ALERT] {results['count']} credential leaks detected")
```

### Paste Feed → bl0ckList Intel
```python
from hermes_tools import write_file
result = ail.submit_paste(raw_content, tags='telegram-wallet-scrape')
# Appends to intelligence pipeline automatically via AIL feeder
```

## Pitfalls

### Python interpreter mismatch (Hermes venv vs system pip)
Hermes' venv may use a different Python than the one `pip` targets, leading to `ModuleNotFoundError` after "successful" installs. Use `/usr/bin/python3 -m pip install` or run the wrapper with `/usr/bin/python3` to ensure packages land in the interpreter executing the script.

### No sudo / no Docker
When `docker build` fails with "permission denied" and `sudo` is unavailable, build Redis from source and install Python deps with `pip install --break-system-packages` (Ubuntu/Debian PEP 668 systems) or into a user-local venv.

### Redis build from source (no apt)
```bash
cd /tmp && curl -sL https://download.redis.io/redis-stable.tar.gz | tar xz
cd redis-stable && make -j$(nproc)
mkdir -p ~/.local/bin && cp src/redis-server src/redis-cli ~/.local/bin/
# Launch with explicit port configs
redis-server ail-framework/configs/6379.conf --daemonize yes --port 6379
redis-server ail-framework/configs/6380.conf --daemonize yes --port 6380
redis-server ail-framework/configs/6381.conf --daemonize yes --port 6381
```

### AIL full pipeline requires more than the wrapper
The `AILClient` wrapper handles metadata, paste submission, and tracker creation. But live leak analysis (retro search returning matches) requires the full AIL Flask server + module pipeline (Item, Bitcoin, Keys, Credentials, etc.) to process items into Redis log queues. If retro search returns zero matches but Redis is alive, the core pipeline isn't feeding data yet.

### `run_cli()` caveat
AIL bin/ scripts depend on the AIL Redis queues and the internal package path. If the full server isn't running, individual scripts may fail or produce no output. Use `check_server()` first.

## Integration Notes

- AIL uses 3 Redis servers on ports 6379 (cache), 6380 (log), 6381 (mixer). Ensure all are running.
- The web UI serves on `http://localhost:7000` by default (Docker/host deploy dependent).
- For full Docker deployment, see `other_installers/docker/docker-compose.yml` in AIL repo.
- Tight mode = Hermes can call any AIL bin/ script directly as subprocess — no API key needed.
- AIL is an analysis tool, not a collector. You still need feeders (pystemon, ZMQ, crawlers) for data ingestion.

## References

- `references/deployment-pitfalls.md` — Detailed reproduction of interpreter mismatch, Docker/sudo failures, PEP 668 workarounds, Redis source-build path, and the wrapper-vs-full-pipeline distinction. Read this before attempting AIL deployment in restricted environments.

- `references/deployment-pitfalls.md` — detailed repro of interpreter mismatch and manual Redis build path from a non-sudo, Docker-less environment.

## Security & Compliance

- Only monitor sources you are authorized to observe.
- AIL processes potentially sensitive leaked data — handle outputs per your data protection policy.
- Do not submit third-party personal data to public cloud APIs without legal basis.

- Attribution: AIL framework by CIRCL Luxembourg (https://github.com/ail-project/ail-framework)
