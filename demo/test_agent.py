# test_agent.py
import argparse
import json
import re
import subprocess
from pathlib import Path

from google import genai
from google.genai import types

# Repo root (parent of this `demo/` package); SOUL.md, TOOL.md, SKILL.md live here.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

client = genai.Client()

# Directory name segments to skip when scanning (any match in the path under root).
SKIP_DIR_NAMES = frozenset(
    {
        ".git",
        ".venv",
        ".eggs",
        ".mypy_cache",
        ".pytest_cache",
        ".tox",
        "__pycache__",
        "node_modules",
        "venv",
    }
)

# Matches default output from output_path_for(); skip these when scanning dirs so -r
# does not re-process generated files (or create *_documented_documented.py).
DOCUMENTED_STEM_SUFFIX = "_documented"


def _is_generated_docstring_output(path: Path) -> bool:
    return path.suffix.lower() == ".py" and path.stem.endswith(DOCUMENTED_STEM_SUFFIX)


def extract_fenced_block(text: str, language: str) -> str | None:
    """First ```{language} ... ``` block, or None if there is no such fence."""
    pattern = rf"```\s*{re.escape(language)}\s*\r?\n(.*?)```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None


def extract_code(text: str, language: str = "python") -> str:
    """Extracts raw code from a markdown-formatted string; falls back to stripped text if no fence."""
    inner = extract_fenced_block(text, language)
    if inner is not None:
        return inner
    return text.strip()


def execute_bash_tool(command: str):
    """The actual Python capability that runs the terminal command."""
    print(f"\n⚙️  AGENT TOOL TRIGGERED: Executing `{command}`")

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0:
            print(f"✅ Tool Success:\n{result.stdout.strip()}")
            return result.stdout
        print(f"❌ Tool Error:\n{result.stderr.strip()}")
        return result.stderr

    except Exception as e:
        print(f"⚠️ Execution failed: {e}")
        return str(e)


def load_markdown_file(filename: str) -> str:
    path = PROJECT_ROOT / filename
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def _is_under_skipped_dir(root: Path, file_path: Path) -> bool:
    try:
        rel = file_path.resolve().relative_to(root.resolve())
    except ValueError:
        return True
    dir_parts = rel.parts[:-1] if len(rel.parts) > 1 else ()
    return any(part in SKIP_DIR_NAMES for part in dir_parts)


def collect_py_files(path: Path, *, recursive: bool) -> list[Path]:
    """Return .py files: the file itself if path is a file, else under that directory."""
    path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")
    if path.is_file():
        if path.suffix.lower() != ".py":
            raise ValueError(f"Not a Python file: {path}")
        return [path]

    if recursive:
        found = [
            p
            for p in path.rglob("*.py")
            if p.is_file()
            and not _is_under_skipped_dir(path, p)
            and not _is_generated_docstring_output(p)
        ]
    else:
        found = [
            p
            for p in path.iterdir()
            if p.is_file()
            and p.suffix.lower() == ".py"
            and not _is_under_skipped_dir(path, p)
            and not _is_generated_docstring_output(p)
        ]
    return sorted(found)


def output_path_for(source: Path, overwrite: bool) -> Path:
    if overwrite:
        return source
    return source.parent / f"{source.stem}{DOCUMENTED_STEM_SUFFIX}{source.suffix}"


def try_execute_tool_from_response(raw_output: str) -> None:
    # Must not use extract_code() here: its fallback treats the whole reply as "JSON"
    # when there is no ```json block, which always fails json.loads and spams warnings.
    json_string = extract_fenced_block(raw_output, "json")
    if not json_string:
        return
    try:
        command_data = json.loads(json_string)
        if command_data.get("action") == "execute_bash":
            execute_bash_tool(command_data.get("command"))
    except json.JSONDecodeError as e:
        excerpt = json_string[:300] + ("..." if len(json_string) > 300 else "")
        print(f"⚠️ Agent JSON fenced block is not valid JSON ({e}). Excerpt: {excerpt!r}")


def run_agent(target: Path, overwrite: bool, *, recursive: bool) -> None:
    print("📂 Assembling the Agent's Brain...")

    soul_prompt = load_markdown_file("SOUL.md")
    tool_prompt = load_markdown_file("TOOL.md")
    skill_prompt = load_markdown_file("SKILL.md") or load_markdown_file("skill.md")

    master_system_instruction = f"""
    {soul_prompt}

    AVAILABLE CAPABILITIES:
    {tool_prompt}

    CURRENT TASK INSTRUCTIONS:
    {skill_prompt}
    """

    py_files = collect_py_files(target, recursive=recursive)
    if not py_files:
        print("No .py files found to process.")
        return

    for py_path in py_files:
        source_text = py_path.read_text(encoding="utf-8")
        out_path = output_path_for(py_path, overwrite)

        user_prompt = f"""Apply your docstring skill to this file only. Return the complete updated source code
in a single markdown fenced code block with language tag python (```python ... ```). Do not omit any code.

File: {py_path.name}

```python
{source_text}
```
"""

        print(f"\n🤖 DevBot is processing: {py_path} ...")

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=master_system_instruction,
                temperature=0.2,
            ),
        )

        raw_output = response.text or ""
        print("\n💬 Agent's Raw Response (excerpt):")
        preview = raw_output if len(raw_output) <= 2000 else raw_output[:2000] + "\n... [truncated]"
        print(preview)

        try_execute_tool_from_response(raw_output)

        updated = extract_code(raw_output, language="python")
        out_path.write_text(updated, encoding="utf-8")
        print(f"✅ Wrote: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run docstring agent on one .py file or all .py files in a directory.",
    )
    parser.add_argument(
        "path",
        type=Path,
        help="Path to a .py file or a directory of .py files.",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="If path is a directory, include all **/*.py under it. "
        f"Skips directories named: {', '.join(sorted(SKIP_DIR_NAMES))}. "
        f"Skips *{DOCUMENTED_STEM_SUFFIX}.py (this tool's default output files).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Write model output back to each original file. "
        "Default: write <stem>_documented.py beside each source file.",
    )
    args = parser.parse_args()
    run_agent(args.path, overwrite=args.overwrite, recursive=args.recursive)


if __name__ == "__main__":
    main()
