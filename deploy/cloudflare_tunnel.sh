#!/bin/bash
# ==============================================================================
# SNH48 OSINT PORTAL - CLOUDFLARE TUNNEL (Zero-cost Laptop-as-Server Setup)
# Exposes localhost:8000 securely to the Internet via HTTPS URL
# ==============================================================================

set -e

if ! command -v cloudflared &> /dev/null
then
    echo "cloudflared is not installed. Installing..."
    curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
    sudo dpkg -i cloudflared.deb
    rm cloudflared.deb
fi

echo "Starting Cloudflare Quick Tunnel to localhost:8000..."
echo "Copy the generated https://*.trycloudflare.com URL and paste into frontend VITE_BACKEND_URL"
cloudflared tunnel --url http://localhost:8000
