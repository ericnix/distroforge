"""Janela principal do DistroForge."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..catalog import Catalog, CatalogError
from ..i18n import LANGS, NATIVE_NAME, current_lang, set_lang, t
from ..orchestrator import Orchestrator
from ..profile import Profile, ProfileError, slugify
from .build_worker import BuildWorker
from .pages import AppsPage, BasePage, BuildPage, DesktopPage, DetailsPage, SummaryPanel
from .qemu import launch_qemu
from .theme import ACCENT, MUTED, STYLESHEET

# i18n: chaves — resolvidas com t() no momento da renderização (ver _go)
STEPS = [
    ("gui.steps.base", "gui.steps.base.desc"),
    ("gui.steps.desktop", "gui.steps.desktop.desc"),
    ("gui.steps.programs", "gui.steps.programs.desc"),
    ("gui.steps.customize", "gui.steps.customize.desc"),
    ("gui.steps.build", "gui.steps.build.desc"),
]


@dataclass
class GuiState:
    base: str = "debian"
    desktop: str = "kde"
    apps: set[str] = field(default_factory=set)
    # i18n: re-resolver ao trocar idioma (default_factory roda na instanciação)
    name: str = field(default_factory=lambda: t("gui.state.default_name"))
    version: str = "1.0"
    color: str = ACCENT


class MainWindow(QMainWindow):
    def __init__(self, catalog: Catalog, out_dir: Path | None = None) -> None:
        super().__init__()
        self.catalog = catalog
        self.orchestrator = Orchestrator(catalog)
        self.state = GuiState(apps=set(catalog.default_apps("debian")))
        self.out_dir = out_dir or Path.cwd() / "out"
        self.worker: BuildWorker | None = None
        self.lang_combo: QComboBox | None = None

        self.setWindowTitle("DistroForge")
        self.resize(1120, 760)
        self._build_ui()

    def _build_ui(self) -> None:
        """(Re)constrói a interface no idioma atual.

        Todo texto é montado aqui, então refazer é o que garante que nada
        fica para trás na troca de idioma. `self.state` sobrevive às
        páginas — elas leem dele ao construir (`BasePage` marca a base,
        `DesktopPage` chama `load()` e marca o desktop, `AppsPage` filtra
        por `state.apps`) — então o progresso do assistente se mantém.
        """
        previous = self.centralWidget()
        index = self.stack.currentIndex() if getattr(self, "stack", None) else 0

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)
        self.setCentralWidget(central)
        if previous is not None:
            previous.deleteLater()

        root.addWidget(self._build_sidebar())
        root.addWidget(self._build_main(), 1)
        self.summary = SummaryPanel()
        root.addWidget(self.summary)

        self._refresh()
        self._go(index)

    def _on_lang_changed(self, index: int) -> None:
        """Troca o idioma e refaz a interface.

        Ignorado durante o build: o worker emite sinais para widgets que
        esta troca destruiria. O combo fica desabilitado enquanto roda, mas
        a guarda cobre o caso de o sinal chegar na borda.
        """
        lang = LANGS[index]
        if lang == current_lang():
            return
        if self.worker is not None and self.worker.isRunning():
            return
        set_lang(lang)
        self._build_ui()

    # ------------------------------------------------------------- construção

    def _build_sidebar(self) -> QFrame:
        side = QFrame()
        side.setObjectName("panel")
        side.setFixedWidth(206)
        layout = QVBoxLayout(side)
        layout.setContentsMargins(14, 16, 14, 16)
        layout.setSpacing(4)

        brand = QLabel("DistroForge")  # i18n: nome próprio — não traduzir
        font = QFont()
        font.setPointSize(13)
        font.setBold(True)
        brand.setFont(font)
        layout.addWidget(brand)

        # i18n: re-resolver ao trocar idioma (itens montados só no __init__)
        subtitle = QLabel(t("gui.sidebar.subtitle"))
        subtitle.setObjectName("tiny")
        layout.addWidget(subtitle)
        layout.addSpacing(12)

        self.steps = QListWidget()
        self.steps.setFocusPolicy(Qt.NoFocus)
        for index, (name_key, _) in enumerate(STEPS, start=1):
            item = QListWidgetItem(f"{index}. {t(name_key)}")
            item.setSizeHint(QSize(0, 34))
            self.steps.addItem(item)
        self.steps.currentRowChanged.connect(self._go)
        layout.addWidget(self.steps, 1)

        note = QLabel(t("gui.sidebar.phase"))
        note.setObjectName("tiny")
        layout.addWidget(note)

        # Idioma: lista fixa na ordem de LANGS; o índice é o atual, setado
        # ANTES de conectar para o setCurrentIndex não disparar a troca na
        # reconstrução da interface.
        layout.addSpacing(10)
        self.lang_combo = QComboBox()
        for lang in LANGS:
            self.lang_combo.addItem(NATIVE_NAME[lang], lang)
        self.lang_combo.setCurrentIndex(LANGS.index(current_lang()))
        self.lang_combo.setToolTip(t("gui.lang.tooltip"))
        self.lang_combo.currentIndexChanged.connect(self._on_lang_changed)
        layout.addWidget(self.lang_combo)
        return side

    def _build_main(self) -> QWidget:
        main = QWidget()
        layout = QVBoxLayout(main)
        layout.setContentsMargins(4, 0, 4, 0)
        layout.setSpacing(10)

        self.header = QLabel()
        self.header.setObjectName("h1")
        layout.addWidget(self.header)

        self.header_sub = QLabel()
        self.header_sub.setObjectName("muted")
        self.header_sub.setWordWrap(True)
        layout.addWidget(self.header_sub)

        self.stack = QStackedWidget()

        self.base_page = BasePage(self.catalog, self.state)
        self.base_page.changed.connect(self._on_base_changed)

        self.desktop_page = DesktopPage(self.catalog, self.state)
        self.desktop_page.changed.connect(self._refresh)

        self.apps_page = AppsPage(self.catalog, self.state)
        self.apps_page.changed.connect(self._refresh)

        self.details_page = DetailsPage(self.state)
        self.details_page.changed.connect(self._refresh)

        self.build_page = BuildPage(self.orchestrator, self.out_dir)
        self.build_page.build_requested.connect(self._start_build)

        for page in (
            self.base_page,
            self.desktop_page,
            self.apps_page,
            self.details_page,
            self.build_page,
        ):
            self.stack.addWidget(page)
        layout.addWidget(self.stack, 1)

        footer = QHBoxLayout()
        # i18n: re-resolver ao trocar idioma (o texto do próximo é refeito em _go)
        self.back_button = QPushButton(t("gui.nav.back"))
        self.back_button.clicked.connect(lambda: self._go(self.stack.currentIndex() - 1))
        footer.addWidget(self.back_button)
        footer.addStretch(1)
        self.next_button = QPushButton(t("gui.nav.next"))
        self.next_button.setObjectName("primary")
        self.next_button.clicked.connect(lambda: self._go(self.stack.currentIndex() + 1))
        footer.addWidget(self.next_button)
        layout.addLayout(footer)

        return main

    # ---------------------------------------------------------------- estado

    def current_profile(self) -> Profile:
        base = self.catalog.base(self.state.base)
        return Profile(
            name=self.state.name.strip() or t("gui.state.fallback_name"),
            version=self.state.version.strip() or "1.0",
            base=base.id,
            variant=base.build_codename,
            desktop=self.state.desktop,
            apps=sorted(self.state.apps),
            color=self.state.color,
        )

    def _on_base_changed(self) -> None:
        self.desktop_page.load(self.state.base)
        self.apps_page.load(self.state.base)
        self._refresh()

    def _refresh(self) -> None:
        try:
            profile = self.current_profile()
            resolution = self.catalog.resolve(profile)
        except (CatalogError, ProfileError) as error:
            self.summary.show_error(str(error))
            self.next_button.setEnabled(False)
            return

        self.summary.set_resolution(resolution, profile)
        self.build_page.update_plan(resolution)
        self.next_button.setEnabled(True)

    # ------------------------------------------------------------ navegação

    def _go(self, index: int) -> None:
        index = max(0, min(index, len(STEPS) - 1))
        if self.steps.currentRow() != index:
            self.steps.blockSignals(True)
            self.steps.setCurrentRow(index)
            self.steps.blockSignals(False)

        self.stack.setCurrentIndex(index)
        # i18n: re-resolver ao trocar idioma (chamar _go de novo após set_lang)
        name_key, description_key = STEPS[index]
        self.header.setText(t(name_key))
        self.header_sub.setText(t(description_key))
        self.back_button.setEnabled(index > 0)
        self.next_button.setVisible(index < len(STEPS) - 1)
        if index == len(STEPS) - 2:
            self.next_button.setText(t("gui.nav.go_to_build"))
        else:
            self.next_button.setText(t("gui.nav.next"))
        if index == len(STEPS) - 1:
            self._refresh()

    # ---------------------------------------------------------------- build

    def _start_build(self) -> None:
        try:
            profile = self.current_profile()
            self.orchestrator.plan(profile)
        except (CatalogError, ProfileError) as error:
            QMessageBox.warning(self, t("gui.dialog.invalid_profile"), str(error))
            return

        if self.worker is not None and self.worker.isRunning():
            return

        self.build_page.log.clear()
        self.build_page.set_running(True)
        self.next_button.setEnabled(False)
        # Não dá para trocar de idioma no meio do build: a troca refaz a
        # interface e o worker emite para os widgets que seriam destruídos.
        if self.lang_combo is not None:
            self.lang_combo.setEnabled(False)

        self.worker = BuildWorker(self.orchestrator, profile, self.out_dir)
        self.worker.line.connect(self.build_page.append)
        self.worker.succeeded.connect(self._build_succeeded)
        self.worker.failed.connect(self._build_failed)
        self.worker.start()

    def _lang_combo_back(self) -> None:
        if self.lang_combo is not None:
            self.lang_combo.setEnabled(True)

    def _build_succeeded(self, iso: str) -> None:
        self.build_page.set_running(False)
        self.build_page.finished(Path(iso))
        self.next_button.setEnabled(True)
        self._lang_combo_back()

    def _build_failed(self, message: str) -> None:
        self.build_page.set_running(False)
        self.build_page.failed(message)
        self.next_button.setEnabled(True)
        self._lang_combo_back()
        QMessageBox.critical(self, t("gui.dialog.build_failed"), message)

    def _test_qemu(self) -> None:
        iso = self.build_page.iso
        if iso is None or not iso.is_file():
            return
        try:
            launch_qemu(iso)
        except (RuntimeError, OSError) as error:
            QMessageBox.critical(self, "QEMU", str(error))  # i18n: nome próprio — não traduzir

    def _open_folder(self) -> None:
        iso = self.build_page.iso
        folder = iso.parent if iso is not None else self.out_dir
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))


def main(argv: list[str] | None = None) -> int:
    app = QApplication(argv if argv is not None else sys.argv)
    app.setApplicationName("DistroForge")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    try:
        catalog = Catalog.locate()
    except CatalogError as error:
        QMessageBox.critical(None, "DistroForge", str(error))  # i18n: nome próprio — não traduzir
        return 1

    window = MainWindow(catalog)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
