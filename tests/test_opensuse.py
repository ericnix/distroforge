"""Fase 5 — openSUSE: builder `kiwi` (remaster da ISO do Agama) + `agama`.

Cobre o contrato dos dois adapters, o perfil JSON que eles geram e o
passo de remaster. A validação do perfil contra o schema oficial do Agama
não cabe aqui (exige o binário `agama` em um container openSUSE) — ela é
feita em `docs/FASE5.md`; o que garantimos aqui é a forma e o mapeamento.
"""

from __future__ import annotations

import json

import pytest

from distroforge.catalog import Catalog
from distroforge.orchestrator import Orchestrator
from distroforge.profile import Profile


@pytest.fixture()
def orchestrator() -> Orchestrator:
    return Orchestrator(Catalog.locate())


@pytest.fixture()
def opensuse_profile() -> Profile:
    return Profile(
        name="Minha Distro SUSE",
        version="1.0",
        hostname="minha-distro-suse",
        base="opensuse",
        variant="tumbleweed",
        desktop="kde",
        apps=["firefox", "git"],
        iso_name="minha-distro-suse-1.0-x86_64.iso",
    )


def _root(generated):
    return generated.workdir


# ------------------------------------------------------------------ orquestração


def test_opensuse_vai_para_kiwi_e_agama(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    plan = orchestrator.plan(opensuse_profile)

    assert plan.builder == "kiwi"
    assert plan.installer == "agama"
    # a base virou `stable` depois do E2E (fase 5) — sem mais aquele aviso
    assert not any("não está estável" in w for w in plan.warnings)


def test_opensuse_gera_a_arvore_com_os_dois_adapters(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    root = _root(generated)

    assert (root / "overlay" / "autoinst.json").is_file()  # do installer
    assert (root / "autoinst.json").is_file()  # copiado pelo builder
    assert (root / "build.sh").is_file()
    assert generated.plan.installer == "agama"


# ------------------------------------------------------------------ perfil Agama


def test_perfil_agama_tem_produto_hostname_e_software(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    document = json.loads(
        (_root(generated) / "overlay" / "autoinst.json").read_text(encoding="utf-8")
    )

    # o mínimo absoluto do Agama é `product` (+ root|user, que fica para o
    # instalador perguntar — mesmo comportamento do wizard do Calamares)
    assert document["product"]["id"] == "Tumbleweed"
    assert document["hostname"]["static"] == "minha-distro-suse"
    # sem credencial fixada: o Agama pergunta usuário/senha na dele
    assert "user" not in document
    assert "root" not in document
    # idioma e particionamento também são dele de perguntar
    assert "localization" not in document
    assert "storage" not in document


def test_software_vai_para_as_duas_chaves_do_agama(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    document = json.loads(
        (_root(generated) / "overlay" / "autoinst.json").read_text(encoding="utf-8")
    )
    software = document["software"]

    # o catálogo guarda o pacote zypper (patterns-kde-kde); o Agama quer o
    # nome curto do pattern numa chave e os pacotes noutra
    assert software["patterns"] == ["kde"]
    assert sorted(software["packages"]) == ["MozillaFirefox", "git"]
    assert "patterns-kde-kde" not in software["packages"]


@pytest.mark.parametrize(
    "package,expected",
    [
        ("patterns-kde-kde", "kde"),
        ("patterns-gnome-gnome", "gnome"),
        ("patterns-xfce-xfce", "xfce"),
        # nome não-duplicado volta inteiro (é o nome no zypper)
        ("patterns-kde-kde_pim", "kde-kde_pim"),
        # pacote comum não é pattern
        ("MozillaFirefox", "MozillaFirefox"),
    ],
)
def test_pattern_vira_nome_curto_do_agama(package: str, expected: str):
    from distroforge.installers.agama import _pattern_name

    assert _pattern_name(package) == expected


def test_split_software_separa_patterns_de_pacotes(
    orchestrator: Orchestrator, opensuse_profile: Profile
):
    from distroforge.installers.agama import split_software

    resolution = orchestrator.catalog.resolve(opensuse_profile)
    patterns, packages = split_software(resolution)

    assert patterns == ["kde"]
    assert "MozillaFirefox" in packages
    assert "git" in packages
    assert all(not p.startswith("patterns-") for p in patterns + packages)


def test_product_id_mapeia_o_variant():
    from distroforge.installers.agama import product_id

    assert product_id("tumbleweed", "") == "Tumbleweed"
    assert product_id("", "tumbleweed") == "Tumbleweed"
    assert product_id("leap", "leap") == "Leap"
    # variant desconhecido não estoura: o validate do Agama reclama antes
    assert product_id("calculo", "") == "Calculo"


# ------------------------------------------------------------------ builder


def test_kiwi_copia_o_perfil_para_a_raiz_do_workdir(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    overlay = generated.overlay
    workdir = generated.workdir

    assert (workdir / "autoinst.json").read_text(encoding="utf-8") == (
        overlay / "autoinst.json"
    ).read_text(encoding="utf-8")


def test_build_sh_injeta_profile_e_live_options(tmp_path, orchestrator, opensuse_profile):
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    # é o caminho que o autoinstallador do Agama procura no medium
    assert "inst.auto=file:///run/initramfs/live/autoinst.json" in script
    assert "inst.self_update=0" in script
    # o ponteiro do QEMU não chega ao Xorg nesta live, então o E2E dirige o
    # Agama pela serial — o console precisa estar ativo no kernel
    assert "console=ttyS0,115200" in script
    # root no live nasce bloqueado (password="!*") e o live-password.service
    # aplica isto vindo do cmdline; sem ele não há como falar com a API
    assert "live.password=distroforge" in script
    # autoinst.json vai para a RAIZ da ISO (montada em /run/initramfs/live)
    assert '-map "/build/autoinst.json" "/autoinst.json"' in script
    # o set é feito uma vez e as entradas linux já expandem ${live_options}
    assert "set live_options=\"inst.auto=" in script
    assert "-boot_image any replay" in script
    # Em BIOS "Boot from Hard Disk" ocupa a posição 0 e em UEFI não existe —
    # default numérico só serviria para uma plataforma. Escolhemos pelo
    # título (igual nas duas) e com guard, para não gerar uma ISO que tenta
    # bootar um disco vazio.
    assert 'set default="Install openSUSE (x86_64)"' in script
    assert "grep -q 'set default=\"Install openSUSE'" in script
    # A guarda do sed tem que ser por `inst.auto=`: o grub.cfg original já
    # contém "set live_options=" dentro do hiddenentry da senha do live, e
    # checar a variável faria o sed nunca rodar — a ISO sairia sem a
    # injeção e o autoinstallador não subiria. Bug real, pegado na
    # verificação manual da primeira ISO gerada.
    assert "grep -q 'inst\\.auto='" in script
    assert "grep -q 'set live_options='" not in script


def test_kiwi_dry_run_nao_exige_runtime_e_usa_cache(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    from distroforge.builders.kiwi import IMAGE, KiwiBuilder

    generated = orchestrator.generate(opensuse_profile, tmp_path)
    builder = KiwiBuilder()
    result = builder.build(opensuse_profile, generated.workdir, dry_run=True)

    assert result.dry_run is True
    assert result.iso is None
    assert result.command[0] in {"podman", "docker"}
    assert f"{IMAGE}" in result.command
    assert "/build/build.sh" in " ".join(result.command)
    # a ISO base é baixada uma vez só, em cache
    assert any("/cache" in arg for arg in result.command)
    assert "opensuse" in " ".join(result.command)


def test_kiwi_falha_se_o_installer_nao_escreveu_o_perfil(tmp_path, opensuse_profile):
    from distroforge.builders.kiwi import KiwiBuilder
    from distroforge.catalog import Catalog

    catalog = Catalog.locate()
    resolution = catalog.resolve(opensuse_profile)
    builder = KiwiBuilder()

    with pytest.raises(FileNotFoundError, match="autoinst.json"):
        builder.prepare(opensuse_profile, resolution, catalog, tmp_path, tmp_path / "overlay")


def test_opensuse_ficou_estavel_depois_do_e2e():
    """A fase 5 só vira `stable` depois do E2E fechado.

    O tripwire acima (`test_toda_base_estavel_tem_adapter_implementado`) é o
    que garante que builder e instalador estão registrados antes disso; aqui
    registramos que a virada aconteceu — se alguém voltar a `soon` sem
    motivo, este teste reclama.
    """
    from distroforge.catalog import Catalog

    base = Catalog.locate().base("opensuse")
    assert base.status == "stable"
    assert base.is_stable
