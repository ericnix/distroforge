"""Builders disponíveis, indexados pelo nome que aparece no catálogo."""

from __future__ import annotations

from .archiso import ArchisoBuilder
from .base import Builder, BuildError, BuildResult
from .kiwi import KiwiBuilder
from .lorax import LoraxBuilder
from .livebuild import LiveBuildBuilder

# A chave é o `builder` do bases.yaml em minúsculas.
BUILDERS: dict[str, type[Builder]] = {
    "archiso": ArchisoBuilder,
    "kiwi": KiwiBuilder,
    "lorax": LoraxBuilder,
    "live-build": LiveBuildBuilder,
}

__all__ = [
    "BUILDERS",
    "ArchisoBuilder",
    "BuildError",
    "BuildResult",
    "Builder",
    "KiwiBuilder",
    "LiveBuildBuilder",
    "LoraxBuilder",
]
