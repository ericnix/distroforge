r"""Builder Fedora: remasteriza a ISO netinst com o nosso kickstart.

Por que remaster e não um build do zero com o lorax
---------------------------------------------------
O lorax gera o **boot.iso do instalador** (kernel + initrd com o Anaconda +
stage2 + bootloaders + shim) — é a imagem do instalador, não uma "product
media". Quem baixa os pacotes em tempo de instalação é o próprio Anaconda.
Gerar essa ISO do zero significaria recriar o que a Fedora já publica
testado: kernel, initrd, **shim assinado** (Secure Boot), GRUB e o
``.treeinfo`` que aponta os repositórios. Custaria root + loop devices +
minutos de lorax, sem ganho no nosso caso — o que o DistroForge decide
(desktop + apps) vive no **kickstart**, que é injetado como arquivo.

A própria Fedora documenta esse caminho: o `mkksiso` do lorax faz
exatamente ``xorriso -boot_image any replay -map <kickstart>``.

Por que não o `mkksiso` (e o que ele faz no lugar)
--------------------------------------------------
O ``mkksiso`` faria o trabalho chato: editar os quatro ``grub.cfg``,
reconstruir a imagem EFI e aplicar ``implantisomd5``. Só que a etapa da
imagem EFI é o ``mkefiboot``, que roda ``losetup`` — e isso **não funciona
em container rootless**: o ``mknod /dev/loop0`` dá ``EPERM`` dentro do
user namespace mesmo com ``--privileged`` (testado; o ``docker`` rootful
funciona, mas o DistroForge roda em ``podman``). E ``--skip-mkefiboot``
não é saída: sem ele o ``mkksiso`` não emite ``-append_partition 2`` e a
ISO perde o boot UEFI.

Este builder faz o mesmo trabalho com ferramentas que **não precisam de
loop**:

1. ``dd`` extrai a imagem EFI (FAT) direto da partição do El Torito;
2. ``mcopy -o`` do **mtools** edita o ``grub.cfg`` de dentro da FAT — é
   ele que o GRUB do UEFI lê (o ``/EFI/BOOT/grub.cfg`` da árvore é byte a
   byte igual, mas não é o que roda);
3. ``xorriso`` remasteriza: ``-boot_image any replay`` + a FAT como
   partição EFI appended (``-append_partition 2``) + o El Torito apontando
   pra ela (``efi_path=--interval:``) + os ``grub.cfg`` da árvore
   atualizados (``-update``) + o kickstart na raiz (``-map``).

Por que editar a FAT e não só a árvore
--------------------------------------
O caminho de boot do UEFI é: firmware → imagem EFI do El Torito (uma FAT)
→ ``\EFI\BOOT\BOOTX64.EFI`` → ``\EFI\BOOT\grub.cfg`` **de dentro da
FAT**. O ``grub.cfg`` que está na árvore ISO9660 em ``/EFI/BOOT/`` não é
lido nesse caminho — por isso adicionar ``inst.ks=`` só na árvore não
bastaria: o BIOS (que lê ``/boot/grub2/grub.cfg`` da árvore) funcionaria
e o UEFI não.

Fontes: https://weldr.io/lorax/mkksiso.html e o código do mkksiso
(``src/pylorax/cmdline/mkksiso.py``: ``RebuildEFIBoot`` → ``mkefiboot``).
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from ..catalog import Catalog, Resolution
from ..container import container_command, run
from ..i18n import t
from ..profile import Profile
from .base import Builder, BuildResult

# ISO netinst do Fedora (Everything). É a "netinstall": o root só tem o
# kernel/initrd do instalador e o .treeinfo apontando os repositórios — os
# pacotes são baixados na hora. Pinamos a versão exata para o build ser
# reproduzível (a Fedora não publica symlink "current" para release ISO).
BASE_ISO_URL = (
    "https://download.fedoraproject.org/pub/fedora/linux/releases/45/"
    "Everything/x86_64/iso/Fedora-Everything-netinst-x86_64-45-1.4.iso"
)

# Console na serial: é o caminho de automação do E2E (o QEMU roda com
# -display none) e o mesmo critério do builder openSUSE — sem isto o
# kernel não imprime nada em ttyS0 e não há como ver o %pre do kickstart.
KERNEL_ARGS = "console=ttyS0,115200"

IMAGE = "debian:trixie-slim"

# Imagem EFI do El Torito: partição EFI System Partition no GPT (o GUID
# C12A7328-… aparece na ordem mista do GPT como 28732ac1…). É para ela
# que o -append_partition 2 aponta.
EFI_PART_TYPE = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B"

# Os quatro grub.cfg que o Anaconda/GRUB podem ler. O mkksiso edita os
# quatro; nós editamos os que existirem na ISO base (o Fedora 45 tem os
# três abaixo — `boot/grub/grub.cfg` é o legado e não existe mais).
GRUB_CONFIGS = (
    "/boot/grub2/grub.cfg",
    "/EFI/BOOT/grub.cfg",
    "/EFI/BOOT/BOOT.conf",
)

# Addon do Anaconda que dá ao usuário a tela de seleção de apps (sem ele
# eles ficam fixos no %packages). O nome é o do diretório em
# /usr/share/anaconda/addons — é ele que vira o pacote Python importado
# (org_distroforge_apps.tui.spokes.apps).
ADDON_ID = "org_distroforge_apps"

_BUILD_SH = r"""#!/bin/bash
# Gera a ISO DistroForge remasterizando a ISO netinst do Fedora com o
# kickstart que o installer escreveu no overlay.
set -euo pipefail

