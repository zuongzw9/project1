#!/bin/bash
# ==============================================================================
# SNH48 OSINT PORTAL - ORACLE CLOUD ALWAYS FREE PROVISIONING SCRIPT
# Architecture: ARM64 (Ampere A1) | OS: Ubuntu 22.04 / 24.04 LTS
# ==============================================================================

set -e

echo "=== [1/4] Updating Ubuntu Packages ==="
sudo apt update && sudo apt upgrade -y

echo "=== [2/4] Installing Docker & Docker Compose ==="
sudo apt install -y docker.io docker-compose curl git htop ffmpeg
sudo usermod -aG docker $USER

echo "=== [3/4] Configuring Firewall & Iptables for Port 80, 443, 8000 ==="
# Oracle Ubuntu iptables requires explicit flushing or open rules
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 8000 -j ACCEPT

# Save iptables rules permanently
sudo apt install -y iptables-persistent
sudo netfilter-persistent save

echo "=== [4/4] Creating Storage Directories ==="
mkdir -p storage/vods storage/highlights

echo "=============================================================================="
echo "✅ Oracle Cloud Instance is Ready!"
echo "Next steps:"
echo "1. Clone project repo: git clone <YOUR_REPO_URL>"
echo "2. Configure .env file: cp .env.example .env && nano .env"
echo "3. Start all services: docker-compose up -d --build"
echo "=============================================================================="
