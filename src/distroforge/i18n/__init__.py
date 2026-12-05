"""Internacionalização do DistroForge (CLI e GUI).

Inglês é o idioma principal: é o fallback e o que aparece quando nada foi
configurado. A ordem de detecção é ``DISTROFORGE_LANG`` (explícito, para o
teste e para o usuário forçar), depois as variáveis de locale do sistema e
por fim ``en``.

O mesmo módulo serve a CLI e a GUI — a GUI troca o idioma em runtime com
:func:`set_lang` e os widgets se atualizam ao re-resolverem as strings.

Uso::

    from distroforge.i18n import t
    t("cli.base")                    # sem interpolação
    t("cli.pacotes", count=3)        # com {count} no texto
"""

from __future__ import annotations

import os
from typing import Any

from .i18n_data import DICTS, DEFAULT_LANG, LANGS

__all__ = ["LANGS", "DEFAULT_LANG", "NATIVE_NAME", "t", "set_lang", "current_lang", "available"]

# Rótulo de cada idioma no próprio idioma — é o que o seletor da GUI
# mostra, e traduzir para o idioma ativo só confundiria.
NATIVE_NAME: dict[str, str] = {
    "en": "English",
    "es": "Español",
    "pt": "Português",
    "zh": "中文",
}

_lang: str | None = None


class _Vars(dict):
    """Não levanta KeyError: ``{chave}`` que não veio como argumento fica
    literal, igual ao ``.format()`` faria — só evita o crash do template."""

    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _parse(value: str | None) -> str | None:
    """``pt_BR.UTF-8`` → ``pt``; ``zh_Hans_CN`` → ``zh``."""
    if not value:
        return None
    code = value.split(".")[0].split("@")[0].replace("-", "_")
    if not code or code.lower() in ("c", "posix"):
        return None
    primary = code.split("_")[0].lower()
    return primary if primary in LANGS else None


def detect_lang() -> str:
    """Idioma do ambiente, sem cachear (pode mudar entre chamadas)."""
    explicit = _parse(os.environ.get("DISTROFORGE_LANG"))
    if explicit:
        return explicit
    for var in ("LC_ALL", "LANGUAGE", "LANG"):
        found = _parse(os.environ.get(var))
        if found:
            return found
    return DEFAULT_LANG


def set_lang(lang: str) -> None:
    """Fixa o idioma (GUI). Aceita códigos como ``pt_BR`` ou ``zh-CN``."""
    parsed = _parse(lang)
    global _lang
    _lang = parsed if parsed in LANGS else DEFAULT_LANG


def current_lang() -> str:
    """Idioma fixado por :func:`set_lang`, ou o detectado do ambiente.

    Não cacheta a detecção: é só ler variáveis de ambiente e custa nada,
    e assim um teste que mude ``LANG`` entre chamadas vê o efeito.
    """
    return _lang if _lang is not None else detect_lang()


def available() -> tuple[str, ...]:
    """Idiomas com tradução — o fallback cobre o resto."""
    return LANGS


def t(key: str, /, **vars: Any) -> str:
    """Traduz ``key`` no idioma atual, interpolando ``vars``."""
    lang = current_lang()
    text = DICTS[lang].get(key)
    if text is None:
        text = DICTS[DEFAULT_LANG].get(key, key)
    if not vars:
        return text
    return text.format_map(_Vars(vars))
