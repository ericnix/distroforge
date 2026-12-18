"""Fase 5 — openSUSE: builder `kiwi` (remaster da ISO do Agama) + `agama`.

Cobre o contrato dos dois adapters, o perfil JSON que eles geram, o
passo de remaster e o `offline_fallback` (qual ISO base entra no build).
A validação do perfil contra o schema oficial do Agama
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
    assert not any("is not stable" in w for w in plan.warnings)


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


def test_build_sh_trata_efi_hidden_da_iso_offline(tmp_path, orchestrator, opensuse_profile):
    """A ISO offline do TW guarda a imagem EFI do El Torito como partição
    GPT escondida antes da área de dados — o `-boot_image any replay`
    não a reabilita e a ISO sairia sem boot UEFI (só BIOS). O build.sh
    precisa detectar isso e refaz a ISO materializando a ESP com dd e
    marcando-a com efi_path. Bug real: a primeira ISO offline gerada
    bootei só em BIOS ("No bootable option" no UEFI)."""
    generated = orchestrator.generate(opensuse_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    # o caminho normal continua sendo o replay
    assert "-boot_image any replay" in script
    # detecta a ausência da imagem UEFI no relatório da ISO gerada
    assert 'if [[ "$EL_TORITO" != *UEFI* ]]' in script
    # materializa a ESP: LBA do El Torito (blocos de 2048) -> setores de 512
    assert "skip=$((EFI_LBA * 4))" in script
    assert "count=\"$EFI_LDSIZ\"" in script
    # e refaz com efi_path apontando pra ela — sem loop device
    assert "-boot_image any efi_path=/boot/x86_64/loader/efiboot.img" in script
    assert "losetup" not in script and "mkefiboot" not in script
    # o SORRY 32 "Cannot enable EL Torito boot image" é o caso conhecido
    # e não pode derrubar o build; qualquer outro erro sim
    assert "Cannot enable EL Torito boot image" in script
    assert "falha_grave" in script
    # guard final: a ISO precisa das duas entradas El Torito
    assert 'if [[ "$EL_TORITO" != *BIOS* || "$EL_TORITO" != *UEFI* ]]' in script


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


# ---------------------------------------------------------- offline_fallback


def test_fallback_minimal_troca_a_iso_base_para_a_offline(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    """`minimal` (default) → ISO do Tumbleweed offline installer.

    O Agama não tem `skip_if_no_internet`: sem um repositório no medium o
    install falharia no meio. A ISO offline traz o repositório do produto
    em `/install` (4.469 pacotes), que o Agama acha sozinho — aí sim sem
    rede a instalação não aborta. A netinstall (que é o default anterior)
    não tem `/install`.
    """
    from distroforge.builders.kiwi import OFFLINE_ISO_URL

    generated = orchestrator.generate(opensuse_profile, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    assert OFFLINE_ISO_URL in script
    assert 'BASE_ISO="/cache/TW-offline-installer.iso"' in script
    # a ISO netinstall não pode entrar num build que promete fallback
    assert "agama-installer.x86_64-openSUSE.iso" not in script


def test_fallback_none_continua_na_iso_netinstall(
    tmp_path, orchestrator: Orchestrator, opensuse_profile: Profile
):
    """`none` mantém o contrato: sem rede o install falha com erro visível
    — para isso o build continua na ISO netinstall, sem `/install`."""
    import dataclasses

    from distroforge.builders.kiwi import BASE_ISO_URL

    strict = dataclasses.replace(opensuse_profile, offline_fallback="none")
    generated = orchestrator.generate(strict, tmp_path)
    script = (_root(generated) / "build.sh").read_text(encoding="utf-8")

    assert BASE_ISO_URL in script
    assert 'BASE_ISO="/cache/agama-installer.iso"' in script
    assert "TW-offline-installer" not in script


def test_as_isos_tem_cache_distinto():
    """O cache é reuso entre builds: se as duas ISOs caíssem no mesmo
    arquivo, trocar o offline_fallback reaproveitaria a ISO errada (o
    build `minimal` sairia sem `/install` e falharia sem rede)."""
    from distroforge.builders.kiwi import BASE_ISO_URL, OFFLINE_ISO_URL, _ISO_CACHE

    assert _ISO_CACHE[BASE_ISO_URL] != _ISO_CACHE[OFFLINE_ISO_URL]


def test_plano_avisa_a_escolha_da_iso_offline(
    orchestrator: Orchestrator, opensuse_profile: Profile
):
    """O cache do medium é um subconjunto (chromium, mpv, htop… não estão
    lá), então o `plan` avisa o que `minimal` significa nesta base."""
    plan = orchestrator.plan(opensuse_profile)

    assert any("offline_fallback=minimal" in w for w in plan.warnings)


def test_plano_nao_avisa_quando_o_fallback_e_none(
    orchestrator: Orchestrator, opensuse_profile: Profile
):
    import dataclasses

    strict = dataclasses.replace(opensuse_profile, offline_fallback="none")
    plan = orchestrator.plan(strict)

    assert not any("offline_fallback=minimal" in w for w in plan.warnings)


def test_o_aviso_da_iso_offline_e_so_do_opensuse(orchestrator: Orchestrator):
    debian = Profile(
        name="PoC", base="debian", variant="trixie",
        desktop="kde", apps=["firefox"],
    )
    plan = orchestrator.plan(debian)

    assert not any("offline_fallback=minimal" in w for w in plan.warnings)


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
