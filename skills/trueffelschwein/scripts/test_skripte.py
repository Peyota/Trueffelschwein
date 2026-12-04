"""Tests für die Hilfsskripte des Skills trueffelschwein.

Aufruf aus dem Vault-Hauptordner:
    python -I -m unittest discover -s .claude/skills/trueffelschwein/scripts -p "test_*.py" -v

Alle Namen in diesen Tests sind Platzhalter.
"""
import json
import os
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

import pruefe_auftrag  # noqa: E402
import pruefe_pdf  # noqa: E402
import pruefe_vertrauen  # noqa: E402
import schreibschutz  # noqa: E402

finde = pruefe_auftrag.finde_treffer


def starte(skript, *argumente, stdin=None, env=None):
    return subprocess.run(
        [sys.executable, "-I", str(HIER / skript), *argumente],
        input=stdin, capture_output=True, text=True, encoding="utf-8", env=env,
    )


class TestFindeTreffer(unittest.TestCase):
    def test_treffer_projektname(self):
        self.assertEqual(finde("Störlichtbogenschutz Umspannwerk Nordstern Musterstadt", ["Nordstern", "Musterstadt"]),
                         ["Nordstern", "Musterstadt"])

    def test_gross_klein_egal(self):
        self.assertEqual(finde("nordstern anlage", ["Nordstern"]), ["Nordstern"])

    def test_wortgrenze(self):
        self.assertEqual(finde("Museum", ["Muse"]), [])
        self.assertEqual(finde("MUSE Gruppe", ["Muse"]), ["Muse"])

    def test_mehrwortbegriff(self):
        self.assertEqual(finde("NVP St. Musterau Netz", ["St. Musterau"]), ["St. Musterau"])

    def test_trennzeichen_varianten(self):
        self.assertEqual(finde("NVP St Musterau", ["St. Musterau"]), ["St. Musterau"])
        self.assertEqual(finde("NVP St.Musterau", ["St. Musterau"]), ["St. Musterau"])

    def test_genitiv_und_plural(self):
        self.assertEqual(finde("Nordsterns Anlage", ["Nordstern"]), ["Nordstern"])
        self.assertEqual(finde("Muses Werk", ["Muse"]), ["Muse"])

    def test_kompositum(self):
        self.assertEqual(finde("Nordsternprojekt Schutz", ["Nordstern"]), ["Nordstern"])

    def test_leerzeichen_im_namen(self):
        self.assertEqual(finde("Nord Stern Anlage", ["Nordstern"]), ["Nordstern"])

    def test_umlaut_umschrift(self):
        self.assertEqual(finde("Muellerbau Halle", ["Müllerbau"]), ["Müllerbau"])
        self.assertEqual(finde("Mullerbau Halle", ["Müllerbau"]), ["Müllerbau"])
        self.assertEqual(finde("Müllerbau Halle", ["Muellerbau"]), ["Muellerbau"])

    def test_nfd_form(self):
        self.assertEqual(finde(unicodedata.normalize("NFD", "Müllerbau Halle"), ["Müllerbau"]), ["Müllerbau"])

    def test_kein_treffer_ueber_wortgrenze(self):
        self.assertEqual(finde("Stage Stern", ["eStern"]), [])


