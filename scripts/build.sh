#!/usr/bin/env bash
# Build Ikemen GO from the engine submodule and place the binary in game/.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENGINE="$ROOT/engine/Ikemen-GO"
[ -f "$ENGINE/go.mod" ] || git -C "$ROOT" submodule update --init --depth 1 engine/Ikemen-GO

# Ikemen GO needs a recent Go (go.mod says 1.27+); let the go command fetch it.
export GOTOOLCHAIN="${GOTOOLCHAIN:-auto}"

case "$(uname -s)" in
  Linux)  TARGET=Linux;  OUT=Ikemen_GO ;;
  Darwin) TARGET=MacOS;  OUT=Ikemen_GO ;;
  *)      TARGET=Win64;  OUT=Ikemen_GO.exe ;;
esac

( cd "$ENGINE" && ./build/build.sh "$TARGET" )
cp "$ENGINE/bin/$OUT" "$ROOT/game/$OUT"
echo "Built: game/$OUT"
