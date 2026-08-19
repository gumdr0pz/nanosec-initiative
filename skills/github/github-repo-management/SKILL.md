---
name: github-repo-management
description: "GitHub Operations: auth, clone, create, fork, repo settings, releases, secrets, PRs, code review, CI, issues, and workflows."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GitHub, Repositories, Git, Releases, Secrets, Configuration, CI/CD, Authentication, Pull-Requests, Code-Review, Issues]
    related_skills: [dev-process, plan]
---

# GitHub Repository Management

Create, clone, fork, configure, and manage GitHub repositories. Each section shows `gh` first, then the `git` + `curl` fallback.

## Prerequisites

- Authenticated with GitHub (see the **Authentication** section below)

### Setup

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  if [ -z "$GITHUB_TOKEN" ]; then
    if _hermes_env="${HERMES_HOME:-$HOME/.hermes}/.env"; [ -f "$_hermes_env" ] && grep -q "^GITHUB_TOKEN=" "$_hermes_env"; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" "$_hermes_env" | head -1 | cut -d= -f2 | tr -d '\n\r')
    elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
      GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
    fi
  fi
fi

# Get your GitHub username (needed for several operations)
if [ "$AUTH" = "gh" ]; then
  GH_USER=$(gh api user --jq '.login')
else
  GH_USER=$(curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user | python3 -c "import sys,json; print(json.load(sys.stdin)['login'])")
fi
```

If you're inside a repo already:

```bash
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

---

## 1. Cloning Repositories

Cloning is pure `git` — works identically either way:

```bash
# Clone via HTTPS (works with credential helper or token-embedded URL)
git clone https://github.com/owner/repo-name.git

# Clone into a specific directory
git clone https://github.com/owner/repo-name.git ./my-local-dir

# Shallow clone (faster for large repos)
git clone --depth 1 https://github.com/owner/repo-name.git

# Clone a specific branch
git clone --branch develop https://github.com/owner/repo-name.git

# Clone via SSH (if SSH is configured)
git clone git@github.com:owner/repo-name.git
```

**With gh (shorthand):**

```bash
gh repo clone owner/repo-name
gh repo clone owner/repo-name -- --depth 1
```

## 2. Creating Repositories

**With gh:**

```bash
# Create a public repo and clone it
gh repo create my-new-project --public --clone

# Private, with description and license
gh repo create my-new-project --private --description "A useful tool" --license MIT --clone

# Under an organization
gh repo create my-org/my-new-project --public --clone

# From existing local directory
cd /path/to/existing/project
gh repo create my-project --source . --public --push
```

**With git + curl:**

```bash
# Create the remote repo via API
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/user/repos \
  -d '{
    "name": "my-new-project",
    "description": "A useful tool",
    "private": false,
    "auto_init": true,
    "license_template": "mit"
  }'

# Clone it
git clone https://github.com/$GH_USER/my-new-project.git
cd my-new-project

# -- OR -- push an existing local directory to the new repo
cd /path/to/existing/project
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/$GH_USER/my-new-project.git
git push -u origin main
```

To create under an organization:

```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/orgs/my-org/repos \
  -d '{"name": "my-new-project", "private": false}'
```

### From a Template

**With gh:**

```bash
gh repo create my-new-app --template owner/template-repo --public --clone
```

**With curl:**

```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/owner/template-repo/generate \
  -d '{"owner": "'"$GH_USER"'", "name": "my-new-app", "private": false}'
```

## 3. Forking Repositories

**With gh:**

```bash
gh repo fork owner/repo-name --clone
```

**With git + curl:**

```bash
# Create the fork via API
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/owner/repo-name/forks

# Wait a moment for GitHub to create it, then clone
sleep 3
git clone https://github.com/$GH_USER/repo-name.git
cd repo-name

# Add the original repo as "upstream" remote
git remote add upstream https://github.com/owner/repo-name.git
```

### Keeping a Fork in Sync

```bash
# Pure git — works everywhere
git fetch upstream
git checkout main
git merge upstream/main
git push origin main
```

**With gh (shortcut):**

```bash
gh repo sync $GH_USER/repo-name
```

## 4. Repository Information

**With gh:**

```bash
gh repo view owner/repo-name
gh repo list --limit 20
gh search repos "machine learning" --language python --sort stars
```

**With curl:**

