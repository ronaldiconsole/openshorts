# OpenShorts VPS Deployment Guide

## Architecture

```
User → clip.ronaldiii.site (HTTPS via Cloudflare)
    → Cloudflare Tunnel → 127.0.0.1:80
        → Nginx (port 80)
            ├── /        → 127.0.0.1:18732 (Frontend)
            ├── /api/*   → 127.0.0.1:18731 (Backend)
            └── /stv/*   → 127.0.0.1:18731 (Backend)
```

## Quick Start (Manual)

### 1. Setup environment

```bash
cd /root/openshorts
cp .env.example .env
nano .env  # Fill in your API keys
```

### 2. Run automated setup

```bash
bash deploy/setup.sh
```

This installs Nginx, configures reverse proxy, installs Node.js and frontend deps.

### 3. Start services

Terminal 1 — Backend:
```bash
cd /root/openshorts
source .venv/bin/activate
python app.py
```

Terminal 2 — Frontend:
```bash
cd /root/openshorts/dashboard
npm run dev -- --port 18732
```

### 4. Setup Cloudflare Tunnel

```bash
# Login (opens browser for OAuth)
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create openshorts

# Add DNS record
cloudflared tunnel route dns openshorts clip.ronaldiii.site

# Run tunnel
cloudflared tunnel run openshorts

# (Optional) Install as systemd service for auto-start
cloudflared service install
```

### 5. Access

Open https://clip.ronaldiii.site

## Quick Start (Docker)

```bash
cd /root/openshorts
cp .env.example .env
nano .env  # Fill in your API keys
docker compose up -d --build
```

Then setup Nginx and Cloudflare Tunnel as above.

## Ports

| Service  | Container Port | Host Port |
|----------|--------------|-----------|
| Backend  | 8000         | 18731     |
| Frontend | 5173         | 18732     |
| Renderer | 3100         | 3100      |
| Nginx    | 80           | 80        |

## Updating

```bash
cd /root/openshorts
git pull origin feature/script-to-video

# Manual
# Restart backend and frontend terminals

# Docker
docker compose down
docker compose up -d --build
```

## Troubleshooting

- **502 Bad Gateway**: Backend/frontend not running. Check terminals.
- **Cloudflare Tunnel not connecting**: Run `cloudflared tunnel list` to verify tunnel exists.
- **Nginx config error**: Run `nginx -t` to check syntax.
