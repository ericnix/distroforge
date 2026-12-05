"""Ajustes globais de teste.

Os testes casam mensagens de erro por regex em inglês
(`pytest.raises(..., match="invalid base")`). Se o idioma do ambiente
valesse, uma tradução dessas mensagens quebraria a suíte dependendo da
máquina — o teste passaria em `LANG=en` e falharia em `LANG=pt_BR`.

Fixar `DISTROFORGE_LANG` aqui isola a suíte do locale de quem roda. É
atribuição e não `setdefault` de propósito: uma variável presente porém
vazia (`DISTROFORGE_LANG=`) faria o `setdefault` não valer e o teste
rodaria no idioma da máquina. Quem quer exercitar a detecção usa
`monkeypatch.setenv`/`delenv`, que sobrescreve e restaura por teste
(`tests/test_i18n.py` faz exatamente isso).
"""

from __future__ import annotations

import os

os.environ["DISTROFORGE_LANG"] = "en"