BASE_ISO="/cache/__CACHE__"
OUT_DIR="/build/out"
ISO_NAME="__ISO_NAME__"
KS_ARGS_EXTRA="__KERNEL_ARGS__"

mkdir -p "$OUT_DIR"
cd /build

# Ferramentas: o debian:trixie-slim não traz xorriso nem mtools. O mtools
# é o ponto deste builder — é ele que edita a imagem EFI sem loop device
# (o caminho que o mkefiboot do mkksiso faz com losetup e que não roda em
# container rootless).
if ! command -v xorriso >/dev/null 2>&1 || ! command -v mcopy >/dev/null 2>&1; then
  echo "instalando ferramentas do build (xorriso, mtools, cpio)..."
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends xorriso mtools curl ca-certificates cpio >/dev/null
fi

if [ ! -f "$BASE_ISO" ]; then
  echo "baixando a ISO base: __URL__"
  curl -fSL --retry 3 -o "$BASE_ISO.part" "__URL__"
  mv "$BASE_ISO.part" "$BASE_ISO"
else
  echo "ISO base em cache: $(du -h "$BASE_ISO" | cut -f1)"
fi

# O volid é o label que o inst.ks=hd:LABEL=... usa para achar o /ks.cfg no
# medium. Sai daí mesmo — trocar o label da ISO sem trocar o inst.ks= (ou
# vice-versa) faria o Anaconda não achar o kickstart.
VOLID=$(xorriso -indev "$BASE_ISO" -pvd_info 2>/dev/null \
  | sed -n 's/^Volume Id *: *//p' | head -1)
if [ -z "$VOLID" ]; then
  echo "ERRO: não achei o volid da ISO base" >&2
  exit 1
fi
# inst.updates= é o caminho oficial do updates.img (mkksiso -u faz o
# mesmo): o dracut espera o device por LABEL e descompacta para /updates.
# A detecção automática em images/updates.img só roda em alguns caminhos
# de montagem do stage2 — não é o caso da netinst.
KS_ARGS="inst.ks=hd:LABEL=$VOLID:/ks.cfg inst.updates=hd:LABEL=$VOLID:/updates.img $KS_ARGS_EXTRA"
echo "volid: $VOLID"
echo "args:  $KS_ARGS"

# --- imagem EFI (FAT) --------------------------------------------------
# O El Torito mede LBA em blocos de 2048 e Ldsiz em blocos de 512; o dd
# trabalha em setores de 512, daí o x4 no skip.
EL_BASE=$(xorriso -indev "$BASE_ISO" -report_el_torito plain 2>/dev/null || true)
EFI_LDSIZ=$(awk '/boot img/ && /UEFI/ {print $(NF-1); exit}' <<<"$EL_BASE")
EFI_LBA=$(awk '/boot img/ && /UEFI/ {print $NF; exit}' <<<"$EL_BASE")
if [ -z "$EFI_LBA" ] || [ -z "$EFI_LDSIZ" ]; then
  echo "ERRO: não achei a imagem EFI no El Torito da ISO base" >&2
  exit 1
