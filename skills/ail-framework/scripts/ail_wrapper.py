#!/usr/bin/env python3

"""
Explicit shebang: /usr/bin/python3 (system Python where packages were installed via pip).

AIL Integration for Hermes — Tight Wrapper.
Provides native access to AIL's Redis feeds, CLI tools, and API endpoints
without leaving the agent context.

Usage:
    from hermes_tools import terminal, read_file
    import ail_wrapper
    
    ail = ail_wrapper.AILClient()
    ail.start_server()
    items = ail.query_items(date='today', tracker='wallet')
    
Or interactively within Hermes:
    python3 /home/mtadmin/.hermes/skills/ail-framework/scripts/ail_wrapper.py --help
"""

import os, sys, json, re, subprocess, time, redis

# Paths — adjust to actual deploy location after install
AIL_HOME = os.environ.get('AIL_HOME', '/home/mtadmin/ail-framework')
AIL_VENV = os.environ.get('AIL_VENV', '/home/mtadmin/.local/ail-venv')
REDIS_PORTS = {'cache': 6379, 'log': 6380, 'mixer': 6381}

class AILClient:
    """Native AIL client for Hermes integration."""
    
    def __init__(self, ail_home=None, redis_host='localhost'):
        self.ail_home = ail_home or AIL_HOME
        self.redis_host = redis_host
        self.redis = {}
        
    def _connect_redis(self, port):
        try:
            r = redis.Redis(host=self.redis_host, port=port, decode_responses=True, socket_connect_timeout=5)
            r.ping()
            return r
        except Exception as e:
            print(f"[AIL] Redis on {port} unreachable: {e}")
            return None
    
    def check_server(self):
        """Check if AIL Redis services are alive. Returns status dict."""
        status = {}
        for name, port in REDIS_PORTS.items():
            r = self._connect_redis(port)
            if r:
                info = r.info()
                status[name] = {
                    'alive': True,
                    'version': info.get('redis_version'),
                    'db_size': r.dbsize()
                }
            else:
                status[name] = {'alive': False}
        return status
    
    def start_server(self):
        """Attempt to start AIL core services (Redis + AIL queue manager)."""
        print("[AIL] Auto-start is placeholder — start services manually via AIL LAUNCH.sh or systemd.")
        # In a Docker-tight deployment, this would call docker compose up -d
        return self.check_server()
    
    def query_items(self, date=None, tracker=None, limit=50):
        """Query AIL items via Redis pubs or API fallback.
        
        Args:
            date: YYYY-MM-DD string
            tracker: specific tracker name (e.g., 'wallet', 'credentials')
            limit: max items to return
        """
        r_log = self._connect_redis(REDIS_PORTS['log'])
        if not r_log:
            return {'error': 'AIL Redis log service unreachable'}
        
        # AIL stores item metadata on Redis lists keyed by date
        # Keys: ail:YYYY-MM-DD:Item or ail:YYYY-MM-DD:tracker_name
        date_str = date or time.strftime('%Y-%m-%d')
        search_keys = []
        if tracker:
            search_keys.append(f'ail:{date_str}:{tracker}')
        search_keys.append(f'ail:{date_str}:Item')
        
        items = []
        for key in search_keys:
            if r_log.exists(key):
                batch = r_log.lrange(key, 0, limit-1)
                for raw in batch:
                    try:
                        obj = json.loads(raw)
                        items.append(obj)
                    except json.JSONDecodeError:
                        items.append({'raw': raw})
            if len(items) >= limit:
                break
        
        return {
            'date': date_str,
            'tracker': tracker,
            'count': len(items),
            'items': items[:limit]
        }
    
    def submit_paste(self, content, tags=None):
        """Feed text content into AIL for processing.
        
        This writes to the paste directory where AIL's feeder picks it up.
        Alternatively, submit via ZMQ if configured.
        """
        paste_dir = os.path.join(self.ail_home, 'PASTES')
        os.makedirs(paste_dir, exist_ok=True)
        
        import hashlib
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        filename = f"hermes_{content_hash}_{int(time.time())}.txt"
        filepath = os.path.join(paste_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(content)
            if tags:
                f.write(f"\n\n# TAGS: {tags}\n")
        
        return {'status': 'submitted', 'path': filepath, 'hash': content_hash}
    
    def run_cli(self, script_name, *args):
        """Execute an AIL bin/ script via the wrapper.
        
        Args:
            script_name: e.g., 'CveModule', 'Keys', 'Bitcoin'
            *args: passed to the script
        """
        script_path = os.path.join(self.ail_home, 'bin', f'{script_name}.py')
        if not os.path.exists(script_path):
            return {'error': f'Script not found: {script_path}'}
        
        cmd = [sys.executable, script_path] + list(args)
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=self.ail_home)
            return {
                'script': script_name,
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
        except subprocess.TimeoutExpired:
            return {'error': f'Timeout running {script_name}'}
    
    # ---- Convenience wrappers for common intel tasks ----
    
    def track_crypto_wallets(self, wallet_list, label='valkyrie_tracker'):
        """Submit a tracker for crypto wallets.
        
        Writes a YARA / regex tracker config and triggers AIL's Bitcoin/Keys modules.
        """
        trackers_dir = os.path.join(self.ail_home, 'bin', 'trackers')
        os.makedirs(trackers_dir, exist_ok=True)
        
        tracker = {
            'name': label,
            'type': 'regex',
            'patterns': [r'\b' + re.escape(w) + r'\b' for w in wallet_list],
            'action': 'alert'
        }
        
        tracker_path = os.path.join(trackers_dir, f'{label}.json')
        with open(tracker_path, 'w') as f:
            json.dump(tracker, f, indent=2)
        
        return {'status': 'tracker_created', 'path': tracker_path, 'wallets': len(wallet_list)}
    
    def retro_search(self, keyword, days_back=7):
        """Retroactive search across passed days of AIL items."""
        results = []
        r_log = self._connect_redis(REDIS_PORTS['log'])
        if not r_log:
            return {'error': 'Redis not available'}
        
        for day_offset in range(days_back):
            date_str = time.strftime('%Y-%m-%d', time.localtime(time.time() - day_offset * 86400))
            key = f'ail:{date_str}:Item'
            if r_log.exists(key):
                batch = r_log.lrange(key, 0, -1)
                for raw in batch:
                    text = raw if isinstance(raw, str) else raw.decode('utf-8', errors='ignore')
                    if keyword in text:
                        try:
                            obj = json.loads(text)
                            results.append({'date': date_str, 'item': obj})
                        except:
                            results.append({'date': date_str, 'raw': text[:500]})
        
        return {'keyword': keyword, 'matches': len(results), 'results': results}


def cli_main():
    import argparse
    parser = argparse.ArgumentParser(description='AIL Framework tight wrapper for Hermes')
    parser.add_argument('--check', action='store_true', help='Check AIL server health')
    parser.add_argument('--submit-paste', type=str, help='Submit a file path to AIL for processing')
    parser.add_argument('--query-items', type=str, help='Query AIL items by date (YYYY-MM-DD)')
    parser.add_argument('--tracker', type=str, help='Filter by tracker name')
    parser.add_argument('--track-wallets', type=str, help='Comma-separated wallet addresses to track')
    parser.add_argument('--retro', type=str, help='Retro search keyword')
    parser.add_argument('--days', type=int, default=7, help='Days back for retro search')
    parser.add_argument('--ail-home', type=str, default=AIL_HOME, help='AIL install directory')
    parser.add_argument('--run-script', type=str, help='Run an AIL bin/ script (e.g., Keys)')
    parser.add_argument('--script-args', type=str, default='', help='Args for script')
    
    args = parser.parse_args()
    client = AILClient(ail_home=args.ail_home)
    
    if args.check:
        print(json.dumps(client.check_server(), indent=2))
    elif args.track_wallets:
        wallets = args.track_wallets.split(',')
        print(json.dumps(client.track_crypto_wallets(wallets), indent=2))
    elif args.submit_paste:
        with open(args.submit_paste, 'r') as f:
            content = f.read()
        print(json.dumps(client.submit_paste(content), indent=2))
    elif args.query_items or args.tracker:
        print(json.dumps(client.query_items(date=args.query_items, tracker=args.tracker), indent=2))
    elif args.retro:
        print(json.dumps(client.retro_search(args.retro, args.days), indent=2))
    elif args.run_script:
        result = client.run_cli(args.run_script, *args.script_args.split())
        print(json.dumps(result, indent=2))
    else:
        parser.print_help()

if __name__ == '__main__':
    cli_main()
