# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Installe les dépendances d'une partie du projet : `uv run scripts/install.py backend|frontend`.

En CI (variable `CI` définie), un fichier de lock présent est respecté à la lettre
(`uv sync --locked`, `npm ci`) : une dépendance ajoutée sans mettre le lock à jour fait échouer
la CI. En local, ou sans lock, les dépendances sont résolues et le lock est créé ou mis à jour.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK_FILES = {"backend": "uv.lock", "frontend": "package-lock.json"}


def in_ci() -> bool:
    return os.environ.get("CI", "").strip().lower() not in ("", "0", "false")


def install_command(part: str, *, locked: bool) -> list[str]:
    if part == "backend":
        return ["uv", "sync", "--locked"] if locked else ["uv", "sync"]
    return ["npm", "ci" if locked else "install", "--no-audit", "--no-fund"]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in LOCK_FILES:
        print("usage : uv run scripts/install.py backend|frontend", file=sys.stderr)
        return 2
    part = argv[0]
    directory = ROOT / part
    locked = in_ci() and (directory / LOCK_FILES[part]).exists()
    command = install_command(part, locked=locked)

    # shutil.which trouve aussi npm.cmd sous Windows.
    executable = shutil.which(command[0])
    if executable is None:
        print(f"{command[0]} est introuvable dans le PATH", file=sys.stderr)
        return 127

    # `uv run` a activé l'environnement isolé de ce script : on ne le transmet pas à `uv sync`,
    # qui doit travailler dans celui du backend.
    env = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    print(f"[{part}] {' '.join(command)}", flush=True)
    return subprocess.call([executable, *command[1:]], cwd=directory, env=env)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
