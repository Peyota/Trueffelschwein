"""Prüft eine heruntergeladene Datei, bevor sie im Vault abgelegt wird.

Aufruf: python -I pruefe_pdf.py DATEI
Exit 0 = echtes PDF bis 50 MB, Exit 1 = kein PDF oder zu groß.
"""
import sys
from pathlib import Path

MAX_BYTES = 50 * 1024 * 1024


def ist_pdf(pfad: Path, max_bytes: int = MAX_BYTES) -> bool:
    pfad = Path(pfad)
    if not pfad.is_file() or pfad.stat().st_size > max_bytes:
        return False
    with pfad.open("rb") as datei:
        return datei.read(5) == b"%PDF-"


if __name__ == "__main__":
    ok = len(sys.argv) == 2 and ist_pdf(Path(sys.argv[1]))
    print("OK" if ok else "KEIN PDF ODER ZU GROSS")
    sys.exit(0 if ok else 1)