fi
echo "imagem EFI: LBA $EFI_LBA (2048) x $EFI_LDSIZ setores (512)"
dd if="$BASE_ISO" of=/tmp/efiboot.img bs=512 skip=$((EFI_LBA * 4)) \
   count="$EFI_LDSIZ" status=none
test -s /tmp/efiboot.img || { echo "ERRO: dd da imagem EFI falhou" >&2; exit 1; }

# O grub.cfg de dentro da FAT é o que o GRUB do UEFI lê. Dois ajustes além
# do inst.ks=, os mesmos que o mkksiso faz com -R: o default "1" é "Test
# this media" (roda rd.live.check, minutos de verificação de mídia) e o
# timeout de 60s atrasa qualquer boot automatizado.
mcopy -i /tmp/efiboot.img ::/EFI/BOOT/grub.cfg /tmp/fat-grub.cfg
sed -i "s|inst.stage2=hd:LABEL=$VOLID|inst.stage2=hd:LABEL=$VOLID $KS_ARGS|g" /tmp/fat-grub.cfg
sed -i 's|^set default="1"$|set default="0"|; s|^set timeout=60$|set timeout=3|' /tmp/fat-grub.cfg
if ! grep -q 'inst\.ks=' /tmp/fat-grub.cfg; then
  echo "ERRO: inst.ks= não entrou no grub.cfg da FAT" >&2
  exit 1
fi
mcopy -o -i /tmp/efiboot.img /tmp/fat-grub.cfg ::/EFI/BOOT/grub.cfg
echo "FAT: $(grep -c 'inst\.ks=' /tmp/fat-grub.cfg) ocorrências de inst.ks="

# --- grub.cfg da árvore (o do BIOS é /boot/grub2/grub.cfg) ---------------
UPDATED=()
for f in __GRUB_CONFIGS__; do
  name=$(echo "$f" | tr '/' '_')
  if xorriso -indev "$BASE_ISO" -osirrox on -extract "$f" "/tmp/tree$name" >/dev/null 2>&1; then
    sed -i "s|inst.stage2=hd:LABEL=$VOLID|inst.stage2=hd:LABEL=$VOLID $KS_ARGS|g" "/tmp/tree$name"
    sed -i 's|^set default="1"$|set default="0"|; s|^set timeout=60$|set timeout=3|' "/tmp/tree$name"
    UPDATED+=(-update "/tmp/tree$name" "$f")
    echo "  $f: $(grep -c 'inst\.ks=' "/tmp/tree$name") inst.ks"
  fi
done

# --- addon do Anaconda (updates.img) --------------------------------------
# O dracut do Anaconda detecta images/updates.img no medium sozinho
# (anaconda_auto_updates) e o unpack_img aceita gzip+cpio — o magic \x1f\x8b
# cai no det_archive, então é cpio|gzip puro: sem loop device e sem root
# (o mkefiboot do mkksiso falharia aqui, EPERM em container rootless).
if [ -d /build/addon ]; then
  (cd /build/addon && find . | cpio -o -H newc --quiet | gzip -9 > /tmp/updates.img)
  echo "updates.img: $(du -h /tmp/updates.img | cut -f1), $(find /build/addon -type f | wc -l) arquivos"
  gzip -t /tmp/updates.img || { echo "ERRO: updates.img corrompido" >&2; exit 1; }
fi

# --- remaster ------------------------------------------------------------
# -append_partition 2 coloca a FAT editada como partição EFI no fim do
# disco (é o que o mkksiso faz) e o efi_path com a sintaxe de intervalo
# faz o El Torito #2 apontar para ela — assim CD e USB leem a mesma FAT.
echo "remasterizando..."
XORRISO_ERR=/tmp/xorriso.err
UPDATES_MAP=()
if [ -f /tmp/updates.img ]; then
  # Na raiz, com o nome updates.img — é o que o inst.updates=hd:LABEL=...:
  # /updates.img procura (mesmo caminho do mkksiso -u).
  UPDATES_MAP=(-map /tmp/updates.img /updates.img)
