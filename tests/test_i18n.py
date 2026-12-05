"""Internacionalização do programa (CLI e GUI).

O sistema é pequeno de propósito — sem dependência, um dict por idioma e
fallback para o inglês — então os testes cobrem justamente as bordas que
quebrariam silencioso: idioma detectado errado, chave faltando, interpolação
sumindo e o `set_lang` da GUI não limpar o estado entre janelas.
"""

from __future__ import annotations

import pytest

from distroforge import i18n
from distroforge.i18n import DEFAULT_LANG, LANGS, current_lang, detect_lang, set_lang, t


@pytest.fixture(autouse=True)
def _idioma_limpo():
    """Cada teste começa sem idioma fixado e com o ambiente neutro."""
    set_lang(DEFAULT_LANG)
    # `set_lang` aceita só código válido; para "não fixado" voltamos ao
    # default e deixamos a detecção ler o ambiente controlado pelo teste.
    yield
    set_lang(DEFAULT_LANG)


def test_idiomas_declarados():
    assert DEFAULT_LANG == "en"
    assert LANGS == ("en", "es", "pt", "zh")


def test_detecta_pelo_env_explicito(monkeypatch):
    monkeypatch.setenv("DISTROFORGE_LANG", "zh")
    assert detect_lang() == "zh"


def test_detecta_pelo_locale_do_sistema(monkeypatch):
    monkeypatch.delenv("DISTROFORGE_LANG", raising=False)
    monkeypatch.setenv("LC_ALL", "")
    monkeypatch.setenv("LANGUAGE", "")
    monkeypatch.setenv("LANG", "pt_BR.UTF-8")
    assert detect_lang() == "pt"


def test_locale_fora_da_lista_ca_em_ingles(monkeypatch):
    monkeypatch.delenv("DISTROFORGE_LANG", raising=False)
    monkeypatch.setenv("LC_ALL", "")
    monkeypatch.setenv("LANGUAGE", "")
    monkeypatch.setenv("LANG", "fr_FR.UTF-8")
    assert detect_lang() == DEFAULT_LANG


def test_locale_c_ou_posix_ca_em_ingles(monkeypatch):
    monkeypatch.delenv("DISTROFORGE_LANG", raising=False)
    monkeypatch.setenv("LC_ALL", "C")
    monkeypatch.setenv("LANGUAGE", "")
    monkeypatch.setenv("LANG", "POSIX")
    assert detect_lang() == DEFAULT_LANG


def test_set_lang_aceita_variante_e_invalido():
    set_lang("pt_BR")
    assert current_lang() == "pt"
    set_lang("zh-Hans-CN")
    assert current_lang() == "zh"
    set_lang("klingon")
    assert current_lang() == DEFAULT_LANG


def test_chave_inexistente_devolve_a_propria_chave():
    assert t("nao.existe.em.lugar.nenhum") == "nao.existe.em.lugar.nenhum"


def test_interpola_e_nao_explode_com_variavel_faltando():
    from distroforge.i18n import i18n_data

    i18n_data.DICTS["en"]["_teste.msg"] = "instalando {count} pacotes"
    i18n_data.DICTS["zh"]["_teste.msg"] = "正在安装 {count} 个软件包"
    try:
        set_lang("en")
        assert t("_teste.msg", count=3) == "instalando 3 pacotes"
        # variável que não veio: o placeholder fica literal, sem KeyError
        assert t("_teste.msg") == "instalando {count} pacotes"

        set_lang("zh")
        assert t("_teste.msg", count=3) == "正在安装 3 个软件包"

        # idioma sem a chave cai no inglês, nunca na chave crua
        set_lang("es")
        assert t("_teste.msg", count=3) == "instalando 3 pacotes"
    finally:
        del i18n_data.DICTS["en"]["_teste.msg"]
        del i18n_data.DICTS["zh"]["_teste.msg"]


def test_todos_os_idiomas_tem_dicionario():
    for lang in LANGS:
        assert isinstance(i18n.DICTS[lang], dict)
