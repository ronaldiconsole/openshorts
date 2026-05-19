# OpenShorts — Script to Video Feature

## Overview

Add a new "Script to Video" tab to the existing OpenShorts dashboard. This feature allows content creator teams to generate short-form videos from scratch using a script, without needing existing long-form video input. All existing features (Clip Cutter, Gallery, Social Distribution) remain unchanged.

**Goal:** Internal tool for content creator teams to produce vertical (9:16) and horizontal (16:9) short videos from scripts with AI-generated imagery, AI narration, and auto-subtitles.

**Approach:** Additive — new tab alongside existing features, no modifications to existing workflows.

---

## User Workflow

1. User opens "Script to Video" tab in dashboard
2. User writes/pastes script, broken into scenes
3. For each scene, user selects image source:
   - **AI Generate** — type image prompt, select style (realistic/anime/3d)
   - **Stock Image** — search Unsplash/Pexels
   - **Upload** — drag-drop custom image
4. User configures global settings:
   - Voice provider (ElevenLabs or OpenAI TTS)
   - Voice selection (with preview)
   - Aspect ratio (9:16 vertical or 16:9 horizontal)
   - Subtitle style
5. User clicks "Generate Video"
6. System processes scenes (with real-time progress):
   - Generate/download/upload image per scene
   - Generate narration audio per scene (TTS)
   - Generate subtitle file per scene
   - Assemble each scene: image + audio + subtitle → video clip
   - Concatenate all scene clips → final video
7. User previews and downloads final video
8. (Optional) User posts to social media via existing Upload-Post integration

---

## Architecture

### File Structure (New Files)

```
Backend:
├── script_to_video.py      # Core pipeline orchestrator
├── ai_image_generator.py   # DALL-E 3 / Stability AI integration
├── stock_image.py          # Unsplash/Pexels API search
├── tts_engine.py           # ElevenLabs + OpenAI TTS wrapper
└── video_assembler.py      # FFmpeg: image + audio + subtitle → video

Frontend:
├── dashboard/src/components/
│   ├── ScriptToVideoTab.jsx    # Main tab component
│   ├── ScriptEditor.jsx        # Scene-based script input
│   ├── SceneCard.jsx           # Per-scene card (image + text)
│   ├── ImageSelector.jsx       # Image source selector (AI/Stock/Upload)
│   ├── VoiceSelector.jsx       # Voice provider & voice picker
│   ├── AspectRatioSelector.jsx # 9:16 / 16:9 toggle
│   └── VideoPreview.jsx        # Video player for result preview

Modified Files:
├── app.py                  # Add 6 new API endpoints
├── App.jsx                 # Add "Script to Video" tab
├── .env.example            # Add new API key placeholders
└── requirements.txt        # Add openai dependency
```

### Data Flow

```
User Input (Script + Config)
         │
         ▼
   ScriptToVideoTab.jsx
         │
         ▼
   POST /api/script-to-video/create
         │
         ▼
   script_to_video.py (orchestrator)
         │
    ┌────┼────┐
    ▼    ▼    ▼
  Image Audio Subtitle   ← Per scene, can run in parallel
  Gen    Gen   Gen
    │    │    │
    └────┼────┘
         ▼
   video_assembler.py (FFmpeg)
         │
         ▼
   Final MP4 → S3 Upload
         │
         ▼
   VideoPreview.jsx (user sees result)
```

---

## Backend API Endpoints

### POST /api/script-to-video/create

Submit a script-to-video job.

**Request:**
```json
{
  "title": "Video Title",
  "scenes": [
    {
      "text": "Narration text for this scene",
      "image_source": "ai_generate | stock | upload",
      "image_prompt": "A futuristic city at sunset",
      "image_style": "realistic",
      "image_url": "https://...",
      "image_file_id": "uploaded_file_id",
      "duration": 5
    }
  ],
  "voice_provider": "elevenlabs | openai",
  "voice_id": "voice_id_here",
  "aspect_ratio": "9:16 | 16:9",
  "subtitle_style": "default | bold | minimal",
  "background_music": "none | upbeat | calm | dramatic"
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "status": "queued"
}
```

