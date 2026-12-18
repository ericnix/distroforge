"""Orquestrador: liga perfil → catálogo → instalador → builder.

É o único lugar que conhece as duas dimensões ao mesmo tempo. A GUI e a CLI
conversam só com ele.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from .builders import BUILDERS, BuildError, BuildResult
from .catalog import Catalog, CatalogError, Resolution
from .container import remove_tree
from .i18n import t
from .installers import INSTALLERS
from .profile import Profile


@dataclass(slots=True)
class Plan:
    """O que será feito, sem tocar em disco."""

    profile: Profile
    resolution: Resolution
    builder: str
    installer: str
    warnings: list[str] = field(default_factory=list)

    @property
    def distribution(self) -> str:
        return self.profile.variant or self.resolution.base.build_codename


@dataclass(slots=True)
class Generated:
    workdir: Path
    overlay: Path
    files: list[Path]
    plan: Plan


class Orchestrator:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    # --------------------------------------------------------------- planejar

    def plan(self, profile: Profile) -> Plan:
        resolution = self.catalog.resolve(profile)
        base = resolution.base

        builder_name = (base.builder or "live-build").lower()
        installer_name = (base.installer or "calamares").lower()

        if builder_name not in BUILDERS or installer_name not in INSTALLERS:
            missing = []
            if builder_name not in BUILDERS:
                missing.append(t("orchestrator.missing.builder", name=builder_name))
            if installer_name not in INSTALLERS:
                missing.append(t("orchestrator.missing.installer", name=installer_name))
            raise CatalogError(
                t(
                    "orchestrator.error.unimplemented",
                    base=base.label,
                    missing=t("orchestrator.missing.join").join(missing),
                    builders=", ".join(sorted(BUILDERS)),
                    installers=", ".join(sorted(INSTALLERS)),
                )
            )

        return Plan(
            profile=profile,
            resolution=resolution,
            builder=builder_name,
            installer=installer_name,
            warnings=self._warnings(profile, resolution),
        )

    def _warnings(self, profile: Profile, resolution: Resolution) -> list[str]:
        warnings: list[str] = []
        base = resolution.base

        if not base.is_stable:
            warnings.append(t("orchestrator.warn.unstable", base=base.label))
        if profile.install_mode == "offline":
            warnings.append(t("orchestrator.warn.offline"))
        if profile.arch != "amd64":
            warnings.append(t("orchestrator.warn.arch_untested", arch=profile.arch))
        if base.id == "ubuntu":
            warnings.append(t("orchestrator.warn.ubuntu_poc"))
        # openSUSE cumpre o `minimal` com a ISO offline (tem /install), mas o
        # cache do medium é um subconjunto: o usuário precisa saber que,
        # sem rede, só instala o que está lá.
        if base.id == "opensuse" and profile.offline_fallback == "minimal":
            warnings.append(t("orchestrator.warn.opensuse_offline_iso"))
        if resolution.desktop.kind == "wm":
            warnings.append(t("orchestrator.warn.wm", desktop=resolution.desktop.label))

        external = [app.label for app in resolution.apps if app.external]
        if external:
            warnings.append(
                t("orchestrator.warn.external_apps", apps=", ".join(external))
            )
        if not resolution.apps:
            warnings.append(t("orchestrator.warn.no_apps"))

        return warnings

    # --------------------------------------------------------------- gerar

    def generate(
        self,
        profile: Profile,
        out_dir: str | Path,
        *,
        force: bool = False,
    ) -> Generated:
        plan = self.plan(profile)
        workdir = Path(out_dir) / profile.hostname

        if workdir.exists():
            if not force:
                raise FileExistsError(
                    t("orchestrator.error.workdir_exists", path=workdir)
                )
            remove_tree(workdir)
        workdir.mkdir(parents=True)

        profile.save(workdir / "profile.yaml")
        files: list[Path] = [workdir / "profile.yaml"]

        overlay = workdir / "overlay"
        installer = INSTALLERS[plan.installer]()
        files.extend(
            installer.generate(profile, plan.resolution, self.catalog, overlay)
        )

        builder = BUILDERS[plan.builder]()
        files.extend(
            builder.prepare(profile, plan.resolution, self.catalog, workdir, overlay)
        )

        return Generated(workdir=workdir, overlay=overlay, files=files, plan=plan)

    # --------------------------------------------------------------- buildar

    def build(
        self,
        profile: Profile,
        out_dir: str | Path,
        *,
        force: bool = False,
        dry_run: bool = False,
        on_line=None,
    ) -> BuildResult:
        generated = self.generate(profile, out_dir, force=force)
        builder = BUILDERS[generated.plan.builder]()

        result = builder.build(
            profile, generated.workdir, dry_run=dry_run, on_line=on_line
        )
        if dry_run:
            return result

        if result.returncode != 0:
            raise BuildError(
                t(
                    "orchestrator.error.build_failed",
                    code=result.returncode,
                    log=result.log,
                )
            )
        if result.iso is None or not result.iso.is_file():
            raise BuildError(
                t("orchestrator.error.no_iso", log=result.log)
            )

        destination = Path(out_dir) / profile.iso_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(result.iso), destination)
        result.iso = destination
        return result
