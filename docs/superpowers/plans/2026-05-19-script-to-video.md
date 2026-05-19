# Script to Video — Implementation Plan (v2: Conflict-Safe)

> **For agents:** Start each task by loading the `superpowers:test-driven-development` skill.
> After each task, load the `superpowers:requesting-code-review` skill.

## Spec

See: `docs/superpowers/specs/2026-05-19-script-to-video-design.md`

## Conflict-Safe Strategy

**RULE: Only ADD new files. Minimize changes to existing files.**

All new backend code lives in `script_to_video/` module.
All new frontend code lives in `dashboard/src/stv/`.

Files we MUST touch (minimal changes):
- `app.py` — 1 line: mount sub-app
- `dashboard/src/App.jsx` — 2 lines: import + add tab
- `requirements.txt` — 1 line: add openai
- `.env.example` — 3 lines: add new API keys

These files are HOT upstream (frequently changed). Our changes are at the END of each file, making merge conflicts easy to resolve.

---

## File Structure

### New Files (Backend) — `script_to_video/`

```
script_to_video/
├── __init__.py              # Exports stv_app (FastAPI sub-app)
├── stv_app.py               # FastAPI router with all endpoints
├── tts_engine.py            # ElevenLabs + OpenAI TTS wrapper
├── ai_image_generator.py    # DALL-E 3 image generation
├── stock_image.py           # Unsplash + Pexels API
├── video_assembler.py       # FFmpeg pipeline
├── pipeline.py              # Orchestrator
└── models.py                # Pydantic models
```

### New Tests — `script_to_video/tests/`

```
script_to_video/tests/
├── __init__.py
├── test_tts_engine.py
├── test_ai_image_generator.py
├── test_stock_image.py
├── test_video_assembler.py
├── test_pipeline.py
└── test_api.py
```

### New Files (Frontend) — `dashboard/src/stv/`

```
dashboard/src/stv/
├── ScriptToVideoTab.jsx     # Main tab container
├── ScriptEditor.jsx         # Scene-based script input
├── SceneCard.jsx            # Per-scene card
├── ImageSelector.jsx        # AI/Stock/Upload selector
├── VoiceSelector.jsx        # Voice picker
├── AspectRatioSelector.jsx  # 9:16 / 16:9 toggle
├── VideoPreview.jsx         # Result player
└── api.js                   # API client functions
```

### Minimal Touches to Existing Files

```python
# app.py — ADD at the end (1 line):
from script_to_video import stv_app
app.mount("/stv", stv_app)
```

```jsx
// App.jsx — ADD import + tab (2 lines):
import ScriptToVideoTab from './stv/ScriptToVideoTab';
// Add to tab rendering:
{activeTab === 'script-to-video' && <ScriptToVideoTab config={config} />}
```

---

## Task 1: Project Setup — Create Module Structure

**Files to create:**
- `script_to_video/__init__.py`
- `script_to_video/models.py`
- `script_to_video/tests/__init__.py`

**Files to modify (minimal):**
- `requirements.txt` — add 1 line: `openai>=1.0.0`
- `.env.example` — add 3 lines for new API keys

**Steps:**
1. Create directory structure:
   ```
   mkdir -p script_to_video/tests
   ```
2. Create `script_to_video/__init__.py`:
   ```python
   from .stv_app import stv_app
   __all__ = ["stv_app"]
   ```
3. Create `script_to_video/models.py`:
   ```python
   from pydantic import BaseModel
   from typing import Optional, List
   from enum import Enum

   class ImageSource(str, Enum):
       ai_generate = "ai_generate"
       stock = "stock"
       upload = "upload"

   class AspectRatio(str, Enum):
       vertical = "9:16"
       horizontal = "16:9"

   class SceneRequest(BaseModel):
       text: str
       image_source: ImageSource
       image_prompt: Optional[str] = None
       image_style: str = "realistic"
       image_url: Optional[str] = None
       image_file_id: Optional[str] = None
       duration: int = 5

   class VideoRequest(BaseModel):
       title: str
       scenes: List[SceneRequest]
       voice_provider: str = "elevenlabs"
       voice_id: str = ""
       aspect_ratio: AspectRatio = AspectRatio.vertical
       subtitle_style: str = "default"
   ```
