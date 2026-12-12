#!/usr/bin/env bash
# Build Ikemen GO from the engine submodule and place the binary in game/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENGINE="$ROOT/engine/Ikemen-GO"
[ -f "$ENGINE/go.mod" ] || git -C "$ROOT" submodule update --init --depth 1 engine/Ikemen-GO

# Ikemen GO needs a recent Go (go.mod says 1.27+); let the go command fetch it.
export GOTOOLCHAIN="${GOTOOLCHAIN:-auto}"

case "$(uname -s)" in
  Linux)  TARGET=Linux;  BIN=Ikemen_GO_Linux; OUT=Ikemen_GO ;;
  Darwin) TARGET=MacOS;  BIN=Ikemen_GO_MacOS; OUT=Ikemen_GO ;;
  *)      TARGET=Win64;  BIN=Ikemen_GO.exe;   OUT=Ikemen_GO.exe ;;
esac

( cd "$ENGINE" && ./build/build.sh "$TARGET" )
cp "$ENGINE/$BIN" "$ROOT/game/$OUT"
# bundled runtime libs (FFmpeg/SDL2/libxmp); the binary finds them via rpath
[ -d "$ENGINE/lib" ] && rm -rf "$ROOT/game/lib" && cp -a "$ENGINE/lib" "$ROOT/game/lib"
echo "Built: game/$OUT"
