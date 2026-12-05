#!/usr/bin/env bash
# Constrói o AppImage do DistroForge GUI.
#
#   bash scripts/build-appimage.sh
#
# Três etapas:
#   1. PyInstaller → pasta com o binário e as libs do Qt (roda no venv);
#   2. montagem do AppDir (binário, catálogo, .desktop, ícone, AppRun);
#   3. empacotamento em AppImage.
#
# A etapa 3 precisa de mksquashfs. Se o host não tiver (sem sudo), o script
# a roda em container — o mesmo contrato dos builders do projeto.
set -euo pipefail
cd "$(dirname "$0")/.."

NAME=DistroForge
ARCH="$(uname -m)"
VERSION="$(sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml)"
APPDIR="dist/$NAME.AppDir"
OUT="dist/$NAME-$VERSION-$ARCH.AppImage"

# No local usamos o venv do projeto; no CI (Actions) não há .venv e o python
# do sistema, com as dependências instaladas, serve.
if [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
else
  PY=python3
fi

"$PY" -c 'import PySide6' 2>/dev/null || {
  echo "PySide6 ausente (uv pip install -e '.[gui]')" >&2; exit 1;
}

echo "==> binário (PyInstaller)"
"$PY" -m PyInstaller --noconfirm --clean --windowed \
  --name "$NAME" --paths src tools/appimage/main.py

echo "==> AppDir"
rm -rf "$APPDIR"
mkdir -p \
  "$APPDIR/usr/lib/$NAME" \
  "$APPDIR/usr/share/distroforge/catalog" \
  "$APPDIR/usr/share/applications" \
  "$APPDIR/usr/share/icons/hicolor/512x512/apps"

cp -a "dist/$NAME/." "$APPDIR/usr/lib/$NAME/"
# O catálogo viaja junto e o AppRun aponta DISTROFORGE_CATALOG para cá — o
# Catalog.locate() não acharia a árvore do repositório dentro da imagem.
cp catalog/*.yaml "$APPDIR/usr/share/distroforge/catalog/"
cp tools/appimage/distroforge.png "$APPDIR/distroforge.png"
cp tools/appimage/distroforge.png "$APPDIR/usr/share/icons/hicolor/512x512/apps/distroforge.png"
cp tools/appimage/distroforge.desktop "$APPDIR/distroforge.desktop"
cp tools/appimage/distroforge.desktop "$APPDIR/usr/share/applications/"
install -m 755 tools/appimage/AppRun "$APPDIR/AppRun"

echo "==> AppImage"
rm -f "$OUT"

if command -v mksquashfs >/dev/null 2>&1; then
  bash tools/appimage/package.sh "$APPDIR" "$OUT"
else
  echo "    mksquashfs ausente — empacotando em container"
  RUNTIME="$(command -v podman || command -v docker)"
  # :Z porque o host pode ter SELinux (o projeto roda em Fedora).
  "$RUNTIME" run --rm \
    -v "$PWD/$APPDIR:/appdir:Z" \
    -v "$PWD/dist:/out:Z" \
    -v "$PWD/tools/appimage:/tools:Z" \
    -e ARCH="$ARCH" \
    -e OUT_NAME="$(basename "$OUT")" \
    debian:trixie-slim \
    bash -c 'set -e
      apt-get update -qq
      apt-get install -y -qq --no-install-recommends squashfs-tools curl ca-certificates file >/dev/null
      bash /tools/package.sh /appdir "/out/$OUT_NAME"'
fi

test -s "$OUT" || { echo "AppImage não foi gerado: $OUT" >&2; exit 1; }
echo "==> pronto: $OUT"
