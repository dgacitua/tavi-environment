# TAVI Environment: Python + LangChain in Docker

This project builds an image containing all the dependencies required to develop AI agents for the TAVI course (Taller de Agentes Virtuales Inteligentes, Intelligent Virtual Agents Workshop), including Python, LangChain, Pydantic, and JupyterLab.

## Guidelines for editing the repository

- OpenCode is the recommended coding assistant agent.
- Documentation and code comments must be written in Spanish.
- Verify that `uv` is installed before making any changes to the repository with the agent. If not installed, suggest the user to do so (see install instructions below).
- When editing the dependencies in `pyproject.toml`, run `uv lock` to pin the new versions.

## Installing `uv`

### Linux / macOS

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```