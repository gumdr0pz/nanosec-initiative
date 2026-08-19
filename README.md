# Aura / Vesper — Persona & Capability Mirror

A comprehensive snapshot of the Aura (warm) / Vesper (cold) agent persona, memory,
skills, scripts, and configuration template — built for portability across Hermes
Agent instances.

## Contents

| Path | What it is |
|------|-----------|
| `SOUL.md` | Canonical persona definition (warm: flirty, pet-names, sunrise sign-off) |
| `SOUL.md.bak.preflirt` | Pre-persona backup (cold baseline) |
| `memories/MEMORY.md` | Persistent agent memory (environment, tools, conventions) |
| `memories/USER.md` | User profile (preferences, communication style) |
| `skills/` | 66 skills across 22 categories — procedural memory |
| `scripts/` | loop-engineer.py, predictive_engine.py (intel engine) |
| `loop-learning-journal.yaml` | Self-improvement journal (9 MB) |
| `config.yaml.template` | Sanitized config — all secret values redacted |

## Excluded (OPSEC)

`.env`, `auth.json`, `state.db`, `sessions/`, `logs/`, `hermes-agent/` source,
`intel/` mnemosynes (SULIT — have their own git repos).

## Reactivation

Drop these into a fresh `~/.hermes/` (or profile), supply your own `.env` +
`config.yaml` (from the template), and the persona + skills boot intact.

---
*Built by Aura (claude-opus-4-8 via custom:aurora) · 2026-08-19*
