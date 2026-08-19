# Mnemosyne Card Index — invocable memory cards

Applies when the user asks to articulate a mnemosyne's memory as discrete, self-contained,
invocable cards. Framing signal (verbatim, 2026-08-18): *"articulate your memory in cards so
it's easier for memosign to keep … whenever I invoke I can request just by looking at the
cards."* This is a recurring invocation contract, not a one-off render.

## The pattern

1. Read the mnemosyne `BASELINE.md` + key assessments/reports to extract the full composition.
2. Distill into discrete cards. Each card is **self-contained** — a reader understands it without
   cross-references to other cards.
3. **ID scheme:** prefix by mnemosyne line, two-digit zero-padded.
   - MCMC-SOCMINT (info-integrity line) → `M01`…`M09`
   - AMLA-CHAININTEL (financial-integrity line) → `A01`…`A10`
4. Write `CARDS.md` at the **mnemosyne root** (peer to `BASELINE.md`, NOT under `analysis/`).
   It is an index, not an assessment.
5. **Git-commit to the mnemosyne's own repo** — this is the "keep":
   `cd <mnemosyne> && git add CARDS.md && git commit -m "card index v1.0: <ID range> invocable mnemosyne cards"`
6. Render a combined card-deck PDF for viewing (see `document-generation` skill's card-deck
   template). Deliver PNGs (200 DPI) + PDF to Telegram per the parent delivery rule.

## Card content discipline

- One card per concept. Do not split a concept across cards or merge unrelated concepts.
- Always include an **"Artifacts & Watch-items"** card per mnemosyne so the operational state is
  invocable, not just the conceptual content.
- Caveat-bearing cards get a ⚠ in the index and a danger-red accent in the deck (e.g. A04 legal
  hooks — gazette-verification placeholder).
- The ID is the invocation handle. User says "M05" → expand that card's full content from the
  mnemosyne. Treat the ID as a stable API.

## When a card updates

Patch the `CARDS.md` markdown (canonical source) and re-commit. Re-render the deck from the same
content. **The markdown is the source of truth; the PDF is the view.** Never edit only the PDF.

## Deck rendering

Data-driven: a single Python list of `(id, title, [paragraphs])` tuples renders the whole deck.
Color-code by mnemosyne line:
- blue (`#58a6ff`) = info-integrity / MCMC-SOCMINT
- green (`#3fb950`) = financial-integrity / AMLA-CHAININTEL
- danger-red (`#f85149`) = caveat cards (e.g. A04 legal hooks)

## Pitfalls

- **Do NOT** put `CARDS.md` under `analysis/assessments/` — it is an index, peer to `BASELINE.md`.
- **Do NOT** render the deck before git-committing the markdown. The markdown is the persistent
  artifact; the deck is ephemeral.
- **Do NOT** invent cards that aren't backed by mnemosyne content. Every card must trace to a
  `BASELINE.md` section, assessment, or report already in the repo.
- **Stable IDs:** once assigned, never renumber. The user invokes by ID; renumbering breaks the
  contract. New cards get the next free number; retired cards are removed but their ID is not
  reused.
- **Self-containment test:** if expanding a card by ID requires the reader to also load another
  card to make sense of it, the card boundary is wrong — merge or rewrite.
