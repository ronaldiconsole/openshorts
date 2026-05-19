#!/bin/bash
# OpenShorts VPS Setup Script
# Usage: bash deploy/setup.sh

set -e

echo "=== OpenShorts VPS Setup ==="

# 1. Install Nginx
echo "[1/5] Installing Nginx..."
apt-get update -qq
apt-get install -y -qq nginx

# 2. Copy Nginx config
echo "[2/5] Configuring Nginx..."
cp deploy/nginx-openshorts.conf /etc/nginx/sites-available/openshorts
ln -sf /etc/nginx/sites-available/openshorts /etc/nginx/sites-enabled/openshorts
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx
systemctl enable nginx

# 3. Install Node.js (if not present)
if ! command -v node &> /dev/null; then
    echo "[3/5] Installing Node.js..."
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
    apt-get install -y -qq nodejs
else
    echo "[3/5] Node.js already installed: $(node --version)"
fi

# 4. Setup .env
if [ ! -f .env ]; then
    echo "[4/5] Creating .env from template..."
    cp .env.example .env
    echo ">>> Edit .env with your API keys: nano .env"
else
    echo "[4/5] .env already exists"
fi

# 5. Install frontend deps
echo "[5/5] Installing frontend dependencies..."
cd dashboard && npm install && cd ..

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "  1. Edit .env with your API keys:  nano .env"
echo "  2. Start backend:                 source .venv/bin/activate && python app.py"
echo "  3. Start frontend:                cd dashboard && npm run dev -- --port 18732"
echo "  4. Setup Cloudflare Tunnel:"
echo "     cloudflared tunnel login"
echo "     cloudflared tunnel create openshorts"
echo "     cloudflared tunnel route dns openshorts clip.ronaldiii.site"
echo "     cloudflared tunnel run openshorts"
echo ""
echo "Access: https://clip.ronaldiii.site"
