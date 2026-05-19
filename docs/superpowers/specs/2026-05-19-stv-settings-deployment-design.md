# Script to Video — Settings UI + VPS Deployment

## Overview

Two additions to the OpenShorts Script-to-Video addon:
1. **Settings UI Panel** — Add API key + base URL configuration for all STV providers in the Settings page
2. **VPS Deployment Guide** — Nginx reverse proxy + Cloudflare Tunnel setup for `clip.ronaldiii.site`

## Part 1: Settings UI Panel

### What Changes

Add a new "Script to Video" settings panel in the existing Settings page (`App.jsx`), following the same `glass-panel` pattern as existing panels (Social Integration, Video Translation, AI Shorts).

### Panel Layout

```
┌─────────────────────────────────────────────┐
│  Script to Video                    [New]   │
│                                             │
│  Buat video short dari script dengan AI.    │
│                                             │
│  ── OpenAI (Image Gen + TTS) ──             │
│  Base URL                                   │
│  [https://api.openai.com/v1__________]      │
│  API Key                                    │
│  [sk-____________________________] [Save]   │
│  Get key: platform.openai.com/api-keys      │
│                                             │
│  ── ElevenLabs (TTS) ──                     │
│  Base URL                                   │
│  [https://api.elevenlabs.io_________]       │
│  API Key                                    │
│  [_________________________________] [Save] │
│  Get key: elevenlabs.io/app/settings/...    │
│                                             │
│  ── Unsplash (Stock Images) ──              │
│  Base URL                                   │
│  [https://api.unsplash.com_________]        │
│  API Key                                    │
│  [_________________________________] [Save] │
│  Free: unsplash.com/developers              │
│                                             │
│  ── Pexels (Stock Images) ──                │
│  Base URL                                   │
│  [https://api.pexels.com____________]       │
│  API Key                                    │
│  [_________________________________] [Save] │
│  Free: pexels.com/api                       │
│                                             │
│  * Keys stored in browser only              │
└─────────────────────────────────────────────┘
```

### State Management (App.jsx)

New state variables:
```javascript
const [openaiBaseUrl, setOpenaiBaseUrl] = useState(...)
const [openaiKey, setOpenaiKey] = useState(...)
const [elevenLabsBaseUrl, setElevenLabsBaseUrl] = useState(...)
const [elevenLabsKey, setElevenLabsKey] = useState(...)  // already exists, reuse
const [unsplashBaseUrl, setUnsplashBaseUrl] = useState(...)
const [unsplashKey, setUnsplashKey] = useState(...)
const [pexelsBaseUrl, setPexelsBaseUrl] = useState(...)
const [pexelsKey, setPexelsKey] = useState(...)
```

Storage keys (localStorage):
- `stv_openai_base_url` (plain text — URL, not sensitive)
- `stv_openai_key_v1` (encrypted)
- `stv_elevenlabs_base_url` (plain text)
- `stv_elevenlabs_key_v1` (encrypted — reuse existing `elevenLabsKey_v1`)
- `stv_unsplash_base_url` (plain text)
- `stv_unsplash_key_v1` (encrypted)
- `stv_pexels_base_url` (plain text)
- `stv_pexels_key_v1` (encrypted)

Default base URLs (pre-filled):
- OpenAI: `https://api.openai.com/v1`
- ElevenLabs: `https://api.elevenlabs.io`
- Unsplash: `https://api.unsplash.com`
- Pexels: `https://api.pexels.com`

### API Key Flow

Frontend sends keys + base URLs via custom headers:
```
X-Openai-Key: sk-...
X-Openai-Base-Url: https://api.openai.com/v1
X-Elevenlabs-Key: ...
X-Elevenlabs-Base-Url: https://api.elevenlabs.io
X-Unsplash-Key: ...
X-Unsplash-Base-Url: https://api.unsplash.com
X-Pexels-Key: ...
X-Pexels-Base-Url: https://api.pexels.com
```

Backend (`stv_app.py`) `_get_api_keys()` already reads from headers with env fallback. Add base URL header reading.

### Files Modified

| File | Changes | Lines |
|------|---------|-------|
| `App.jsx` | +8 state vars, +8 useEffect (storage), +1 settings panel, update STV props | ~80 lines |
| `dashboard/src/stv/api.js` | Update headers to include base URLs | ~10 lines |
| `dashboard/src/stv/ScriptToVideoTab.jsx` | Accept and pass base URLs in config | ~5 lines |
| `script_to_video/stv_app.py` | Read base URL headers | ~8 lines |
| `script_to_video/tts_engine.py` | Accept custom base URL | ~3 lines |
| `script_to_video/ai_image_generator.py` | Accept custom base URL | ~3 lines |
| `script_to_video/stock_image.py` | Accept custom base URL | ~3 lines |

### Conflict Risk

- `App.jsx`: ~80 new lines in settings section (moderate risk, isolated to settings block)
- Backend modules: 3-5 lines each (low risk, adding optional parameter)

## Part 2: VPS Deployment

### Architecture

```
User → clip.ronaldiii.site (HTTPS via Cloudflare)
    → Cloudflare Tunnel → 127.0.0.1:80
        → Nginx (port 80)
            ├── /        → 127.0.0.1:18732 (Frontend)
            ├── /api/*   → 127.0.0.1:18731 (Backend)
            └── /stv/*   → 127.0.0.1:18731 (Backend)
```

### Port Mapping

| Service  | Internal Port | Host Port |
|----------|--------------|-----------|
| Backend  | 8000         | 18731     |
| Frontend | 5173         | 18732     |
| Renderer | 3100         | 3100      |
| Nginx    | 80           | 80        |

### Files Created

| File | Purpose |
|------|---------|
| `deploy/nginx-openshorts.conf` | Nginx reverse proxy config |
| `deploy/setup.sh` | Automated setup script (install nginx, config, etc.) |
| `deploy/README.md` | Step-by-step deployment guide |

### docker-compose.yml Changes

Update port mappings:
```yaml
backend:
  ports:
    - "18731:8000"
  env_file: .env

frontend:
  ports:
    - "18732:5173"
```

### Cloudflare Tunnel Config

```yaml
tunnel: YOUR_TUNNEL_ID
credentials-file: /root/.cloudflared/YOUR_TUNNEL_ID.json

ingress:
  - hostname: clip.ronaldiii.site
    service: http://localhost:80
  - service: http_status:404
```

### Manual Steps (User)

1. `cloudflared tunnel login` (browser OAuth)
2. `cloudflared tunnel create openshorts`
3. `cloudflared tunnel route dns openshorts clip.ronaldiii.site`
4. `cloudflared tunnel run openshorts`
5. (Optional) `cloudflared service install` for auto-start

### Frontend Config Update

`dashboard/src/config.js` — API base URL should be relative (`""`) when behind Nginx proxy, so requests go to same origin.

## Success Criteria

- [ ] Settings page shows "Script to Video" panel with 4 providers
- [ ] Each provider has Base URL + API Key fields
- [ ] Keys persist in localStorage (encrypted)
- [ ] Base URLs have sensible defaults pre-filled
- [ ] API keys are sent to backend via headers
- [ ] Backend uses custom base URLs for API calls
- [ ] Nginx config serves frontend + backend on port 80
- [ ] Cloudflare Tunnel exposes via clip.ronaldiii.site
- [ ] All 45 existing tests still pass
