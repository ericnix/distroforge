"""Agrega os dicionários de idioma em um só lugar.

Cada idioma mora no seu módulo (``i18n/en.py``, ``i18n/es.py``…) para que
as traduções possam ser extraídas e revisadas sem conflito. O inglês é a
fonte: :func:`distroforge.i18n.t` só cai num idioma diferente se a chave
existir lá, e volta para o inglês antes de devolver a chave crua.
"""

from __future__ import annotations

from .en import STRINGS as _en
from .es import STRINGS as _es
from .pt import STRINGS as _pt
from .zh import STRINGS as _zh

DEFAULT_LANG = "en"
LANGS: tuple[str, ...] = ("en", "es", "pt", "zh")

DICTS: dict[str, dict[str, str]] = {
    "en": _en,
    "es": _es,
    "pt": _pt,
    "zh": _zh,
}
