---
name: media-content
description: "Create, edit, search, download, and extract media — GIFs (Tenor, GIF search), YouTube transcripts, analysis, and summary."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [media, GIF, YouTube, search, Tenor, transcripts, content, download]
    related_skills: [comfyui, image_gen, video]
---

# Media Content

Multi-source media discovery, download, search, and extraction. One skill for all common media tasks involving GIFs and YouTube content.

## When to use this skill

- User asks to search or download a GIF from Tenor
- User shares a YouTube URL — extract transcript, summarize, or convert to chapters/blogs/threads
- Fetch transcripts from any YouTube video into structured formats

## GIF Search (Tenor API)

Search and download GIFs directly via the Tenor API using curl. No extra tools needed.

### Setup

Set your Tenor API key in your environment (add to `${HERMES_HOME:-~/.hermes}/.env`):

```bash
TENOR_API_KEY=your_key_here
```

Get a free API key at https://developers.google.com/tenor/guides/quickstart — the Google Cloud Console Tenor API key is free and has generous rate limits.

### Prerequisites

- `curl` and `jq` (both standard on macOS/Linux)
- `TENOR_API_KEY` environment variable

### Search for GIFs

```bash
# Search and get GIF URLs
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=5&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.gif.url'

# Get smaller/preview versions
curl -s "https://tenor.googleapis.com/v2/search?q=nice+work&limit=3&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.tinygif.url'
```

### Download a GIF

```bash
# Search and download the top result
URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=celebration&limit=1&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')
curl -sL "$URL" -o celebration.gif
```

### Get Full Metadata

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=cat&limit=3&key=${TENOR_API_KEY}" | jq '.results[] | {title: .title, url: .media_formats.gif.url, preview: .media_formats.tinygif.url, dimensions: .media_formats.gif.dims}'
```

### API Parameters

| Parameter | Description |
|-----------|-------------|
| `q` | Search query (URL-encode spaces as `+`) |
| `limit` | Max results (1-50, default 20) |
| `key` | API key (from `$TENOR_API_KEY` env var) |
| `media_filter` | Filter formats: `gif`, `tinygif`, `mp4`, `tinymp4`, `webm` |
| `contentfilter` | Safety: `off`, `low`, `medium`, `high` |
| `locale` | Language: `en_US`, `es`, `fr`, etc. |

### Available Media Formats

Each result has multiple formats under `.media_formats`:

| Format | Use case |
|--------|----------|
| `gif` | Full quality GIF |
| `tinygif` | Small preview GIF |
| `mp4` | Video version (smaller file size) |
| `tinymp4` | Small preview video |
| `webm` | WebM video |
| `nanogif` | Tiny thumbnail |

### Notes

- URL-encode the query: spaces as `+`, special chars as `%XX`
- For sending in chat, `tinygif` URLs are lighter weight
- GIF URLs can be used directly in markdown: `![alt](url)`

---

## YouTube Transcript & Content

Extract YouTube transcripts and convert them into useful formats. Useful for summarizing videos, writing threads, or capturing meeting content.

### Setup

```bash
uv pip install youtube-transcript-api
```

### Fetch transcript

`scripts/fetch_transcript.py` accepts standard YouTube URLs, short links, embeds, live links, or raw video IDs.

```bash
# JSON output with metadata
uv run python3 scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
uv run python3 scripts/fetch_transcript.py "URL" --text-only

# With timestamps
uv run python3 scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
uv run python3 scripts/fetch_transcript.py "URL" --language tr,en
```

### Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

### Workflow

1. **Fetch** the transcript using `--text-only --timestamps`
2. **Validate**: confirm non-empty output in the expected language
3. **Chunk if needed**: if >50K chars, split into overlapping chunks and summarize each before merging
4. **Transform** into the requested output format. Default to summary if none specified.
5. **Verify**: re-read output for coherence, correct timestamps, and completeness

### Error Handling

- **Transcript disabled**: tell the user and suggest checking if subtitles are available
- **Private/unavailable video**: relay error, ask user to verify URL
- **No matching language**: retry without `--language`, note the discovered language
- **Dependency missing**: run `uv pip install youtube-transcript-api` and retry

## Pitfalls

1. **Tenor API key** — without `TENOR_API_KEY` in `.env`, GIF search will fail with a 401
2. **YouTube rate limits** — do not mass-scrape. Respect `youtube-transcript-api` and YouTube TOS
3. **Language fallback** — always retry without `--language` when the first attempt returns empty
4. **Large transcripts** — chunk into ~40K char slices with 2K overlap before summarizing