4. Create `script_to_video/tests/__init__.py` (empty)
5. Add to `requirements.txt`:
   ```
   openai>=1.0.0
   ```
6. Add to `.env.example`:
   ```
   # Script to Video
   OPENAI_API_KEY=sk-...
   UNSPLASH_ACCESS_KEY=...
   PEXELS_API_KEY=...
   ```
7. Run `pip install openai`
8. Commit: "feat(stv): create module structure with models"

**Verification:**
- [ ] Module imports correctly: `from script_to_video import stv_app`
- [ ] Pydantic models validate correctly
- [ ] openai package installed

---

## Task 2: TTS Engine Module

**Files to create:**
- `script_to_video/tts_engine.py`
- `script_to_video/tests/test_tts_engine.py`

**Steps:**
1. Create `script_to_video/tests/test_tts_engine.py`:
   ```python
   import pytest
   from unittest.mock import patch, MagicMock
   from script_to_video.tts_engine import TTSEngine

   class TestTTSEngine:
       def test_init_with_keys(self):
           engine = TTSEngine(elevenlabs_key="test", openai_key="test")
           assert engine.elevenlabs_key == "test"

       def test_generate_audio_elevenlabs(self, tmp_path):
           engine = TTSEngine(elevenlabs_key="test_key")
           output = str(tmp_path / "audio.mp3")
           with patch("httpx.Client.post") as mock_post:
               mock_post.return_value = MagicMock(
                   status_code=200,
                   content=b"fake_audio_data"
               )
               result = engine.generate_audio(
                   "Hello world", "voice_id", "elevenlabs", output
               )
               assert result == output

       def test_generate_audio_openai(self, tmp_path):
           engine = TTSEngine(openai_key="test_key")
           output = str(tmp_path / "audio.mp3")
           with patch("openai.OpenAI") as mock_client:
               mock_instance = MagicMock()
               mock_client.return_value = mock_instance
               mock_instance.audio.speech.create.return_value = MagicMock()
               result = engine.generate_audio(
                   "Hello world", "alloy", "openai", output
               )
               assert result == output

       def test_generate_audio_invalid_provider(self, tmp_path):
           engine = TTSEngine()
           with pytest.raises(ValueError, match="Unknown provider"):
               engine.generate_audio("text", "v", "invalid", "/tmp/a.mp3")

       def test_list_voices_elevenlabs(self):
           engine = TTSEngine(elevenlabs_key="test")
           with patch("httpx.Client.get") as mock_get:
               mock_get.return_value = MagicMock(
                   status_code=200,
                   json=lambda: {"voices": [{"voice_id": "v1", "name": "Rachel"}]}
               )
               voices = engine.list_voices("elevenlabs")
               assert len(voices) > 0

       def test_list_voices_openai(self):
           engine = TTSEngine(openai_key="test")
           voices = engine.list_voices("openai")
           assert len(voices) > 0
   ```
2. Run tests — confirm they fail
3. Create `script_to_video/tts_engine.py`:
   - Class `TTSEngine` with `__init__`, `generate_audio`, `list_voices`
   - ElevenLabs: httpx REST calls
   - OpenAI: openai library
4. Run tests — confirm they pass
5. Commit: "feat(stv): add TTS engine with ElevenLabs + OpenAI"

**Verification:**
- [ ] Tests fail before implementation
- [ ] Tests pass after implementation
- [ ] Both providers work

---

## Task 3: AI Image Generator Module

**Files to create:**
- `script_to_video/ai_image_generator.py`
- `script_to_video/tests/test_ai_image_generator.py`

