#!/usr/bin/env bash
# Empacota um AppDir em AppImage. Rode onde houver mksquashfs — no host com
# squashfs-tools instalados, ou dentro de um container (é o que o
# scripts/build-appimage.sh faz quando o host não tem sudo).
#
# Uso: package.sh <AppDir> <destino.AppImage>
set -euo pipefail

APPDIR="${1:?AppDir obrigatório}"
DEST="${2:?destino obrigatório}"
ARCH="${ARCH:-$(uname -m)}"
HERE="$(cd "$(dirname "$0")" && pwd)"

command -v mksquashfs >/dev/null || {
  echo "mksquashfs ausente (instale squashfs-tools)" >&2
  exit 1
}

# O appimagetool é distribuído como AppImage; extraímos em vez de montar
# porque o container costuma vir sem FUSE.
TOOL_DIR="${TMPDIR:-/tmp}/appimagetool.$$"
cleanup() { rm -rf "$TOOL_DIR"; }
trap cleanup EXIT

if [ ! -x "$TOOL_DIR/squashfs-root/usr/bin/appimagetool" ]; then
  mkdir -p "$TOOL_DIR"
  curl -fsSL --retry 3 -o "$TOOL_DIR/appimagetool.AppImage" \
    "https://github.com/AppImage/AppImageKit/releases/download/13/obsolete-appimagetool-x86_64.AppImage"
  chmod +x "$TOOL_DIR/appimagetool.AppImage"
  (cd "$TOOL_DIR" && ./appimagetool.AppImage --appimage-extract >/dev/null 2>&1)
fi

# appimagetool lê o ícone/arquitetura do ambiente.
export ARCH

# Pelo AppRun e não pelo binário direto: o AppRun monta LD_LIBRARY_PATH com
# as libs que acompanham a ferramenta (libglib, pcre…), que numa base mínima
# não estão no sistema — rodar o ELF cru falhava em libglib-2.0.so.0.
TOOL="$TOOL_DIR/squashfs-root/AppRun"

# --no-appstream: não há metadados AppStream e o aviso não vale um abort.
"$TOOL" --no-appstream "$APPDIR" "$DEST"
echo "AppImage gerado: $DEST ($(du -h "$DEST" | cut -f1))"