fi
RC=0
xorriso -indev "$BASE_ISO" -outdev "$OUT_DIR/$ISO_NAME" \
  -boot_image any replay \
  -append_partition 2 __EFI_PART_TYPE__ /tmp/efiboot.img \
  -boot_image any efi_path=--interval:appended_partition_2:all:: \
  "${UPDATED[@]}" \
  -map /build/ks.cfg /ks.cfg \
  "${UPDATES_MAP[@]}" \
  >/dev/null 2>"$XORRISO_ERR" || RC=$?
if [ "$RC" -ne 0 ]; then
  cat "$XORRISO_ERR" >&2
  echo "ERRO: xorriso falhou com código $RC" >&2
  exit "$RC"
fi

# --- guards -------------------------------------------------------------
# Sem as duas entradas El Torito (BIOS e UEFI) a ISO não serve; sem o
# inst.ks= nos três grub.cfgs o Anaconda nunca fica sabendo do kickstart
# (e no UEFI ele nem leria o da árvore, mas o da FAT — daí o check da FAT).
EL_TORITO=$(xorriso -indev "$OUT_DIR/$ISO_NAME" -report_el_torito plain 2>/dev/null || true)
if [[ "$EL_TORITO" != *BIOS* || "$EL_TORITO" != *UEFI* ]]; then
  echo "ERRO: a ISO gerada não tem boot BIOS + UEFI completo" >&2
  printf '%s\n' "$EL_TORITO" >&2
  exit 1
fi
if ! xorriso -indev "$OUT_DIR/$ISO_NAME" -osirrox on -extract /ks.cfg /tmp/ks.chk >/dev/null 2>&1; then
  echo "ERRO: /ks.cfg ausente na ISO gerada" >&2
  exit 1
fi
# O updates.img do addon: sem ele o Anaconda não tem a tela de seleção
# de apps (os apps ficam fixos no kickstart, como antes do addon).
if [ -d /build/addon ]; then
  if ! xorriso -indev "$OUT_DIR/$ISO_NAME" -osirrox on -extract /updates.img /tmp/upd.chk >/dev/null 2>&1; then
    echo "ERRO: /updates.img ausente na ISO gerada" >&2
    exit 1
  fi
  if ! gzip -dc /tmp/upd.chk | cpio -t 2>/dev/null | grep -q "tui/spokes/apps.py"; then
    echo "ERRO: updates.img sem o spoke do addon" >&2
    exit 1
  fi
  if ! grep -q 'inst\.updates=' "/tmp/fat-grub.cfg"; then
    echo "ERRO: inst.updates= não entrou no grub.cfg da FAT" >&2
    exit 1
  fi
fi
for f in /boot/grub2/grub.cfg /EFI/BOOT/grub.cfg; do
  if ! xorriso -indev "$OUT_DIR/$ISO_NAME" -osirrox on -extract "$f" "/tmp/chk$(echo "$f" | tr '/' '_')" >/dev/null 2>&1 \
     || ! grep -q 'inst\.ks=' "/tmp/chk$(echo "$f" | tr '/' '_')"; then
    echo "ERRO: $f sem inst.ks= na ISO gerada" >&2
    exit 1
  fi
done
# A FAT que o UEFI lê: lê de volta do El Torito #2 da ISO gerada.
OUT_LDSIZ=$(awk '/boot img/ && /UEFI/ {print $(NF-1); exit}' <<<"$EL_TORITO")
OUT_LBA=$(awk '/boot img/ && /UEFI/ {print $NF; exit}' <<<"$EL_TORITO")
dd if="$OUT_DIR/$ISO_NAME" of=/tmp/out-efi.img bs=512 skip=$((OUT_LBA * 4)) \
   count="$OUT_LDSIZ" status=none
mcopy -i /tmp/out-efi.img ::/EFI/BOOT/grub.cfg /tmp/out-fat.cfg 2>/dev/null || {
  echo "ERRO: não li o grub.cfg da FAT da ISO gerada" >&2; exit 1; }
if ! grep -q 'inst\.ks=' /tmp/out-fat.cfg; then
  echo "ERRO: a FAT do El Torito da ISO gerada não tem inst.ks=" >&2
  exit 1