**Steps:**
1. Create tests with mocked OpenAI responses:
   - Test generate returns URL
   - Test vertical/horizontal sizes
   - Test download saves file
2. Run tests — confirm they fail
3. Create `ai_image_generator.py`:
   - Class `AIImageGenerator` with `generate_image`, `download_image`
   - DALL-E 3 via openai library
   - Sizes: 1024x1792 (vertical), 1792x1024 (horizontal)
4. Run tests — confirm they pass
5. Commit: "feat(stv): add AI image generator with DALL-E 3"

**Verification:**
- [ ] Correct sizes for each aspect ratio
- [ ] Download saves file to disk

---

## Task 4: Stock Image Module

**Files to create:**
- `script_to_video/stock_image.py`
- `script_to_video/tests/test_stock_image.py`

**Steps:**
1. Create tests:
   - Test search_unsplash returns list
   - Test search_pexels returns list
   - Test download saves file
   - Test empty query returns empty
2. Run tests — confirm they fail
3. Create `stock_image.py`:
   - Class `StockImageSearch` with `search`, `download_image`
   - Unsplash: GET /search/photos
   - Pexels: GET /v1/search
4. Run tests — confirm they pass
5. Commit: "feat(stv): add stock image search (Unsplash + Pexels)"

**Verification:**
- [ ] Both providers work
- [ ] Download saves file

---

## Task 5: Video Assembler Module

**Files to create:**
- `script_to_video/video_assembler.py`
- `script_to_video/tests/test_video_assembler.py`

**Steps:**
1. Create tests:
   - Test assemble_scene creates MP4
   - Test vertical/horizontal scaling
   - Test subtitle burning
   - Test concat_scenes joins clips
   - Test generate_srt creates valid SRT
2. Run tests — confirm they fail
3. Create `video_assembler.py`:
   - Class `VideoAssembler` with:
     - `assemble_scene(image, audio, subtitle, output, ratio, style)`
     - `concat_scenes(scene_paths, output)`
     - `generate_srt(text, duration, output)`
   - FFmpeg via subprocess
4. Run tests — confirm they pass
5. Commit: "feat(stv): add video assembler with FFmpeg"

**Verification:**
- [ ] Output videos have correct aspect ratio
- [ ] Subtitles burned correctly
- [ ] Concat works

---

## Task 6: Pipeline Orchestrator

**Files to create:**
- `script_to_video/pipeline.py`
- `script_to_video/tests/test_pipeline.py`

**Steps:**
1. Create tests:
   - Test process_video with 1 scene
   - Test process_video with multiple scenes
   - Test progress callback called
   - Test error handling (skip failed scene)
2. Run tests — confirm they fail
3. Create `pipeline.py`:
   - Class `ScriptToVideoPipeline` with `process_video`
   - Coordinates: image → audio → subtitle → assemble → concat
   - Progress callback for UI updates
4. Run tests — confirm they pass
5. Commit: "feat(stv): add pipeline orchestrator"

**Verification:**
- [ ] Full pipeline produces valid MP4
- [ ] Progress updates work

---

## Task 7: FastAPI Sub-App (Backend API)

**Files to create:**
- `script_to_video/stv_app.py`
- `script_to_video/tests/test_api.py`

**Files to modify (minimal):**
- `app.py` — ADD 2 lines at the END

**Steps:**
1. Create tests:
   - Test POST /create returns job_id
   - Test GET /status/{id} returns status
   - Test POST /generate-image returns url
   - Test GET /stock-search returns images
   - Test GET /voices returns voices
   - Test POST /upload-image returns file_id
2. Run tests — confirm they fail
3. Create `stv_app.py`:
   ```python
   from fastapi import FastAPI, UploadFile, File, HTTPException, Header
   from fastapi.middleware.cors import CORSMiddleware
   from typing import Optional
   import uuid, os

   stv_app = FastAPI(title="Script to Video")
   stv_app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

   # Job storage
   stv_jobs = {}

   @stv_app.post("/create")
   async def create_video(request: VideoRequest, x_gemini_key: Optional[str] = Header(None)):
       # ... implementation
       pass

   @stv_app.get("/status/{job_id}")
   async def get_status(job_id: str):
       # ... implementation
       pass

   # ... other endpoints
   ```
