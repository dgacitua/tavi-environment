# syntax=docker/dockerfile:1
# Imagen oficial del curso TAVI: Python 3.12 + LangChain + llama.cpp (CPU/OpenBLAS) + JupyterLab
ARG PYTHON_VERSION=3.12
ARG DEBIAN_RELEASE=trixie

########################  Etapa 1: construcción  ########################
FROM python:${PYTHON_VERSION}-slim-${DEBIAN_RELEASE} AS builder

# uv: instalador rápido que respeta el lockfile al pie de la letra
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /bin/

# Compiladores y OpenBLAS solo para compilar llama-cpp-python (no llegan a la imagen final)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential cmake git pkg-config libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/tavi/.venv \
    # GGML_NATIVE=OFF es clave: sin esto llama.cpp se optimiza para la CPU de la máquina
    # que construye y falla con "Illegal instruction" en los computadores de los estudiantes.
    CMAKE_ARGS="-DGGML_NATIVE=OFF"

WORKDIR /opt/tavi
COPY pyproject.toml uv.lock ./
# --locked: falla si uv.lock no coincide con pyproject.toml (nada se resuelve "al vuelo")
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project --no-dev

########################  Etapa 2: imagen final  ########################
FROM python:${PYTHON_VERSION}-slim-${DEBIAN_RELEASE}

ARG IMAGE_VERSION=2027.1.1
LABEL org.opencontainers.image.title="tavi-environment" \
      org.opencontainers.image.description="Entorno del curso Taller de Agentes Virtuales Inteligentes (USACH)" \
      org.opencontainers.image.version="${IMAGE_VERSION}" \
      org.opencontainers.image.licenses="MIT"

# Solo librerías de ejecución (sin compiladores)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libopenblas0 libgomp1 git curl tini \
    && rm -rf /var/lib/apt/lists/*

# Usuario sin privilegios (UID 1000 coincide con el usuario típico de Linux)
RUN useradd --create-home --uid 1000 --shell /bin/bash tavi

# El venv va en la MISMA ruta que en la etapa de construcción
COPY --from=builder --chown=tavi:tavi /opt/tavi/.venv /opt/tavi/.venv
COPY --chown=tavi:tavi pyproject.toml uv.lock check_env.py /opt/tavi/
COPY --chown=tavi:tavi tests/dummy_llm_test.py /opt/tavi/tests/

ENV PATH="/opt/tavi/.venv/bin:${PATH}" \
    VIRTUAL_ENV=/opt/tavi/.venv \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/home/tavi/.cache/huggingface \
    TAVI_IMAGE_VERSION=${IMAGE_VERSION}

USER tavi
WORKDIR /workspace
EXPOSE 8888

# Falla el build si algún import clave no funciona
RUN python /opt/tavi/check_env.py --quiet
RUN python -m unittest discover -s /opt/tavi/tests -p '*_test.py'

ENTRYPOINT ["tini", "--"]
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--ServerApp.root_dir=/workspace"]
