---
name: design-systems
description: "Class-level umbrella for design systems, token specs, and real-world design catalogs: DESIGN.md specs, 54 popular web design templates, HTML/CSS generation, and design workflow."
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, design-system, tokens, ui, accessibility, wcag, tailwind, dtcg, html, css, web-development, templates, design-patterns]
    related_skills: [claude-design, excalidraw, architecture-diagram, comfyui, p5js]
---

# Design Systems

A class-level skill covering design-token specs (Google DESIGN.md), real-world design-system catalogs, and HTML/CSS generation workflows. Agents load this when the user wants visual identity definitions, brand-styled web artifacts, or consistent UI across projects.

## When to load this skill

- User asks for a DESIGN.md token spec file → load the **DESIGN.md Token Spec** section
- User wants a web page styled like Stripe, Linear, Vercel, Apple, etc. → load the **Popular Web Designs Catalog** section
- User asks for design tokens, color palettes, typography systems, WCAG validation → load the **Token Spec** section
- User wants to generate HTML/CSS from a design description → use the **HTML Generation** section
- User mentions UI libraries, component systems, or design-language consistency → load the full skill

---

## DESIGN.md Token Spec

Google's open spec (`google-labs-code/design.md`) for describing visual identity to coding agents. One file combines:

- **YAML front matter** — machine-readable design tokens (normative values)
- **Markdown body** — human-readable rationale, organized into canonical sections

### File anatomy

```md
---
version: alpha
name: Heritage
description: Architectural minimalism meets journalistic gravitas.
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
  tertiary: "#B8422E"
  neutral: "#F7F5F2"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
rounded:
  sm: 4px
  md: 8px
  lg: 16px
spacing:
  sm: 8px
  md: 16px
  lg: 24px
components:
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    padding: 12px
  button-primary-hover:
    backgroundColor: "{colors.primary}"
---

## Overview

...
```

### Token types

| Type | Format | Example |
|------|--------|---------|
| Color | `#` + hex (sRGB) | `"#1A1C1E"` |
| Dimension | number + unit (`px`, `em`, `rem`) | `48px`, `-0.02em` |
| Token reference | `{path.to.token}` | `{colors.primary}` |
| Typography | object with `fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing` | see front matter |

### Canonical section order

Sections are optional but must appear in this order: Overview → Colors → Typography → Layout → Elevation & Depth → Shapes → Components → Do's and Don'ts.

### CLI Validation

```bash
# Validate structure + WCAG contrast
npx -y @google/design.md lint DESIGN.md

# Diff versions
npx -y @google/design.md diff DESIGN.md DESIGN-v2.md

# Export to Tailwind / DTCG
npx -y @google/design.md export --format tailwind DESIGN.md > tailwind.theme.json
npx -y @google/design.md export --format dtcg DESIGN.md > tokens.json
```

For full spec details (lint rules, component whitelist, pitfalls, YAML edge cases), load:
```
skill_view(name="design-systems", file_path="references/design-md-spec.md")
```

---

## Popular Web Designs Catalog

54 real-world design systems ready for use when generating HTML/CSS. Each template captures a site's complete visual language: color palette, typography hierarchy, component styles, spacing system, shadows, responsive behavior, and agent prompts with exact CSS values.

### How to use the catalog

1. Pick a design from the catalog below
2. Load it: `skill_view(name="design-systems", file_path="templates/popular/<site>.md")`
3. Use the design tokens and component specs when generating HTML (see HTML Generation section)

### Choosing a design

| Category | Recommended templates |
|---|---|
| Developer tools / dashboards | Linear, Vercel, Supabase, Raycast, Sentry |
| Documentation / content sites | Mintlify, Notion, Sanity, MongoDB |
| Marketing / landing pages | Stripe, Framer, Apple, SpaceX |
| Dark mode UIs | Linear, Cursor, ElevenLabs, Warp, Superhuman |
| Light / clean UIs | Vercel, Stripe, Notion, Cal, Replicate |
| Playful / friendly | PostHog, Figma, Lovable, Zapier, Miro |
| Premium / luxury | Apple, BMW, Stripe, Superhuman, Revolut |
| Data-dense / dashboards | Sentry, Kraken, Cohere, ClickHouse |
| Monospace / terminal | Ollama, OpenCode, xAI, VoltAgent |

