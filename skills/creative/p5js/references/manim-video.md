# Manim Video Production (reference index)

Produce 3Blue1Brown-style animated math/algorithm/educational videos with Manim Community Edition. **Load this file first for any Manim task** — it routes you to the topic references on demand instead of loading everything.

For browser-based generative/interactive art, use this skill's p5.js sections instead. Decision table lives in the Manim section of `SKILL.md`.

## Prerequisites

- Python 3.10+, Manim CE v0.20+ (`pip install manim`), LaTeX (`texlive-full` on Linux, `mactex` on macOS), ffmpeg.
- Verify with `scripts/manim-setup.sh`. References documented against Manim CE v0.20.1.

## Pipeline

```
PLAN --> CODE --> RENDER --> STITCH --> AUDIO (optional) --> REVIEW
```

1. **PLAN** — write `plan.md` (narrative arc, scene list, palette, voiceover script) → `references/scene-planning.md`
2. **CODE** — one class per scene in `script.py`, each independently renderable → `references/mobjects.md`, `references/animations.md`
3. **RENDER** — `manim -ql script.py Scene1 Scene2` (draft), `-qh` (production) → `references/rendering.md`
4. **STITCH** — ffmpeg concat list → `final.mp4` → `references/rendering.md`
5. **AUDIO** (optional) — voiceover/music mux via ffmpeg → `references/rendering.md`
6. **REVIEW** — preview stills: `manim -ql --format=png -s script.py SceneName` → `references/production-quality.md`

## Quick-start scene

```python
from manim import *

BG = "#1C1C1C"
PRIMARY = "#58C4DD"
MONO = "Menlo"

class ExplainDerivative(Scene):
    def construct(self):
        self.camera.background_color = BG
        axes = Axes(x_range=[-3, 3], y_range=[-2, 2])
        parabola = axes.plot(lambda x: x**2 / 3, color=PRIMARY)
        tangent = axes.plot(lambda x: 2*x / 3 - 1, color=YELLOW)
        self.play(Create(axes), Create(parabola))
        self.wait()
        self.play(Create(tangent))
        self.wait(2)
```

Render: `manim -qh explain.py ExplainDerivative` → 1080p MP4.

## Topic references (load on demand)

| File | Contents |
|------|----------|
| `references/scene-planning.md` | Narrative arcs, layout templates, scene transitions, plan.md template |
| `references/equations.md` | LaTeX in Manim (`MathTex`), `TransformMatchingTex`, derivation patterns |
| `references/mobjects.md` | Text, shapes, `VGroup`/`Group`, positioning, styling, custom mobjects |
| `references/animations.md` | Core animations, rate functions, composition, `.animate` syntax, timing |
| `references/camera-and-3d.md` | `MovingCameraScene`, `ThreeDScene`, 3D surfaces, camera control |
| `references/graphs-and-data.md` | `Axes`, plotting, `BarChart`, animated data, algorithm visualization |
| `references/updaters-and-trackers.md` | `ValueTracker`, `add_updater`, `always_redraw`, time-based updaters |
| `references/decorations.md` | `SurroundingRectangle`, `Brace`, arrows, `DashedLine`, `Angle`, annotation lifecycle |
| `references/animation-design-thinking.md` | When to animate vs show static, decomposition, pacing, narration sync |
| `references/visual-design.md` | 12 design principles, opacity layering, layout templates, color palettes |
| `references/production-quality.md` | Pre-code, pre-render, post-render checklists; spatial layout, color, tempo |
| `references/paper-explainer.md` | Turning research papers into animations — workflow, templates, domain patterns |
| `references/rendering.md` | CLI reference, quality presets, ffmpeg stitching, voiceover workflow, GIF export |

## Design standards (condensed)

- **Monospace fonts for all Text()** — Manim's Pango renderer produces broken kerning with proportional fonts. Define `MONO = "Menlo"` once per file. Min `font_size=18`. (Math via `MathTex` uses LaTeX and is unaffected.)
- **Opacity layering** — primary 1.0, contextual 0.4, structural (axes/grids) 0.15.
- **`self.wait()` after every animation** — 1–2 s after key reveals; never chain animations without pauses.
- **Shared constants at file top** (`BG`, `PRIMARY`, `SECONDARY`, `ACCENT`, `MONO`) so every scene shares the visual language; set `self.camera.background_color` in every scene.
- **Per-scene variation** — vary dominant color, layout, entry animation, visual density between scenes.
- **Clean exits** — `FadeOut(Group(*self.mobjects))` at each scene end.
- **Raw strings for LaTeX** — `MathTex(r"\frac{1}{2}")`, never plain strings.

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/manim-setup.sh` | Verify manim/LaTeX/ffmpeg dependencies |
