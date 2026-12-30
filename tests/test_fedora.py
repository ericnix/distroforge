"""Fase 6 — Fedora: builder `lorax` (remaster da ISO netinst) + `anaconda`.

Cobre o contrato dos dois adapters, o kickstart parcial que o installer
gera e o passo de remaster — em particular a edição da imagem EFI com
`mtools` em vez de `mkefiboot`, que exigiria loop device.

A validação do boot (UEFI carrega o kickstart, o Anaconda sobe e pergunta
o que falta) não cabe aqui: é E2E, e a evidência está em `docs/FASE6.md`.
O que garantimos aqui é a forma, o mapeamento e os guards do build.sh.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from distroforge.catalog import Catalog
from distroforge.orchestrator import Orchestrator
from distroforge.profile import Profile

from distroforge.builders.lorax import ADDON_ID


@pytest.fixture()
def orchestrator() -> Orchestrator:
    return Orchestrator(Catalog.locate())


@pytest.fixture()
def fedora_profile() -> Profile:
    return Profile(
        name="Minha Distro",
        version="1.0",
        hostname="minha-distro",
        base="fedora",
        desktop="kde",
        apps=["firefox", "git"],
        iso_name="minha-distro-1.0-amd64.iso",
    )


def _root(generated):
    return generated.workdir


# ------------------------------------------------------------------ orquestração


def test_fedora_vai_para_lorax_e_anaconda(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    plan = orchestrator.plan(fedora_profile)
    assert plan.builder == "lorax"
    assert plan.installer == "anaconda"


def test_fedora_esta_no_catalogo_com_a_iso_certa(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    plan = orchestrator.plan(fedora_profile)
    # A ISO que usamos é a F45 (1.202,7 MiB); o catálogo antigo dizia 760 MB
    # para a F44 — o site mostrava ~440 MB a menos no download.
    assert plan.resolution.base.release == "45"
    assert plan.resolution.base.iso_size == 1203


def test_apps_sem_repo_no_fedora_ficam_indisponiveis(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """brave e vscode não existem nos repos Fedora: uma chave `pkgs.fedora`
    com pacote inexistente faria a transação do dnf abortar no meio da
    instalação. O mecanismo de indisponibilidade do catálogo (ausência da
    chave) é o que os filtra."""
    plan = orchestrator.plan(fedora_profile)
    ids = plan.resolution.app_ids
    assert "brave" not in ids
    assert "vscode" not in ids
    # e o desktop continua vindo como environment do comps, não como group
    assert "@^kde-desktop-environment" in plan.resolution.packages


# ------------------------------------------------------------------ kickstart


def test_kickstart_e_parcial(tmp_path, orchestrator: Orchestrator, fedora_profile: Profile):
    """O kickstart só decide o que o DistroForge decide (software) e o
    mínimo para a rede existir. Disco, senha e usuário são perguntados —
    é o contrato do "kickstart parcial" do QA da Fedora e o mesmo
    comportamento do Calamares e do Agama."""
    generated = orchestrator.generate(fedora_profile, tmp_path)
    ks = (_root(generated) / "ks.cfg").read_text(encoding="utf-8")

    # rede: sem isto a netinst não tem de onde baixar nada
    assert "network --device=link --activate" in ks
    # seleção de software: environment do desktop + apps escolhidos
    assert "@^kde-desktop-environment" in ks
    assert "firefox" in ks
    assert "git" in ks
    # o que FICA DE FORA de propósito
    assert "rootpw" not in ks, "rootpw --lock deixaria o sistema sem login"
    assert "clearpart" not in ks and "autopart" not in ks, "kickstart não pode decidir o disco"
    assert "%packages" in ks and "%end" in ks


def test_kickstart_carimba_o_distroforge_no_sistema(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """O fedora-release é dono do /etc/os-release e pode reescrevê-lo, então
    o carimbo vai num arquivo próprio — é o que o E2E confere no sistema
    instalado."""
    generated = orchestrator.generate(fedora_profile, tmp_path)
    ks = (_root(generated) / "ks.cfg").read_text(encoding="utf-8")
    assert "/etc/distroforge-release" in ks
    assert 'NAME="Minha Distro"' in ks


def test_kickstart_escapa_aspas_do_nome(tmp_path, orchestrator: Orchestrator):
    """O %post roda como shell: um nome com aspas ou `$` quebraria o
    printf (ou executaria algo). O escape é do `_shell_quote`."""
    from distroforge.installers.anaconda import _shell_quote

    assert _shell_quote('Minha "Distro"') == 'Minha \\"Distro\\"'
    assert _shell_quote("Distro $HOME") == "Distro \\$HOME"


# ------------------------------------------------------------------ build.sh


def test_build_sh_edita_a_fat_sem_loop(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """A config de boot do UEFI vive DENTRO da imagem EFI (FAT), não só na
    árvore — o GRUB do UEFI lê a de lá. O mkksiso reconstrói essa FAT com
    `mkefiboot`, que roda `losetup` e não funciona em container rootless.
    O nosso caminho é o `mcopy -o` do mtools, que edita a FAT no arquivo.
    """
    generated = orchestrator.generate(fedora_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")
    # só o código conta: a explicação do porquê aparece em comentário
    code = "\n".join(
        line for line in script.splitlines() if not line.lstrip().startswith("#")
    )

    # edição da FAT com mtools, sem loop
    assert "mcopy -o -i /tmp/efiboot.img" in script
    assert "losetup" not in code
    assert "mkefiboot" not in code
    # a FAT sai da partição do El Torito via dd (LBA em 2048 → setores de 512)
    assert "skip=$((EFI_LBA * 4))" in script
    # e volta como partição EFI appended, com o El Torito apontando pra ela
    assert "-append_partition 2 C12A7328-F81F-11D2-BA4B-00A0C93EC93B" in script
    assert "-boot_image any efi_path=--interval:appended_partition_2:all::" in script


def test_build_sh_le_o_volid_e_monta_o_inst_ks(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """O `inst.ks=hd:LABEL=...` precisa bater com o volid REAL da ISO base —
    trocar um sem o outro faria o Anaconda não achar o kickstart. Por isso
    o label é lido do `-pvd_info` no build, não escrito à mão."""
    generated = orchestrator.generate(fedora_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    assert '-pvd_info' in script
    assert 'sed -n \'s/^Volume Id *: *//p\'' in script
    assert 'KS_ARGS="inst.ks=hd:LABEL=$VOLID:/ks.cfg' in script
    # e o console na serial é o caminho de automação do E2E
    assert "console=ttyS0,115200" in script


def test_build_sh_tem_guards_de_boot_e_kickstart(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """Sem as duas entradas El Torito a ISO não serve (nem BIOS nem UEFI);
    sem inst.ks= nos grub.cfgs e na FAT o Anaconda nunca fica sabendo do
    kickstart — e no UEFI ele lê o da FAT, não o da árvore."""
    generated = orchestrator.generate(fedora_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    assert 'if [[ "$EL_TORITO" != *BIOS* || "$EL_TORITO" != *UEFI* ]]' in script
    assert "guards: OK" in script
    # o check da FAT relê o El Torito #2 da ISO gerada
    assert 'mcopy -i /tmp/out-efi.img ::/EFI/BOOT/grub.cfg' in script
    # e os dois grub.cfg da árvore precisam do inst.ks=
    assert "for f in /boot/grub2/grub.cfg /EFI/BOOT/grub.cfg" in script


def test_build_sh_muda_default_e_timeout_do_menu(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """O default "1" do Fedora é "Test this media" (roda rd.live.check,
    minutos de verificação) e o timeout de 60s atrasa qualquer boot
    automatizado — os mesmos ajustes que o mkksiso faz com -R."""
    generated = orchestrator.generate(fedora_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    assert 's|^set default="1"$|set default="0"|' in script
    assert "s|^set timeout=60$|set timeout=3|" in script


def test_dry_run_do_fedora(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    result = orchestrator.build(fedora_profile, tmp_path / "saida", dry_run=True)
    command = " ".join(result.command)
    assert "debian:trixie-slim" in command
    assert "/cache" in command
    assert result.dry_run is True


def test_fedora_ficou_estavel_depois_do_e2e():
    """O `status: stable` só veio depois do E2E fechado (fase 6).

    O E2E rodou de ponta a ponta: ISO de produção → TUI dirigida pelo
    `fedora-drive.py` → `Installation complete` → boot do disco → login
    root → asserções (`/etc/distroforge-release`, `plasma-workspace`,
    `firefox`/`git`). Se alguém voltar a `soon` sem motivo, este teste
    reclama — e o card do Fedora some do site (o `CatalogTable` lista
    só `stable`).
    """
    from distroforge.catalog import Catalog

    base = Catalog.locate().base("fedora")
    assert base.status == "stable"
    assert base.is_stable


# ------------------------------------------------------------------ addon


def test_addon_fonte_tem_o_spoke_tui():
    """O addon é um pacote Python no formato que o Anaconda descobre.

    O ``collect_addon_ui_paths`` varre ``/usr/share/anaconda/addons/<id>/tui/spokes``
    e importa ``<id>.tui.spokes.<módulo>`` — a árvore e a classe precisam
    seguir o padrão do addon real de referência (``com_redhat_kdump``).
    O host não tem ``pyanaconda``, então conferimos a forma no texto.
    """
    from distroforge.builders.lorax import ADDON_ID

    root = Path(__file__).resolve().parent.parent / "src" / "distroforge" / "addons" / ADDON_ID
    spoke = root / "tui" / "spokes" / "apps.py"

    assert (root / "__init__.py").is_file()
    assert (root / "tui" / "spokes" / "__init__.py").is_file()
    assert spoke.is_file()

    source = spoke.read_text(encoding="utf-8")
    assert "class AppsSpoke(NormalTUISpoke)" in source
    assert 'return "distroforge-apps"' in source
    # o apply leva a marcação para o payload — é o ponto do addon
    assert "set_packages_selection" in source
    assert "__all__ = [\"AppsSpoke\"]" in source
    # O _DATA precisa subir TRÊS níveis (spokes → tui → raiz do addon):
    # com dois o should_run lia .../tui/apps.json, devolvia False e o
    # spoke sumia do resumo sem nenhum log (bug real, E2E de 2026-12-29).
    assert 'parent.parent.parent / "apps.json"' in source
    # A escrita no payload é ADITIVA: remover do `selection.packages`
    # (`set(packages) - catalog`) perdia pacotes que o environment também
    # pedia e a resolução da transação caía — o guest resetava no `b` e a
    # VM caía no boot da ISO, com o disco vazio (E2E de 2026-12-29). Os
    # apps desmarcados entram em `excluded_packages`, que o dnf tira da
    # transação sem tocar no resto.
    assert "list(selection.packages) + sorted(" in source
    assert "excluded_packages" in source
    # O toggle escreve também: neste TUI o `apply()` (chamado no
    # fechamento do spoke) nem sempre roda — o toggle é o ponto que
    # sabemos que acontece (o status "N of 38" muda nele).
    assert source.count("_write_selection(") >= 3  # def + toggle + apply


def test_prepare_gera_o_addon_com_apps_do_perfil(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """O prepare copia o addon e escreve o apps.json do catálogo fedora.

    Os ``default`` são o que o perfil pediu (firefox, git) — é isso que o
    spoke pré-marca ao abrir; os ``packages`` vêm de ``pkgs.fedora`` (os
    nomes verificados no primary.xml, não os do Debian).
    """
    catalog = Catalog.locate()
    generated = orchestrator.generate(fedora_profile, tmp_path)
    tree = _root(generated) / "addon" / "usr" / "share" / "anaconda" / "addons" / ADDON_ID

    assert (tree / "tui" / "spokes" / "apps.py").is_file()

    data = json.loads((tree / "apps.json").read_text(encoding="utf-8"))
    apps = {app["id"]: app for app in data["apps"]}

    # disponíveis na base fedora (o catálogo todo, não só os do perfil)
    assert set(apps) == {a.id for a in catalog.apps_for("fedora")}
    # defaults do perfil
    assert {a for a, v in apps.items() if v["default"]} == {"firefox", "git"}
    # packages da base, não de outro distro
    assert apps["firefox"]["packages"] == ["firefox"]
    assert apps["git"]["packages"] == ["git"]


def test_build_sh_monta_e_mapeia_o_updates_img(
    tmp_path, orchestrator: Orchestrator, fedora_profile: Profile
):
    """O build.sh gera o updates.img (cpio|gzip, sem loop) e o mapeia.

    O ``mkksiso -u`` faz exatamente isto: mapa o updates.img na raiz da
    ISO e injeta ``inst.updates=hd:LABEL=...:/updates.img`` no cmdline —
    é o caminho oficial, a detecção automática em ``images/`` não roda em
    todos os caminhos de montagem do stage2. O guard relê a ISO e confere
    o spoke dentro: sem ele o addon não carrega e os apps ficam fixos no
    kickstart.
    """
    generated = orchestrator.generate(fedora_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    # montagem: gzip+cpio é o que o det_archive do dracut reconhece
    assert "cpio -o -H newc --quiet | gzip -9" in script
    # o cpio precisa estar no container (o debian slim não traz)
    assert " ca-certificates cpio" in script
    # mapeamento na raiz do medium, como o mkksiso -u
    assert "-map /tmp/updates.img /updates.img" in script
    # e o inst.updates= no mesmo cmdline do inst.ks
    assert "inst.updates=hd:LABEL=$VOLID:/updates.img" in script
    # guard: extrai da ISO gerada, confere o spoke e o arg no cmdline
    assert "-extract /updates.img" in script
    assert 'gzip -dc /tmp/upd.chk | cpio -t' in script
    assert "inst\\.updates=" in script
