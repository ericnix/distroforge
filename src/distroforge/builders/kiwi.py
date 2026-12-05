"""Builder openSUSE: remasteriza a ISO do Agama com o nosso perfil.

Por que remaster e não um build KIWI do zero
--------------------------------------------
O KIWI-NG gera a **live ISO do instalador**, não uma "product media" — quem
baixa os pacotes em tempo de instalação é o instalador (Agama aqui, o
Calamares nas outras bases). Gerar uma ISO netinstall openSUSE do zero com
KIWI significa recriar o que a openSUSE já publica testado: o kernel, o
initrd, o **shim assinado** (Secure Boot) e o GRUB, mais os serviços do
Agama habilitados no ``config.sh`` oficial. Custaria root + loop devices +
~25 GiB e falharia no bootloader fora de VM, sem ganho no nosso caso — o que
o DistroForge decide (produto, desktop, apps) vive no **perfil JSON**, que é
injetado como arquivo.

A própria openSUSE documenta esse caminho (``agama-iso-builder`` faz
exatamente isto): ``xorriso -boot_image any replay -map <perfil> /autoinst.json``.

O que este builder faz
----------------------
1. copia o ``autoinst.json`` do overlay para a raiz da ISO — é de lá que o
   autoinstallador procura (``file:///run/initramfs/live/autoinst.json``);
2. seta ``live_options`` no ``grub.cfg``: as entradas ``linux`` do menu já
   expandem ``${live_options}``, então um único ``set`` alimenta todas
   (é o mesmo mecanismo que o menu usa para a senha do live);
3. baixa a ISO oficial uma vez só, em cache (``~/.cache/distroforge/opensuse``).
"""

from __future__ import annotations

import os
from pathlib import Path

from ..catalog import Catalog, Resolution
from ..container import container_command, run
from ..i18n import t
from ..profile import Profile
from .base import Builder, BuildResult

# ISO do instalador Agama (Tumbleweed). O sufixo "-openSUSE" é um symlink
# para a snapshot corrente — pinamos a versão para o build ser reproduzível.
BASE_ISO_URL = (
    "https://download.opensuse.org/tumbleweed/appliances/iso/"
    "agama-installer.x86_64-openSUSE.iso"
)
IMAGE = "debian:trixie-slim"
GRUB_CFG = "/boot/grub2/grub.cfg"
PROFILE_IN_ISO = "/autoinst.json"

# Instalação não-interativa: o perfil vem do medium, e sem self-update a ISO
# não muda no meio do teste (reprodutibilidade do E2E).
#
# O console na serial é o caminho de automação — o ponteiro do QEMU não
# entrega eventos ao Xorg nesta live (mesmo diagnóstico do Calamares), então
# quem dirige o Agama fala com a CLI/API via ttyS0, não com mouse.
#
# `live.password` entrega o root no live: o perfil do kiwi nasce com
# `password="!*"` (bloqueado) e o `live-password.service` aplica esta senha
# vinda do kernel cmdline. É o mesmo mecanismo do hiddenentry "Set Live
# system password" do menu — só que aqui fica fixa e junto com os outros
# parâmetros, porque esse hiddenentry SOBRESCREVE `live_options` inteiro e
# perderia o inst.auto.
LIVE_OPTIONS = (
    "inst.auto=file:///run/initramfs/live/autoinst.json "
    "inst.self_update=0 "
    "console=ttyS0,115200 "
    "live.password=distroforge"
)

