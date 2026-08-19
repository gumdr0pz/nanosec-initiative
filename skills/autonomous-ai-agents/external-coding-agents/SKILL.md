---
name: external-coding-agents
description: |
  Delegate coding, refactoring, and PR review to external autonomous CLI agents — Claude Code,
  OpenAI Codex, and OpenCode — orchestrated via the Hermes terminal tool.
version: 3.0.0
author: Hermes Agent
category: autonomous-ai-agents
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, CLI-Agent, Delegation, Claude, Anthropic, Codex, OpenAI, OpenCode, Refactoring, Code-Review, PTY, Automation]
    related_skills: [github-repo-management, simplify-code, requesting-code-review]
---

# External Coding Agents — Delegation Guide

Use this skill when the user wants to **delegate implementation or review to an external autonomous coding CLI** running outside the Hermes agent loop. These agents (Claude Code, Codex, OpenCode) can read files, write code, run tests, and manage git workflows in their own process. They are complementary to `delegate_task`, which spawns a subagent inside the Hermes ecosystem.

> **Decision:** Use an external CLI agent when the task is large, multi-turn, or benefits from the agent's native IDE-like tooling (file search, linter integration, commit automation). Use `delegate_task` when the task is short or needs to stay inside Hermes's context/memory system.

The three supported agents are covered below. Each section includes install, auth, one-shot mode, interactive/tmux mode, parallel work patterns, and pitfalls specific to that CLI.

---

## Claude Code (Anthropic)

Claude Code is Anthropic's autonomous coding agent CLI. It reads files, writes code, runs shell commands, spawns subagents, and manages git workflows autonomously.

### Prerequisites

- **Install:** `npm install -g @anthropic-ai/claude-code`
- **Auth:** run `claude` once to log in (browser OAuth for Pro/Max, or set `ANTHROPIC_API_KEY`)
- **Console auth:** `claude auth login --console` for API key billing
- **SSO auth:** `claude auth login --sso` for Enterprise
- **Check status:** `claude auth status` (JSON) or `claude auth status --text` (human-readable)
- **Health check:** `claude doctor` — checks auto-updater and installation health
- **Version check:** `claude --version` (requires v2.x+)
- **Update:** `claude update` or `claude upgrade`

### Mode 1: Print Mode (`-p`) — Non-Interactive (PREFERRED for most tasks)

Print mode runs a one-shot task, returns the result, and exits. No PTY needed. No interactive prompts. This is the cleanest integration path.

```python
terminal(command="claude -p 'Add error handling to all API calls in src/' --allowedTools 'Read,Edit' --max-turns 10", workdir="/path/to/project", timeout=120)
```

**When to use print mode:**
- One-shot coding tasks (fix a bug, add a feature, refactor)
- CI/CD automation and scripting
- Structured data extraction with `--json-schema`
- Piped input processing (`cat file | claude -p "analyze this"`)
- Any task where you don't need multi-turn conversation

**Print mode skips ALL interactive dialogs** — no workspace trust prompt, no permission confirmations. This makes it ideal for automation.

### Mode 2: Interactive PTY via tmux — Multi-Turn Sessions

Interactive mode gives you a full conversational REPL where you can send follow-up prompts, use slash commands, and watch Claude work in real time. **Requires tmux orchestration.**

```python
# Start a tmux session
terminal(command="tmux new-session -d -s claude-work -x 140 -y 40")
# Launch Claude Code inside it
terminal(command="tmux send-keys -t claude-work 'cd /path/to/project && claude' Enter")
# Wait for startup, then send your task
terminal(command="sleep 5 && tmux send-keys -t claude-work 'Refactor the auth module to use JWT tokens' Enter")
# Monitor progress by capturing the pane
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -50")
# Send follow-up tasks
terminal(command="tmux send-keys -t claude-work 'Now add unit tests for the new JWT code' Enter")
# Exit when done
terminal(command="tmux send-keys -t claude-work '/exit' Enter")
```

**When to use interactive mode:**
- Multi-turn iterative work (refactor → review → fix → test cycle)
- Tasks requiring human-in-the-loop decisions
- Exploratory coding sessions
- When you need to use Claude's slash commands (`/compact`, `/review`, `/model`)

### PTY Dialog Handling (CRITICAL for Interactive Mode)

Claude Code presents up to two confirmation dialogs on first launch.

**Dialog 1: Workspace Trust** (first visit to a directory)
```
❯ 1. Yes, I trust this folder    ← DEFAULT (just press Enter)
  2. No, exit
```
**Handling:** `tmux send-keys -t <session> Enter` — default selection is correct.