### GET /api/script-to-video/status/{job_id}

Poll job progress.

**Response:**
```json
{
  "status": "processing | completed | failed",
  "progress": 45,
  "current_step": "Generating audio for scene 3/5",
  "logs": ["Scene 1 image generated", "Scene 1 audio generated"],
  "result": {
    "video_url": "/videos/{job_id}/output.mp4",
    "thumbnail_url": "/videos/{job_id}/thumb.jpg",
    "duration": 25.5,
    "file_size_mb": 12.3
  }
}
```

### POST /api/script-to-video/generate-image

Generate an image via AI (for preview before committing to a scene).

**Request:**
```json
{
  "prompt": "A futuristic city at sunset",
  "style": "realistic | anime | 3d",
  "aspect_ratio": "9:16 | 16:9"
}
```

**Response:**
```json
{
  "image_url": "https://...",
  "revised_prompt": "..."
}
```

### GET /api/script-to-video/stock-search?q=...&provider=unsplash|pexels

Search stock images.

**Response:**
```json
{
  "images": [
    {
      "id": "photo_id",
      "url": "https://...",
      "thumb": "https://...",
      "author": "Photographer Name",
      "source": "unsplash"
    }
  ]
}
```

### GET /api/script-to-video/voices

List available TTS voices.

**Response:**
```json
{
  "voices": [
    {
      "id": "voice_id",
      "name": "Rachel",
      "provider": "elevenlabs",
      "language": "en",
      "preview_url": "https://..."
    }
  ]
}
```

### POST /api/script-to-video/upload-image

Upload a custom image for a scene.

**Request:** `multipart/form-data` with `file` field

**Response:**
```json
{
  "file_id": "uuid",
  "url": "/uploads/uuid_filename.jpg"
}
```

---

## AI Integration Details

### Image Generation (DALL-E 3)

- **Provider:** OpenAI DALL-E 3
- **Endpoint:** `POST /v1/images/generations`
- **Sizes:** 1024x1792 (vertical 9:16), 1792x1024 (horizontal 16:9)
- **Quality:** `standard` (fast, ~10s) or `hd` (better, ~15s)
- **Fallback:** If DALL-E fails, try Stability AI SDXL

### Stock Images (Unsplash + Pexels)

- **Unsplash:** `GET /search/photos?query=...` (free, 50 req/hour)
- **Pexels:** `GET /v1/search?query=...` (free, 200 req/hour)
- **Auto-download:** Fetch and save to local storage

### Text-to-Speech

**Option A — ElevenLabs (already integrated in OpenShorts):**
- Endpoint: `POST /v1/text-to-speech/{voice_id}`
- Supports 30+ languages
- Most natural-sounding voices
- Higher cost (~$0.30/1000 chars)

**Option B — OpenAI TTS:**
- Endpoint: `POST /v1/audio/speech`
- Models: `tts-1` (fast) or `tts-1-hd` (quality)
- 6 voices: alloy, echo, fable, onyx, nova, shimmer
- Lower cost (~$0.015/1000 chars)

**Default:** ElevenLabs for quality, OpenAI TTS as fallback

### Video Assembly (FFmpeg)

Per scene:
```bash
ffmpeg -loop 1 -i scene.jpg -i scene.mp3 \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,subtitles=scene.srt:force_style='FontSize=24,PrimaryColour=&HFFFFFF&'" \
  -c:v libx264 -tune stillimage -c:a aac -b:a 192k \
  -t {duration} -pix_fmt yuv420p scene.mp4
```

Concatenate all scenes:
```bash
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4
```

---

## Frontend Components

### ScriptToVideoTab.jsx (Main Tab)

- Container for all sub-components
- Manages global state (title, scenes, settings)
- Handles job submission and polling

### ScriptEditor.jsx

- Textarea for each scene
- "Add Scene" button
- Drag-and-drop scene reordering
- Scene numbering (auto)

### SceneCard.jsx

