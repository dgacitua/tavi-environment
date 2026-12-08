"""Sincroniza las referencias de la imagen con la versión de pyproject.toml."""

import re
import sys
import tomllib
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((RAIZ / "pyproject.toml").read_text())["project"]["version"]
REFERENCIAS = {
    "Dockerfile": r"(?m)^(ARG IMAGE_VERSION=)[^\s]+($)",
    "compose.yaml": r"(image: [^\s]+/tavi-environment:\$\{IMAGE_VERSION:-)[^}]+(\})",
    ".devcontainer/devcontainer.json": r'("image": "[^"]+/tavi-environment:)[^"]+(")',
    ".env.example": r"(?m)^(IMAGE_VERSION=)[^\r\n]*($)",
}


def main() -> int:
    comprobar = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not comprobar:
        print("Uso: python scripts/sync_version.py [--check]", file=sys.stderr)
        return 2

    pendientes = {}
    for archivo, patron in REFERENCIAS.items():
        ruta = RAIZ / archivo
        original = ruta.read_text()
        actualizado, coincidencias = re.subn(
            patron,
            lambda hallazgo: f"{hallazgo[1]}{VERSION}{hallazgo[2]}",
            original,
        )
        if coincidencias != 1:
            print(f"No se encontró una única referencia en {archivo}", file=sys.stderr)
            return 1
        if actualizado != original:
            pendientes[archivo] = actualizado

    if comprobar and pendientes:
        print(f"Versiones desactualizadas: {', '.join(pendientes)}", file=sys.stderr)
        return 1
    for archivo, contenido in pendientes.items():
        (RAIZ / archivo).write_text(contenido)
    return 0


if __name__ == "__main__":
    sys.exit(main())
