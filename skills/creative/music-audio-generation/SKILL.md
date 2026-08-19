---
name: music-audio-generation
category: media
alias: ai-music-audio-creation
description: |
  Generate and analyze audio/music with AI: HeartMuLa multi-track song generation from lyrics+tags, 
  AudioCraft MusicGen text-to-music, AudioGen text-to-sound, and Songsee spectrogram analysis.
  Covers lagu-length composition, text-to-sound effects, and audio instrumentation.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Music, Audio, Generation, AI, HeartMuLa, Songsee, AudioCraft, MusicGen, Spectrogram]
    related_skills: [llm-inference]
---

# AI Music & Audio Generation

Umbrella skill for AI-driven audio/music creation and analysis. Choose the right tool by use case.

---

## Section A: HeartMuLa — Full Song Generation from Lyrics + Tags

Apache-2.0 open-source music foundation models. Generates complete multi-track songs from lyrics and genre tags.

### When to use
- Want an open-source Suno alternative
- Generate full-length songs (up to 4 minutes) from lyrics
- Multiple styles: piano, rock, electronic, acoustic, etc.

### Installation
```bash
git clone https://github.com/HeartMuLa/heartlib.git
cd heartlib
uv venv --python 3.10 .venv && . .venv/bin/activate
uv pip install -e .
uv pip install --upgrade datasets transformers
```

### Required patches (Feb 2026 dependencies)
**Patch 1 — RoPE cache fix** in `src/heartlib/heartmula/modeling_heartmula.py`, after `reset_caches` try/except, before `with device:`:
```python
from torchtune.models.llama3_1._position_embeddings import Llama3ScaledRoPE
for module in self.modules():
    if isinstance(module, Llama3ScaledRoPE) and not module.is_cache_built:
        module.rope_init(); module.to(device)
```

**Patch 2 — HeartCodec VQ init fix** in `src/heartlib/pipelines/music_generation.py`:
Add `ignore_mismatched_sizes=True` to ALL `HeartCodec.from_pretrained()` calls.

### Download models
```bash
hf download --local-dir './ckpt' 'HeartMuLa/HeartMuLaGen'
hf download --local-dir './ckpt/HeartMuLa-oss-3B' 'HeartMuLa/HeartMuLa-oss-3B-happy-new-year'
hf download --local-dir './ckpt/HeartCodec-oss' 'HeartMuLa/HeartCodec-oss-20260123'
```

### Generate a song
```bash
python ./examples/run_music_generation.py \
  --model_path=./ckpt --version="3B" \
  --lyrics="./assets/lyrics.txt" \
  --tags="./assets/tags.txt" \
  --save_path="./assets/output.mp3" \
  --lazy_load true
```

### Tags format (comma-separated, no spaces)
```
piano,happy,wedding,synthesizer,romantic
rock,energetic,guitar,drums,male-vocal
```

### Lyrics format (bracketed structural tags)
```
[Intro]

[Verse]
Your lyrics here...

[Chorus]
Chorus lyrics...

[Bridge]

[Outro]
```

### Key parameters
| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_audio_length_ms` | 240000 | Max length (240s = 4 min) |
| `topk` | 50 | Top-k sampling |
| `temperature` | 1.0 | Sampling temperature |
| `cfg_scale` | 1.5 | Classifier-free guidance |
| `lazy_load` | false | Load/unload on demand (saves VRAM) |
| `mula_dtype` | bfloat16 | HeartMuLa dtype |
| `codec_dtype` | float32 | HeartCodec dtype (MUST stay fp32) |

### Hardware
- **Minimum:** 8GB VRAM with `--lazy_load true`
- **Recommended:** 16GB+ VRAM
- **Multi-GPU:** `--mula_device cuda:0 --codec_device cuda:1`
- **No GPU:** `--mula_device cpu` but ~30-60 min per song

### Pitfalls
- **Do NOT use bf16 for HeartCodec** — degrades audio quality
- **Tags may be ignored** — known issue; lyrics dominate
- **Triton unavailable on macOS** — Linux/CUDA only for GPU acceleration

---

## Section B: AudioCraft — Text-to-Music & Text-to-Sound

Meta's AudioCraft: MusicGen, AudioGen, and EnCodec. For text-to-music, text-to-sound effects, and audio compression.

### When to use
- Text-to-music generation (30s to 120s)
- Sound effect generation (ambient, explosions, footsteps)
- Audio continuation from existing clips
- Audio compression/reconstruction with EnCodec

### Install
```bash
pip install audiocraft
# Or from GitHub: pip install git+https://github.com/facebookresearch/audiocraft.git
```

### Text-to-music
```python
from audiocraft.models import MusicGen
import torchaudio

