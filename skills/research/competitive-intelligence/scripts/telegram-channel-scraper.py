#!/usr/bin/env python3
"""Scrape public Telegram channel histories via t.me/s/<channel> GET endpoint.

Public channels with web preview enabled serve post HTML directly at t.me/s/<channel>.
Private channels or channels with web preview disabled return an empty shell.
This script extracts text content and wallet addresses from the raw HTML.
"""

import requests, re, html, json, sys

def scrape_channel(channel_name: str, limit: int = 20):
    url = f"https://t.me/s/{channel_name}"
    resp = requests.get(url, timeout=15, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    if resp.status_code != 200:
        print(f"Error: HTTP {resp.status_code} for {url}")
        return []

    # Extract messages from the public Telegram widget HTML
    msgs = re.findall(
        r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',
        resp.text, re.DOTALL
    )
    results = []
    wallet_pattern = re.compile(r'(0x[a-fA-F0-9]{40}|[13][a-zA-Z0-9]{26,33}|[TN][a-zA-Z0-9]{24,33})')

    for i, raw in enumerate(msgs[:limit]):
        clean = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
        clean = re.sub(r'\s+', ' ', clean).strip()
        wallets = wallet_pattern.findall(clean)
        results.append({
            "index": i,
            "text": clean[:500],
            "wallets": wallets
        })
    return results

if __name__ == "__main__":
    channel = sys.argv[1] if len(sys.argv) > 1 else "investigations"
    print(f"Scraping @{channel} ...")
    posts = scrape_channel(channel, limit=20)
    wallet_count = sum(len(p["wallets"]) for p in posts)
    print(f"Found {len(posts)} posts, {wallet_count} wallet addresses.")
    for p in posts[:10]:
        if p["wallets"]:
            print(f"--- Post {p['index']+1} ---")
            print(p["text"][:300])
            print("Wallets:", p["wallets"])
            print()
