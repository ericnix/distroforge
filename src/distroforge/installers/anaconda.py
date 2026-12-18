"""Adapter do Anaconda — o instalador do Fedora (e RHEL/CentOS).

O Anaconda não tem "módulos" nem perfil: ele lê um **kickstart**. O nosso
kickstart é *parcial* — só o que o DistroForge decide (a seleção de
software) e o mínimo para a rede existir. O resto (idioma, teclado, disco,
senha, usuário) ele pergunta na UI. É o mesmo contrato do Calamares e do
Agama: quem monta a ISO escolhe produto/desktop/apps, quem instala escolhe
como instalar.

Por que parcial e não completo
------------------------------
Um kickstart completo (``autopart`` + ``user`` + ``rootpw``) tornaria a ISO
um instalador não-interativo com decisões nossas fixas — partição, senha,
conta. O QA oficial da Fedora chama isso de *kickstart parcial* e é o caso
de teste documentado em https://fedoraproject.org/wiki/QA:Testcase_kickstart_partial:
sem ``storage`` o instalador **obriga** a configurar o particionamento na
hora, em vez de instalar por baixo do usuário.

O ``rootpw`` fica de fora de propósito. Com ``rootpw --lock`` a senha de
root nasce travada: se o usuário também não criar conta na UI, o sistema
instalado fica **sem nenhum login possível**. Sem ``rootpw`` o spoke de
senha do root é obrigatório e o sistema instalado sempre tem como entrar —
é o que a própria ISO netinst do Fedora faz (ela não traz kickstart nenhum).

Rede
----
``network --device=link --activate`` é o mínimo para o netinst baixar os
pacotes. O ``--device=link`` avisa "No device with link found" no estágio
de initramfs (a NIC ainda não enumerou) mas o NetworkManager sobe a
depois — verificado no E2E, onde a TUI mostra ``Conectado: ens3``. Sem
este comando o Anaconda não tem de onde baixar nada numa netinst.

Fontes: https://pykickstart.readthedocs.io/ e
https://fedoraproject.org/wiki/Anaconda/Kickstart
"""

from __future__ import annotations

from pathlib import Path

from ..catalog import Catalog, Resolution
from ..profile import Profile
from .base import Installer


def _shell_quote(text: str) -> str:
    """Escapeia para dentro de uma string entre aspas duplas do shell.

    O ``%post`` roda como shell; o nome do produto vem do perfil do usuário
    e pode ter aspas, `$` ou barra invertida. Sem escape, um nome como
    ``Minha "Distro"`` quebraria o ``printf`` (ou pior, executaria algo).
    """
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("$", "\\$")
        .replace("`", "\\`")
    )


class AnacondaInstaller(Installer):
    """Escreve o kickstart parcial no overlay do live."""

    name = "anaconda"

    def generate(
        self,
        profile: Profile,
        resolution: Resolution,
        catalog: Catalog,
        overlay: Path,
    ) -> list[Path]:
        # `resolution.packages` já traz o `@^environment` do desktop escolhido
        # e os nomes dos apps — é o mesmo array que o Agama recebe em
        # `software.packages` e o Calamares usa como lista de pacotes. Os
        # apps `external: true` já vêm fora daqui (o catálogo filtra por
        # `pkgs[base]`), então não há risco de um pacote inexistente derrubar
        # a transação do dnf.
        name = _shell_quote(profile.name)
        version = _shell_quote(profile.version)

        lines = [
            "# gerado pelo DistroForge — kickstart parcial do Anaconda.",
            "# O que está aqui o instalador aplica sozinho; o resto (disco,",
            "# senha, usuário, idioma) ele pergunta na UI.",
            "network --device=link --activate",
            "",
            "%packages",
            *resolution.packages,
            "%end",
            "",
            "%post --erroronfail",
            # O `fedora-release` é dono do /etc/os-release e pode reescrevê-lo
            # numa atualização, então o carimbo do DistroForge vai num arquivo
            # próprio — este some só se o usuário apagar.
            f"printf 'NAME=\"{name}\"\\nPRETTY_NAME=\"{name} {version}\"\\n' "
            "> /etc/distroforge-release",
            "%end",
        ]

        content = "\n".join(lines) + "\n"
        return [self._write(overlay / "ks.cfg", content)]