### Design catalog index

| Template | Site | Style |
|---|---|---|
| `claude.md` | Anthropic Claude | Warm terracotta accent, clean editorial |
| `cohere.md` | Cohere | Vibrant gradients, data-rich dashboard |
| `elevenlabs.md` | ElevenLabs | Dark cinematic UI, audio-waveform aesthetics |
| `minimax.md` | Minimax | Bold dark interface with neon accents |
| `mistral.ai.md` | Mistral AI | French-engineered minimalism, purple-toned |
| `ollama.md` | Ollama | Terminal-first, monochrome simplicity |
| `opencode.ai.md` | OpenCode AI | Developer-centric dark theme, full monospace |
| `replicate.md` | Replicate | Clean white canvas, code-forward |
| `runwayml.md` | RunwayML | Cinematic dark UI, media-rich layout |
| `together.ai.md` | Together AI | Technical, blueprint-style |
| `voltagent.md` | VoltAgent | Void-black canvas, emerald accent, terminal-native |
| `x.ai.md` | xAI | Stark monochrome, futuristic minimalism |
| `cursor.md` | Cursor | Sleek dark interface, gradient accents |
| `expo.md` | Expo | Dark theme, tight letter-spacing |
| `linear.app.md` | Linear | Ultra-minimal dark-mode, precise, purple accent |
| `lovable.md` | Lovable | Playful gradients, friendly dev |
| `mintlify.md` | Mintlify | Clean, green-accented, reading-optimized |
| `posthog.md` | PostHog | Playful branding, developer-friendly dark UI |
| `raycast.md` | Raycast | Sleek dark chrome, vibrant gradient accents |
| `resend.md` | Resend | Minimal dark theme, monospace accents |
| `sentry.md` | Sentry | Dark dashboard, data-dense, pink-purple accent |
| `supabase.md` | Supabase | Dark emerald theme, code-first |
| `superhuman.md` | Superhuman | Premium dark UI, keyboard-first, purple glow |
| `vercel.md` | Vercel | Black and white precision, Geist font system |
| `warp.md` | Warp | Dark IDE-like interface, block-based |
| `zapier.md` | Zapier | Warm orange, friendly illustration-driven |
| `clickhouse.md` | ClickHouse | Yellow-accented, technical documentation |
| `composio.md` | Composio | Modern dark with colorful integration icons |
| `hashicorp.md` | HashiCorp | Enterprise-clean, black and white |
| `mongodb.md` | MongoDB | Green leaf branding, developer docs focus |
| `sanity.md` | Sanity | Red accent, content-first editorial |
| `stripe.md` | Stripe | Signature purple gradients, weight-300 elegance |
| `airtable.md` | Airtable | Colorful, friendly, structured data |
| `cal.md` | Cal.com | Clean neutral UI, developer simplicity |
| `clay.md` | Clay | Organic shapes, soft gradients, art-directed |
| `figma.md` | Figma | Vibrant multi-color, playful yet professional |
| `framer.md` | Framer | Bold black and blue, motion-first |
| `intercom.md` | Intercom | Friendly blue palette, conversational UI |
| `miro.md` | Miro | Bright yellow accent, infinite canvas |
| `notion.md` | Notion | Warm minimalism, serif headings, soft surfaces |
| `pinterest.md` | Pinterest | Red accent, masonry grid, image-first |
| `webflow.md` | Webflow | Blue-accented, polished marketing site |
| `coinbase.md` | Coinbase | Clean blue identity, trust-focused |
| `kraken.md` | Kraken | Purple-accented dark UI, data-dense dashboards |
| `revolut.md` | Revolut | Sleek dark interface, gradient cards |
| `wise.md` | Wise | Bright green accent, friendly and clear |
| `airbnb.md` | Airbnb | Warm coral accent, photography-driven |
| `apple.md` | Apple | Premium white space, SF Pro, cinematic |
| `bmw.md` | BMW | Dark premium surfaces, precise engineering |
| `ibm.md` | IBM | Carbon design system, structured blue palette |
| `nvidia.md` | NVIDIA | Green-black energy, technical power |
| `spacex.md` | SpaceX | Stark black and white, full-bleed imagery |
| `spotify.md` | Spotify | Vibrant green on dark, bold type |
| `uber.md` | Uber | Bold black and white, tight type, urban energy |

