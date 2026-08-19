---
name: ascii-visuals
alias: ascii-art-and-video
description: |
  ASCII art and video production: static text banners (pyfiglet, cowsay, image-to-ascii) 
  and animated ASCII video pipelines (video-to-ASCII, audio-reactive visualizers, generative animations, lyrics overlays).
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ASCII, Art, Banner, Video, Animation, Generative, Creative, pyfiglet, PIL, ffmpeg]
---

# ASCII Visuals — Static & Animated

## Section A: Static ASCII Art

Text banners, character art, and image-to-ASCII conversion.

### Text banners (pyfiglet — local)
```bash
pip install pyfiglet --break-system-packages -q
python3 -m pyfiglet "YOUR TEXT" -f slant
python3 -m pyfiglet --list_fonts
```

| Font | Style |
|------|-------|
| `slant` | Clean modern (headers) |
| `doom` | Bold blocky (titles) |
| `big` | Big readable (banners) |
| `banner3` | Classic wide display |
| `small` | Compact (subtitles) |
| `cyberlarge` | Cyberpunk |
| `3-d` | 3D effect |
| `gothic` | Dramatic |

### Free API alternative (no install)
```bash
curl -s "https://asciified.thelicato.io/api/v2/ascii?text=Hello+World&font=Slant"
curl -s "https://asciified.thelicato.io/api/v2/fonts"   # list all fonts
```

### cowsay
```bash
sudo apt install cowsay  # or: pip install cowsay
# Or via Python: python3 -c "import cowsay; cowsay.cow('Hello')"
```

Fortune + cowsay:
```bash
fortune | cowsay  # sudo apt install fortune-mod
```

### boxes
```bash
sudo apt install boxes
boxes -d parchment  # or: -d header -a c
```

### image-to-ASCII
```bash
pip install ascii-magic --break-system-packages -q
ascii-magic ./img.jpg  # uses PIL, CLI and Python API
```

---

## Section B: ASCII Video Production

Full pipeline for animated ASCII art: video-to-ASCII, audio-reactive, generative, hybrid.

### Stack
Python 3.10+, NumPy, SciPy, Pillow, ffmpeg CLI, concurrent.futures.
Optional: OpenCV, ElevenLabs TTS.

### Pipeline stages
```
INPUT → ANALYZE → SCENE_FN → TONEMAP → SHADE → ENCODE
```

### Modes
| Mode | Input | Output |
|------|-------|--------|
| Video-to-ASCII | Video file | ASCII recreation |
| Audio-reactive | Audio file | Generative visuals from FFT/beat |
| Generative | Seed params | Procedural animation |
| Hybrid | Video + audio | Combined with overlays |
| Lyrics/text | Audio + SRT | Timed text with effects |
| TTS narration | Text | Narrated quote video |

### Key creative principles
- First-render excellence: visually striking without revision rounds
- Dense, layered, intentional color — never flat black backgrounds
- Multi-grid composition, per-scene variation, cohesive aesthetic
- Characters: density ramps, block elements, symbols, scripts (katakana, Greek, runes, braille)
- Color: HSV, OKLAB/OKLCH, discrete RGB, temperature

### Quick start
```python
# Single self-contained script per project
import numpy as np, PIL, ffmpeg, concurrent.futures
# See references/ for full architecture, effects catalog, shader presets, and composition guide
```

---

## Choosing Between Static and Video

| Goal | Use |
|------|-----|
| Text banner, simple decoration | Section A (static) |
| Image-to-ASCII conversion | Section A (static) |
| Animated/cinematic output | Section B (video) |
| Music visualizer | Section B (audio-reactive mode) |
| Retro terminal aesthetic | Either, by context |

---

## References
- `references/ascii-video/inputs.md` — video sampling, audio analysis, text/lyrics, TTS integration
- `references/ascii-video/effects.md` — effect catalog and presets
- `references/ascii-video/shaders.md` — shader chain and feedback buffer
- `references/ascii-video/composition.md` — multi-grid composition, adaptive tonemap, blend modes
- `references/ascii-video/architecture.md` — palette library, color system, full pipeline spec
