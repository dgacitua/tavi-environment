# Entorno TAVI: Python + LangChain en Docker

Imagen única para el curso **Taller de Agentes Virtuales Inteligentes**. Todos los estudiantes ejecutan exactamente el mismo Python, las mismas librerías y las mismas versiones, sin importar si usan Windows, macOS o Linux.

## Qué incluye

| Área | Paquetes |
|---|---|
| Base | Python 3.12, JupyterLab, python-dotenv |
| LangChain | langchain 1.5, langchain-core, langchain-community, text-splitters, LangGraph, LangSmith |
| Modelos locales | llama-cpp-python (CPU + OpenBLAS), langchain-ollama |
| Modelos en la nube | langchain-openai (también LM Studio, Groq, OpenRouter), google-genai, anthropic |
| RAG | sentence-transformers, PyTorch CPU, FAISS, Chroma, pypdf, pdfplumber |
| MCP | mcp[cli] 1.x, langchain-mcp-adapters |

Las versiones directas están en `pyproject.toml`; **todas** las dependencias transitivas quedan fijadas en `uv.lock`.

---

## Parte 1: Profesor (construir y publicar)

Los estudiantes **no construyen** la imagen: la descargan ya hecha. Así la homogeneidad no depende de lo que haya en PyPI el día en que cada uno instala.

### 1. Generar el lockfile (una vez por semestre o al actualizar)

```bash
# Instalar uv: https://docs.astral.sh/uv/
uv lock            # genera uv.lock, válido para cualquier plataforma
git add pyproject.toml uv.lock
```

### 2. Construir y probar localmente

```bash
docker build -t tavi-environment:2027.1.0 .
docker run --rm tavi-environment:2027.1.0 python /opt/tavi/check_env.py
```

El build ejecuta `check_env.py` al final: si algún import falla, la imagen no se genera.

### 3. Publicar en Docker Hub con GitHub Actions (recomendado)

El workflow `.github/workflows/docker-publish.yml` construye la imagen para `linux/amd64` y `linux/arm64` en runners nativos de GitHub (sin emulación) y la publica en Docker Hub.

**Configuración inicial (una sola vez):**

1. En Docker Hub, cree el repositorio público `tavi-environment`.
2. En Docker Hub, vaya a *Account settings > Personal access tokens* y genere un token con permiso **Read & Write**.
3. En GitHub, vaya a *Settings > Secrets and variables > Actions* y agregue:
   - **Variable** `DOCKERHUB_USERNAME`: su usuario u organización de Docker Hub.
   - **Secret** `DOCKERHUB_TOKEN`: el token del paso 2.
4. Reemplace `USUARIO` en `compose.yaml` y `.devcontainer/devcontainer.json` por su usuario de Docker Hub.

**Publicar una versión:**

```bash
git tag v2027.1.0
git push origin v2027.1.0
```

Esto publica `USUARIO/tavi-environment:2027.1.0`, `:2027.1` y `:latest`. El workflow se detiene si la versión del tag no coincide con la de `pyproject.toml` y el `ARG IMAGE_VERSION` del Dockerfile. Los pull requests que modifiquen el entorno solo construyen la imagen, sin publicarla.

**Publicación manual (alternativa):**

```bash
docker login
docker buildx create --use --name tavi-builder
docker buildx build --platform linux/amd64,linux/arm64 \
  -t USUARIO/tavi-environment:2027.1.0 --push .
```

Compilar llama.cpp para arm64 bajo emulación es lento (puede tardar más de 30 minutos), por eso se recomienda GitHub Actions.

**No sobrescriba tags.** Si corrige algo a mitad de semestre, publique `2027.1.1` y avise. Para máxima rigurosidad puede fijar el digest (`imagen@sha256:...`) en `compose.yaml`.

### 4. Actualizar una versión