```bash
# View repo details
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO \
  | python3 -c "
import sys, json
r = json.load(sys.stdin)
print(f\"Name: {r['full_name']}\")
print(f\"Description: {r['description']}\")
print(f\"Stars: {r['stargazers_count']}  Forks: {r['forks_count']}\")
print(f\"Default branch: {r['default_branch']}\")
print(f\"Language: {r['language']}\")"

# List your repos
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/user/repos?per_page=20&sort=updated" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin):
    vis = 'private' if r['private'] else 'public'
    print(f\"  {r['full_name']:40}  {vis:8}  {r.get('language', ''):10}  ★{r['stargazers_count']}\")"

# Search repos
curl -s \
  "https://api.github.com/search/repositories?q=machine+learning+language:python&sort=stars&per_page=10" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin)['items']:
    print(f\"  {r['full_name']:40}  ★{r['stargazers_count']:6}  {r['description'][:60] if r['description'] else ''}\")"
```

## 5. Repository Settings

**With gh:**

```bash
gh repo edit --description "Updated description" --visibility public
gh repo edit --enable-wiki=false --enable-issues=true
gh repo edit --default-branch main
gh repo edit --add-topic "machine-learning,python"
gh repo edit --enable-auto-merge
```

**With curl:**

```bash
curl -s -X PATCH \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO \
  -d '{
    "description": "Updated description",
    "has_wiki": false,
    "has_issues": true,
    "allow_auto_merge": true
  }'

# Update topics
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.mercy-preview+json" \
  https://api.github.com/repos/$OWNER/$REPO/topics \
  -d '{"names": ["machine-learning", "python", "automation"]}'
```

## 6. Branch Protection

```bash
# View current protection
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection

# Set up branch protection
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection \
  -d '{
    "required_status_checks": {
      "strict": true,
      "contexts": ["ci/test", "ci/lint"]
    },
    "enforce_admins": false,
    "required_pull_request_reviews": {
      "required_approving_review_count": 1
    },
    "restrictions": null
  }'
```

## 7. Secrets Management (GitHub Actions)

**With gh:**

```bash
gh secret set API_KEY --body "your-secret-value"
gh secret set SSH_KEY < ~/.ssh/id_rsa
gh secret list
gh secret delete API_KEY
```

**With curl:**

Secrets require encryption with the repo's public key — more involved via API:

```bash
# Get the repo's public key for encrypting secrets
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets/public-key

# Encrypt and set (requires Python with PyNaCl)
python3 -c "
from base64 import b64encode
from nacl import encoding, public
import json, sys

# Get the public key
key_id = '<key_id_from_above>'
public_key = '<base64_key_from_above>'

# Encrypt
sealed = public.SealedBox(
    public.PublicKey(public_key.encode('utf-8'), encoding.Base64Encoder)
).encrypt('your-secret-value'.encode('utf-8'))
print(json.dumps({
    'encrypted_value': b64encode(sealed).decode('utf-8'),
    'key_id': key_id
}))"

# Then PUT the encrypted secret
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets/API_KEY \
  -d '<output from python script above>'

# List secrets (names only, values hidden)
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/secrets \
  | python3 -c "
import sys, json
for s in json.load(sys.stdin)['secrets']:
    print(f\"  {s['name']:30}  updated: {s['updated_at']}\")"
```

Note: For secrets, `gh secret set` is dramatically simpler. If setting secrets is needed and `gh` isn't available, recommend installing it for just that operation.

## 8. Releases

**With gh:**

```bash
gh release create v1.0.0 --title "v1.0.0" --generate-notes
gh release create v2.0.0-rc1 --draft --prerelease --generate-notes
gh release create v1.0.0 ./dist/binary --title "v1.0.0" --notes "Release notes"
gh release list
gh release download v1.0.0 --dir ./downloads
```

**With curl:**

```bash
# Create a release
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/releases \
  -d '{
    "tag_name": "v1.0.0",
    "name": "v1.0.0",
    "body": "## Changelog\n- Feature A\n- Bug fix B",
    "draft": false,
    "prerelease": false,
    "generate_release_notes": true
  }'

# List releases
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/releases \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin):
    tag = r.get('tag_name', 'no tag')
    print(f\"  {tag:15}  {r['name']:30}  {'draft' if r['draft'] else 'published'}\")"

# Upload a release asset (binary file)
RELEASE_ID=<id_from_create_response>
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Content-Type: application/octet-stream" \
  "https://uploads.github.com/repos/$OWNER/$REPO/releases/$RELEASE_ID/assets?name=binary-amd64" \
  --data-binary @./dist/binary-amd64
```

