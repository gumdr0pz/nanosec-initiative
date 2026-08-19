# Content-Opacity Test — Grading a Competitor's URL-List Intel Product

## When to use
A competitor or allied unit hands you an "intelligence product" that is really just a **list of URLs**
(social-media posts, articles, share links) — one per page, little or no analytical overlay.
Common shapes: a "posting kritik" dump, a "monitoring shift report" of raw links, a "watchlist" PDF.

The question that decides the competitive counter: **can a client understand what was said
without manually clicking open every link?** If not, the product is a *raw link inventory*,
not intelligence — it transfers the burden of analysis to the client. That opacity is itself
the finding, and often the strongest sales argument for your own product.

## The test
Direct HTTP fetch of a representative sample (one URL per platform) with a desktop User-Agent,
then inspect the static response body for post content.

```bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
for url in "<threads-url>" "<facebook-url>" "<instagram-url>" "<tiktok-url>"; do
  echo "=== $url ==="
  body=$(curl -sL -A "$UA" --max-time 12 "$url" 2>/dev/null)
  echo "$body" | grep -ioE '<title>[^<]*</title>' | head -1
  echo "$body" | grep -ioE '<meta[^>]*(og:title|og:description|description)[^>]*>' | head -4
  echo "(bytes: ${#body})"
done
```

## Platform-specific signatures (observed 2026-08-18)

| Platform URL shape | Static-fetch result | Content recoverable? |
|---|---|---|
| `facebook.com/share/<id>/` | HTTP `Error` page (~1.5 KB, blocked) | **None** |
| `threads.com/@<handle>/post/<id>` | JS shell, `<title>Threads</title>`, no post text | **None** |
| `instagram.com/p/<id>/` | ~600 KB JS bundle, no inline content | **None** |
| `instagram.com/reel/<id>/` | same JS bundle pattern | **None** |
| `vt.tiktok.com/<id>/` | ~420 KB JS shell, no extractable text | **None** |

These platforms render content client-side via JS and/or block non-logged-in static fetches.
A URL alone carries **zero self-describing content**.

## Interpretation
- **0% self-describing** → the product is a raw link inventory. A client must manually open
  every link (several behind login walls) to learn what was said. Grade the product as
  *counted, not analyzed*: no narrative classification, no authenticity/bot share, no
  crossover/legitimacy chain, no actor profiling, no grading, no recommended action.
- **Partial** → note which platforms carry static content (e.g. a blog URL with OG tags) vs
  which are opaque. The opaque share is the gap.
- **Mostly self-describing** → the competitor product has real analytical value; do not
  overclaim the gap.

## Grading the test itself
The opacity test is **direct observation** of the competitor artifact — Admiralty **B2**
(reliable source, directly observed, single-source on the fetch mechanics). The conclusion
("raw link inventory") follows from the fetch result plus inspection of the document structure.

## How it becomes the counter
Once opacity is demonstrated, the competitive move is to **exhibit the competitor's document,
not attack it**: "47 URLs, 48 pages, zero 'so what'." Then map each missing analytical layer to
a module in your own product (narrative classification, crossover scoring, authenticity,
actor profiling, grading). The competitor's ceiling becomes your sales asset. Do not fabricate
content the URLs *might* contain — the point is precisely that you cannot know without
clicking, and neither can their client.

## Pitfalls
- **Default `curl` UA is blocked** by most social platforms — always send a desktop browser UA.
- **`--max-time` low** → bump to 12–15s; JS bundles are large and slow on first fetch.
- **Don't generalize from one URL** → sample at least one per platform present in the dump.
- **Don't claim the posts say nothing** → claim the *URLs don't say anything without click-through*.
  The posts may contain real criticism; the failing is the deliverable, not the content.
