"""Prüft, ob Claude Code dem Vault-Ordner vertraut.

Nur dann führt Claude Code die Schreibschutz-Hooks der Rollen aus. Sonst überspringt es sie stillschweigend.
Aufruf: python -I pruefe_vertrauen.py   (Ordner aus CLAUDE_PROJECT_DIR, sonst aktuelles Verzeichnis)
Exit 0 = vertraut, Exit 1 = nicht vertraut.
"""
import json
import os
import sys
from pathlib import Path


def _schluessel(pfad: str) -> str:
    return os.path.normpath(pfad).replace("\\", "/").rstrip("/").casefold()


def ist_vertraut(projekt: str, config: Path) -> bool:
    """True, wenn config für genau diesen Ordner hasTrustDialogAccepted = true enthält."""
    try:
        projekte = json.loads(Path(config).read_text(encoding="utf-8")).get("projects", {})
    except (OSError, ValueError):
        return False
    ziel = _schluessel(projekt)
    return any(_schluessel(k) == ziel and isinstance(v, dict) and v.get("hasTrustDialogAccepted") is True
               for k, v in projekte.items())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    projekt = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if ist_vertraut(projekt, Path.home() / ".claude.json"):
        print("VERTRAUT")
        sys.exit(0)
    print(f"NICHT VERTRAUT: {projekt}. Schreibschutz der Rollen ist aus. "
          "Abhilfe: einmal im Terminal in diesem Ordner `claude` starten und den Vertrauensdialog bestätigen. "
          "Erscheint kein Dialog, weil ein Elternordner schon vertraut ist, in ~/.claude.json unter "
          f"projects[\"{projekt.replace(os.sep, '/')}\"] den Wert hasTrustDialogAccepted auf true setzen.")
    sys.exit(1)
