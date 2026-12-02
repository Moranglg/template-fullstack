# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Hook Claude Code PostToolUse (Edit|Write|MultiEdit) : formate le fichier que Claude a modifié.

Lancé par .claude/settings.json (`uv run scripts/hooks/format_file.py`), qui lui passe l'entrée
JSON du hook sur stdin :

- `.py` : `ruff check --fix` puis `ruff format`, avec le Ruff et la configuration du backend ;
- `.ts` / `.tsx` de frontend/ : `biome check --write` (format, imports, corrections sûres).

Toujours silencieux et en succès : ce que l'outil ne sait pas corriger seul est signalé par le
hook Stop (`just check-fast`), une fois la modification terminée. La règle F401 (import inutilisé)
n'est pas corrigée ici : Claude ajoute souvent un import avant le code qui s'en sert.
Sans backend/.venv ou frontend/node_modules, le fichier n'est pas touché : le premier
`just check-fast` (hook Stop) installe les dépendances.
"""

import contextlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
TIMEOUT_SECONDS = 60


def as_dict(value: object) -> dict[str, object]:
    return cast("dict[str, object]", value) if isinstance(value, dict) else {}


def edited_file(payload: dict[str, object]) -> Path | None:
    """Le fichier modifié par l'outil, s'il existe et appartient au projet."""
    raw = as_dict(payload.get("tool_input")).get("file_path")
    if not isinstance(raw, str) or not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        cwd = payload.get("cwd")
        path = (Path(cwd) if isinstance(cwd, str) else ROOT) / path
    path = path.resolve()
    if not path.is_file() or not path.is_relative_to(ROOT):
        return None
    return path


def find_tool(name: str, *directories: Path) -> str | None:
    """Exécutable installé dans le projet (shutil.which trouve aussi biome.cmd sous Windows)."""
    return shutil.which(name, path=os.pathsep.join(str(d) for d in directories))


def run_quietly(command: list[str], cwd: Path) -> None:
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        subprocess.run(command, cwd=cwd, capture_output=True, timeout=TIMEOUT_SECONDS, check=False)


def format_python(path: Path) -> None:
    venv = BACKEND / ".venv"
    ruff = find_tool("ruff", venv / "Scripts", venv / "bin")
    if ruff is None:
        return
    # Lancé depuis backend/ : backend/pyproject.toml s'applique aussi à scripts/, comme dans `just`.
    run_quietly(
        [ruff, "check", "--fix", "--unfixable", "F401", "--exit-zero", "--quiet", str(path)],
        BACKEND,
    )
    run_quietly([ruff, "format", "--quiet", str(path)], BACKEND)


def format_typescript(path: Path) -> None:
    if not path.is_relative_to(FRONTEND):
        return
    biome = find_tool("biome", FRONTEND / "node_modules" / ".bin")
    if biome is None:
        return
    run_quietly([biome, "check", "--write", "--no-errors-on-unmatched", str(path)], FRONTEND)


def main() -> int:
    try:
        payload = as_dict(json.loads(sys.stdin.buffer.read() or b"{}"))
    except ValueError:
        return 0
    path = edited_file(payload)
    if path is None:
        return 0
    if path.suffix == ".py":
        format_python(path)
    elif path.suffix in (".ts", ".tsx"):
        format_typescript(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
