#!/bin/bash

# Quick sync script

if [ -z "$1" ]; then
    echo "Usage: ./scripts/sync.sh <email> [--full] [--limit N]"
    exit 1
fi

# Activate venv if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run sync
python -m src.main "$@" --sync-only
