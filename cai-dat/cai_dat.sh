#!/usr/bin/env bash
# Cài kỹ năng "ve-ban-ve-ket-cau" cho Claude Code trên macOS/Linux.
# Chạy: bash cai-dat/cai_dat.sh   (từ thư mục đã giải nén)
set -euo pipefail

GOC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NGUON="$GOC/.claude/skills/ve-ban-ve-ket-cau"
DICH="$HOME/.claude/skills/ve-ban-ve-ket-cau"

echo "== Cài kỹ năng vẽ bản vẽ kết cấu cho Claude Code =="
[ -f "$NGUON/SKILL.md" ] || { echo "LỖI: không thấy $NGUON/SKILL.md — hãy giải nén đủ file zip."; exit 1; }

# 1. Chép skill (sao lưu bản cũ nếu có, không ghi đè)
mkdir -p "$HOME/.claude/skills"
if [ -e "$DICH" ]; then
  mkdir -p "$HOME/.claude/skills-sao-luu"
  BAK="$HOME/.claude/skills-sao-luu/ve-ban-ve-ket-cau-$(date +%Y%m%d%H%M%S)"
  mv "$DICH" "$BAK"
  echo "Đã sao lưu bản cũ: $BAK"
fi
cp -R "$NGUON" "$DICH"
echo "[1/3] Đã chép skill vào $DICH"

# 2. Thư viện Python miễn phí
PY="$(command -v python3 || command -v python || true)"
[ -n "$PY" ] || { echo "LỖI: chưa có Python 3. Cài tại https://www.python.org/downloads/ rồi chạy lại."; exit 1; }
LIBS="ezdxf matplotlib imageio-ffmpeg"
"$PY" -m pip install --user --quiet $LIBS 2>/dev/null \
  || "$PY" -m pip install --quiet $LIBS 2>/dev/null \
  || "$PY" -m pip install --user --break-system-packages --quiet $LIBS
echo "[2/3] Đã cài thư viện ezdxf, matplotlib, imageio-ffmpeg"

# 3. Chạy thử: vẽ hố ga mẫu rồi tự rà soát
TMP="$(mktemp -d)"
"$PY" "$DICH/scripts/ve_ho_ga.py" --ten THU --thu-muc "$TMP" >/dev/null
if "$PY" "$DICH/scripts/kiem_tra_ban_ve.py" "$TMP/THU_NHAP.dxf" --ty-le 25 \
     --bang-thep "$TMP/THU_thong_ke_thep.csv" >/dev/null; then
  echo "[3/3] Chạy thử: vẽ hố ga mẫu + tự rà soát ĐẠT"
else
  echo "[3/3] CẢNH BÁO: chạy thử chưa đạt — gửi ảnh màn hình này cho Claude"; exit 1
fi
rm -rf "$TMP"

echo
echo "XONG. Mở Claude Code và gõ:  /ve-ban-ve-ket-cau"
