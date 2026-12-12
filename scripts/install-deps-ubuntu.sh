#!/usr/bin/env bash
# Build dependencies for Ubuntu/Debian (FFmpeg itself is built locally by the engine's build.sh).
set -euo pipefail
sudo apt-get update
sudo apt-get install -y git pkg-config make nasm yasm build-essential \
  libxmp-dev libsdl2-dev libgtk-3-dev libgl1-mesa-dev libasound2-dev