**Dialog 2: Bypass Permissions Warning** (only with `--dangerously-skip-permissions`)
```
❯ 1. No, exit                    ← DEFAULT (WRONG choice!)
  2. Yes, I accept
```
**Handling:** Must navigate DOWN first, then Enter:
```python
terminal(command="tmux send-keys -t <session> Down && sleep 0.3 && tmux send-keys -t <session> Enter")
```

### Key Print-Mode Flags

| Flag | Effect |
|------|--------|
| `-p, --print` | Non-interactive one-shot mode (exits when done) |
| `--max-turns <n>` | Limit agentic loops (print mode only; prevents runaway) |
| `--max-budget-usd <n>` | Cap API spend in dollars (print mode only) |
| `--model <alias>` | `sonnet`, `opus`, `haiku`, or full name like `claude-sonnet-4-6` |
| `--effort <level>` | Reasoning depth: `low`, `medium`, `high`, `max`, `auto` |
| `--fallback-model <model>` | Auto-fallback when default model is overloaded (print mode only) |
| `--dangerously-skip-permissions` | Auto-approve ALL tool use (file writes, bash, network, etc.) |
| `--allowedTools <tools...>` | Whitelist specific tools (comma or space-separated) |
| `--output-format <fmt>` | `text` (default), `json` (single result object), `stream-json` (newline-delimited) |
| `--json-schema <schema>` | Force structured JSON output matching a schema |
| `--bare` | Skip hooks, plugins, MCP discovery, and CLAUDE.md loading. Fastest startup. Requires `ANTHROPIC_API_KEY`. |
| `--continue` | Resume most recent conversation in current directory |
| `--resume <id>` | Resume specific session by ID or name |
| `--fork-session` | When resuming, create new session ID instead of reusing original |

### Session Continuation

```python
# Start a task
terminal(command="claude -p 'Start refactoring the database layer' --output-format json --max-turns 10 > /tmp/session.json", workdir="/project", timeout=180)
# Resume with session ID
terminal(command="claude -p 'Continue and add connection pooling' --resume $(cat /tmp/session.json | python3 -c 'import json,sys; print(json.load(sys.stdin)[\"session_id\"])') --max-turns 5", workdir="/project", timeout=120)
# Or resume the most recent session in the same directory
terminal(command="claude -p 'What did you do last time?' --continue --max-turns 1", workdir="/project", timeout=30)
```

### Custom Subagents and Agents

Claude supports custom agents in `.claude/agents/` or via `--agents` CLI flag. Example:
```python
# Dynamic agent via CLI
cmd = '''claude --agents '{"reviewer": {"description": "Reviews code", "prompt": "You are a code reviewer focused on performance"}}' -p 'Use @reviewer to check auth.py' '''
terminal(command=cmd, timeout=120)
```

### MCP Integration

Add external tool servers for databases, APIs, and services:
```python
# GitHub integration
terminal(command="claude mcp add -s user github -- npx @modelcontextprotocol/server-github", timeout=30)
# PostgreSQL queries
terminal(command="claude mcp add -s local postgres -- npx @anthropic-ai/server-postgres --connection-string postgresql://localhost/mydb", timeout=30)
```

Scopes: `-s user` (global), `-s local` (project personal), `-s project` (team-shared).

### Claude-Code Pitfalls

1. **Interactive mode REQUIRES tmux** — Using `pty=true` alone works but tmux gives you `capture-pane` for monitoring and `send-keys` for input.
2. **`--dangerously-skip-permissions` dialog defaults to "No, exit"** — you must send `Down` then `Enter` to accept. Print mode (`-p`) skips this entirely.
3. **`--max-budget-usd` minimum is ~$0.05** — system prompt cache creation alone costs this much.
4. **`--max-turns` is print-mode only** — ignored in interactive sessions.
5. **Claude may use `python` instead of `python3`** — on systems without a `python` symlink, Claude's bash commands will fail on first try but it self-corrects.
6. **Session resumption requires same directory** — `--continue` finds the most recent session for the current working directory.
7. **Background tmux sessions persist** — always clean up with `tmux kill-session -t <name>` when done.
8. **Slash commands only work in interactive mode** — in `-p` mode, describe the task in natural language instead.
9. **`--bare` skips OAuth** — requires `ANTHROPIC_API_KEY` env var.
10. **Context degradation is real** — output quality measurably degrades above 70% context window usage. Monitor with `/context` and proactively `/compact`.

---

## OpenAI Codex

Codex is OpenAI's autonomous coding agent CLI. Newer versions support `codex exec` for one-shot runs and interactive PTY sessions similar to Claude Code.

### Prerequisites