# Placeholder que não colide com as chaves do bash em ${...}: o build.sh é
# escrito no prepare(), onde já temos o profile para resolver a URL e o nome
# final da ISO.
_BUILD_SH = r"""#!/bin/bash
# Gera a ISO DistroForge remasterizando a ISO oficial do Agama.
# Roda em container: raiz em /build, ISO base em cache (/cache).
set -euo pipefail

BASE_ISO="/cache/agama-installer.iso"
OUT_DIR="/build/out"
GRUB_TMP="/tmp/grub.cfg"
ISO_NAME="__ISO_NAME__"

mkdir -p "$OUT_DIR"
cd /build

if [ ! -f "$BASE_ISO" ]; then
  echo "baixando a ISO base do Agama..."
  curl -fSL --retry 3 -o "$BASE_ISO.part" "__URL__"
  mv "$BASE_ISO.part" "$BASE_ISO"
else
  echo "ISO base em cache: $(du -h "$BASE_ISO" | cut -f1)"
fi

# xorriso não vem numa base mínima; instala uma vez por build.
if ! command -v xorriso >/dev/null 2>&1; then
  echo "instalando xorriso..."
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends xorriso curl >/dev/null
fi

echo "extraindo o grub.cfg da ISO base..."
xorriso -indev "$BASE_ISO" -osirrox on \
  -extract "__GRUB_CFG__" "$GRUB_TMP" >/dev/null 2>&1
test -s "$GRUB_TMP" || { echo "ERRO: extração do grub.cfg falhou" >&2; exit 1; }

# Em BIOS o menu põe "Boot from Hard Disk" na posição 0 (um disco vazio não
# tem o que bootar) e em UEFI esse bloco nem existe — então um default
# numérico serviria para uma plataforma só. Escolhemos pelo título, que é o
# mesmo nas duas; se a openSUSE renomear a entrada, o guard falha o build em
# vez de gerar uma ISO que tenta bootar o disco vazio.
if ! grep -q 'set default="Install openSUSE' "$GRUB_TMP"; then
  sed -i 's|^set default=0$|set default="Install openSUSE (x86_64)"|' "$GRUB_TMP"
fi
grep -q 'set default="Install openSUSE' "$GRUB_TMP" || {
  echo "ERRO: não injetei o default do GRUB (esperava 'set default=0')" >&2
  exit 1
}

# As entradas do menu já expandem ${live_options}; um único set alimenta o
# boot inteiro — é o mesmo mecanismo que o menu usa para a senha do live.
# A guarda é por `inst.auto=`, não pela variável: o grub.cfg original já
# contém "set live_options=" dentro do hiddenentry da senha do live, e uma
# guarda por nome de variável faria o sed nunca rodar.
if ! grep -q 'inst\.auto=' "$GRUB_TMP"; then
  sed -i 's|^set timeout=60$|set timeout=60\nset live_options="__OPTIONS__"|' "$GRUB_TMP"
fi
grep -q 'inst\.auto=' "$GRUB_TMP" || {
  echo "ERRO: não injetei live_options (procurava 'set timeout=60' no grub.cfg)" >&2
  exit 1
}

echo "gerando a ISO remasterizada..."
rm -f "$OUT_DIR"/*.iso
xorriso -indev "$BASE_ISO" -outdev "$OUT_DIR/$ISO_NAME" \
  -boot_image any replay \
  -map "$GRUB_TMP" "__GRUB_CFG__" \
  -map "/build/autoinst.json" "__PROFILE__" \
  >/dev/null

test -s "$OUT_DIR/$ISO_NAME" || { echo "ERRO: xorriso não gerou a ISO" >&2; exit 1; }
echo "ISO gerada:"
ls -lh "$OUT_DIR"
"""


class KiwiBuilder(Builder):
    name = "kiwi"

    @staticmethod
    def cache_dir() -> Path:
        """Cache da ISO base — montado no container como /cache."""
        root = os.environ.get("DISTROFORGE_CACHE") or (
            Path.home() / ".cache" / "distroforge"
        )
        return Path(root).expanduser() / "opensuse"

    def prepare(
        self,
        profile: Profile,
        resolution: Resolution,
        catalog: Catalog,
        workdir: Path,
        overlay: Path,
    ) -> list[Path]:
        written: list[Path] = []

        # O overlay NUNCA entra na árvore do live: o squashfs da ISO oficial é
        # selado e reescrevê-lo exigiria reconstruir o meio inteiro. O que o
        # Agama lê é a raiz do medium, então só o perfil viaja.
        source = overlay / "autoinst.json"
        if not source.is_file():
            raise FileNotFoundError(
                t("builders.kiwi.missing_autoinst", name=source.name)
            )
        written.append(
            self._write(workdir / "autoinst.json", source.read_text(encoding="utf-8"))
        )

        script = (
            _BUILD_SH.replace("__URL__", BASE_ISO_URL)
            .replace("__GRUB_CFG__", GRUB_CFG)
            .replace("__PROFILE__", PROFILE_IN_ISO)
            .replace("__OPTIONS__", LIVE_OPTIONS)
            .replace("__ISO_NAME__", profile.iso_name)
        )
        written.append(self._write(workdir / "build.sh", script, executable=True))
        return written

    def build(
        self,
        profile: Profile,
        workdir: Path,
        *,
        dry_run: bool = False,
        on_line=None,
    ) -> BuildResult:
        cache = self.cache_dir()
        cache.mkdir(parents=True, exist_ok=True)
        command = container_command(
            IMAGE,
            workdir,
            "build.sh",
            extra_args=["-v", f"{cache}:/cache:Z"],
        )
        log = workdir / "build.log"
        if dry_run:
            return BuildResult(workdir=workdir, command=command, dry_run=True)

        code = run(command, log, on_line=on_line)
        iso = workdir / "out" / profile.iso_name
        return BuildResult(
            workdir=workdir,
            command=command,
            log=log,
            iso=iso if iso.is_file() else None,
            returncode=code,
        )
