# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Hook Claude Code Stop : `just check-fast` quand le code a changé, erreurs renvoyées à Claude.

Lancé par .claude/settings.json (`uv run scripts/hooks/check_on_stop.py`), qui lui passe l'entrée
JSON du hook sur stdin. Ne fait rien :

- si `stop_hook_active` est vrai : Claude continue déjà à cause de ce hook, on ne boucle pas ;
- hors dépôt git, ou si `git status` est vide (rien de modifié) ;
- si les modifications sont exactement celles du dernier `just check-fast` réussi (empreinte
  gardée dans .git/claude-check-fast) : une réponse qui ne touche à rien ne relance pas les
  contrôles.

Sinon il lance `just check-fast`. En cas d'échec, la sortie part sur stderr avec le code 2 :
Claude Code empêche Claude de s'arrêter et lui transmet les erreurs à corriger.
"""

import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parents[2]
# Sous la limite du hook (timeout de .claude/settings.json) : un dépassement est signalé ici.
CHECK_TIMEOUT_SECONDS = 540
MAX_OUTPUT_CHARS = 15_000


def as_dict(value: object) -> dict[str, object]:
    return cast("dict[str, object]", value) if isinstance(value, dict) else {}


def git(*args: str) -> str | None:
    """Sortie d'une commande git dans le projet ; None hors dépôt git ou sans git."""
    executable = shutil.which("git")
    if executable is None:
        return None
    result = subprocess.run(
        [executable, *args],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
    )
    return result.stdout if result.returncode == 0 else None


def changes_fingerprint() -> str | None:
    """Empreinte des modifications non commitées ; "" si aucune, None hors dépôt git."""
    status = git("status", "--porcelain=v1", "-z", "--untracked-files=all")
    if not status:
        return status
    digest = hashlib.sha256(status.encode("utf-8", "surrogateescape"))
    entries = iter(status.split("\0"))
    for entry in entries:
        if len(entry) < 4:
            continue
        if entry[0] in "RC":
            next(entries, None)  # renommage ou copie : l'entrée suivante est le chemin d'origine
        with contextlib.suppress(OSError):  # fichier supprimé : son statut suffit
            digest.update((ROOT / entry[3:]).read_bytes())
    return digest.hexdigest()


def state_file() -> Path | None:
    path = git("rev-parse", "--git-path", "claude-check-fast")
    return ROOT / path.strip() if path else None


def run_check_fast(just: str) -> subprocess.CompletedProcess[str]:
    # Le hook tourne dans l'environnement isolé de `uv run` : on ne le transmet pas aux outils
    # du projet, qui ont le leur.
    env = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    return subprocess.run(
        [just, "check-fast"],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        timeout=CHECK_TIMEOUT_SECONDS,
        check=False,
    )


def report(message: str) -> None:
    """Message pour Claude Code, en UTF-8 quel que soit l'encodage de la console (Windows)."""
    sys.stderr.flush()
    sys.stderr.buffer.write(message.encode("utf-8", "replace") + b"\n")
    sys.stderr.buffer.flush()


def main() -> int:
    try:
        payload = as_dict(json.loads(sys.stdin.buffer.read() or b"{}"))
    except ValueError:
        payload = {}
    if payload.get("stop_hook_active") is True:
        return 0

    fingerprint = changes_fingerprint()
    if not fingerprint:
        return 0
    state = state_file()
    if state is not None and state.is_file() and state.read_text("utf-8") == fingerprint:
        return 0

    just = shutil.which("just")
    if just is None:
        report("Hook Stop : `just` introuvable dans le PATH, contrôles non lancés.")
        return 1
    try:
        result = run_check_fast(just)
    except subprocess.TimeoutExpired:
        report(f"Hook Stop : `just check-fast` dépasse {CHECK_TIMEOUT_SECONDS} s.")
        return 1

    if result.returncode == 0:
        # Empreinte recalculée : l'installation des dépendances a pu créer un fichier de lock.
        after = changes_fingerprint()
        if state is not None and after:
            state.write_text(after, "utf-8")
        return 0

    output = result.stdout.strip()
    if len(output) > MAX_OUTPUT_CHARS:
        output = "[…début tronqué…]\n" + output[-MAX_OUTPUT_CHARS:]
    report(
        f"`just check-fast` a échoué (code {result.returncode}) après tes modifications. "
        f"Corrige les erreurs ci-dessous, puis vérifie avec `just check-fast`.\n\n{output}"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
