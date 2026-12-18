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
3. escolhe a ISO base conforme ``offline_fallback`` (ver
   ``base_iso_url``) e baixa uma vez só, em cache
   (``~/.cache/distroforge/opensuse``).

Por que a ISO base muda com o ``offline_fallback``
--------------------------------------------------
As duas ISOs são instaladores do Agama, mas só a **offline** traz o
repositório do produto embutido em ``/install``:

* ``minimal`` → ``TW-offline-installer-x86_64.iso`` (4,5 GiB): o Agama
  acha o repositório do medium sozinho (``run/initramfs/live/install`` →
  alias ``Installation``) e instala sem rede. É o que cumpre a promessa
  "sem rede a instalação não aborta" — o Agama **não** tem
  ``skip_if_no_internet``, então sem um repositório local o install falharia
  no meio;
* ``none`` → ``agama-installer.x86_64-openSUSE.iso`` (877 MiB, sem
  ``/install``): sem rede o install falha com erro visível, que é
  exatamente o que ``none`` pede.

Fontes: https://news.opensuse.org/2026/11/09/agama-is-coming-to-tw e o
código do Agama (``rust/agama-software/src/service.rs`` e
``model/state.rs``), comentados nas constantes abaixo.
"""

from __future__ import annotations

import os
from pathlib import Path

from ..catalog import Catalog, Resolution
from ..container import container_command, run
from ..i18n import t
from ..profile import Profile
from .base import Builder, BuildResult

# ISO do instalador Agama (Tumbleweed) — a "netinstall": o root só tem
# BOOT/EFI, nenhum repositório, então o install baixa tudo da rede. O
# sufixo "-openSUSE" é um symlink para a snapshot corrente — pinamos a
# versão para o build ser reproduzível.
BASE_ISO_URL = (
    "https://download.opensuse.org/tumbleweed/appliances/iso/"
    "agama-installer.x86_64-openSUSE.iso"
)

# ISO *offline* do Tumbleweed (o "TW-offline-installer"): o mesmo Agama
# (o grub.cfg dela é byte a byte o da netinstall — md5 856430045ac19589…)
# com o repositório do produto embutido em /install (4.469 pacotes,
# ~4,5 GiB / 4,83 GB). O Agama procura esse diretório sozinho
# (LIVE_REPO_DIR = "run/initramfs/live/install", alias "Installation",
# em rust/agama-software/src/service.rs) e o `build_repositories`
# (model/state.rs) mantém os repositórios do produto só se estiverem
# acessíveis — ou seja, sem rede o install sai do cache do medium, com
# rede os dois se somam. Verificado nesta ISO: `patterns-kde-kde`,
# `MozillaFirefox` e `git` (o que o nosso perfil pede) estão no cache;
# apps fora dele (chromium, mpv, htop…) só instalam com rede.
# Anúncio oficial: https://news.opensuse.org/2026/11/09/agama-is-coming-to-tw
OFFLINE_ISO_URL = (
    "https://download.opensuse.org/tumbleweed/iso/TW-offline-installer-x86_64.iso"
)

# Nome de cada ISO no cache. Precisa ser distinto: o build.sh baixa uma vez
# e reusa, então trocar o offline_fallback sem trocar o nome devolveria a
# ISO antiga (o build "minimal" sairia sem o /install e falharia sem rede).
# O nome da netinstall é o histórico — quem já baixou não baixa de novo.
_ISO_CACHE = {
    BASE_ISO_URL: "agama-installer.iso",
    OFFLINE_ISO_URL: "TW-offline-installer.iso",
}


def base_iso_url(profile: Profile) -> str:
    """ISO base conforme o contrato de ``offline_fallback``.

    * ``minimal`` → ISO offline com repositório no medium: sem rede o
      Agama instala do próprio medium (a instalação não aborta);
    * ``none``    → ISO netinstall: sem rede o install falha visível.
    """
    if profile.offline_fallback == "minimal":
        return OFFLINE_ISO_URL
    return BASE_ISO_URL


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
# escrito no prepare(), onde já temos o profile para resolver a URL da ISO
# base (offline_fallback), o nome do cache e o nome final da ISO.
_BUILD_SH = r"""#!/bin/bash
# Gera a ISO DistroForge remasterizando a ISO oficial do Agama.
# Roda em container: raiz em /build, ISO base em cache (/cache).
set -euo pipefail

BASE_ISO="/cache/__CACHE__"
OUT_DIR="/build/out"
GRUB_TMP="/tmp/grub.cfg"
ISO_NAME="__ISO_NAME__"

mkdir -p "$OUT_DIR"
cd /build

  # Ferramentas do build: o debian:trixie-slim não traz nem curl nem xorriso,
  # e instala ANTES do download — o curl só é usado no ramo do cache vazio,
  # e o build passou a falhar em "curl: command not found" justamente quando
  # uma ISO nova (nome de cache distinto) precisou ser baixada.
  if ! command -v curl >/dev/null 2>&1 || ! command -v xorriso >/dev/null 2>&1; then
    echo "instalando ferramentas do build (curl, xorriso)..."
    apt-get update -qq
    apt-get install -y -qq --no-install-recommends xorriso curl ca-certificates >/dev/null
  fi

