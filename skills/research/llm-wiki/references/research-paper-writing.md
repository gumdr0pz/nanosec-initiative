# Research Paper Writing (reference index)

End-to-end pipeline for ML/AI research papers targeting **NeurIPS, ICML, ICLR, ACL, AAAI, COLM**. Load this file first for any paper task; it routes you to the topic references and LaTeX templates on demand.

This is **not a linear pipeline** — it is an iterative loop. Results trigger new experiments; reviews trigger new analysis; rejections trigger reframing.

```
Setup → Literature review → Experiment design → Execution/monitoring
      → Analysis → Drafting → Self-review/revision → Submission
             ▲________________|__________________|
                   (feedback loops)
```

## When to load what

| Situation | Load |
|-----------|------|
| Writing/revising any section | `references/writing-guide.md` |
| Designing experiments | `references/experiment-patterns.md` |
| Theory / survey / benchmark / position paper | `references/paper-types.md` |
| Literature review, citation verification | `references/citation-workflow.md` |
| Designing a human-evaluation study | `references/human-evaluation.md` |
| Responding to reviews / writing a rebuttal | `references/reviewer-guidelines.md` + `references/checklists.md` |
| Pre-submission compliance sweep | `references/checklists.md` |
| Iterative draft refinement method | `references/autoreason-methodology.md` |
| Source bibliography for this skill | `references/sources.md` |

## Topic references (load on demand)

| File | Contents |
|------|----------|
| `references/writing-guide.md` | ML paper writing philosophy & best practices — IMRaD structure, mathematical notation, style |
| `references/experiment-patterns.md` | Experiment design patterns — grid/random search, statistical rigor (paired t-tests, Bonferroni), pre-registration, tracking |
| `references/paper-types.md` | Paper types beyond empirical ML — theory, survey, benchmark, position |
| `references/citation-workflow.md` | Citation management & hallucination prevention — Semantic Scholar search, arXiv/HuggingFace/dataset discovery, pruning |
| `references/human-evaluation.md` | Human evaluation guide for NLP, HCI, alignment research |
| `references/reviewer-guidelines.md` | Reviewer guidelines & evaluation criteria; addressing every reviewer point; rebuttal structure |
| `references/checklists.md` | Conference paper checklists (auto-checklist compliance) |
| `references/autoreason-methodology.md` | Autoreason: iterative refinement methodology |
| `references/sources.md` | Source bibliography |

## LaTeX templates (copy and modify)

Official venue bundles under `templates/` — see `templates/README.md` for compile instructions (VS Code + LaTeX Workshop, or `texlive-full`/MacTeX + latexmk).

| Venue | Path |
|-------|------|
| NeurIPS 2025 | `templates/neurips2025/` (`main.tex`, `neurips.sty`, `extra_pkgs.tex`, Makefile) |
| ICLR 2026 | `templates/iclr2026/` (`iclr2026_conference.tex`, `.sty/.bst`, `math_commands.tex`) |
| ICML 2026 | `templates/icml2026/` (`example_paper.tex`, `icml2026.sty/.bst`, algorithm styles) |
| ACL | `templates/acl/` (`acl_latex.tex`, `acl_lualatex.tex`, `acl.sty`, formatting.md) |
| COLM 2025 | `templates/colm2025/` (`colm2025_conference.tex`, `.sty/.bst`, `math_commands.tex`) |
| AAAI 2026 | `templates/aaai2026/` (`aaai2026-unified-template.tex`, `-supp.tex`) |

## Core rules

- **Never invent citations** — verify every reference via the workflow in `references/citation-workflow.md` before it enters the bib.
- **Statistical claims need statistical backing** — paired tests, multiple-comparison correction; see `references/experiment-patterns.md`.
- **Run the venue checklist before submission** — `references/checklists.md`; anonymous-submission and formatting violations desk-reject.
- **Rebuttals answer every point** — `references/reviewer-guidelines.md`; no unaddressed concern.
- **Document failed experiments** — cherry-picking and p-hacking are anti-patterns.
- **Figure quality** — SciencePlots for publication-grade matplotlib; consistent fonts/sizes across figures.
