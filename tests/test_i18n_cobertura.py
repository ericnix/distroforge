"""Cobertura do dicionário inglês do programa.

Espelho do `npm run check:i18n` do site: uma chave usada com `t()` e não
definida em `en.STRINGS` não derruba nada (o `t` devolve a própria chave),
mas aparece exatamente assim para o usuário — "cli.build.iso_done" no meio
da frase. Custo do teste é baixo (varre6 arquivos de texto), então vale
pegar na hora em vez de na tela de alguém.
"""

from __future__ import annotations

import re
from pathlib import Path

from distroforge.i18n import i18n_data

SRC = Path(__file__).resolve().parent.parent / "src" / "distroforge"

# Só onde o `t` é o da internacionalização: a CLI e a GUI. Os demais módulos
# usam `t` como variável local ocasionalmente (ex.: tabela de transformação).
WATCHED = [
    "cli.py",
    "gui/app.py",
    "gui/pages.py",
    "gui/widgets.py",
    "gui/build_worker.py",
    "gui/qemu.py",
    "orchestrator.py",
    "profile.py",
    "catalog.py",
    "container.py",
]

# t("chave") ou t('chave', ...) — com aspas duplas ou simples.
CALL = re.compile(r'(?<![\w.])t\(\s*([\'"])([a-z][\w.]*)\1')


def _usadas() -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for name in WATCHED:
        path = SRC / name
        if not path.is_file():
            continue
        for match in CALL.finditer(path.read_text(encoding="utf-8")):
            found.setdefault(match.group(2), set()).add(name)
    return found


def test_nenhuma_chave_usada_esta_sem_traducao():
    en = i18n_data.DICTS["en"]
    faltando = {k: v for k, v in _usadas().items() if k not in en}
    assert not faltando, (
        "chave usada em t() e ausente de i18n/en.py — apareceria crua ao usuário:\n"
        + "\n".join(f"  {k}  ({', '.join(sorted(v))})" for k, v in sorted(faltando.items()))
    )


def test_todas_as_traducoes_cobrem_as_chaves_do_ingles():
    """Os outros idiomas são opt-in: faltando, cai no inglês. Só acusa se
    existir chave num idioma que não existe nem em inglês — isso é erro de
    digitação no arquivo do idioma, não tradução pendente."""
    en = i18n_data.DICTS["en"]
    for lang in ("es", "pt", "zh"):
        extras = [k for k in i18n_data.DICTS[lang] if k not in en]
        assert not extras, f"{lang}: chave inexistente em en: {sorted(extras)}"


def test_placeholders_nao_quebram_por_idioma():
    """Um placeholder trocado ({cont} por {count}) quebraria o `.format_map`
    na hora de exibir — pego aqui, não no terminal do usuário."""
    en = i18n_data.DICTS["en"]
    padrao = re.compile(r"\{(\w+)\}")
    for lang, strings in i18n_data.DICTS.items():
        for key, text in strings.items():
            if key not in en:
                continue
            esperados = set(padrao.findall(en[key]))
            encontrados = set(padrao.findall(text))
            assert esperados == encontrados, (
                f"{lang}:{key} tem placeholders {sorted(encontrados)}, "
                f"en tem {sorted(esperados)}"
            )