class TestPruefeAuftragCli(unittest.TestCase):
    def _cli(self, auftragstext, *extra, laufliste=None):
        with tempfile.TemporaryDirectory() as tmp:
            grund = Path(tmp) / "grund.txt"
            grund.write_text("Musterfirma\nMuse\n", encoding="utf-8")
            auftrag = Path(tmp) / "auftrag.md"
            auftrag.write_text(auftragstext, encoding="utf-8")
            argumente = [str(auftrag)]
            if laufliste is not None:
                lauf = Path(tmp) / "lauf.txt"
                lauf.write_text(laufliste, encoding="utf-8")
                argumente.append(str(lauf))
            return starte("pruefe_auftrag.py", *argumente, "--grundliste", str(grund), *extra)

    def test_lade_begriffe_ignoriert_kommentare(self):
        with tempfile.TemporaryDirectory() as tmp:
            datei = Path(tmp) / "liste.txt"
            datei.write_text("# Firmen\nMusterfirma\n\n  Nordstern  \n", encoding="utf-8")
            self.assertEqual(pruefe_auftrag.lade_begriffe(datei), ["Musterfirma", "Nordstern"])

    def test_lade_begriffe_mit_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            datei = Path(tmp) / "liste.txt"
            datei.write_text("Musterfirma\n", encoding="utf-8-sig")
            self.assertEqual(pruefe_auftrag.lade_begriffe(datei), ["Musterfirma"])

    def test_erlaube_hebt_treffer_auf(self):
        ergebnis = self._cli("MUSE Konzern Umsatz", "--erlaube", "Muse")
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stdout + ergebnis.stderr)
        self.assertIn("ERLAUBT: Muse", ergebnis.stdout)

    def test_cli_meldet_treffer(self):
        ergebnis = self._cli("Musterfirma Übernahme")
        self.assertEqual(ergebnis.returncode, 1)
        self.assertIn("Musterfirma", ergebnis.stdout)

    def test_cli_sauberer_auftrag(self):
        ergebnis = self._cli("VDE-AR-N 4110 Störlichtbogen IAC")
        self.assertEqual(ergebnis.returncode, 0)
        self.assertIn("OK", ergebnis.stdout)

    def test_cli_laufliste(self):
        ergebnis = self._cli("PV Nordstern Halle", laufliste="Nordstern\n")
        self.assertEqual(ergebnis.returncode, 1)
        self.assertIn("Nordstern", ergebnis.stdout)

    def test_cli_laufliste_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp:
            grund = Path(tmp) / "grund.txt"
            grund.write_text("Musterfirma\n", encoding="utf-8")
            auftrag = Path(tmp) / "auftrag.md"
            auftrag.write_text("IAC", encoding="utf-8")
            ergebnis = starte("pruefe_auftrag.py", str(auftrag), str(Path(tmp) / "fehlt.txt"),
                              "--grundliste", str(grund))
        self.assertEqual(ergebnis.returncode, 3)

    def test_cli_grundliste_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp:
            auftrag = Path(tmp) / "auftrag.md"
            auftrag.write_text("egal", encoding="utf-8")
            ergebnis = starte("pruefe_auftrag.py", str(auftrag), "--grundliste", str(Path(tmp) / "fehlt.txt"))
        self.assertEqual(ergebnis.returncode, 3)

    def test_cli_ignoriert_benutzerpfad(self):
        text = "Thema: IAC\nNotizen nach: C:/Users/musterfirma.user/.recherche/2026-12-04 IAC Mittelspannung/web-1.md\n"
        self.assertEqual(self._cli(text).returncode, 0)

    def test_cli_prueft_ordnertitel(self):
        text = "Thema: IAC\nNotizen nach: C:/v/.recherche/2026-12-04 Muse IAC/web-1.md\n"
        self.assertEqual(self._cli(text).returncode, 1)

    def test_cli_pfadzeile_ohne_recherche_wird_geprueft(self):
        self.assertEqual(self._cli("Notizen nach: C:/Musterfirma/web-1.md\n").returncode, 1)

    def test_cli_prueft_rest_trotz_pfadzeile(self):
        self.assertEqual(self._cli("Thema: Musterfirma IAC\nNotizen nach: C:/x/.recherche/a/web-1.md\n").returncode, 1)

    def test_cli_liest_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            grund = Path(tmp) / "grund.txt"
            grund.write_text("Musterfirma\n", encoding="utf-8")
            treffer = starte("pruefe_auftrag.py", "-", "--grundliste", str(grund), stdin="Musterfirma Übernahme")
            sauber = starte("pruefe_auftrag.py", "-", "--grundliste", str(grund), stdin="IEC TR 61641 Stand")
        self.assertEqual(treffer.returncode, 1)
        self.assertEqual(sauber.returncode, 0)


