"""Interface de linha de comando do DistroForge."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .builders.base import BuildError
from .catalog import Catalog, CatalogError, Resolution
from .container import ContainerError
from .i18n import current_lang, t
from .orchestrator import Orchestrator, Plan
from .profile import ARCHES, BASES, INSTALL_MODES, Profile, ProfileError


# ------------------------------------------------------------------ formatação

def _color(code: str, text: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"\033[{code}m{text}\033[0m"


def dim(text: str) -> str:
    return _color("2", text)


def bold(text: str) -> str:
    return _color("1", text)


def green(text: str) -> str:
    return _color("32", text)


def blue(text: str) -> str:
    return _color("36", text)


def yellow(text: str) -> str:
    return _color("33", text)


def fmt_mb(mb: int) -> str:
    if mb >= 1024:
        value = f"{mb / 1024:.1f}"
        # i18n: o separador decimal é localizado (pt/es usam vírgula)
        if current_lang() in ("pt", "es"):
            value = value.replace(".", ",")
        return t("cli.units.gb", value=value)
    return t("cli.units.mb", value=str(mb))


def _row(key: str, value: str) -> str:
    return f"  {dim(key.ljust(10))} {value}"


def print_plan(plan: Plan) -> None:
    profile = plan.profile
    resolution: Resolution = plan.resolution

    print()
    print(f"  {bold(profile.product_name)}  {dim('· ' + profile.hostname)}")
    print(_row(t("cli.row.base"), f"{resolution.base.label} {resolution.base.release}".strip()))
    print(_row(t("cli.row.builder"), plan.builder))
    print(_row(t("cli.row.installer"), plan.installer))
    print(_row(t("cli.row.distro"), plan.distribution))
    print(_row(t("cli.row.arch"), profile.arch))

    desktop_size = resolution.desktop.size_for(resolution.base.id)
    print(_row(t("cli.row.desktop"), f"{resolution.desktop.label}  {dim(fmt_mb(desktop_size))}"))
    apps_size = sum(app.size_for(resolution.base.id) for app in resolution.apps)
    print(
        _row(
            t("cli.row.apps"),
            f"{t('cli.plan.apps_selected', count=len(resolution.apps))}  {dim(fmt_mb(apps_size))}"
            if resolution.apps
            else dim(t("cli.plan.none")),
        )
    )
    print(_row(t("cli.row.packages"), str(len(resolution.packages))))
    print(_row(t("cli.row.iso"), fmt_mb(resolution.iso_mb)))
    print(_row(t("cli.row.download"), blue(fmt_mb(resolution.download_mb))))
    print(_row(t("cli.row.disk"), fmt_mb(resolution.disk_mb)))

    for warning in plan.warnings:
        print(f"  {yellow('!')} {dim(warning)}")
    print()


# ---------------------------------------------------------------------- comandos

def cmd_init(args: argparse.Namespace) -> int:
    catalog = Catalog.locate()
    base = catalog.base(args.base)

    graphical = {item.id: item for item in catalog.graphical_for(base.id)}
    if args.desktop not in graphical:
        raise CatalogError(
            t(
                "cli.init.desktop_unavailable",
                desktop=args.desktop,
                base=base.label,
                available=", ".join(graphical),
            )
        )

    if args.apps:
        apps = [app.strip() for app in args.apps.split(",") if app.strip()]
    else:
        apps = catalog.default_apps(base.id)

    profile = Profile(
        name=args.name,
        version=args.version_name,
        base=base.id,
        variant=args.variant or base.build_codename,
        arch=args.arch,
        install_mode=args.install_mode,
        desktop=args.desktop,
        apps=apps,
    )

    out = Path(args.out)
    if out.exists() and not args.force:
        raise FileExistsError(t("cli.init.exists", path=out))
    profile.save(out)

    print(f"{green('✓')} {t('cli.init.created', path=bold(str(out)))}")
    print(_row(t("cli.row.base"), base.label))
    print(_row(t("cli.row.desktop"), graphical[profile.desktop].label))
    print(_row(t("cli.row.apps"), str(len(profile.apps))))
    print(dim(t("cli.init.next_step", path=str(out))))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    profile = Profile.from_file(args.file)
    catalog = Catalog.locate()
    resolution = catalog.resolve(profile)

    print(f"{green('✓')} {t('cli.validate.valid', name=bold(profile.product_name))}")
    print(_row(t("cli.row.base"), resolution.base.label))
    print(_row(t("cli.row.desktop"), resolution.desktop.label))
    print(_row(t("cli.row.packages"), str(len(resolution.packages))))
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    profile = Profile.from_file(args.file)
    orchestrator = Orchestrator(Catalog.locate())
    print_plan(orchestrator.plan(profile))
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    profile = Profile.from_file(args.file)
    orchestrator = Orchestrator(Catalog.locate())
    generated = orchestrator.generate(profile, args.out, force=args.force)

    print(f"{green('✓')} {t('cli.generate.tree', path=bold(str(generated.workdir)))}")
    print(_row(t("cli.row.files"), str(len(generated.files))))
    print(_row(t("cli.row.overlay"), str(generated.overlay)))
    print()
    for path in generated.files:
        try:
            shown = path.relative_to(generated.workdir)
        except ValueError:
            shown = path
        print(f"  {dim('·')} {shown}")
    print()
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    profile = Profile.from_file(args.file)
    orchestrator = Orchestrator(Catalog.locate())
    plan = orchestrator.plan(profile)
    print_plan(plan)

    result = orchestrator.build(
        profile,
        args.out,
        force=args.force,
        dry_run=args.dry_run,
    )

    if result.dry_run:
        print(f"{yellow('·')} {t('cli.build.dry_run')}")
        print("  " + " ".join(result.command))
        return 0

    print(f"{green('✓')} {t('cli.build.iso_done', path=bold(str(result.iso)))}")
    if result.log:
        print(_row(t("cli.row.log"), str(result.log)))
    return 0


def cmd_gui(args: argparse.Namespace) -> int:
    try:
        from .gui.app import main as gui_main
    except ImportError:
        print(
            t("cli.gui.no_pyside6"),
            file=sys.stderr,
        )
        return 2
    return gui_main([])


def cmd_catalog(args: argparse.Namespace) -> int:
    catalog = Catalog.locate()
    print(f"\n  {bold(t('cli.catalog.title'))}  {dim(str(catalog.root))}\n")

    bases = [catalog.base(args.base)] if args.base else catalog.bases
    for base in bases:
        mark = green("●") if base.is_stable else dim("○")
        print(
            f"  {mark} {bold(base.label):<18} {dim(base.release):<18} "
            f"{dim(base.pkg_manager):<8} {t('cli.catalog.iso_size', size=fmt_mb(base.iso_size))}"
        )
        if args.base:
            print()
            desktops = catalog.graphical_for(base.id)
            print(f"    {dim(t('cli.catalog.desktops'))}")
            for item in desktops:
                print(
                    f"    · {item.label:<16} {dim(fmt_mb(item.size_for(base.id))):<10} "
                    f"{dim(', '.join(item.packages(base.id)))}"
                )
            app_count = len(catalog.apps_for(base.id))
            print(f"\n    {dim(t('cli.catalog.apps_available', count=app_count))}\n")
    print()
    return 0


# ------------------------------------------------------------------------ parser

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="distroforge",
        description=t("cli.parser.description"),
    )
    parser.add_argument("--version", action="version", version=f"distroforge {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help=t("cli.cmd.init.help"))
    init.add_argument("--base", default="debian", choices=BASES)
    init.add_argument("--desktop", default="kde", help=t("cli.cmd.init.desktop_help"))
    init.add_argument("--apps", help=t("cli.cmd.init.apps_help"))
    init.add_argument("--name", default=t("cli.init.default_name"))
    init.add_argument("--version", dest="version_name", default="1.0")
    init.add_argument("--variant", default="", help=t("cli.cmd.init.variant_help"))
    init.add_argument("--arch", default="amd64", choices=ARCHES)
    init.add_argument("--install-mode", default="netinstall", choices=INSTALL_MODES)
    init.add_argument("--out", default="profile.yaml")
    init.add_argument("--force", action="store_true")
    init.set_defaults(func=cmd_init)

    validate = subparsers.add_parser("validate", help=t("cli.cmd.validate.help"))
    validate.add_argument("file")
    validate.set_defaults(func=cmd_validate)

    plan = subparsers.add_parser("plan", help=t("cli.cmd.plan.help"))
    plan.add_argument("file")
    plan.set_defaults(func=cmd_plan)

    generate = subparsers.add_parser(
        "generate", help=t("cli.cmd.generate.help")
    )
    generate.add_argument("file")
    generate.add_argument("--out", default="build")
    generate.add_argument("--force", action="store_true")
    generate.set_defaults(func=cmd_generate)

    build = subparsers.add_parser("build", help=t("cli.cmd.build.help"))
    build.add_argument("file")
    build.add_argument("--out", default="out")
    build.add_argument("--force", action="store_true")
    build.add_argument("--dry-run", action="store_true", help=t("cli.cmd.build.dry_run_help"))
    build.set_defaults(func=cmd_build)

    gui = subparsers.add_parser("gui", help=t("cli.cmd.gui.help"))
    gui.set_defaults(func=cmd_gui)

    catalog = subparsers.add_parser("catalog", help=t("cli.cmd.catalog.help"))
    catalog.add_argument("--base", help=t("cli.cmd.catalog.base_help"))
    catalog.set_defaults(func=cmd_catalog)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        return int(args.func(args) or 0)
    except (ProfileError, CatalogError, FileExistsError, ContainerError) as error:
        print(f"{_color('31', t('cli.error_prefix'))} {error}", file=sys.stderr)
        return 2
    except BuildError as error:
        print(f"{_color('31', t('cli.fail_prefix'))} {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(t("cli.interrupted"), file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
