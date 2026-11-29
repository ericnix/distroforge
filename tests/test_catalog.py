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


def test_app_desconhecido(catalog: Catalog):
    profile = Profile(base="debian", desktop="kde", apps=["naoexiste"])
    with pytest.raises(CatalogError, match="apps desconhecidos: naoexiste"):
        catalog.resolve(profile)


def test_desktop_indisponivel_na_base(catalog: Catalog):
    profile = Profile(base="fedora", desktop="cinnamon")
    with pytest.raises(CatalogError, match="não está disponível em Fedora"):
        catalog.resolve(profile)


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

    with pytest.raises(CatalogError, match="base desconhecida 'gentoo'"):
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
