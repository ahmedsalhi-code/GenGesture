#!/usr/bin/env bash
# GestureDeck Setup Script
# Run: bash setup.sh

set -e

echo "=============================================="
echo "  GestureDeck v1.0 — Environment Setup"
echo "=============================================="

# Check Python version
PY=$(python3 --version 2>&1 | awk '{print $2}')
MAJOR=$(echo "$PY" | cut -d. -f1)
MINOR=$(echo "$PY" | cut -d. -f2)

if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]; }; then
  echo "ERROR: Python 3.10+ required. Found: $PY"
  exit 1
fi
echo "✅ Python $PY"

# Create and activate virtual environment
if [ ! -d "venv" ]; then
  echo "→ Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null || true
echo "✅ Virtual environment ready"

# Upgrade pip
pip install --upgrade pip -q

# Install dependencies
echo "→ Installing dependencies..."
pip install -r requirements.txt -q
echo "✅ Dependencies installed"

echo ""
echo "=============================================="
echo "  Setup Complete!"
echo ""
echo "  To run GestureDeck:"
echo "    source venv/bin/activate"
echo "    python main.py          # terminal + overlay"
echo "    python launch_gui.py    # with config panel"
echo ""
echo "  To run tests:"
echo "    python -m pytest tests/ -v"
echo "=============================================="
