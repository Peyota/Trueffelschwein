"""PreToolUse-Hook für die Rollen des Skills trueffelschwein.

Erlaubt Schreibzugriffe nur unterhalb von <Vault>/.recherche/. Liest das Hook-JSON von stdin.
Exit 0 = erlaubt, Exit 2 = blockiert (Meldung auf stderr, die Rolle sieht sie).
"""
import json
import os
import sys


def _normal(pfad: str) -> str:
    return os.path.normcase(os.path.realpath(pfad))


def ist_erlaubt(ziel: str, projekt: str) -> bool:
    """True, wenn ziel (absolut oder relativ zu projekt) unterhalb von projekt/.recherche/ liegt."""
    basis = _normal(os.path.join(projekt, ".recherche"))
    pfad = _normal(os.path.join(projekt, ziel))
    return pfad.startswith(basis + os.sep)


def main() -> int:
    try:
        daten = json.load(sys.stdin)
        ziel = daten["tool_input"]["file_path"]
        projekt = os.environ.get("CLAUDE_PROJECT_DIR") or daten["cwd"]
    except (ValueError, KeyError, TypeError):
        print("Blockiert: Hook-Eingabe unlesbar, Schreiben abgelehnt.", file=sys.stderr)
        return 2
    if ist_erlaubt(ziel, projekt):
        return 0
    print("Blockiert: Rollen dürfen nur unter .recherche/ schreiben.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