model = MusicGen.get_pretrained('facebook/musicgen-medium')
model.set_generation_params(duration=30, top_k=250, temperature=1.0)

descriptions = ["epic orchestral soundtrack with strings and brass"]
wav = model.generate(descriptions)
torchaudio.save("music.wav", wav[0].cpu(), sample_rate=32000)
```

### Text-to-sound
```python
from audiocraft.models import AudioGen
import torchaudio

model = AudioGen.get_pretrained('facebook/audiogen-medium')
model.set_generation_params(duration=10)

descriptions = ["thunderstorm with heavy rain and lightning"]
wav = model.generate(descriptions)
torchaudio.save("thunder.wav", wav[0].cpu(), sample_rate=16000)
```

### Melody-conditioned generation
```python
model = MusicGen.get_pretrained('facebook/musicgen-melody')
melody, sr = torchaudio.load("melody.wav")
wav = model.generate_with_chroma(
    ["acoustic guitar folk song"], melody, sr
)
```

### Model variants
| Model | Size | Use Case |
|-------|------|----------|
| musicgen-small | 300M | Quick generation |
| musicgen-medium | 1.5B | Balanced quality |
| musicgen-large | 3.3B | Best quality |
| musicgen-melody | 1.5B | Melody conditioning |
| musicgen-stereo-* | varies | Stereo output |
| musicgen-style | 1.5B | Style transfer |
| audiogen-medium | 1.5B | Sound effects |

---

## Section C: Songsee — Audio Spectrogram & Feature Analysis

CLI tool for generating spectrograms and multi-panel feature visualizations from audio files.

### Install
```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

### Basic spectrogram
```bash
songsee track.mp3 -o spectrogram.png
```

### Multi-panel visualization
```bash
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux
```

### Visualization types
| Type | Description |
|------|-------------|
| spectrogram | Standard frequency spectrogram |
| mel | Mel-scaled spectrogram |
| chroma | Pitch class distribution |
| hpss | Harmonic/percussive separation |
| selfsim | Self-similarity matrix |
| loudness | Loudness over time |
| tempogram | Tempo estimation |
| mfcc | Mel-frequency cepstral coefficients |
| flux | Spectral flux (onset detection) |

### Common flags
| Flag | Description |
|------|-------------|
| `--style` | classic, magma, inferno, viridis, gray |
| `--width` / `--height` | Image dimensions |
| `--min-freq` / `--max-freq` | Frequency range filter |
| `--start` / `--duration` | Time slice |
| `--format` | jpg or png |

---

## Choosing Between Engines

| Use Case | Tool | Output |
|----------|------|--------|
| Full song from lyrics (Suno-like) | HeartMuLa | ~4 min MP3, full multi-track |
| Short music from text (ambient, instrumental) | MusicGen | 10-120s music clip |
| Sound effects from text | AudioGen | 3-10s sound effect |
| Audio analysis / spectrograms | Songsee | PNG visualizations |
| EnCodec compression | AudioCraft.EnCodec | Tokenized audio |

---

## References
- `references/heartmula.md` — full installation guide, patches, GPU setup
- `references/audiocraft.md` — MusicGen/AudioGen API, batch generation, Gradio demo
- `references/songsee.md` — all viz flags, filtering, stdin mode