4. Modify `app.py` — ADD at the very end:
   ```python
   # === Script to Video (addon) ===
   from script_to_video import stv_app
   app.mount("/stv", stv_app)
   ```
   **NOTE:** Add a clear comment marker so merge conflicts are obvious.
5. Run tests — confirm they pass
6. Commit: "feat(stv): add FastAPI sub-app and mount in main app"

**Verification:**
- [ ] Endpoints work at /stv/create, /stv/status/{id}, etc.
- [ ] Main app still works at original endpoints
- [ ] Only 2 lines added to app.py

---

## Task 8: Frontend — API Client & Tab Container

**Files to create:**
- `dashboard/src/stv/api.js`
- `dashboard/src/stv/ScriptToVideoTab.jsx`

**Files to modify (minimal):**
- `dashboard/src/App.jsx` — ADD 3 lines

**Steps:**
1. Create `dashboard/src/stv/api.js`:
   ```javascript
   import { getApiUrl } from '../config';

   const STV_BASE = '/stv';

   export const createVideo = async (data, geminiKey) => {
       const res = await fetch(getApiUrl(`${STV_BASE}/create`), {
           method: 'POST',
           headers: {
               'Content-Type': 'application/json',
               'X-Gemini-Key': geminiKey || '',
           },
           body: JSON.stringify(data),
       });
       return res.json();
   };

   export const getStatus = async (jobId) => {
       const res = await fetch(getApiUrl(`${STV_BASE}/status/${jobId}`));
       return res.json();
   };

   // ... other API functions
   ```
2. Create `dashboard/src/stv/ScriptToVideoTab.jsx`:
   - Container component with state management
   - Renders sub-components
   - Handles API calls
3. Modify `App.jsx` — ADD:
   ```jsx
   // At top with other imports:
   import ScriptToVideoTab from './stv/ScriptToVideoTab';

   // In tab navigation (find the tab buttons area):
   <button onClick={() => setActiveTab('script-to-video')}
           className={activeTab === 'script-to-video' ? '...' : '...'}>
     Script to Video
   </button>

   // In content area (find where tabs render):
   {activeTab === 'script-to-video' && <ScriptToVideoTab config={config} />}
   ```
4. Test manually: tab appears, renders
5. Commit: "feat(stv): add frontend tab container and API client"

**Verification:**
- [ ] Tab appears in navigation
- [ ] Tab renders without errors
- [ ] API client connects to /stv endpoints

---

## Task 9: Frontend — ScriptEditor & SceneCard

**Files to create:**
- `dashboard/src/stv/ScriptEditor.jsx`
- `dashboard/src/stv/SceneCard.jsx`

**Steps:**
1. Create `SceneCard.jsx`:
   - Text input for narration
   - Duration slider (3-15s)
   - Image preview placeholder
   - Delete button
2. Create `ScriptEditor.jsx`:
   - Title input
   - List of SceneCard
   - "Add Scene" button
3. Test: add/remove scenes, edit text
4. Commit: "feat(stv): add script editor with scene cards"

**Verification:**
- [ ] Can add/remove scenes
- [ ] Can edit text per scene
- [ ] Duration slider works

---

## Task 10: Frontend — ImageSelector

**Files to create:**
- `dashboard/src/stv/ImageSelector.jsx`

**Steps:**
1. Create ImageSelector with 3 tabs:
   - AI Generate: prompt + style + generate button
   - Stock: search + grid
   - Upload: drag-drop zone
2. Connect to /stv/generate-image, /stv/stock-search, /stv/upload-image
3. Test: all 3 modes work
4. Commit: "feat(stv): add image selector (AI/Stock/Upload)"

