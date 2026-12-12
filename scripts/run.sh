#!/usr/bin/env bash
# Run the game from game/ (Ikemen GO resolves data/, chars/, stages/ relative to cwd).
cd "$(dirname "$0")/../game" && exec ./Ikemen_GO "$@"
