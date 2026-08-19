# Short-Form Prose Compression (abstracts, talk summaries, BLUF briefs)

Applies when the user asks for an abstract / executive summary / talk summary / conference
submission / BLUF brief — any short-form prose deliverable, usually with a word cap.

The rendering side (reportlab PDF, PyMuPDF rasterization, Telegram PNG delivery) is covered in
the parent SKILL.md. This file covers the **content-shaping craft**, which the parent does not.

## The iteration pattern (learned 2026-08-18, AMLA talk abstract)

The user iterates SHORTER across 2–4 rounds. Each "make it shorter" / "less words" request means
**aggressive redundancy-cutting, NOT a token trim.** A 5-word trim on a 230-word abstract wastes
their turn. Cut hard.

| Pass | What to cut | What to KEEP (never cut these) |
|------|-------------|-------------------------------|
| 1st compression | filler adverbs, repeated clauses, "that process/which is" | the thesis/wound sentence |
| 2nd compression | redundant qualifiers ("full", "denominated"), merged phrases | the conceptual anchors that make it readable |
| 3rd+ compression | parentheticals, secondary examples | the honesty/limits line |

**Insight-preservation test:** a non-specialist who reads the compressed version must still
understand the *situation*, not just the *jargon*. If compression turns it into acronym-only
prose, you overcut. The user explicitly asked for "people who reads the extract would understand
the situation" — readability is a hard requirement, not a nice-to-have.

## Output sequence — TEXT before PDF

For prose deliverables being iterated:
1. Deliver the prose as **text in chat** (markdown) first.
2. Only render to PDF **after** the user confirms the words or explicitly asks for PDF.
3. Do NOT jump to PDF mid-iteration — they are iterating on words, not layout. A PDF rebuild
   per revision wastes a turn and forces them to describe changes they could have made inline.

This does NOT conflict with the parent skill's "rasterize PDF to PNG for Telegram" rule:
- TEXT-in-chat = the iteration medium (words).
- PDF-rasterization = the delivery medium (final artifact, once words are locked).
They are different steps in the same workflow.

## Word-count honesty

State the actual word count in the deliverable line ("~175 words", "127 words"). Do not claim
"<130" if you delivered 175. The user counts. A wrong count claim erodes trust on the next ask.

## Anchors that survived full compression (AMLA abstract)

These conceptual anchors survived every compression round because they carry the insight:
- The **attributive gap** framed as the investigator's unanswerable questions: *who controls it,
  where it came from, where it goes next.*
- The **three dependencies** unpacked with one-word parentheticals: jurisdictional / strategic /
  structural. Parentheticals compress to a clause without losing the distinction.
- The **honest-limits line**: "clustering is probabilistic; person-level attribution typically
  needs an exchange chokepoint." This is the line that makes the whole abstract read as credible
  to an enforcement audience instead of sales copy. NEVER cut it to hit a word cap — cut elsewhere.

## Anti-patterns

- Token-trimming (5–10 words off a 230-word draft) on a "make it shorter" ask.
- Compressing into jargon-only and claiming it's "tighter" — it's just less readable.
- Rendering a PDF on every revision turn instead of showing text.
- Dropping the honesty/limits line to save words — it is the credibility anchor.
- Inventing word counts or rounding down in the deliverable header.
