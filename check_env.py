"""Verifica que el entorno TAVI esté completo y muestra las versiones instaladas.

Uso dentro del contenedor:
    python /opt/tavi/check_env.py            # informe completo
    python /opt/tavi/check_env.py --quiet    # solo errores (usado en el build)
"""

import importlib
import os
import platform
import sys
from importlib.metadata import PackageNotFoundError, version

# (nombre del paquete en PyPI, módulo a importar)
PAQUETES = [
    ("langchain", "langchain"),
    ("langchain-core", "langchain_core"),
    ("langchain-community", "langchain_community"),
    ("langchain-text-splitters", "langchain_text_splitters"),
    ("langgraph", "langgraph"),
    ("langsmith", "langsmith"),
    ("langchain-ollama", "langchain_ollama"),
    ("langchain-openai", "langchain_openai"),
    ("langchain-google-genai", "langchain_google_genai"),
    ("langchain-anthropic", "langchain_anthropic"),
    ("langchain-huggingface", "langchain_huggingface"),
    ("llama-cpp-python", "llama_cpp"),
    ("torch", "torch"),
    ("sentence-transformers", "sentence_transformers"),
    ("faiss-cpu", "faiss"),
    ("langchain-chroma", "langchain_chroma"),
    ("pypdf", "pypdf"),
    ("pdfplumber", "pdfplumber"),
    ("mcp", "mcp"),
    ("langchain-mcp-adapters", "langchain_mcp_adapters"),
    ("python-dotenv", "dotenv"),
    ("jupyterlab", "jupyterlab"),
]


def main() -> int:
    quiet = "--quiet" in sys.argv
    errores = []

    if not quiet:
        print(f"Imagen TAVI: {os.getenv('TAVI_IMAGE_VERSION', 'desconocida')}")
        print(f"Python {platform.python_version()} en {platform.machine()}\n")

    for dist, modulo in PAQUETES:
        try:
            importlib.import_module(modulo)
            v = version(dist)
            if not quiet:
                print(f"  OK  {dist:<26} {v}")
        except (ImportError, PackageNotFoundError) as exc:
            errores.append(dist)
            print(f"  ERR {dist:<26} {exc}")

    if not quiet and "llama-cpp-python" not in errores:
        import llama_cpp

        info = llama_cpp.llama_print_system_info().decode().strip()
        print(f"\nllama.cpp system info: {info}")

    if errores:
        print(f"\nFaltan o fallan {len(errores)} paquetes: {', '.join(errores)}")
        return 1
    if not quiet:
        print("\nEntorno correcto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
