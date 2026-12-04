"""Prüft einen Web-Auftrag auf interne Begriffe, bevor er an einen Web-Rechercheur geht.

Aufruf:
    python -I pruefe_auftrag.py AUFTRAG [LAUFLISTE] [--grundliste PFAD] [--erlaube BEGRIFF]...
    AUFTRAG = Datei oder "-" für stdin (einzelne Suchanfrage).

Exit-Codes: 0 = sauber ("OK"), 1 = Treffer ("TREFFER: a, b"), 3 = Liste fehlt.
Nur bei Exit 0 darf der Auftrag starten.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

STANDARD_GRUNDLISTE = Path(__file__).resolve().parent.parent / "interne-begriffe.txt"
UMSCHRIFT = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue"})
TRENNER = r"[\W_]"
LANG = 6  # ab so vielen Buchstaben/Ziffern: Komposita und Leerzeichen im Namen erkennen


def lade_begriffe(pfad: Path) -> list[str]:
    """Eine Zeile je Begriff; Leerzeilen und Zeilen mit # werden ignoriert. BOM wird toleriert."""
    begriffe = []
    for zeile in Path(pfad).read_text(encoding="utf-8-sig").splitlines():
        zeile = zeile.strip()
        if zeile and not zeile.startswith("#"):
            begriffe.append(zeile)
    return begriffe


def _varianten(text: str) -> set[str]:
    """Schreibweisen eines Texts: Umlaute als ae/oe/ue und ohne Akzente (ß wird durch casefold zu ss)."""
    grund = unicodedata.normalize("NFKC", text).casefold()
    ohne_akzente = "".join(z for z in unicodedata.normalize("NFKD", grund) if not unicodedata.combining(z))
    return {unicodedata.normalize("NFC", grund).translate(UMSCHRIFT), ohne_akzente}


def _muster(begriff: str) -> str:
    """Regex für einen normalisierten Begriff: beginnt an einer Wortgrenze, Trennzeichen im Namen sind frei.

    Lange Begriffe dürfen zusätzlich einzelne Trennzeichen zwischen Buchstaben haben ("Nord Stern")
    und als Wortanfang eines Kompositums stehen ("Nordsternprojekt"). Kurze Begriffe enden an einer
    Wortgrenze, optional mit Genitiv- oder Plural-Endung.
    """
    lang = sum(z.isalnum() for z in begriff) >= LANG
    teile = []
    for i, zeichen in enumerate(begriff):
        if zeichen.isalnum():
            teile.append(re.escape(zeichen))
            if lang and i + 1 < len(begriff) and begriff[i + 1].isalnum():
                teile.append(TRENNER + "?")
        elif not teile or teile[-1] != TRENNER + "*":
            teile.append(TRENNER + "*")
    ende = r"\w*" if lang else r"(?:s|es|'s|’s|')?(?!\w)"
    return r"(?<!\w)" + "".join(teile) + ende


def finde_treffer(text: str, begriffe: list[str]) -> list[str]:
    """Begriffe, die im Text vorkommen, unabhängig von Schreibweise, Umlaut-Umschrift und Endung."""
    texte = _varianten(text)
    treffer = []
    for begriff in begriffe:
        muster = [_muster(v) for v in _varianten(begriff)]
        if begriff not in treffer and any(re.search(m, t) for m in muster for t in texte):
            treffer.append(begriff)
    return treffer


def pruefbarer_text(text: str) -> str:
    """Von der Zeile "Notizen nach:" zählt nur der Teil ab .recherche/ (Ordnertitel und Dateiname).

    Der Pfad davor ist lokal und enthält z. B. den Benutzernamen. Fehlt .recherche/, wird die ganze Zeile geprüft.
    """
    zeilen = []
    for zeile in text.splitlines():
        if zeile.lstrip().startswith("Notizen nach:"):
            rest = re.search(r"[\\/]\.recherche[\\/](.*)$", zeile)
            zeilen.append(rest.group(1) if rest else zeile)
        else:
            zeilen.append(zeile)
    return "\n".join(zeilen)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("auftrag", type=Path)
    parser.add_argument("laufliste", type=Path, nargs="?")
    parser.add_argument("--grundliste", type=Path, default=STANDARD_GRUNDLISTE)
    parser.add_argument("--erlaube", action="append", default=[])
    args = parser.parse_args(argv)

    if not args.grundliste.is_file():
        print(f"FEHLER: Grundliste fehlt: {args.grundliste}. "
              "Lege sie an (Vorlage: interne-begriffe.beispiel.txt). Keine Websuche starten.")
        return 3
    if args.laufliste is not None and not args.laufliste.is_file():
        print(f"FEHLER: Laufliste fehlt: {args.laufliste}. Keine Websuche starten.")
        return 3

    begriffe = lade_begriffe(args.grundliste)
    if args.laufliste is not None:
        begriffe += lade_begriffe(args.laufliste)
    if args.erlaube:
        print("ERLAUBT: " + ", ".join(args.erlaube))
    erlaubt = {unicodedata.normalize("NFKC", b).casefold() for b in args.erlaube}
    begriffe = [b for b in begriffe if unicodedata.normalize("NFKC", b).casefold() not in erlaubt]

    if str(args.auftrag) == "-":
        sys.stdin.reconfigure(encoding="utf-8")
        text = sys.stdin.read()
    else:
        text = args.auftrag.read_text(encoding="utf-8-sig")
    treffer = finde_treffer(pruefbarer_text(text), begriffe)
    if treffer:
        print("TREFFER: " + ", ".join(treffer))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