### Font substitution reference

| Proprietary Font | CDN Substitute | Character |
|---|---|---|
| Geist / Geist Sans | Geist (Google Fonts) | Geometric, compressed tracking |
| sohne-var (Stripe) | Source Sans 3 | Light weight elegance |
| Berkeley Mono | JetBrains Mono | Technical monospace |
| Airbnb Cereal VF | DM Sans | Rounded, friendly geometric |
| Circular (Spotify) | DM Sans | Geometric, warm |
| figmaSans | Inter | Clean humanist |
| CoinbaseDisplay/Sans | DM Sans | Geometric, trustworthy |
| UberMove | DM Sans | Bold, tight |
| HashiCorp Sans | Inter | Enterprise, neutral |
| IBM Plex Sans/Mono | IBM Plex Sans/Mono | Available natively |
| Rubik (Sentry) | Rubik | Available natively |

For the full template content (color palettes, typography details, component specs, shadows, responsive breakpoints), load the individual templates via `skill_view`.

---

## HTML Generation Workflow

When building a styled web artifact from a design system:

1. **Identify the design** — ask the user or infer from context (e.g., "build a landing page like Linear")
2. **Load its template** — `skill_view(name="design-systems", file_path="templates/popular/linear.app.md")`
3. **Apply tokens** — extract color palette, typography, and component specs from the template. Convert palette to CSS custom properties (`:root { --color-bg: #fff ... }`).
4. **Generate HTML** — use `write_file` to create `index.html` with inline CSS in a `<style>` block. Use CDN fonts via Google Fonts `<link>` tags (listed in each template's Hermes notes). Build from component spec examples.
5. **Serve and verify** — use `cloudflared tunnel` for live preview + `browser_vision` for verification.

### HTML boilerplate

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page Title</title>
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    :root {
      --color-bg: #ffffff;
      --color-text: #171717;
      --color-accent: #533afd;
      /* ... from template's Color Palette section */
    }
    body { font-family: 'Inter', system-ui, sans-serif; color: var(--color-text); background: var(--color-bg); }
    /* Apply typography and components from template Sections 3-4 */
  </style>
</head>
<body>
  <!-- Build using component specs from template -->
</body>
</html>
```

---

## Decision Tree

| User says... | Section / action |
|---|---|
| "Create a DESIGN.md" | Token Spec section — write YAML front matter + body |
| "Lint my DESIGN.md" | `npx -y @google/design.md lint file.md` |
| "Build a page that looks like Linear" | Popular Catalog → load `linear.app.md` template → generate HTML |
| "What design system should I use?" | Ask: developer tool? → Linear/Vercel. Marketing? → Stripe/Apple. Dark UI? → Cursor/Superhuman |
| "Extract this website's design" | Use `firecrawl-website-design-clone` or ask user to approve extraction |

## Related Skills

- **`claude-design`** — use for the design *process and taste* (scoping a brief, producing variants, verifying a local HTML artifact, avoiding AI-design slop). Pair it with this skill when you need both workflow and visual vocabulary.
- **`firecrawl-website-design-clone`** — extract any website's design system into an agent-ready DESIGN.md. Use when you need to capture a live site's design tokens.
- **`excalidraw`** — hand-drawn style diagrams and visual artifacts. Use when the deliverable is a sketch, diagram, or wireframe.
- **`comfyui`** / **`p5js`** — creative media and generative art. Use when the deliverable is an image, video, or procedural visual.