1. Editar las versiones de paquetes y la versión del entorno en `pyproject.toml`.
2. Actualizar `ARG IMAGE_VERSION` en el Dockerfile y el tag en `compose.yaml` y `devcontainer.json`.
3. `uv lock` y subir los cambios.
4. Crear y subir el tag nuevo (`git tag v2027.1.1 && git push origin v2027.1.1`).

---

## Parte 2: Estudiantes (uso diario)

### Requisitos

- Docker Desktop (Windows/macOS) o Docker Engine + Compose (Linux).
- Unos 4 GB libres de disco para la imagen.

### Primera vez

```bash
# 1. En la carpeta de su proyecto, copiar compose.yaml y .env.example
cp .env.example .env          # y completar las API keys que vaya a usar

# 2. Iniciar sesión en Docker Hub (cuenta gratuita) y descargar la imagen
docker login
docker compose pull

# 3. Levantar JupyterLab
docker compose up
```

> Inicie sesión antes de descargar: Docker Hub limita las descargas anónimas por dirección IP, y en la red de la universidad muchos estudiantes comparten la misma IP. Idealmente, descargue la imagen en su casa antes de la primera clase.

Abrir **http://localhost:8888** e ingresar el token (por defecto `tavi`; se cambia con la variable `JUPYTER_TOKEN`).

### Cómo funciona la carpeta de trabajo

- La carpeta donde está `compose.yaml` aparece dentro del contenedor como `/workspace`.
- Todo lo que guarde ahí (notebooks, código, modelos `.gguf`) **queda en su computador**, aunque borre el contenedor.
- Lo que guarde fuera de `/workspace` se pierde al recrear el contenedor. No instale paquetes con `pip install` dentro: si falta algo, se pide al profesor para que todos tengan lo mismo.

### Comandos útiles

```bash
docker compose up -d                 # levantar en segundo plano
docker compose down                  # detener
docker compose exec lab bash         # abrir una terminal dentro del contenedor
docker compose exec lab python /opt/tavi/check_env.py   # verificar versiones
docker compose run --rm lab python mi_script.py         # ejecutar un script suelto
```

### Usar VS Code en vez de Jupyter

Con la extensión **Dev Containers**, abra la carpeta del proyecto y elija *Reopen in Container*. Se usa el archivo `.devcontainer/devcontainer.json` (requiere que exista `.env`).

### Modelos locales

**llama-cpp-python (dentro del contenedor, CPU):** deje el `.gguf` en `./models/` y cárguelo con la ruta del contenedor:

```python
from langchain_community.llms import LlamaCpp

llm = LlamaCpp(model_path="/workspace/models/modelo.gguf", n_ctx=4096, n_batch=256, temperature=0.7)
```

**Ollama o LM Studio (en su computador, con GPU):** Docker en macOS no tiene acceso a la GPU (Metal), y en Windows/Linux requiere configuración extra. Para aprovechar la GPU, ejecute Ollama o LM Studio fuera de Docker y conéctese desde el contenedor:

```python
import os
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

llm = ChatOllama(model="llama3.2")        # usa OLLAMA_HOST automáticamente
lms = ChatOpenAI(base_url=os.environ["LMSTUDIO_BASE_URL"], api_key="lm-studio", model="nombre-del-modelo")
```

### Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `port is already allocated` | Otro Jupyter usa el 8888. Cambie a `"127.0.0.1:8889:8888"` en `compose.yaml`. |
| En Linux, archivos creados quedan con otro dueño | Su UID no es 1000. Descomente `user:` en `compose.yaml` con el valor de `id -u`. |
| En Linux, el contenedor no llega a Ollama | Ollama escucha solo en 127.0.0.1. Inícielo con `OLLAMA_HOST=0.0.0.0 ollama serve`. En LM Studio, active "Serve on Local Network". |
| `Illegal instruction` al cargar un modelo | Avise al profesor: la imagen debe construirse con `GGML_NATIVE=OFF`. |

---

## Licencia

Distribuido bajo licencia MIT. Ver `LICENSE.txt`.
