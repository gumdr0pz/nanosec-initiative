# Telegram SPA Scraping Reference

## Problem
Standard scraping (curl, Firecrawl, `browser_navigate`) against `https://t.me/<channel>` does not return post content.

Why: Telegram serves a JS-driven SPA (Single Page Application). The HTML shell contains only:
- `<meta>` OpenGraph tags (title, description, avatar)
- `<script>` that triggers Telegram app deep links (`tg://resolve?domain=...`)
- No actual `<div>` post content unless rendered by Telegram's own JavaScript

Firecrawl and other headless tools also get blocked by Telegram's script because:
- The page uses deep-link negotiation
- The app (`org.telegram.messenger`) is required for real rendering

## Solution: Use the Public Widget Endpoint

**Endpoint:** `https://t.me/s/<channel>`  
**Behavior:** Returns plain HTML with `<div class="tgme_widget_message_text">` blocks containing post text.

**Limitation:** Only works for channels that have **Public** setting **AND** "Web Preview" enabled. If a channel is Private or disables preview, the endpoint returns empty.

## Verification Script

```bash
python3 ~/.hermes/skills/research/competitive-pricing-research/scripts/telegram_scrape.py <channel_name>
```

The script in `scripts/telegram_scrape.py` handles:
- HTML unescaping
- Tag stripping
- Wallet address regex extraction (ETH, BTC, TRON)

## Related: MTProto API (Not Free, but More Reliable)

For private channels or when `t.me/s/` fails:
- Register bot via @BotFather
- Add bot as channel subscriber
- Poll via `python-telegram-bot` or Telethon
- Requires API token and channel membership

## Source

Captured live on 14 June 2026 during ChainSentry OSINT sourcing for Codeberg `bl0ckList` repo.
- `@investigations` — ✅ web preview enabled, 20 posts scraped
- `@defensor_eng` — ❌ web preview disabled, 0 posts