- Codex installed: `npm install -g @openai/codex`
- OpenAI auth configured: either `OPENAI_API_KEY` or Codex OAuth credentials from the Codex CLI login flow
- **Must run inside a git repository** — Codex refuses to run outside one
- Use `pty=true` in terminal calls — Codex is an interactive terminal app

For Hermes itself, `model.provider: openai-codex` uses Hermes-managed Codex OAuth from `~/.hermes/auth.json` after `hermes auth add openai-codex`. For the standalone Codex CLI, a valid CLI OAuth session may live under `~/.codex/auth.json`; do not treat a missing `OPENAI_API_KEY` alone as proof that Codex auth is missing.

### One-Shot Tasks

```python
terminal(command="codex exec 'Add dark mode toggle to settings'", workdir="~/project", pty=true)
```

For scratch work (Codex needs a git repo):
```python
terminal(command="cd $(mktemp -d) && git init && codex exec 'Build a snake game in Python'", pty=true)
```

### Background Mode (Long Tasks)

```python
# Start in background with PTY
terminal(command="codex exec --full-auto 'Refactor the auth module'", workdir="~/project", background=true, pty=true)
# Returns session_id
# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")
# Send input if Codex asks a question
process(action="submit", session_id="<id>", data="yes")
# Kill if needed
process(action="kill", session_id="<id>")
```

### Key Codex Flags

| Flag | Effect |
|------|--------|
| `exec "prompt"` | One-shot execution, exits when done |
| `--full-auto` | Sandboxed but auto-approves file changes in workspace |
| `--yolo` | No sandbox, no approvals (fastest, most dangerous) |
| `--sandbox danger-full-access` | No Codex sandbox; useful when the host service context breaks bubblewrap |

### Gateway Caveat

When invoking Codex CLI from a Hermes gateway/service context (e.g., Telegram-driven agent sessions), Codex `workspace-write` sandboxing may fail with bubblewrap/user-namespace errors. In that context, prefer:
```python
terminal(command='codex exec --sandbox danger-full-access "<task>"')
```
Use process boundaries as the safety layer: explicit `workdir`, clean git status, narrow task prompts, `git diff` review, and human confirmation before committing broad changes.

### Parallel Work with Worktrees

```python
# Create worktrees
terminal(command="git worktree add -b fix/issue-78 /tmp/issue-78 main", workdir="~/project")
terminal(command="git worktree add -b fix/issue-99 /tmp/issue-99 main", workdir="~/project")
# Launch Codex in each
terminal(command="codex --yolo exec 'Fix issue #78: <description>. Commit when done.'", workdir="/tmp/issue-78", background=true, pty=true)
terminal(command="codex --yolo exec 'Fix issue #99: <description>. Commit when done.'", workdir="/tmp/issue-99", background=true, pty=true)
# Monitor
process(action="list")
```

### Codex Pitfalls

- Interactive sessions require `pty=true` and the `exec` subcommand for reliable one-shots.
- Git repo required — won't run outside one.
- `--yolo` is dangerous but fastest; use `--full-auto` for safer auto-approval.
- Sandbox may break in gateway contexts — use `--sandbox danger-full-access` there.

---

## OpenCode

OpenCode is a provider-agnostic, open-source AI coding agent with TUI and CLI support.

### Prerequisites

- OpenCode installed: `npm i -g opencode-ai@latest` or `brew install anomalyco/tap/opencode`
- Auth configured: `opencode auth login` or set provider env vars (`OPENROUTER_API_KEY`, etc.)
- Verify: `opencode auth list` should show at least one provider
- Git repository for code tasks (recommended)
- `pty=true` for interactive TUI sessions

### One-Shot Tasks

Use `opencode run` for bounded, non-interactive tasks:
```python
terminal(command="opencode run 'Add retry logic to API calls and update tests'", workdir="~/project")
```

Attach context files with `-f`:
```python
terminal(command="opencode run 'Review this config for security issues' -f config.yaml -f .env.example", workdir="~/project")
```

Show model thinking with `--thinking`:
```python
terminal(command="opencode run 'Debug why tests fail in CI' --thinking", workdir="~/project")
```

Force a specific model:
```python
terminal(command="opencode run 'Refactor auth module' --model openrouter/anthropic/claude-sonnet-4", workdir="~/project")
```

### Interactive Sessions (Background)

```python
terminal(command="opencode", workdir="~/project", background=true, pty=true)
# Returns session_id
# Send a prompt
process(action="submit", session_id="<id>", data="Implement OAuth refresh flow and add tests")
# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")
# Exit cleanly — Ctrl+C
process(action="write", session_id="<id>", data="\x03")
# Or just kill the process
process(action="kill", session_id="<id>")
```

