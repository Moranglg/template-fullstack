# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Échoue si du code désactive un contrôle : `uv run scripts/check_suppressions.py [fichier…]`.

Interdits : `noqa` (Ruff), `type: ignore` et `pyright: ignore` (Pyright), `biome-ignore` (Biome),
`@ts-ignore`, `@ts-expect-error` et `@ts-nocheck` (TypeScript). Une erreur se corrige à la source,
elle ne se fait pas taire.

Sans argument, tout le code du projet est analysé (`just lint`, donc la CI). Avec des fichiers
(hook pre-commit), seuls ceux-là. Seuls les fichiers de code sont lus : la documentation peut
citer ces directives. Exclus : le code généré (`frontend/src/api/generated/`), les dépendances
et caches, et ce script, qui les nomme forcément.
"""

import re
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE_SUFFIXES = {
    *(".py", ".pyi", ".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"),
    *(".json", ".jsonc", ".css"),
}
EXCLUDED_DIRS = {
    *(".git", ".venv", "node_modules", "__pycache__", ".ruff_cache", ".pytest_cache"),
    *("dist", "coverage", "htmlcov"),
}
EXCLUDED_PREFIXES = (Path("frontend/src/api/generated"),)
SELF = Path(__file__).resolve()
# Directive -> outil qu'elle désactive.
DIRECTIVES = {
    r"\bnoqa\b": "Ruff",
    r"\btype:\s*ignore\b": "Pyright",
    r"\bpyright:\s*ignore\b": "Pyright",
    r"\bbiome-ignore": "Biome",
    r"@ts-ignore\b": "TypeScript",
    r"@ts-expect-error\b": "TypeScript",
    r"@ts-nocheck\b": "TypeScript",
}
PATTERN = re.compile("|".join(f"({regex})" for regex in DIRECTIVES), re.IGNORECASE)
TOOLS = list(DIRECTIVES.values())


def is_checked(path: Path) -> bool:
    """Fichier de code du projet, hors code généré, dépendances et caches."""
    if path.suffix not in CODE_SUFFIXES or path == SELF or not path.is_relative_to(ROOT):
        return False
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        return False
    return not any(relative.is_relative_to(prefix) for prefix in EXCLUDED_PREFIXES)


def project_files() -> Iterator[Path]:
    for path in ROOT.rglob("*"):
        if path.is_file() and is_checked(path):
            yield path


def violations(path: Path) -> Iterator[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return
    for number, line in enumerate(text.splitlines(), start=1):
        for match in PATTERN.finditer(line):
            tool = TOOLS[(match.lastindex or 1) - 1]
            relative = path.relative_to(ROOT).as_posix()
            yield f"{relative}:{number}: « {match.group(0)} » désactive {tool}"


def main(argv: list[str]) -> int:
    if argv:
        files = [path for arg in argv if is_checked(path := Path(arg).resolve())]
    else:
        files = sorted(project_files())
    found = [message for path in files for message in violations(path)]
    if found:
        print(*found, sep="\n", file=sys.stderr)
        print(
            f"\n{len(found)} contrôle(s) désactivé(s) : corrigez la cause de l'erreur au lieu "
            "de la faire taire (voir AGENTS.md, « Interdits »).",
            file=sys.stderr,
        )
        return 1
    print(f"Aucun contrôle désactivé ({len(files)} fichiers de code analysés).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
