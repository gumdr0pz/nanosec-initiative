---
name: dev-process
description: |
  Software development process workflows: spiking/throwaway experiments, test-driven development (RED-GREEN-REFACTOR),
  parallel 3-agent code cleanup, and in-repo SKILL.md authoring with frontmatter validation.
  Covers the full lifecycle from discovery to delivery maintenance.
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [spike, tdd, testing, cleanup, review, quality, skill-authoring, development-process, feaasibility, prototype]
    relaoffered_skills: [plan, external-coding-agents, dogfood]
---

# Development Process Workflows

Umbrella skill for software development lifecycle support. Choose the right workflow by stage.

| Stage | When | Tool |
|-------|------|------|
| Discovery | Unsure if X is feasible | Spike (§A) |
| Implementation | Writing production code | TDD (§B) |
| Review (pre-commit) | User asks to simplify/cleanup | Parallel Review (§C) |
| Hermes skill creation | Creating/editing SKILL.md | Skill Authoring (§D) |
| QA / testing | Systematic web application testing or deployment readiness | Testing & QA (§E) |
| Debugging | Root-cause investigation | Debugging (§F) |

---

## Section A: Spike — Throwaway Feasibility Experiments

Use when you need to **validate an idea** before committing to a real build.

### When to use
- "Let me try this", "Is this even possible?"
- "Compare approach A vs B"
- "Quick prototype of Z"
- "Feel out an idea" before committing to real build

### When NOT to use
- Answer knowable from docs → just research
- Production path → use `plan` instead
- Idea already validated → jump to implementation

### Core loop
```
decompose → research → build → verdict
   ↑______________________________↓
```

### 1. Decompose
Break into 2-5 independent feasibility questions:

| # | Spike | Validates (Given/When/Then) | Risk |
|---|-------|-----------------------------|------|
| 001 | websocket-streaming | Given WS connection, when LLM streams tokens, then client receives chunks < 100ms | High |
| 002a | pdf-parse-pdfjs | Given multi-page PDF, when parsed with pdfjs, then structured text extracted | Medium |
| 002b | pdf-parse-camelot | Same, different approach | Medium |

Order by risk — the spike most likely to kill the idea runs first.

### 2. Align
Present the spike table. Ask: "Build all in this order, or adjust?"

### 3. Research (per spike)
- Brief it: 2-3 sentences on what and why
- Surface competing approaches via table
- Pick one and state why
- Use `web_search`, `web_extract`, `terminal("pip show ...")`

### 4. Build
One directory per spike:
```
spikes/
├── 001-websocket-streaming/
│   ├── README.md
│   └── main.py
└── 002a-pdf-parse-pdfjs/
    ├── README.md
    └── parse.js
```

Bias toward something the user can interact with: CLI > HTML > web server > unit test.

Parallel comparison spikes: use `delegate_task` batch mode with two tasks.

### 5. Verdict
Each README closes with:

```markdown
## Verdict: VALIDATED | PARTIAL | INVALIDATED

### What worked
### What didn't
### Surprises
### Recommendation for the real build
```

### Frontier mode
If spikes already exist and user asks "what next?", look for:
- Integration risks between independently-tested components
- Data handoff assumptions that were never proven
- Gaps in the vision
- Alternative approaches for PARTIAL/INVALIDATED spikes

---

## Section B: Test-Driven Development (TDD)

### When to use
**Always** for new features, bug fixes, refactoring, behavior changes.

**Ask first:** Throwaway prototypes, generated code, config files.

### Iron Law
```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Write code before the test? **Delete it. Start over.**

### RED-GREEN-REFACTOR Cycle

**RED — Write failing test (mandatory)**
```python
def test_retries_failed_operations_3_times():
    attempts = 0
    def operation():
        nonlocal attempts
        attempts += 1
        if attempts < 3: raise Exception('fail')
        return 'success'
    result = retry_operation(operation)
    assert result == 'success'; assert attempts == 3
