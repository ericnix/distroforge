"""Adapters de instalador disponíveis."""

from __future__ import annotations

from .agama import AgamaInstaller
from .anaconda import AnacondaInstaller
from .base import Installer
from .calamares import CalamaresInstaller

# A chave é o `installer` do bases.yaml em minúsculas.
INSTALLERS: dict[str, type[Installer]] = {
    "agama": AgamaInstaller,
    "anaconda": AnacondaInstaller,
    "calamares": CalamaresInstaller,
}

__all__ = [
    "INSTALLERS",
    "AgamaInstaller",
    "AnacondaInstaller",
    "CalamaresInstaller",
    "Installer",
]