class TestSchreibschutz(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.P = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_schutz_erlaubt_recherche(self):
        self.assertTrue(schreibschutz.ist_erlaubt(self.P + r"\.recherche\2026-12-04 X\web-1.md", self.P))

    def test_schutz_blockt_vault(self):
        self.assertFalse(schreibschutz.ist_erlaubt(self.P + r"\02 Projekte\X.md", self.P))

    def test_schutz_blockt_ausbruch(self):
        self.assertFalse(schreibschutz.ist_erlaubt(self.P + r"\.recherche\..\CLAUDE.md", self.P))

    def test_schutz_schreibweise(self):
        ziel = self.P.lower().replace("\\", "/") + "/.recherche/a.md"
        self.assertTrue(schreibschutz.ist_erlaubt(ziel, self.P))

    def test_schutz_relativ(self):
        self.assertTrue(schreibschutz.ist_erlaubt(".recherche/a.md", self.P))

    def test_schutz_aehnlicher_ordner(self):
        self.assertFalse(schreibschutz.ist_erlaubt(self.P + r"\.recherche-alt\a.md", self.P))

    def test_hook_exit_codes(self):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.P)
        erlaubt = json.dumps({"tool_input": {"file_path": self.P + r"\.recherche\a.md"}, "cwd": self.P})
        verboten = json.dumps({"tool_input": {"file_path": self.P + r"\CLAUDE.md"}, "cwd": self.P})
        self.assertEqual(starte("schreibschutz.py", stdin=erlaubt, env=env).returncode, 0)
        ergebnis = starte("schreibschutz.py", stdin=verboten, env=env)
        self.assertEqual(ergebnis.returncode, 2)
        self.assertIn("Blockiert", ergebnis.stderr)

    def test_hook_kaputtes_json_blockt(self):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.P)
        self.assertEqual(starte("schreibschutz.py", stdin="kein json", env=env).returncode, 2)


class TestPruefeVertrauen(unittest.TestCase):
    def _config(self, projekte):
        tmp = tempfile.NamedTemporaryFile("w", delete=False, suffix=".json", encoding="utf-8")
        json.dump({"projects": projekte}, tmp)
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        return Path(tmp.name)

    def test_vertraut_exakter_pfad(self):
        config = self._config({"C:/X/Vault": {"hasTrustDialogAccepted": True}})
        self.assertTrue(pruefe_vertrauen.ist_vertraut(r"C:\X\Vault", config))

    def test_vertraut_schreibweise(self):
        config = self._config({"C:/X/Vault": {"hasTrustDialogAccepted": True}})
        self.assertTrue(pruefe_vertrauen.ist_vertraut(r"c:\x\vault", config))

    def test_nur_elternordner_reicht_nicht(self):
        config = self._config({"C:/X": {"hasTrustDialogAccepted": True}})
        self.assertFalse(pruefe_vertrauen.ist_vertraut(r"C:\X\Vault", config))

    def test_nicht_bestaetigt(self):
        config = self._config({"C:/X/Vault": {"hasTrustDialogAccepted": False}})
        self.assertFalse(pruefe_vertrauen.ist_vertraut(r"C:\X\Vault", config))

    def test_config_fehlt(self):
        self.assertFalse(pruefe_vertrauen.ist_vertraut(r"C:\X\Vault", Path(r"C:\gibt\es\nicht.json")))


class TestPruefePdf(unittest.TestCase):
    def _datei(self, inhalt):
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        tmp.write(inhalt)
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        return Path(tmp.name)

    def test_pdf_echt(self):
        self.assertTrue(pruefe_pdf.ist_pdf(self._datei(b"%PDF-1.7\n...")))

    def test_html_ist_kein_pdf(self):
        self.assertFalse(pruefe_pdf.ist_pdf(self._datei(b"<html><body>Fehler</body></html>")))

    def test_pdf_zu_gross(self):
        self.assertFalse(pruefe_pdf.ist_pdf(self._datei(b"%PDF-1.7\n..."), max_bytes=4))

    def test_cli_exit_codes(self):
        self.assertEqual(starte("pruefe_pdf.py", str(self._datei(b"%PDF-1.4"))).returncode, 0)
        self.assertEqual(starte("pruefe_pdf.py", str(self._datei(b"<html>"))).returncode, 1)


if __name__ == "__main__":
    unittest.main()
