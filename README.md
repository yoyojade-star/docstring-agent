# docstring-agent

Small demo that uses **Google Gemini** (`google-genai`) to add **Google-style Python docstrings** to `.py` files. Prompts are assembled from markdown at the repo root (`SOUL.md`, `TOOL.md`, and `SKILL.md` or `skill.md`). The CLI lives in `demo/test_agent.py`.

## Prerequisites

- Python 3.10+ (recommended)
- A Gemini API key in the environment (the client reads **`GEMINI_API_KEY`** by default—see the [google-genai](https://github.com/googleapis/python-genai) docs if you use a different setup)

## Setup

```powershell
cd path\to\docstring-agent
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r demo\requirements.txt
```

## Project layout

| Location | Purpose |
|----------|---------|
| `demo/test_agent.py` | CLI: batch docstring generation |
| `demo/calculator.py` | Example module |
| `demo/test_calculator.py` | `unittest` tests for the example |
| `SOUL.md`, `TOOL.md`, `skill.md` / `SKILL.md` | Stacked system prompt for the model |

## Running the agent

From the **repo root** (so markdown paths resolve correctly):

```powershell
# All `.py` files directly in `demo/` → writes `<name>_documented.py` next to each
python demo\test_agent.py demo

# Same, but recurse into subfolders (skips `venv`, `__pycache__`, `.git`, etc.)
python demo\test_agent.py demo -r

# Overwrite sources in place
python demo\test_agent.py demo --overwrite
```

Use `python demo\test_agent.py -h` for the full CLI help.

## Tests

```powershell
python -m unittest discover -s demo -p "test_*.py" -v
```

`unittest` loads every `test_*.py` under `demo/`, which includes `test_agent.py` and will construct a `genai.Client()` on import. Ensure your API environment is acceptable for that, or run only `python -m unittest demo.test_calculator`.


