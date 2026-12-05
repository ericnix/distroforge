"""Entry point do AppImage do DistroForge GUI.

Separado de ``distroforge.gui.app`` de propósito: o PyInstaller precisa de um
script de arranque (não de um entry point de console-script) e este arquivo é
o que o AppRun do AppImage executa. A lógica continua toda no módulo
``distroforge.gui`` — aqui só há o repasse, para o empacotamento não
acrescentar comportamento próprio.
"""

from __future__ import annotations

import multiprocessing
import sys


def main() -> int:
    # O PyInstaller extrai o bundle para /tmp quando roda a partir da imagem
    # montada; sem isso o multiprocessing (usado pelo BuildWorker) reexecuta
    # este arquivo como se fosse o aplicativo.
    multiprocessing.freeze_support()
    from distroforge.gui.app import main as app_main

    return app_main() or 0


if __name__ == "__main__":
    sys.exit(main())
