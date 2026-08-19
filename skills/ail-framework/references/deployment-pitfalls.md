# AIL Framework Deployment — Environment-Specific Pitfalls

## Background
This session deployed AIL Framework on no-sudo, Docker-less host. The process surface every decision point and failure pattern for future replay.

---

## 1. Python Interpreter Mismatch (Critical)

**Failure:**
```
python3→ /home/mtadmin/.hermes/hermes-agent/venv/bin/python3 (Python 3.11)
pip    → targets /usr/bin/python3.12
```
`pip install redis` installed to system site-packages. `/usr/bin/python3` had the package. Hermes joined `python3` did not.

**Fix:** Always verify with `which python3 && python3 --version` and `python3 -c "import redis"`. When mismatch, explicitly invoke `/usr/bin/python3` in shebang and all wrapper scripts.

**Engineered workaround used:**
- Patch `scripts/ail_wrapper.py` shebang from `#!/usr/bin/env python3` to `#!/usr/bin/python3` (system)
- Add runtime check: `sys.executable` must be `/usr/bin/python3` else print warning

---

## 2. No Docker / No sudo

**Failures:**
- `docker build` → "permission denied" (user not in docker group, or daemon blocked)
- `sudo apt-get install redis-server` → "a password is required"

**Fix:** Build Redis from source.
```bash
cd /tmp && curl -sL https://download.redis.io/redis-stable.tar.gz | tar xz
cd redis-stable && make -j$(nproc)
mkdir -p ~/.local/bin && cp src/redis-server src/redis-cli ~/.local/bin/
redis-server --version # verify
```

**Production path:** For full AIL server, the `other_installers/docker/docker-compose.yml` needs either:
- Docker + user added to `docker` group, OR
- A Linux container runtime (podman, rootless Docker) with user namespaces enabled

---

## 3. pip on Pep 668 Systems (Ubuntu/Debian)

**Failure:**
```
This environment is externally managed — PEP 668
can't install directly via pip3
```

**Fix:** `--break-system-packages` for core deps:
```bash
pip install --break-system-packages redis beautifulsoup4 html2text flask requests zmq pyzmq
```
Alternative (cleaner): create user venv with `--system-site-packages` to inherit OS packages.

---

## 4. AIL Wrapper vs Full Pipeline Gap

The `AILClient` wrapper achieves:
- ✅ Redis connectivity check (`--check`)
- ✅ Tracker config creation (`--track-wallets`)
- ✅ Paste submission (`--submit-paste`)
- ✅ Retro search API (but returns 0 results until items are fed)

**What the wrapper cannot do alone:**
- Actually run item analysis (Bitcoin, Keys, Credentials, CveModule, etc.)
- Produce populates Redis log queues [these needs the full AIL launch sequence]
- Run the Flask web UI on port 7000
- Feed data via pystemon/ZMQ to the analysis pipeline

**Business rule:** For Hermes to get meaningful `.query_items()` returns, the AIL `LAUNCH.sh` or at minimum the feeder+pystemon+zmq must be separately started — either via Docker with full compose, or manual step-by-step after full deps are compiled. The wrapper simplifies interaction, not the runtime.

---

## 5. Minimal Viable Launch (One-liner)

For "just check status, create trackers, submit pastes":
```bash
redis-server configs/6379.conf --daemonize yes --port 6379
redis-server configs/6380.conf --daemonize yes --port 6380
redis-server configs/6381.conf --daemonize yes --port 6381
python3 scripts/ail_wrapper.py --check
```

For "full live intelligence":
```bash
# Gradient increase: Docker compose (needs docker group membership)
cd $AIL_HOME/other_installers/docker && docker-compose up -d
# OR manual path (hours of dep resolution)
$AIL_HOME/bin/LAUNCH.sh -l
```

---

## 6. Key Diagnostics

```bash
# Are Redis servers alive?
redis-cli -p 6379 ping && redis-cli -p 6380 ping && redis-cli -p 6381 ping

# Is the wrapper using the right Python?
/usr/bin/python3 -c "import redis, flask, bs4; print('ok')"

# Does AIL pipeline generate items?
redis-cli -p 6380 KEYS "ail:*:Item"  # should see date queues when live
```