```

Requirements: one behavior per test, clear descriptive name (no "and"), real code not mocks.

**Verify RED**
```bash
pytest tests/test_feature.py::test_specific_behavior -v
```
Confirm: test fails for expected reason. Test passes immediately → fix the test.

**GREEN — Minimal code**
```python
def add(a, b): return a + b
```

Cheating is OK: hardcode, copy-paste, duplicate. Fix in REFACTOR.

**Verify GREEN**
```python
pytest tests/test_feature.py::test_specific_behavior -v
pytest tests/ -q  # confirm no regressions
```

**REFACTOR — Clean up**
Remove duplication, improve names, extract helpers. Keep tests green. Test fails → undo immediately.

### Anti-rationalizations
| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. Test takes 30s. |
| "I'll test after" | Tests passing immediately prove nothing. |
| "Already manually tested" | Ad-hoc ≠ systematic. No record, can't re-run. |
| "Deleting X hours is wasteful" | Sunk cost fallacy. Keeping unverified code = debt. |
| "TDD is dogmatic" | TDD finds bugs before commit. Faster than debugging later. |

### Red flags — STOP and restart with TDD
- Code before test
- Test passes immediately on first run
- "Keep as reference" or "adapt existing code"

---

## Section C: Simplify Code — Parallel 3-Agent Cleanup

### When to use
User explicitly says: "simplify", "simplify my changes", "review my code", "clean up my changes", or "/simplify".

Do NOT auto-run after every edit. Token cost is three subagents' worth.

### Process

**Phase 1 — Identify changes**
```bash
git diff              # default: uncommitted working tree
git diff HEAD         # if empty
git diff --staged     # "staged"
git diff HEAD~1       # "last commit"
git diff main...HEAD  # "this branch"
git diff -- file.py   # specific file
```

**Phase 2 — Launch 3 parallel reviewers**
Use `delegate_task` with tasks array (runs concurrently):

**Reviewer 1 — Code Reuse**
Search codebase for existing utilities/helpers the new code could call instead of reimplementing.

**Reviewer 2 — Code Quality**
Redundant state, parameter sprawl, copy-paste-with-variation, leaky abstractions, stringly-typed code.

**Reviewer 3 — Efficiency**
Unnecessary work, missed concurrency, hot-path bloat, TOCTOU, memory issues, overly broad reads.

**Phase 3 — Aggregate and apply**
1. Merge findings, deduplicate
2. Discard false positives silently
3. Resolve conflicts: correctness > user focus > readability > micro-perf
4. Apply with `patch` / `write_file` (or dry run if requested)
5. Verify: run targeted tests and linter
6. Summarize: applied fixes per category + skipped + why

---

## Section D: Hermes SKILL.md Authoring

### Two locations for skills
1. **User-local:** `~/.hermes/skills/<category>/<name>/SKILL.md` — personal, created via `skill_manage(action='create')`
2. **In-repo:** `/home/bb/hermes-agent/skills/<category>/<name>/SKILL.md` — committed, use `write_file` + `git add`

### Required frontmatter
```yaml
---
name: my-skill-name
  description: "Use when <trigger>. <one-line behavior>."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
  tags: [short, tags]
    related_skills: [other-skill, another-skill]