if [ ! -f "$BASE_ISO" ]; then
  echo "baixando a ISO base: __URL__"
  curl -fSL --retry 3 -o "$BASE_ISO.part" "__URL__"
  mv "$BASE_ISO.part" "$BASE_ISO"
else
  echo "ISO base em cache: $(du -h "$BASE_ISO" | cut -f1)"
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

# O -boot_image any replay reabilita as imagens El Torito da ISO base
# quando elas são arquivos no ISO9660 (ou partições no fim do disco —
# é o caso da ISO net do Agama). A ISO offline do Tumbleweed guarda a
# imagem EFI como partição GPT escondida ANTES da área de dados: o
# replay não consegue reabilitá-la ("Cannot enable EL Torito boot image
# #2 ... not a data file") e a ISO gerada sai sem boot UEFI — só o
# BIOS. Nesse caso materializamos a ESP com dd e apontamos o El Torito
# pra ela com -boot_image any efi_path, a mesma técnica do mkksiso do
# lorax. Sem loop device: o container não tem, e o dd não precisa.
gera_iso() { # $@ = extras do xorriso
  rm -f "$OUT_DIR"/*.iso
  xorriso -indev "$BASE_ISO" -outdev "$OUT_DIR/$ISO_NAME" \
    -boot_image any replay \
    "$@" \
    -map "$GRUB_TMP" "__GRUB_CFG__" \
    -map "/build/autoinst.json" "__PROFILE__" \
    >/dev/null 2>/tmp/xorriso.err
}

# O SORRY 32 com esta mensagem é o caso conhecido da imagem EFI
# hidden — ele é corrigido pelo efi_path; qualquer outro código ou
# mensagem é erro de verdade.
falha_grave() { # $1 = código de saída do xorriso
  [ "$1" -eq 0 ] && return 1
  [ "$1" -eq 32 ] && grep -q 'Cannot enable EL Torito boot image' /tmp/xorriso.err && return 1
  return 0
}

RC=0
gera_iso || RC=$?
if falha_grave "$RC"; then
  cat /tmp/xorriso.err >&2
  echo "ERRO: xorriso falhou com código $RC" >&2
  exit "$RC"
fi

# Relatório El Torito da ISO gerada; vazio se a leitura falhar.
EL_TORITO=$(xorriso -indev "$OUT_DIR/$ISO_NAME" -report_el_torito plain 2>/dev/null || true)

if [[ "$EL_TORITO" != *UEFI* ]]; then
  echo "imagem EFI hidden na ISO base — materializando a ESP e refazendo"
  # O El Torito mede LBA em blocos de 2048 e Ldsiz em blocos de 512;
  # o dd trabalha em setores de 512, daí o x4 no skip.
  EL_BASE=$(xorriso -indev "$BASE_ISO" -report_el_torito plain 2>/dev/null || true)
  EFI_LDSIZ=$(awk '/boot img/ && /UEFI/ {print $(NF-1); exit}' <<<"$EL_BASE")
  EFI_LBA=$(awk '/boot img/ && /UEFI/ {print $NF; exit}' <<<"$EL_BASE")
  if [ -z "$EFI_LBA" ] || [ -z "$EFI_LDSIZ" ]; then
    echo "ERRO: não achei a imagem EFI no El Torito da ISO base" >&2
    exit 1
  fi
  echo "  imagem EFI: LBA $EFI_LBA (2048) x $EFI_LDSIZ setores (512)"
  dd if="$BASE_ISO" of=/tmp/efiboot.img bs=512 skip=$((EFI_LBA * 4)) \
     count="$EFI_LDSIZ" status=none
  test -s /tmp/efiboot.img || { echo "ERRO: dd da ESP falhou" >&2; exit 1; }

  RC=0
  gera_iso -map /tmp/efiboot.img /boot/x86_64/loader/efiboot.img \
           -boot_image any efi_path=/boot/x86_64/loader/efiboot.img || RC=$?
  if falha_grave "$RC"; then
    cat /tmp/xorriso.err >&2
    echo "ERRO: xorriso falhou com código $RC" >&2
    exit "$RC"
  fi
  EL_TORITO=$(xorriso -indev "$OUT_DIR/$ISO_NAME" -report_el_torito plain 2>/dev/null || true)
fi

test -s "$OUT_DIR/$ISO_NAME" || { echo "ERRO: xorriso não gerou a ISO" >&2; exit 1; }

# Guard: sem as duas entradas El Torito (BIOS e UEFI) a ISO não serve —
# foi exatamente o bug que o efi_path acima resolve.
if [[ "$EL_TORITO" != *BIOS* || "$EL_TORITO" != *UEFI* ]]; then
  echo "ERRO: a ISO gerada não tem boot BIOS + UEFI completo" >&2
  printf '%s\n' "$EL_TORITO" >&2
  exit 1
fi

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

        # A ISO base depende do offline_fallback: `minimal` baixa a offline
        # (com o repositório em /install, instala sem rede) e `none` a
        # netinstall (sem rede o install falha visível). Cache por ISO, para
        # um build não reaproveitar o arquivo do outro.
        url = base_iso_url(profile)
        script = (
            _BUILD_SH.replace("__URL__", url)
            .replace("__CACHE__", _ISO_CACHE[url])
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
