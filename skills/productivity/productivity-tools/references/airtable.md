---
name: airtable-ak
description: "Full Airtable reference: REST API via curl. Records CRUD, filters, upserts, pagination."
version: 1.1.0
license: MIT
tags: [Airtable, Productivity, Database, API]
---

# Airtable (legacy support file)

Airtable's REST API via `curl`. No SDK. No OAuth. Just a personal access token.

## Prerequisites

1. Create a **Personal Access Token (PAT)** at https://airtable.com/create/tokens (starts with `pat...`).
2. Grant minimum scopes: `data.records:read`, `data.records:write`, `schema.bases:read`.
3. **Add each base to the token's Access list.** PATs are scoped per-base.
4. Store: `AIRTABLE_API_KEY=pat_...` in `~/.hermes/.env`.

> Legacy `key...` API keys deprecated Feb 2024.

## API Basics

- Endpoint: `https://api.airtable.com/v0`
- Auth: `Authorization: Bearer $AIRTABLE_API_KEY`
- Body: `Content-Type: application/json`
- Object IDs: bases `app...`, tables `tbl...`, records `rec...`, fields `fld...`
- Rate: 5 req/sec per base

## Field Types

| Type | Write shape |
|------|-------------|
| Single line text | `"Name": "hello"` |
| Long text | `"Notes": "multi\nline"` |
| Number | `"Score": 42` |
| Checkbox | `"Done": true` |
| Single select | `"Status": "Todo"` |
| Multi-select | `"Tags": ["urgent", "bug"]` |
| Date | `"Due": "2026-04-01"` |
| DateTime (UTC) | `"At": "2026-04-01T14:30:00.000Z"` |
| URL/Email/Phone | `"Link": "https://…"` |
| Attachment | `"Files": [{"url": "https://…"}]` |
| Linked record | `"Owner": ["rec..."]` |
| User | `"AssignedTo": {"id": "usr..."}` |

Pass `"typecast": true` at the top level to auto-coerce.

## Commands

### List bases
```bash
curl -s "https://api.airtable.com/v0/meta/bases" -H "Authorization: Bearer $AIRTABLE_API_KEY" | python3 -m json.tool
```

### List tables + schema
```bash
curl -s "https://api.airtable.com/v0/meta/bases/$BASE_ID/tables" -H "Authorization: Bearer $AIRTABLE_API_KEY" | python3 -m json.tool
```

### List records
```bash
curl -s "https://api.airtable.com/v0/$BASE_ID/$TABLE?maxRecords=10" -H "Authorization: Bearer $AIRTABLE_API_KEY" | python3 -m json.tool
```

### Filter (URL-encoded formula)
```bash
FORMULA="{Status}='Todo'"
ENC=$(python3 -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1],safe=""))' "$FORMULA")
curl -s "https://api.airtable.com/v0/$BASE_ID/$TABLE?filterByFormula=$ENC&maxRecords=20" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" | python3 -m json.tool
```

Useful formulas:
- Exact: `{Email}='user@example.com'`
- Contains: `FIND('bug', LOWER({Title}))`
- Multiple: `AND({Status}='Todo', {Priority}='High')`
- Date: `IS_AFTER({Due}, TODAY())`

### Sort + select fields
Append to URL: `sort%5B0%5D%5Bfield%5D=Priority&sort%5B0%5D%5Bdirection%5D=asc&fields%5B%5D=Name&fields%5B%5D=Status`

### Create record
```bash
curl -s -X POST "https://api.airtable.com/v0/$BASE_ID/$TABLE" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" -H "Content-Type: application/json" \
  -d '{"fields":{"Name":"New task","Status":"Todo","Priority":"High"}}'
```

### Create up to 10 records (batch)
```bash
curl -s -X POST "https://api.airtable.com/v0/$BASE_ID/$TABLE" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" -H "Content-Type: application/json" \
  -d '{"typecast":true,"records":[{"fields":{"Name":"A","Status":"Todo"}},{"fields":{"Name":"B","Status":"In progress"}}]}'
```

### Update (PATCH, merges fields)
```bash
curl -s -X PATCH "https://api.airtable.com/v0/$BASE_ID/$TABLE/$RECORD_ID" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" -H "Content-Type: application/json" \
  -d '{"fields":{"Status":"Done"}}'
```

### Upsert by merge field
```bash
curl -s -X PATCH "https://api.airtable.com/v0/$BASE_ID/$TABLE" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" -H "Content-Type: application/json" \
  -d '{"performUpsert":{"fieldsToMergeOn":["Email"]},"records":[{"fields":{"Email":"user@e.com","Status":"Active"}}]}'
```

### Delete
```bash
curl -s -X DELETE "https://api.airtable.com/v0/$BASE_ID/$TABLE/$RECORD_ID" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY"
```

### Delete up to 10 records
```bash
curl -s -X DELETE "https://api.airtable.com/v0/$BASE_ID/$TABLE?records%5B%5D=rec1&records%5B%5D=rec2" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY"
```

## Pagination

List endpoints return max 100 records per page. If `"offset": "..."` exists, pass it back. Loop until absent.

```bash
OFFSET=""
while :; do
  URL="https://api.airtable.com/v0/$BASE_ID/$TABLE?pageSize=100"
  [ -n "$OFFSET" ] && URL="$URL&offset=$OFFSET"
  RESP=$(curl -s "$URL" -H "Authorization: Bearer $AIRTABLE_API_KEY")
  OFFSET=$(echo "$RESP" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("offset",""))')
  [ -z "$OFFSET" ] && break
done
```

## Pitfalls

- `filterByFormula` MUST be URL-encoded — use Python stdlib, never hand-escape
- Max 100 records/page; no way to bump cap
- Empty fields omitted from responses
- `PATCH` merges; `PUT` replaces (and clears missing fields)
- Single-select options must exist unless `typecast: true`
- `403` on one base but not another → token Access list missing that base
- Rate limit is per-base, not per-token
- Destructive ops (delete) can't be undone via API