**Verification:**
- [ ] AI generation works
- [ ] Stock search works
- [ ] Upload works

---

## Task 11: Frontend — VoiceSelector & AspectRatioSelector

**Files to create:**
- `dashboard/src/stv/VoiceSelector.jsx`
- `dashboard/src/stv/AspectRatioSelector.jsx`

**Steps:**
1. Create VoiceSelector: provider dropdown + voice list + preview
2. Create AspectRatioSelector: toggle 9:16 / 16:9
3. Connect to /stv/voices
4. Commit: "feat(stv): add voice and aspect ratio selectors"

**Verification:**
- [ ] Voice list loads from API
- [ ] Aspect ratio toggle works

---

## Task 12: Frontend — VideoPreview & Generate Flow

**Files to create:**
- `dashboard/src/stv/VideoPreview.jsx`

**Files to modify:**
- `dashboard/src/stv/ScriptToVideoTab.jsx` — wire up generate flow

**Steps:**
1. Create VideoPreview: HTML5 player + download + progress
2. Wire up ScriptToVideoTab:
   - Collect all scene data
   - Call /stv/create
   - Poll /stv/status/{id}
   - Show progress
   - Show result
3. Test end-to-end: 1-scene video
4. Commit: "feat(stv): add video preview and generate flow"

**Verification:**
- [ ] Generate button works
- [ ] Progress updates
- [ ] Video plays after generation

---

## Task 13: End-to-End Testing & Polish

**Steps:**
1. Test: 3-scene video with AI images (9:16)
2. Test: 3-scene video with stock images (16:9)
3. Test: 3-scene video with uploaded images
4. Test: both voice providers
5. Fix bugs
6. Add error handling & loading states
7. Commit: "fix(stv): polish and bug fixes from e2e testing"

**Verification:**
- [ ] All scenarios work
- [ ] Error states display correctly
- [ ] Upstream app still works independently

---

## Task 14: Documentation & Upstream Sync Test

**Steps:**
1. Update README.md with Script to Video section
2. Test upstream sync simulation:
   ```
   git remote add upstream https://github.com/mutonby/openshorts.git
   git fetch upstream
   git merge upstream/main --no-edit
   ```
3. Verify: no conflicts on our new files
4. Verify: minimal conflicts on touched files (easy to resolve)
5. Commit: "docs(stv): add script-to-video documentation"

**Verification:**
- [ ] README has new section
- [ ] Upstream merge works with minimal/no conflicts
- [ ] All features still work after merge

---

## Summary

| Task | Description | Est. Time |
|------|-------------|-----------|
| 1 | Project Setup + Models | 15 min |
| 2 | TTS Engine | 30 min |
| 3 | AI Image Generator | 20 min |
| 4 | Stock Image | 20 min |
| 5 | Video Assembler | 40 min |
| 6 | Pipeline Orchestrator | 30 min |
| 7 | FastAPI Sub-App + mount | 25 min |
| 8 | Frontend Tab + API client | 20 min |
| 9 | ScriptEditor + SceneCard | 20 min |
| 10 | ImageSelector | 25 min |
| 11 | Voice + AspectRatio | 15 min |
| 12 | VideoPreview + Generate | 20 min |
| 13 | E2E Testing & Polish | 30 min |
| 14 | Docs & Sync Test | 15 min |
| **Total** | | **~4.5 hours** |

## Conflict Risk Matrix

| File | Change | Upstream Freq | Conflict Risk |
|------|--------|---------------|---------------|
| `script_to_video/*` | NEW | N/A | NONE |
| `dashboard/src/stv/*` | NEW | N/A | NONE |
| `app.py` | +2 lines at end | HIGH | VERY LOW |
| `App.jsx` | +3 lines | HIGH | LOW |
| `requirements.txt` | +1 line | MEDIUM | VERY LOW |
| `.env.example` | +3 lines | LOW | NONE |