- Displays scene number and text
- Image preview thumbnail
- Image source tabs: [AI Generate] [Stock] [Upload]
- Duration slider (3-15 seconds)

### ImageSelector.jsx

Three tabs:

1. **AI Generate Tab:**
   - Text input for prompt
   - Style dropdown (realistic/anime/3d)
   - "Generate" button
   - Preview thumbnail
   - "Regenerate" button

2. **Stock Tab:**
   - Search input
   - Grid of results (Unsplash/Pexels)
   - Click to select
   - Source badge

3. **Upload Tab:**
   - Drag-drop zone
   - File picker
   - Preview after upload

### VoiceSelector.jsx

- Provider dropdown (ElevenLabs / OpenAI)
- Voice dropdown (populated from API)
- Preview button (plays sample audio)
- Language indicator

### AspectRatioSelector.jsx

- Toggle buttons: [9:16 Vertical] [16:9 Horizontal]
- Visual preview of frame shape

### VideoPreview.jsx

- HTML5 video player
- Download button
- "Post to Social" button (reuses existing modal)
- Video info (duration, file size)

---

## Dependencies

### Python (add to requirements.txt)

```
openai>=1.0.0
```

### Environment Variables (add to .env.example)

```bash
# OpenAI (for DALL-E 3 image generation + TTS fallback)
OPENAI_API_KEY=sk-...

# Unsplash (free stock images)
UNSPLASH_ACCESS_KEY=...

# Pexels (free stock images)
PEXELS_API_KEY=...

# ElevenLabs (already exists in OpenShorts)
# ELEVENLABS_API_KEY=...
```

### Frontend (no new dependencies needed)

Uses existing React 18 + Tailwind CSS + Lucide icons.

---

## Processing Pipeline Detail

### Parallel Processing

Scenes can be processed in parallel (up to MAX_CONCURRENT_JOBS):

```
Scene 1: [Image Gen] → [Audio Gen] → [Subtitle] → [Assemble]
Scene 2: [Image Gen] → [Audio Gen] → [Subtitle] → [Assemble]
Scene 3: [Image Gen] → [Audio Gen] → [Subtitle] → [Assemble]
                                                    ↓
                                              [Concat All]
                                                    ↓
                                              [Final Video]
```

### Progress Tracking

- Use SSE (Server-Sent Events) or polling
- Progress percentage: `(completed_scenes / total_scenes) * 100`
- Current step description: "Generating audio for scene 3/5"
- Logs array for detailed status

### Error Handling

- If image generation fails: retry once, then fall back to stock image
- If TTS fails: try alternative provider
- If a scene fails: skip it, continue with remaining scenes
- Partial results available (scenes completed so far)

---

## Estimated Processing Time

For a 5-scene video:

| Step | Per Scene | Total (5 scenes) |
|------|-----------|-------------------|
| Image Gen (AI) | ~12s | ~60s (parallel: ~15s) |
| Audio Gen (TTS) | ~4s | ~20s (parallel: ~6s) |
| Subtitle Gen | ~1s | ~5s |
| FFmpeg Assembly | ~7s | ~35s |
| **Total** | | **~2-3 minutes** |

With parallel processing (3 concurrent): ~1-2 minutes

---

## Testing Strategy

1. **Unit tests:**
   - `test_script_to_video.py` — pipeline logic
   - `test_ai_image_generator.py` — image generation
   - `test_tts_engine.py` — TTS wrapper
   - `test_video_assembler.py` — FFmpeg assembly

2. **Integration tests:**
   - Full pipeline with mock APIs
   - API endpoint tests

3. **Manual testing:**
   - 1-scene video (simplest case)
   - 5-scene video (typical use)
   - 10-scene video (stress test)
   - Both aspect ratios
   - All image source types
   - Both voice providers

---

## Future Enhancements (Out of Scope for MVP)

- Background music selection
- Custom subtitle styling (colors, fonts, positions)
- Video templates (pre-defined styles)
- Batch processing (multiple videos)
- AI script generation (write script from topic)
- Scene transition effects
- Watermark/logo overlay
- Multi-language subtitle generation
