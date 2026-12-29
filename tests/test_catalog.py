from __future__ import annotations

import shutil

import pytest
import yaml

from distroforge.catalog import Catalog, CatalogError
from distroforge.profile import Profile


@pytest.fixture(scope="module")
def catalog() -> Catalog:
    return Catalog.locate()


def test_catalogo_do_repositorio(catalog: Catalog):
    assert len(catalog.bases) == 5
    assert catalog.base("debian").codename == "trixie"
    assert catalog.base("arch").codename == "rolling"


def test_resolucao_debian_kde(catalog: Catalog):
    profile = Profile(base="debian", desktop="kde", apps=["firefox", "git"])
    resolution = catalog.resolve(profile)

    assert "task-kde-desktop" in resolution.packages
    assert "firefox-esr" in resolution.packages
    assert "git" in resolution.packages
    assert resolution.download_mb == 1850 + 210 + 45
    assert resolution.iso_mb == 780 + 30
    assert resolution.disk_mb > resolution.download_mb


def test_resolucao_arch_usa_pacotes_do_arch(catalog: Catalog):
    profile = Profile(base="arch", desktop="kde", apps=["firefox"])
    resolution = catalog.resolve(profile)
    assert "plasma-meta" in resolution.packages
    assert "firefox" in resolution.packages
    assert "task-kde-desktop" not in resolution.packages


def test_toda_base_estavel_tem_adapter_implementado(catalog: Catalog):
    """Tripwire: `status: stable` precisa de builder e instalador registrados.

    Sem isto uma base pode virar "estável" no catálogo (ou um adapter pode
    sumir do registro) e o erro só aparece quando alguém tenta buildar. A
    fase 5 troca openSUSE de `soon` para `stable` — este teste é o que
    garante que os adapters entraram junto.
    """
    from distroforge.builders import BUILDERS
    from distroforge.installers import INSTALLERS

    estaveis = [b for b in catalog.bases if b.is_stable]
    assert estaveis, "nenhuma base estável — o catálogo quebrou"

    for base in estaveis:
        assert base.builder.lower() in BUILDERS, (
            f"{base.label} é estável mas o builder '{base.builder}' não está "
            f"registrado (tem: {', '.join(sorted(BUILDERS))})"
        )
        assert base.installer.lower() in INSTALLERS, (
            f"{base.label} é estável mas o instalador '{base.installer}' não "
            f"está registrado (tem: {', '.join(sorted(INSTALLERS))})"
        )


def test_resolucao_opensuse_pronta_para_a_fase_5(catalog: Catalog):
    """Pré-requisito da fase 5: a camada de catálogo do openSUSE já resolve.

    O que falta na fase 5 são os adapters (`kiwi` + `agama`) — a resolução
    de pacotes, tamanhos e o mapa de nomes por base já funcionam, então
    qualquer regressão aqui é barata de pegar num teste e cara num build.
    """
    profile = Profile(
        base="opensuse", variant="tumbleweed", desktop="kde",
        apps=["firefox", "git"],
    )
    resolution = catalog.resolve(profile)
    base = resolution.base

    assert base.pkg_manager == "zypper"
    assert base.builder == "kiwi"
    assert base.installer.lower() == "agama"
    # nomes do openSUSE, não os do Debian (pattern) nem os do Arch
    assert "patterns-kde-kde" in resolution.packages
    assert "MozillaFirefox" in resolution.packages
    assert "task-kde-desktop" not in resolution.packages
    assert resolution.download_mb > 0
    assert resolution.disk_mb > resolution.download_mb


def test_app_desconhecido(catalog: Catalog):
    profile = Profile(base="debian", desktop="kde", apps=["naoexiste"])
    with pytest.raises(CatalogError, match="unknown apps: naoexiste"):
        catalog.resolve(profile)


def test_desktop_indisponivel_na_base(catalog: Catalog):
    """Um item sem a chave da base é indisponível nela.

    Usa `opensuse`: o `fedora` passou a ter cinnamon/mate/lxqt (fase 6) e
    não sobrou nenhum desktop sem chave nele; o opensuse continua sem.
    """
    profile = Profile(base="opensuse", desktop="cinnamon")
    with pytest.raises(CatalogError, match="is not available on openSUSE"):
        catalog.resolve(profile)


def test_fedora_usa_os_nomes_de_pacote_de_la(catalog: Catalog):
    """Os nomes de pacote vêm do primary.xml do Fedora, não do Debian.

    `i3-wm` é o nome no Debian/Ubuntu; no Fedora o pacote se chama `i3`
    (verificado em repodata/…-primary.xml.zst do F45). Copiar a lista do
    Debian faria a transação do dnf abortar no meio da instalação — é o
    mesmo problema do `brave`/`vscode`, que nem existem lá.
    """
    fedora_wms = {wm.id: (wm.pkgs or {}).get("fedora") for wm in catalog.wms}
    assert fedora_wms["i3"] == ["i3", "i3status", "i3lock", "dmenu", "xterm"]
    assert fedora_wms["sway"] == ["sway", "swaybg", "waybar", "foot"]
    # e os desktops entram como environment do comps (é o que aparece no
    # Software Selection do Anaconda), não como group
    fedora_desks = {
        d.id: (d.pkgs or {}).get("fedora") for d in catalog.graphical_for("fedora")
    }
    for desk in ("kde", "gnome", "xfce", "cinnamon", "mate", "lxqt"):
        assert fedora_desks[desk] == [f"@^{desk}-desktop-environment"], desk


def test_hyprland_nao_existe_no_debian(catalog: Catalog):
    debian = {item.id for item in catalog.graphical_for("debian")}
    arch = {item.id for item in catalog.graphical_for("arch")}
    assert "hyprland" not in debian
    assert "hyprland" in arch


def test_apps_recomendados_debian(catalog: Catalog):
    assert catalog.default_apps("debian") == [
        "firefox",
        "libreoffice",
        "vlc",
        "git",
        "python",
        "htop",
    ]


def test_catalogo_com_base_desconhecida_falha(tmp_path, catalog: Catalog):
    root = tmp_path / "catalog"
    shutil.copytree(catalog.root, root)
    desktops = yaml.safe_load((root / "desktops.yaml").read_text(encoding="utf-8"))
    desktops["desktops"][0]["pkgs"]["gentoo"] = ["kde"]
    (root / "desktops.yaml").write_text(
        yaml.safe_dump(desktops, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )

    with pytest.raises(CatalogError, match="unknown base 'gentoo'"):
        Catalog(root)


def test_catalogo_rico_40_apps(catalog: Catalog):
    """Entregável da fase 4: ~40 apps com pacotes para todas as bases."""
    assert len(catalog.apps) >= 40

    for base in catalog.bases:
        available = catalog.apps_for(base.id)
        assert len(available) >= 38, (
            f"{base.id} tem só {len(available)} apps (faltam pacotes?)"
        )


def test_apps_novos_da_fase_4_estao_completos(catalog: Catalog):
    """Os apps adicionados na fase 4 precisam de pkgs e size nas 5 bases."""
    fase4 = [
        "audacity", "inkscape", "blender", "krita", "nodejs",
        "golang", "rust", "wine", "qbittorrent", "filezilla",
        "remmina", "calibre",
    ]
    bases = [base.id for base in catalog.bases]

    for app_id in fase4:
        app = catalog.app(app_id)
        assert app is not None, f"app '{app_id}' sumiu do catálogo"
        for base_id in bases:
            assert app.packages(base_id), f"{app_id} sem pacote para {base_id}"
            assert app.size_for(base_id) > 0, f"{app_id} sem size para {base_id}"
