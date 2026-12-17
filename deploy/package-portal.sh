#!/bin/bash
# Build an allowlisted source archive without local settings, build outputs or user data.
set -eu
cd "$(dirname "$0")/.."
tar --exclude='__pycache__' --exclude='.env*' --exclude='*.jsonl' -czf "${1:-portal48-vps.tar.gz}" \
  deploy/portal.yml deploy/portal.Dockerfile deploy/portal.Dockerfile.dockerignore \
  deploy/check_portal.py deploy/PORTAL.md docs/independent-portal.md \
  backend_api/{app,requirements.txt,main.py} \
  frontend/{index.html,*.config.*,tsconfig*.json,package*.json,src} \
  supabase/migrations/00002_public_broadcasts.sql