## 9. GitHub Actions Workflows

**With gh:**

```bash
gh workflow list
gh run list --limit 10
gh run view <RUN_ID>
gh run view <RUN_ID> --log-failed
gh run rerun <RUN_ID>
gh run rerun <RUN_ID> --failed
gh workflow run ci.yml --ref main
gh workflow run deploy.yml -f environment=staging
```

**With curl:**

```bash
# List workflows
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/workflows \
  | python3 -c "
import sys, json
for w in json.load(sys.stdin)['workflows']:
    print(f\"  {w['id']:10}  {w['name']:30}  {w['state']}\")"

# List recent runs
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$OWNER/$REPO/actions/runs?per_page=10" \
  | python3 -c "
import sys, json
for r in json.load(sys.stdin)['workflow_runs']:
    print(f\"  Run {r['id']}  {r['name']:30}  {r['conclusion'] or r['status']}\")"

# Download failed run logs
RUN_ID=<run_id>
curl -s -L \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/logs \
  -o /tmp/ci-logs.zip
cd /tmp && unzip -o ci-logs.zip -d ci-logs

# Re-run a failed workflow
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/rerun

# Re-run only failed jobs
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/rerun-failed-jobs

# Trigger a workflow manually (workflow_dispatch)
WORKFLOW_ID=<workflow_id_or_filename>
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/workflows/$WORKFLOW_ID/dispatches \
  -d '{"ref": "main", "inputs": {"environment": "staging"}}'
```

## 10. Gists

**With gh:**

```bash
gh gist create script.py --public --desc "Useful script"
gh gist list
```

**With curl:**

```bash
# Create a gist
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/gists \
  -d '{
    "description": "Useful script",
    "public": true,
    "files": {
      "script.py": {"content": "print(\"hello\")"}
    }
  }'

# List your gists
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/gists \
  | python3 -c "
import sys, json
for g in json.load(sys.stdin):
    files = ', '.join(g['files'].keys())
    print(f\"  {g['id']}  {g['description'] or '(no desc)':40}  {files}\")"
```

## Quick Reference Table

| Action | gh | git + curl |
|--------|-----|-----------|
| Clone | `gh repo clone o/r` | `git clone https://github.com/o/r.git` |
| Create repo | `gh repo create name --public` | `curl POST /user/repos` |
| Fork | `gh repo fork o/r --clone` | `curl POST /repos/o/r/forks` + `git clone` |
| Repo info | `gh repo view o/r` | `curl GET /repos/o/r` |
| Edit settings | `gh repo edit --...` | `curl PATCH /repos/o/r` |
| Create release | `gh release create v1.0` | `curl POST /repos/o/r/releases` |
| List workflows | `gh workflow list` | `curl GET /repos/o/r/actions/workflows` |
| Rerun CI | `gh run rerun ID` | `curl POST /repos/o/r/actions/runs/ID/rerun` |
| Set secret | `gh secret set KEY` | `curl PUT /repos/o/r/actions/secrets/KEY` (+ encryption) |

## Multi-Platform Push Workflow

When pushing a local research dossier or project to multiple git hosts:

### 1. Check SSH auth first
```bash
ssh -T git@github.com        # Should print GitHub username
ssh -T git@codeberg.org      # Should print Codeberg username; no shell access
```

### 2. Codeberg — Push-to-Create Disabled
**Constraint**: `git push -u origin main` to a **nonexistent** Codeberg repo fails with:
```
Forgejo: Push to create is not enabled for users.
fatal: Could not read from remote repository.
```

**Fix**: Create the repo via browser UI (or Forgejo API token) **before** push.
```bash
# After repo exists on Codeberg:
git remote add origin git@codeberg.org:USER/REPO.git
git push -u origin main
```

### 3. GitHub — `gh repo create` resolves most friction
```bash
gh repo create REPO --public --description "..." --license MIT
```
- Auto-creates README + LICENSE on remote if `--gitignore` / `--license` passed.
- This causes **"fetch first"** conflict if your local repo already has its own initial commit.