---
```

- Starts with `---` at byte 0 (no leading whitespace)
- `description` required, ≤ 1024 chars
- Full file ≤ 100,000 chars (aim for 8-15k; split large content into `references/`)

### Peer-matched structure
```
# Title
## Overview
## When to Use
## <Topic sections>
## Common Pitfalls
## Verification Checklist
## One-Shot Recipes (optional)
```

### In-repo workflow
1. Survey peers in target category: `ls skills/<category>/`
2. Draft with `write_file` to `skills/<category>/<name>/SKILL.md`
3. Validate (YAML parse, name, description ≤ 1024, length ≤ 100k)
git add + commit
5. New skill won't be visible to `skill_view` until new session (expected)

### Editing existing in-repo skills
- Small fix: `skill_manage(action='patch')`
- Major rewrite: `write_file` or `skill_manage(action='edit')`
- Support files: `skill_manage(action='write_file', file_path='references/...')`

### Common pitfalls
1. `skill_manage(action='create')` → writes to `~/.hermes/skills/`, not repo. Use `write_file` for in-repo.
2. Leading whitespace before `---` fails validator
3. Description too generic → start with "Use when..."
4. Expecting current session to see new skill → won't. Cached at session start.

---

---

## Section E: Testing & QA

Systematic web application quality assurance and deployment readiness.

### E.1 Dogfood — Systematic Web Application QA

Browser-based exploratory testing: navigate, interact, capture evidence, produce structured bug reports.

**Prerequisites:** Browser toolset: `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_vision`, `browser_console`, `browser_scroll`, `browser_back`, `browser_press`

**Workflow:**
```
Phase 1: Plan → build rough sitemap (landing, flows, forms, edge cases)
Phase 2: Explore → browser_navigate, snapshot, console(clear=true), vision, click, type, scroll
Phase 3: Collect Evidence → browser_vision for every issue; capture URL, steps, expected vs actual
Phase 4: Categorize → dedupe, assign severity (Critical/High/Medium/Low), sort
Phase 5: Report → executive summary + per-issue (title, severity, URL, repro, MEDIA:screenshot)
```

**Key tips:**
- Always `browser_console()` after navigating and after every interaction
- Test with valid AND invalid inputs
- Edge cases: empty states, long text, special characters, rapid clicking
- Include `MEDIA:<screenshot_path>` in report

---

### E.2 Operational Deployment Readiness

Pre-flight assessment, minimum-viable deploy path, and definitive status.

**BLUF:** Pre-flight first, execute second, communicate definitively.

**Phase 1 — Pre-Flight (Mandatory):**
1. Target state check (already installed? running? at version?)
2. Permission check (Docker? sudo? pip?)
3. Resource check (disk, memory, ports)
4. Network check (can it reach required URLs?)

If any check fails → STOP and report exact blocker.

**Phase 2 — Minimum-Viable Deploy:**
- Docker available → `docker compose up -d` (fastest, reversible)
- No Docker, has sudo → `apt-get` + systemd
- No sudo, no Docker → Python venv (last resort)

**Phase 3 — Definitive Status:**
- "Done." → summary + location + how to verify
- "Not done. Blocked on: `[exact item]`. Fix: `[exact command]`." → no hedging

**Common pitfalls:**
1. Docker-permission trap → missing `docker` group. Fix: new shell or `sg docker`
2. pip-installation trap → PEP 668 blocks system pip. Fix: venv or `--break-system-packages`
3. Verbose-options trap → state single best option; mention alternatives only if primary blocked
4. Compile-from-source trap → prefer package manager over build

---

## Section F: Debugging — Root-Cause Investigation

Random fixes waste time and create new bugs. Quick patches mask underlying issues.

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

### When to use
Use for ANY technical issue: test failures, bugs, unexpected behavior, performance problems, build failures, integration issues.

### The Four Phases
You MUST complete each phase before proceeding to the next.

1. **Phase 1 — Root Cause Investigation**
   - Read error messages carefully (stack traces, line numbers, error codes)
   - Reproduce consistently
   - Check recent changes (git diff, recent commits, new dependencies)
   - Gather evidence at component boundaries
   - Trace data flow to the source
   - **STOP:** Do not proceed to Phase 2 until you understand WHY it's happening.

2. **Phase 2 — Pattern Analysis**
   - Find working examples in the same codebase
   - Compare against references completely
   - Identify every difference between working and broken
   - Understand dependencies and assumptions

3. **Phase 3 — Hypothesis and Testing**
   - Form a single hypothesis: "I think X is the root cause because Y"
   - Test minimally — one variable at a time
   - Verify before continuing; new hypothesis if failed

4. **Phase 4 — Implementation**
   - Create failing test case (simplest reproduction)
   - Implement single fix
   - Verify with targeted regression test, then full suite
   - **Rule of Three:** if 3+ fixes failed, STOP and question the architecture

### Red Flags — STOP and Return to Phase 1
- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "Add multiple changes, run tests"
- "I don't fully understand but this might work"
- "One more fix attempt" (when already tried 2+)

### Quick Reference: Python Debugging

| Tool | When |
|---|---|
| `breakpoint()` + `pdb` | Local, interactive, simplest. Drop-in REPL. |
| `python -m pdb` | Launch script under pdb with no source edits. |
| `debugpy` | Remote / headless / attach to already-running process. |

**Start with `breakpoint()`.**

Common pdb commands: `h`, `n` (next), `s` (step), `c` (continue), `w` (stack), `u`/`d` (up/down), `b file:line` (breakpoint), `interact` (full REPL), `q` (quit).

Python pitfalls: pytest-xdist silences pdb (`-p no:xdist` or `-n 0`); `breakpoint()` hangs in non-TTY; multithreaded code needs debugpy.

### Quick Reference: Node.js Debugging

| Tool | When |
|---|---|
| `node --inspect` / `node inspect` | Built-in, zero install, CLI REPL. |
| `chrome-remote-interface` (CDP) | Scriptable from Node/Python. Automate breakpoints, collect state. |

Common `node inspect` commands: `c` (continue), `n` (next), `s` (step), `sb('file',42)` (breakpoint), `bt` (backtrace), `repl` (drop into REPL), `.exit` (quit).

Node pitfalls: wrong line numbers in TS source → break in built `dist/*.js` or enable sourcemaps; `--inspect=0.0.0.0:9229` exposes arbitrary code execution; child processes need `NODE_OPTIONS='--inspect-brk'`.

### Full Guides
Load the deep-dive references for your language:
- `skill_view(name="dev-process", file_path="references/python-debugging.md")`
- `skill_view(name="dev-process", file_path="references/nodejs-debugging.md")`

---

## Supporting Files

### Templates
- `templates/spike-readme.md` — spike README template with verdict section

### Scripts
- `scripts/tdd-verify.py` — pre-commit TDD verification checklist script

### References
- `references/spike-frontier.md` — identifying next spikes from existing set
- `references/tdd-anti-patterns.md` — expanded table of anti-rationalizations
- `references/simplify-reviewer-prompts.md` — three reviewer prompt templates
- `references/skill-frontmatter-validator.py` — standalone validator script
