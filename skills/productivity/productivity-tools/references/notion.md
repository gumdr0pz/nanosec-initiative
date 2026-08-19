---
name: notion-ak
description: "Full Notion reference: ntn CLI, curl API, Workers, databases, Markdown pages, file uploads."
version: 2.0.0
license: MIT
tags: [Notion, Productivity, Notes, Database, API, CLI, Workers]
---

# Notion (legacy support file)

Full reference for Notion API, `ntn` CLI Workers, Markdown page creation, and database queries.

## Prerequisites

- `NOTION_API_KEY` (integration token, starts with `ntn_` or `secret_`)
- For `ntn` CLI: macOS or Linux; Windows users can use WSL2

## Setup

1. Create integration at https://notion.so/my-integrations
2. Copy API key → store in `~/.hermes/.env`: `NOTION_API_KEY=ntn_...`
3. **Share pages/databases with the integration** in Notion: page menu → `Connect to` → your integration name
4. (Optional) Install `ntn` CLI: `curl -fsSL https://ntn.dev | bash`

Environment overrides for headless `ntn`:
```bash
export NOTION_API_TOKEN=$NOTION_API_KEY
export NOTION_KEYRING=0
```

## API Basics

- Endpoint: `https://api.notion.com/v1`
- Required header on ALL requests: `Notion-Version: 2025-09-03`
- What users call "databases" are called **data sources** in the API
- Two IDs per database: `database_id` (create pages) and `data_source_id` (query)

## Path A — `ntn` CLI (preferred)

### Raw API calls
```bash
ntn api v1/users
ntn api v1/pages parent[page_id]=abc123 properties[title][0][text][content]="Notes"
ntn api v1/pages/abc123 -X PATCH archived:=true     # typed assignment

# Search, read, create, query, upload
ntn api v1/search query="page title"
ntn api v1/pages/{id}/markdown                      # read as Markdown
ntn api v1/blocks/{id}/children                     # read as block JSON
ntn api v1/pages parent[page_id]=xxx properties[title][0][text][content]="T" markdown="# Agenda\n\n- Q3 roadmap"
ntn api v1/pages/{id}/markdown -X PATCH markdown="## Update\n\nShipped."
ntn api v1/data_sources/{id}/query -X POST filter[property]=Status filter[select][equals]=Active
ntn files create < photo.png                        # one-liner upload
```

### Workers (Notion-hosted TypeScript)
Requires `ntn` CLI, Business/Enterprise plan.

```bash
ntn workers new my-worker
cd my-worker
# edit src/index.ts
ntn workers deploy --name my-worker
```

```typescript
import { Worker } from "@notionhq/workers";
const worker = new Worker();
export default worker;

worker.tool("greet", {
  title: "Greet a User",
  inputSchema: { type: "object", properties: { name: { type: "string" } }, required: ["name"] },
  execute: async ({ name }) => `Hello, ${name}!`,
});
```

## Path B — HTTP + curl (cross-platform)

```bash
BASE="https://api.notion.com/v1"
AUTH="Authorization: Bearer $NOTION_API_KEY"
VER="Notion-Version: 2025-09-03"

# Search
curl -s -X POST "$BASE/search" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{"query": "page title"}'

# Read page as Markdown
curl -s "$BASE/pages/{id}/markdown" -H "$AUTH" -H "$VER"

# Read page as blocks
curl -s "$BASE/blocks/{id}/children" -H "$AUTH" -H "$VER"

# Create page from Markdown
curl -s -X POST "$BASE/pages" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{
  "parent": {"page_id": "xxx"},
  "properties": {"title": [{"text": {"content": "Notes from meeting"}}]},
  "markdown": "# Agenda\n\n- Q3 roadmap\n- Hiring"
}'

# Patch page with Markdown
curl -s -X PATCH "$BASE/pages/{id}/markdown" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{"markdown": "## Update\n\nShipped the prototype."}'

# Query database (data source)
curl -s -X POST "$BASE/data_sources/{id}/query" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{
  "filter": {"property": "Status", "select": {"equals": "Active"}},
  "sorts": [{"property": "Date", "direction": "descending"}]
}'

# Create database
curl -s -X POST "$BASE/data_sources" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{
  "parent": {"page_id": "xxx"},
  "title": [{"text": {"content": "My Database"}}],
  "properties": {
    "Name": {"title": {}},
    "Status": {"select": {"options": [{"name": "Todo"}, {"name": "Done"}]}},
    "Date": {"date": {}}
  }
}'

# Update properties
curl -s -X PATCH "$BASE/pages/{id}" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{"properties": {"Status": {"select": {"name": "Done"}}}}'

# Append blocks
curl -s -X PATCH "$BASE/blocks/{id}/children" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{
  "children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "Hello!"}}]}}]
}'

# File upload (3-step)
curl -s -X POST "$BASE/file_uploads" -H "$AUTH" -H "$VER" -H "Content-Type: application/json" -d '{"filename": "photo.png", "content_type": "image/png"}'
curl -s -X PUT "{upload_url}" --data-binary @photo.png
# reference {file_upload_id} in page/block payload
```

## Property Types

- Title: `{"title": [{"text": {"content": "..."}}]}`
- Rich text: `{"rich_text": [{"text": {"content": "..."}}]}`
- Select: `{"select": {"name": "Option"}}`
- Multi-select: `{"multi_select": [{"name": "A"}, {"name": "B"}]}`
- Date: `{"date": {"start": "2026-01-15", "end": "2026-01-16"}}`
- Checkbox: `{"checkbox": true}`
- Number: `{"number": 42}`
- URL: `{"url": "https://..."}`
- Email: `{"email": "user@example.com"}`
- Relation: `{"relation": [{"id": "page_id"}]}`

## Notion-Flavored Markdown

Standard CommonMark plus XML-like tags:
```
<callout icon="🎯" color="blue_bg">
	Ship by Friday.
</callout>

<details color="gray">
<summary>Toggle</summary>
	Children indented one tab
</details>

<columns>
	<column>Left</column>
	<column>Right</column>
</columns>

<mention-user url="..."/>
<span underline="true">text</span>
<span color="blue">text</span>
$math$
```

Colors: `gray brown orange yellow green blue purple pink red` + `*_bg` variants.

## Notes

- Rate: ~3 req/sec average
- Cannot set database view filters via API (UI-only)
- `"is_inline": true` to embed data sources in a page
- Always pass `-s` to curl for quiet output
- Page/database IDs are UUIDs (with or without dashes)
- Workers: Business/Enterprise plan required; free through Aug 2026; metered after
- Notion also ships an MCP server (`Notion MCP`) — can wire via Hermes MCP support
