# Script to Video — OpenShorts Addon

## Overview

Script-to-Video is an addon feature for OpenShorts that allows you to create short-form videos from text scripts using AI-generated images, stock photos, and AI text-to-speech narration.

## Features

- **Script Editor**: Write scripts with multiple scenes
- **Image Sources**: AI generation (DALL-E 3), stock photos (Unsplash/Pexels), or custom upload
- **AI Voice**: ElevenLabs or OpenAI TTS narration
- **Aspect Ratios**: 9:16 (vertical/TikTok/Reels) and 16:9 (horizontal/YouTube)
- **Subtitle Styles**: Default, bold, or minimal
- **Progress Tracking**: Real-time progress via polling

## Architecture

All new code lives in `script_to_video/` to minimize merge conflicts with upstream OpenShorts.

```
script_to_video/
├── __init__.py              # Exports stv_app
├── models.py                # Pydantic models (VideoRequest, SceneRequest, etc.)
├── stv_app.py               # FastAPI sub-app (mounted at /stv in main app)
├── pipeline.py              # Orchestrates image → audio → video assembly
├── tts_engine.py            # ElevenLabs + OpenAI TTS wrapper
├── ai_image_generator.py    # DALL-E 3 wrapper
├── stock_image.py           # Unsplash + Pexels search
├── video_assembler.py       # FFmpeg: image + audio + subtitle → video
└── tests/                   # 45 unit tests
    ├── test_tts_engine.py
    ├── test_ai_image_generator.py
    ├── test_stock_image.py
    ├── test_video_assembler.py
    ├── test_pipeline.py
    └── test_api.py

dashboard/src/stv/           # Frontend React components
├── api.js                   # API client
├── ScriptToVideoTab.jsx     # Main tab component
├── ScriptEditor.jsx         # Title + scene list
├── SceneCard.jsx            # Per-scene editor
├── ImageSelector.jsx        # AI/Stock/Upload image picker
├── VoiceSelector.jsx        # TTS voice picker
├── AspectRatioSelector.jsx  # 9:16 / 16:9 toggle
└── VideoPreview.jsx         # Progress + video player
```

## Setup

1. Add to `.env`:
```bash
OPENAI_API_KEY=sk-...           # For DALL-E 3 + TTS fallback
UNSPLASH_ACCESS_KEY=...         # Stock images (free)
PEXELS_API_KEY=...              # Stock images (free)
ELEVENLABS_API_KEY=...          # Already in OpenShorts
```

2. Install dependencies:
```bash
pip install openai
```

3. The feature is auto-mounted at `/stv` when the main app starts.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/stv/create` | Submit video generation job |
| GET | `/stv/status/{job_id}` | Poll job progress |
| POST | `/stv/generate-image` | Generate image via DALL-E 3 |
| GET | `/stv/stock-search?q=...` | Search stock images |
| GET | `/stv/voices?provider=...` | List TTS voices |
| POST | `/stv/upload-image` | Upload custom image |

## Syncing with Upstream

To pull updates from the original OpenShorts repo:

```bash
git fetch upstream
git merge upstream/main --no-edit
```

### Conflict-Safe Design

Only 3 lines were changed in existing files:
- `app.py`: +2 lines at end (import + mount)
- `App.jsx`: +3 lines (import, sidebar button, tab render)
- `requirements.txt`: +1 line
- `.env.example`: +3 lines

All new code is in `script_to_video/` and `dashboard/src/stv/` — zero conflict risk.

## Running Tests

```bash
cd /root/openshorts
source .venv/bin/activate
python -m pytest script_to_video/tests/ -v
```

## Processing Pipeline

For each scene:
1. Get image (AI generate / stock search / upload)
2. Resize & crop to target aspect ratio
3. Generate audio narration via TTS
4. Generate SRT subtitles from text
5. Assemble: image + audio + subtitle → video clip via FFmpeg

Final: concatenate all scene clips → output MP4

Estimated time: ~2-3 minutes for a 5-scene video (with parallel image/audio generation).
