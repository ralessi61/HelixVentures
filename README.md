# Helix Ventures — Multi-Agent Startup Due Diligence System

Automated multi-agent due diligence system built for **Helix Ventures**, a venture capital fund. Given a startup name and website URL, the system orchestrates agents in parallel across **market**, **tech**, **team**, and **financial** dimensions and generates a structured Investment Memo.

The project implements the same domain logic **twice** — with **LangGraph** and **CrewAI** — sharing framework-agnostic Pydantic models, prompts, shared-state reducers, tools (mockable or live via Tavily), and a custom Python **MCP Server** (`FastMCP`), exposed via **FastAPI**, containerized with **Docker**, traced with **LangSmith**.

---

## Environment & Setup

> **Python Version Note:**
> - **Google Colab:** Verify the active version in the first cell with `!python --version` and install dependencies directly with `!pip install -q -r requirements.txt`. If a recent Colab runtime upgrade causes a package conflict, switch to the previous runtime via **Runtime → Change runtime type → Runtime version** (when available).

Google Colab (Reproducible Notebook)

Run in the first cell of `notebooks/helix_ventures_demo.ipynb`:

```python
!python --version
!git clone -q https://github.com/ralessi61/HelixVentures.git
%cd /content/HelixVentures
!pip install -q -r requirements.txt
```

Configure API keys via **Colab Secrets** (`OPENAI_API_KEY`, `LANGSMITH_API_KEY`, and optionally `TAVILY_API_KEY` when `USE_REAL_TAVILY=true`).

## Code Quality (Ruff)

### Preview lint and formatting changes (dry-run, no files modified)
```bash
ruff check --fix --diff .
ruff format --diff .
```

### Check for lint errors (read-only)
```bash
ruff check .
```

### Auto-fix lint issues (unused imports, import sorting, etc.)
```bash
ruff check --fix .
```

### Format code
```bash
ruff format .
```

### Verify formatting without modifying files (useful before committing)
```bash
ruff format --check .
```

### Quick routine before every `git commit`
```bash
ruff check --fix .
ruff format .
ruff check .
```

### Check required docstrings
```bash
ruff check --select D src/
```