fi
echo "guards: OK (El Torito BIOS+UEFI, /ks.cfg, inst.ks= nos grub.cfgs e na FAT, /updates.img + inst.updates= do addon)"

echo "ISO gerada:"
ls -lh "$OUT_DIR"
"""


class LoraxBuilder(Builder):
    """Remasteriza a ISO netinst do Fedora com o kickstart do overlay."""

    name = "lorax"

    @staticmethod
    def cache_dir() -> Path:
        """Cache da ISO base — montado no container como /cache."""
        root = os.environ.get("DISTROFORGE_CACHE") or (
            Path.home() / ".cache" / "distroforge"
        )
        return Path(root).expanduser() / "fedora"

    def prepare(
        self,
        profile: Profile,
        resolution: Resolution,
        catalog: Catalog,
        workdir: Path,
        overlay: Path,
    ) -> list[Path]:
        written: list[Path] = []

        # O overlay NUNCA entra na árvore do live: o squashfs da ISO oficial
        # é selado. O que o Anaconda lê é o /ks.cfg na raiz do medium, então
        # só o kickstart viaja — e viaja como arquivo mapeado na raiz.
        source = overlay / "ks.cfg"
        if not source.is_file():
            raise FileNotFoundError(
                t("builders.lorax.missing_kickstart", name=source.name)
            )
        written.append(
            self._write(workdir / "ks.cfg", source.read_text(encoding="utf-8"))
        )

        # Addon do Anaconda: a árvore do pacote Python + o apps.json gerado
        # do catálogo (disponíveis na base + defaults do perfil). No build
        # isso vira o updates.img mapeado em images/updates.img.
        written.extend(self._prepare_addon(workdir, resolution, catalog))

        # O nome do cache é o basename da URL: cada versão pinada tem o seu
        # próprio cache, então trocar a URL (uma nova release) não reaproveita
        # a ISO antiga — ao contrário de um nome fixo.
        url = BASE_ISO_URL
        script = (
            _BUILD_SH.replace("__URL__", url)
            .replace("__CACHE__", url.rsplit("/", 1)[-1])
            .replace("__ISO_NAME__", profile.iso_name)
            .replace("__KERNEL_ARGS__", KERNEL_ARGS)
            .replace("__EFI_PART_TYPE__", EFI_PART_TYPE)
            .replace("__GRUB_CONFIGS__", " ".join(GRUB_CONFIGS))
        )
        written.append(self._write(workdir / "build.sh", script, executable=True))
        return written

    def _prepare_addon(
        self, workdir: Path, resolution: Resolution, catalog: Catalog
    ) -> list[Path]:
        """Copia o addon do Anaconda e gera o apps.json do perfil.

        A árvore vai para ``workdir/addon/usr/share/anaconda/addons/<id>/``
        — é a que o ``updates.img`` carrega em ``/updates`` no instalador,
        de onde o Anaconda importa o spoke (o /usr/bin/anaconda põe
        ``ADDON_PATHS`` no sys.path).
        """
        addon_root = Path(__file__).resolve().parent.parent / "addons" / ADDON_ID
        if not addon_root.is_dir():
            raise FileNotFoundError(
                t("builders.lorax.missing_addon", name=str(addon_root))
            )

        tree = (
            workdir / "addon" / "usr" / "share" / "anaconda" / "addons" / ADDON_ID
        )
        tree.mkdir(parents=True, exist_ok=True)
        written: list[Path] = []
        for src in sorted(addon_root.rglob("*.py")):
            rel = src.relative_to(addon_root)
            dst = tree / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            written.append(self._write(dst, src.read_text(encoding="utf-8")))

        # O catálogo do addon: apps disponíveis nesta base, com os packages
        # da base (nomes verificados no primary.xml — não copiar de outro
        # distro) e o default = o que o perfil pediu.
        chosen = set(resolution.app_ids)
        apps = [
            {
                "id": item.id,
                "label": item.label,
                "category": item.category or "",
                "packages": item.packages(resolution.base.id),
                "default": item.id in chosen,
            }
            for item in catalog.apps_for(resolution.base.id)
        ]
        payload = json.dumps({"apps": apps}, indent=2, ensure_ascii=False) + "\n"
        written.append(self._write(tree / "apps.json", payload))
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