**Fix**: Fetch remote, rebase local history, then force-with-lease:
```bash
git fetch origin main
git rebase origin/main   # OR: git merge --allow-unrelated-histories
# Re-push:
git push -u origin main --force-with-lease
```
**Caution**: `--force-with-lease` may be gated by the terminal safety tool. If blocked, use `--force` **only** when you have verified the remote history is empty/auto-generated. Never force on shared branches.

### 4. Preferred Pattern: Create remote before local commit
Avoids all force gymnastics:
```bash
# Step 1: Create remote (GitHub, Codeberg, or both)
gh repo create REPO --public       # GitHub
curl -X POST https://codeberg.org/api/v1/user/repos -H "..." # Codeberg API

# Step 2: Clone remote to local (gets empty repo with standard files)
git clone git@github.com:USER/REPO.git ~/REPO

# Step 3: Write files, then commit and push
git add -A && git commit -m "Initial commit"
git push -u origin main
```

---

# Pull Request Workflow

Branch, commit, open PR, monitor CI, merge. Condensed from the `github-pr-workflow` subsection.

## Branch and Commit

```bash
git fetch origin && git checkout main && git pull origin main
git checkout -b feat/description
# ... make changes ...
git add . && git commit -m "feat(scope): concise description

- bullet of what changed
- bullet of why" && git push -u origin HEAD
```

Conventional commit types: `feat`, `fix`, `refactor`, `docs`, `test`, `ci`, `chore`, `perf`.

## Open a PR

With `gh`:
```bash
gh pr create --title "feat: description" --body "## Summary
- bullet\n\nCloses #42"
```

With `curl` (requires token from [Authentication]):
```bash
BRANCH=$(git branch --show-current)
curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls \
  -d "{\"title\":\"feat: description\",\"head\":\"$BRANCH\",\"base\":\"main\",\"body\":\"Closes #42\"}"
```

## Monitor CI

With `gh`:
```bash
gh pr checks           # one-shot
gh pr checks --watch   # poll until done
```

With `curl`:
```bash
SHA=$(git rev-parse HEAD)
for i in $(seq 1 20); do
  STATUS=$(curl -s -H "Authorization: token $GITHUB_TOKEN" \
    https://api.github.com/repos/$OWNER/$REPO/commits/$SHA/status \
    | python3 -c "import sys,json; print(json.load(sys.stdin)['state'])")
  echo "Check $i: $STATUS"
  [[ "$STATUS" =~ ^(success|failure|error)$ ]] && break || sleep 30
done
```

## Merge

With `gh`:
```bash
gh pr merge --squash --delete-branch
```

With `curl`:
```bash
PR_NUMBER=<number>
curl -s -X PUT -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER/merge \
  -d '{"merge_method":"squash"}'
```

---

# Code Review

Pre-push or PR review workflows with severity ratings.

## Pre-Push Review (Local)

1. `git diff main...HEAD --stat` — scope
2. `git diff main...HEAD` — full diff
3. Read changed files with `read_file` for context
4. Check for debug prints, merge conflicts, secrets:
```bash
git diff main...HEAD | grep -n "print(\|console\.log\|TODO\|FIXME\|debugger\|<<<<<<\|=======\|>>>>>>"
git diff main...HEAD | grep -in "password\|secret\|api_key\|private_key"
```

## Review Output Format

```
## Code Review Summary

### 🔴 Critical
- **file.py:line** — Issue. Suggestion: fix.

### ⚠️ Warnings
- **file.py:line** — Issue.

### 💡 Suggestions
- **file.py:line** — Improvement idea.

### ✅ Looks Good
- positive call-out
```

## PR Review (End-to-End)

1. Check out PR locally: `git fetch origin pull/123/head:pr-123 && git checkout pr-123`
2. Read diff and files with `read_file` for full context
3. Run automated checks (tests, linters) locally
4. Apply checklist: Correctness, Security, Code Quality, Testing, Performance, Documentation
5. Post formal review with inline comments via `gh pr review 123 --request-changes` or `curl` to `/pulls/N/reviews`

---

# Issues Management

## List and View

With `gh`:
```bash
gh issue list
gh issue list --label bug --state open
gh issue view 42
```

With `curl`:
```bash
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$OWNER/$REPO/issues?state=open&per_page=20" | python3 -c "
import sys,json
for i in json.load(sys.stdin):
    if 'pull_request' not in i:
        print(f\"#{i['number']}\t{i['title']}\")"
```