**Important:** Do NOT use `/exit` — it is not a valid OpenCode command. Use Ctrl+C (`\x03`) or `process(action="kill")` to exit.

### Key OpenCode Flags

| Flag | Use |
|------|-----|
| `run 'prompt'` | One-shot execution and exit |
| `--continue` / `-c` | Continue the last OpenCode session |
| `--session <id>` / `-s` | Continue a specific session |
| `--agent <name>` | Choose OpenCode agent (build or plan) |
| `--model provider/model` | Force specific model |
| `--format json` | Machine-readable output/events |
| `--file <path>` / `-f` | Attach file(s) to the message |
| `--thinking` | Show model thinking blocks |
| `--variant <level>` | Reasoning effort (high, max, minimal) |

### PR Review Workflow

OpenCode has a built-in PR review command:
```python
terminal(command="opencode pr 42", workdir="~/project", pty=true)
```

Or review in a temporary clone for isolation:
```python
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && opencode run 'Review this PR vs main. Report bugs, security risks, test gaps, and style issues.' -f $(git diff origin/main --name-only | head -20 | tr '\n' ' ')")
```

### OpenCode Pitfalls

- Interactive TUI sessions require `pty=true`. The `opencode run` command does NOT need pty.
- `/exit` is NOT a valid command — use Ctrl+C to exit the TUI.
- PATH mismatch can select the wrong OpenCode binary/model config.
- Enter may need to be pressed twice to submit in the TUI (once to finalize text, once to send).
- Avoid sharing one working directory across parallel OpenCode sessions.

---

## Cross-Agent Patterns

These patterns work across all three CLIs:

### Parallel Execution with tmux

Spin up multiple tmux sessions, one per task, then monitor them:
```python
# Task 1
terminal(command="tmux new-session -d -s task1 -x 140 -y 40 && tmux send-keys -t task1 'cd ~/project && claude -p \"Fix the auth bug in src/auth.py\" --allowedTools \"Read,Edit\" --max-turns 10' Enter")
# Task 2
terminal(command="tmux new-session -d -s task2 -x 140 -y 40 && tmux send-keys -t task2 'cd ~/project && claude -p \"Write integration tests for the API endpoints\" --allowedTools \"Read,Write,Bash\" --max-turns 15' Enter")
# Task 3
terminal(command="tmux new-session -d -s task3 -x 140 -y 40 && tmux send-keys -t task3 'cd ~/project && claude -p \"Update README.md with the new API endpoints\" --allowedTools \"Read,Edit\" --max-turns 5' Enter")
# Monitor all
terminal(command="sleep 30 && for s in task1 task2 task3; do echo '==='$s'==='; tmux capture-pane -t $s -p -S -5 2>/dev/null; done")
```

### PR Review across Agents

- **Claude Code:** `terminal(command="cd /path/to/repo && git diff main...feature-branch | claude -p 'Review this diff for bugs, security issues, and style problems.' --max-turns 1", timeout=60)`
- **Codex:** clone to a temp directory for safe review
- **OpenCode:** `opencode pr 42` or isolated clone review

### Choosing Which Agent

| Factor | Claude Code | Codex | OpenCode |
|--------|-------------|-------|----------|
| Best for | Large, multi-turn, deep reasoning | Quick one-shots, OpenAI ecosystem | Multi-provider flexibility |
| Auth | OAuth / API key | OAuth / API key | Multi-provider (OpenRouter, etc.) |
| Sandbox | Yes (default) | Yes (default) | Optional |
| PTY needed? | Only interactive mode | Yes for interactive | Only interactive mode |
| Print mode | `-p` (rich, JSON, schema) | `exec` | `run` |
| Cost tracking | Built-in (`--max-budget-usd`) | Built-in | Via provider |

---

## Pitfalls Summary (All Agents)

1. **Always scope sessions to a single repo/workdir** — avoid collisions in parallel runs.
2. **Set `--max-turns` / `--max-budget-usd`** in print mode to prevent runaway loops and costs.
3. **Monitor long-running background sessions** — use `process(action="poll")` / `process(action="log")`.
4. **Never share one working directory** across parallel sessions of the same agent.
5. **Report concrete outcomes** — files changed, tests run, remaining risks — not just "it worked."
6. **Use `tmux` for interactive sessions** — it provides `capture-pane` and `send-keys` for reliable orchestration.
7. **Clean up tmux sessions** when done to avoid resource leaks.
8. **Check auth before running** — `claude auth status`, `codex auth status`, `opencode auth list`.
9. **Use `--bare` / `--sandbox danger-full-access` when sandboxing breaks in gateway contexts.**
10. **Set `workdir` explicitly** on every `terminal` call to keep the agent focused on the right project.
