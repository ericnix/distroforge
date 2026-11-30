"""Adapter do Agama — o instalador do openSUSE (substituiu o YaST).

O Agama não tem "módulos" como o Calamares: ele recebe um **perfil JSON**
(e aceita Jsonnet, que é um superset). O perfil pode ser:

* carregado na inicialização por ``inst.auto=<url>`` — é o caminho que
  usamos, apontando para o arquivo injetado na raiz do medium;
* gerado/carregado depois pela CLI (``agama config load``) ou pela API HTTP.

O que decidimos aqui é o equivalente ao que o usuário escolhe na UI do
DistroForge: **qual produto instalar** e **qual desktop + apps entram**.
O resto (idioma, usuário, particionamento) fica para o instalador perguntar
— mesmo comportamento do Calamares, cujo wizard pede usuário e mostra a
página de partições. Por isso o perfil é *parcial*: o mínimo absoluto do
Agama é ``product`` + (``root`` ou ``user``), e sem credencial pré-fixada
ele pergunta em vez de travar.

Fontes (a estrutura abaixo é a dos exemplos versionados upstream, em
``rust/share/examples/profile_tw.json``):
  https://agama-project.github.io/docs/user/reference/profile
  https://agama-project.github.io/docs/overview/unattended
"""

from __future__ import annotations

import json
from pathlib import Path

from ..catalog import Catalog, Resolution
from ..profile import Profile
from .base import Installer

# O Agama usa o **id do produto**, não o nome do repositório nem o codename
# que o perfil neutro carrega em `variant`. Os três são os que a ISO do
# Agama consegue instalar; qualquer outro variant cai no capitalize() e o
# `agama config validate` reclama antes do install.
PRODUCT_IDS: dict[str, str] = {
    "tumbleweed": "Tumbleweed",
    "leap": "Leap",
    "microos": "MicroOS",
}


def product_id(variant: str, codename: str) -> str:
    """Mapeia o variant do perfil (ou o codename da base) para o id do Agama."""
    key = (variant or codename or "").strip()
    if key in PRODUCT_IDS:
        return PRODUCT_IDS[key]
    if key.lower() in PRODUCT_IDS:
        return PRODUCT_IDS[key.lower()]
    return key.capitalize() or "Tumbleweed"


def split_software(resolution: Resolution) -> tuple[list[str], list[str]]:
    """Separa ``resolution.packages`` em patterns e pacotes do Agama.

    O catálogo guarda o nome real do **pacote** (é o que o zypper instala e o
    que o resolver soma), mas o Agama tem duas chaves separadas e quer o
    **nome curto** do pattern — os exemplos oficiais usam ``gnome``, não o
    pacote ``patterns-gnome-gnome``.
    """
    patterns: list[str] = []
    packages: list[str] = []
    for package in resolution.packages:
        if package.startswith("patterns-"):
            patterns.append(_pattern_name(package))
        else:
            packages.append(package)
    return patterns, packages


def _pattern_name(package: str) -> str:
    """``patterns-kde-kde`` → ``kde``; mantém os nomes não-duplicados.

    O openSUSE nomeia patterns como ``patterns-<área>-<nome>``; quando os
    dois lados são iguais (``kde``/``gnome``/``xfce``) o Agama quer só a
    área. Caso contrário devolve o nome inteiro (``patterns-kde-kde_pim``),
    que é como ele aparece no ``zypper se --type pattern``. Pacote que não
    é pattern volta intacto (cortar ``len("patterns-")`` de uma string sem
    o prefixo viraria lixo: "MozillaFirefox" → "refox").
    """
    if not package.startswith("patterns-"):
        return package
    rest = package[len("patterns-") :]
    area, _, nome = rest.partition("-")
    return area if nome and nome == area else rest


class AgamaInstaller(Installer):
    """Escreve o perfil JSON de autoinstall no overlay do live."""

    name = "agama"

    def generate(
        self,
        profile: Profile,
        resolution: Resolution,
        catalog: Catalog,
        overlay: Path,
    ) -> list[Path]:
        base = resolution.base
        patterns, packages = split_software(resolution)

        software: dict[str, list[str]] = {}
        if patterns:
            software["patterns"] = patterns
        if packages:
            software["packages"] = packages

        # O overlay inteiro vira a raiz do rootfs no live, mas a ISO do Agama
        # só enxerga o **medium** (montado em /run/initramfs/live) — daí o
        # builder copiar isto para a raiz da ISO. O nome `autoinst.json` é um
        # dos que o auto_loader procura em file://.
        document: dict[str, object] = {
            "product": {"id": product_id(profile.variant, base.codename)},
            "hostname": {"static": profile.hostname},
        }
        if software:
            document["software"] = software

        content = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
        return [self._write(overlay / "autoinst.json", content)]