## Create

With `gh`:
```bash
gh issue create --title "title" --body "body" --label bug
```

With `curl`:
```bash
curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/issues \
  -d '{"title":"title","body":"body","labels":["bug"]}'
```

## Manage (Labels, Assign, Close)

With `gh`:
```bash
gh issue edit 42 --add-label "priority:high"
gh issue edit 42 --add-assignee username
gh issue close 42 --reason "not planned"
gh issue reopen 42
```

---

# Authentication

Required before using any `gh` or `curl` call above.

## Automated Detection

```bash
# Try gh first, then fallback to git credential store
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  if [ -z "$GITHUB_TOKEN" ]; then
    _env="${HERMES_HOME:-$HOME/.hermes}/.env"
    [ -f "$_env" ] && grep -q "^GITHUB_TOKEN=" "$_env" && \
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" "$_env" | head -1 | cut -d= -f2 | tr -d '\n\r')
  fi
  [ -z "$GITHUB_TOKEN" ] && [ -f "$HOME/.git-credentials" ] && \
    GITHUB_TOKEN=$(grep "github.com" "$HOME/.git-credentials" | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
fi
```

Or source the helper script:
```bash
source "${HERMES_HOME:-$HOME/.hermes}/skills/github/github-repo-management/scripts/gh-env.sh"
```

## Set Up a Personal Access Token (Git-Only)

1. Visit `https://github.com/settings/tokens` → Generate new token (classic)
2. Select `repo`, `workflow`, `read:org` scopes
3. Save it and configure git:
```bash
git config --global credential.helper store
git ls-remote https://github.com/<user>/<repo>.git  # prompts for username + token
git config --global user.name "Name"
git config --global user.email "email@example.com"
```

## gh CLI

```bash
# Interactive (desktop)
gh auth login
```bash
# Headless / token
gh auth login --with-token <<< "YOUR_TOKEN"
gh auth setup-git
```

---

# Codebase Inspection with pygount

Use pygount for quick LOC, language-breakdown, and code-vs-comment metrics on any repository.

## Prerequisites

```bash
pip install --break-system-packages pygount 2>/dev/null || pip install pygount
```

## Basic Summary

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**IMPORTANT:** Always use `--folders-to-skip` to exclude dependency/build directories. Without it, pygount crawls everything and may hang.

## Project-specific exclusions

```bash
# Python projects
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"
# JavaScript/TypeScript projects
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"
# General catch-all
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## Filter by Language

```bash
pygount --suffix=py --format=summary .           # Python files only
pygount --suffix=py,yaml,yml --format=summary .  # Python + YAML
```

## Output formats

```bash
pygount --format=summary .   # table (default)
pygount --format=json .      # JSON for programmatic use
pygount . | sort -t$'\t' -k1 -nr | head -20  # top-20 by code lines
```

## Interpreting Results

- **Language** — detected language
- **Files / Code / Comment / %** — file count, executable lines, comment lines, share of total
- Pseudo-languages: `__empty__`, `__binary__`, `__generated__`, `__duplicate__`, `__unknown__`

## Pitfalls

- **Markdown shows 0 code lines** — pygount counts Markdown as comments only; this is expected.
- **JSON files show low code counts** — count with `wc -l` for accuracy if needed.
- **Large monorepos** — consider `--suffix` to target specific languages.

---

# Pre-Commit Code Review Pipeline

Automated verification before code lands. Static scans, baseline-aware quality gates, an independent reviewer subagent, and an auto-fix loop.

**Core principle:** No agent should verify its own work. Fresh context finds what you miss.

## When to Run

- After implementing a feature or bug fix, before `git commit` or `git push`
- When the user says "commit", "push", "ship", "done", "verify", or "review before merge"
- After completing a task with 2+ file edits in a git repo

**Skip for:** documentation-only changes, pure config tweaks, or when the user says "skip verification".

## Step 1 — Get the diff

```bash
git diff --cached
```

If empty, try `git diff` then `git diff HEAD~1 HEAD`. If `git diff --cached` is empty but `git diff` shows changes, tell the user to `git add` first. If the diff exceeds 15,000 characters, split by file.

## Step 2 — Static security scan

Scan added lines only:

