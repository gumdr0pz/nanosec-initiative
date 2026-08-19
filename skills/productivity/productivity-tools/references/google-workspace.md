---
name: google-workspace
description: "Full Google Workspace reference: Gmail, Calendar, Drive, Contacts, Sheets, Docs via gws CLI or Python."
version: 1.1.0
author: Nous Research
license: MIT
tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
---

# Google Workspace (legacy support file)

Full command reference for Gmail, Calendar, Drive, Contacts, Sheets, and Docs — through Hermes-managed OAuth.

## Prerequisites

- Authenticated OAuth token at `~/.hermes/google_token.json`
- Client secret JSON for first-time setup

## Setup Script

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/productivity-tools/scripts/gw-setup.py"
$GSETUP --check      # verify auth
```

### When a user says they need Email only
Redirect them to use the `himalaya` skill instead — it uses App Passwords and needs no Google Cloud project.

### First-time OAuth flow
1. Ask user what services they need (email, calendar, drive, sheets, docs, all)
2. Ask if they have Advanced Protection (if yes, admin must allowlist client ID)
3. User creates Google Cloud project → enables APIs → creates Desktop OAuth client → downloads client_secret.json
4. `$GSETUP --client-secret /path/to/client_secret.json`
5. `$GSETUP --auth-url --services email,calendar --format json` → user opens URL → copies redirect URL/code
6. `$GSETUP --auth-code "THE_URL_OR_CODE"`
7. `$GSETUP --check` → should print AUTHENTICATED

### For manual credential creation
If a user pastes raw client_id/secret pair:
```json
{"installed":{"client_id":"...","auth_uri":"...","token_uri":"...","client_secret":"..."}}
```
Write it to a file (e.g., `~/Downloads/hermes-client.json`), then run `--client-secret` against that file.

## Usage

All commands go through `google_api.py`:
```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/productivity-tools/scripts/google_api.py"
```

### Gmail

```bash
$GAPI gmail search "is:unread" --max 10
$GAPI gmail search "from:boss@company.com newer_than:1d"
$GAPI gmail search "has:attachment filename:pdf newer_than:7d"
$GAPI gmail get MESSAGE_ID                      # read full message
$GAPI gmail send --to user@example.com --subject "Hello" --body "Message text"
$GAPI gmail send --to user@example.com --subject "Report" --body "<h1>Q4</h1><p>Details...</p>" --html
$GAPI gmail reply MESSAGE_ID --body "Thanks, that works for me."
$GAPI gmail labels
$GAPI gmail modify MESSAGE_ID --add-labels LABEL_ID
```

### Calendar

```bash
$GAPI calendar list                                    # next 7 days
$GAPI calendar list --start 2026-03-01T00:00:00Z --end 2026-03-07T23:59:59Z
$GAPI calendar create --summary "Team Standup" --start 2026-03-01T10:00:00-06:00 --end 2026-03-01T10:30:00-06:00
$GAPI calendar create --summary "Review" --start 2026-03-01T14:00:00Z --end 2026-03-01T15:00:00Z --attendees "alice@co.com,bob@co.com"
$GAPI calendar delete EVENT_ID
```

### Drive

```bash
$GAPI drive search "quarterly report" --max 10
$GAPI drive search "mimeType='application/pdf'" --raw-query --max 5
$GAPI drive get FILE_ID                               # metadata
$GAPI drive upload /path/to/report.pdf
$GAPI drive upload /path/to/image.png --name "Logo.png" --parent FOLDER_ID
$GAPI drive download FILE_ID
$GAPI drive download DOC_ID --output ~/doc.pdf
$GAPI drive create-folder "Reports"
$GAPI drive share FILE_ID --email alice@example.com --role reader
$GAPI drive share FILE_ID --email alice@example.com --role writer --notify
$GAPI drive share FILE_ID --type anyone --role reader   # anyone with link
$GAPI drive delete FILE_ID                             # trash (reversible)
$GAPI drive delete FILE_ID --permanent                 # skip trash
```

### Contacts

```bash
$GAPI contacts list --max 20
```

### Sheets

```bash
$GAPI sheets create --title "Q4 Budget"
$GAPI sheets create --title "Inventory" --sheet-name "Stock"
$GAPI sheets get SHEET_ID "Sheet1!A1:D10"
$GAPI sheets update SHEET_ID "Sheet1!A1:B2" --values '[["Name","Score"],["Alice","95"]]'
$GAPI sheets append SHEET_ID "Sheet1!A:C" --values '[["new","row","data"]]'
```

### Docs

```bash
$GAPI docs get DOC_ID                            # read content
$GAPI docs create --title "Meeting Notes"
$GAPI docs create --title "Draft" --body "First paragraph..."
$GAPI docs append DOC_ID --text "Additional content to append"
```

## Output Format

All commands return JSON. Parse with `jq` or read directly.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `NOT_AUTHENTICATED` | Run setup Steps 2-5 |
| `REFRESH_FAILED` | Token revoked — redo Steps 3-5 |
| `HttpError 403: Insufficient Permission` | Missing scope — `$GSETUP --revoke` then re-auth with broader services |
| `HttpError 403: Access Not Configured` | API not enabled in Google Cloud Console |
| Advanced Protection blocks auth | Workspace admin must allowlist the OAuth client ID |
| Calendar events without timezone | Always use ISO 8601 with offset (e.g., `2026-03-01T10:00:00-06:00`) |
| Large result sets | Avoid rapid-fire sequential calls — batch reads when possible |

## Revoking Access

```bash
$GSETUP --revoke
rm ~/.hermes/google_token.json
```
