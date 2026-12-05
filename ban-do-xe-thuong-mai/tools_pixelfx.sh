#!/usr/bin/env bash
# Đóng gói thư viện pixelfx (MIT, patch-gg/pixelfx) cho bản đồ: chỉ lõi + 3 hiệu ứng dùng trong fx.js.
# Dùng: bash tools_pixelfx.sh <thư mục pixelfx đã clone>   →   vendor/pixelfx-dac.min.js (biến toàn cục PixelFX)
set -euo pipefail
SRC=$(realpath "${1:?thiếu đường dẫn pixelfx}"); HERE=$(cd "$(dirname "$0")" && pwd)
ENTRY=$(mktemp -d)/entry.mjs
cat > "$ENTRY" <<JS
export { createFrame, clearFrame, createFx, composite } from "$SRC/src/core/index.js";
export * as burst from "$SRC/src/fx/pickups/collect-burst.js";
export * as firework from "$SRC/src/fx/explosions/firework-burst.js";
export * as dissolve from "$SRC/src/fx/transitions/pixel-dissolve.js";
JS
"$HERE/node_modules/.bin/esbuild" "$ENTRY" --bundle --format=iife --global-name=PixelFX --minify --charset=utf8 --log-level=warning \
  --banner:js="/* pixelfx $(git -C "$SRC" rev-parse --short HEAD) | MIT (c) 2026 Patch, (c) 2026 Hugo Duprez | https://github.com/patch-gg/pixelfx */" \
  --outfile="$HERE/vendor/pixelfx-dac.min.js"
ls -l "$HERE/vendor/pixelfx-dac.min.js"