```bash
# Hardcoded secrets
git diff --cached | grep "^+" | grep -iE "(api_key|secret|password|token|passwd)\s*=\s*['\"][^'\"]{6,}['\"]"
# Shell injection
git diff --cached | grep "^+" | grep -E "os\.system\(|subprocess.*shell=True"
# Dangerous eval/exec
git diff --cached | grep "^+" | grep -E "\beval\(|\bexec\("
# Unsafe deserialization
git diff --cached | grep "^+" | grep -E "pickle\.loads?\("
# SQL injection (string formatting in queries)
git diff --cached | grep "^+" | grep -E "execute\(f\"|\.format\(.*SELECT|\.format\(.*INSERT"
```

## Step 3 — Baseline tests and linting

Detect the project language and run the appropriate tools. Capture the failure count BEFORE your changes as **baseline_failures** (stash changes, run, pop). Only NEW failures introduced by your changes block the commit.

**Test frameworks** (auto-detect by project files):
```bash
python -m pytest --tb=no -q 2>&1 | tail -5
npm test -- --passWithNoTests 2>&1 | tail -5
cargo test 2>&1 | tail -5
go test ./... 2>&1 | tail -5
```

**Linting and type checking** (run only if installed):
```bash
which ruff && ruff check . 2>&1 | tail -10
which mypy && mypy . --ignore-missing-imports 2>&1 | tail -10
which npx && npx eslint . 2>&1 | tail -10
which npx && npx tsc --noEmit 2>&1 | tail -10
cargo clippy -- -D warnings 2>&1 | tail -10
go vet ./... 2>&1 | tail -10
```

**Baseline comparison:** If baseline was clean and your changes introduce failures, that's a regression.

## Step 4 — Self-review checklist

- [ ] No hardcoded secrets, API keys, or credentials
- [ ] Input validation on user-provided data
- [ ] SQL queries use parameterized statements
- [ ] File operations validate paths (no traversal)
- [ ] External calls have error handling (try/catch)
- [ ] No debug print/console.log left behind
- [ ] No commented-out code
- [ ] New code has tests (if test suite exists)

## Step 5 — Independent reviewer subagent

Call `delegate_task` with a fresh context:

```python
delegate_task(
    goal="""You are an independent code reviewer. Review the git diff and return ONLY valid JSON.

FAIL-CLOSED RULES:
- security_concerns non-empty -> passed must be false
- logic_errors non-empty -> passed must be false
- Cannot parse diff -> passed must be false
- Only set passed=true when BOTH lists are empty

SECURITY (auto-FAIL): hardcoded secrets, backdoors, data exfiltration,
shell injection, SQL injection, path traversal, eval()/exec() with user input,
pickle.loads(), obfuscated commands.

LOGIC ERRORS (auto-FAIL): wrong conditional logic, missing error handling for
I/O/network/DB, off-by-one errors, race conditions.

SUGGESTIONS (non-blocking): missing tests, style, performance, naming.

Return ONLY this JSON:
{"passed": true or false, "security_concerns": [], "logic_errors": [],
 "suggestions": [], "summary": "one sentence verdict"}""",
    context="Independent code review. Return only JSON verdict.",
    toolsets=["terminal"]
)
```

## Step 6 — Evaluate results

**All passed:** Proceed to Step 8 (commit).
**Any failures:** Report what failed, then proceed to Step 7 (auto-fix).

## Step 7 — Auto-fix loop

**Maximum 2 fix-and-reverify cycles.** Spawn a third agent context to fix ONLY the reported issues. After the fix, re-run Steps 1-6.

## Step 8 — Commit

If verification passed:
```bash
git add -A && git commit -m "[verified] <description>"
```

## Common Patterns to Flag

**Python:**
```python
# Bad: SQL injection
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
# Good: parameterized
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))

# Bad: shell injection
os.system(f"ls {user_input}")
# Good: safe subprocess
subprocess.run(["ls", user_input], check=True)
```

**JavaScript:**
```javascript
// Bad: XSS
element.innerHTML = userInput;
// Good: safe
element.textContent = userInput;
```

## Pitfalls

- **Empty diff** — check `git status`, tell user nothing to verify
- **Large diff (>15k chars)** — split by file
- **delegate_task returns non-JSON** — retry once, then treat as FAIL
- **No test framework found** — skip regression check, reviewer verdict still runs
- **Lint tools not installed** — skip silently, don't fail
- **Auto-fix introduces new issues** — counts as a new failure, cycle continues

---
