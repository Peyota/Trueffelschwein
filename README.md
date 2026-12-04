# Trüffelschwein

> Schnüffelt erst im eigenen Vault, gräbt dann im Netz, und verrät dabei nichts.

Ein Skill für [Claude Code](https://code.claude.com), der Fragen in einem Obsidian-Vault recherchiert: erst im Vault, dann im Internet. Das Ergebnis legt er selbst im Vault ab. Man stellt nur die Frage. Claude ordnet sie ein, wählt die Tiefe, lässt recherchieren und sagt am Ende, was wo abgelegt wurde.

## So arbeitet er

| Tiefe | Wann | Wer arbeitet |
|---|---|---|
| kurz | einzelner Fakt, aktuelle Zahl | Claude allein, höchstens 3 Websuchen |
| mittel | ein Thema, aktueller Stand | Vault-Rechercheur, danach 1–2 Web-Rechercheure parallel |
| tief | Vergleich, Stand der Technik, Markt | Vault-Rechercheur, 3–4 Web-Rechercheure, Berichtschreiber, Prüfer |

Die Hauptsitzung arbeitet als Supervisor (`skills/trueffelschwein/SKILL.md`). Die vier Rollen liegen unter `agents/`:

| Rolle | Modell | Werkzeuge |
|---|---|---|
| trueffel-vault | sonnet | Vault lesen, in den Zwischenordner schreiben |
| trueffel-web | sonnet | Firecrawl, Websuche, in den Zwischenordner schreiben. **Kein** Lesezugriff auf das Vault, **keine** CLAUDE.md |
| trueffel-bericht | opus | Vault lesen, in den Zwischenordner schreiben |
| trueffel-pruefer | sonnet | Vault lesen, in den Zwischenordner schreiben |

### Vertraulichkeit

- Keine Rolle hat zugleich Lesezugriff auf das Vault und Zugang zum Internet.
- Der Web-Rechercheur startet ohne CLAUDE.md (`omitClaudeMd: true`) und bekommt nur eine allgemeine Fachfrage.
- Jeder Web-Auftrag wird vor dem Start per Skript gegen zwei Listen geprüft: die eigene Liste interner Begriffe (`interne-begriffe.txt`) und die Begriffe des laufenden Themas.
- Ein Hook verhindert, dass Rollen außerhalb von `.recherche/` schreiben.

### Ablage

- Bestehende Notizen werden ergänzt, nie überschrieben.
- Neue Themen bekommen eine eigene Notiz.
- PDFs werden geprüft und im Anhänge-Ordner abgelegt.
- Ort und Form richten sich nach den Regeln in der CLAUDE.md des Vaults.

## Voraussetzungen

- Claude Code ab 2.1.295 (wegen `omitClaudeMd` und `onFailure: block` für den Schreibschutz-Hook)
- Python 3 als `python` im PATH, nur die Standardbibliothek. Fehlt Python, blockiert der Hook jeden Schreibzugriff der Rollen, statt ihn durchzulassen.
- Firecrawl-MCP-Server mit dem Namen `firecrawl`. Ohne ihn weicht der Skill auf die normale Websuche aus (`WebSearch`/`WebFetch`).
- Windows mit PowerShell für Installation und PDF-Download

## Installation

```powershell
.\installieren.ps1 -Vault "C:\Pfad\zum\Vault"
```

Danach:

1. **`interne-begriffe.txt`** im Skill-Ordner mit den eigenen Firmen, Kunden, Projekten, Partnern und Personen füllen. Die Datei gehört nie in ein Repo.
2. **Eine Zeile in die CLAUDE.md des Vaults:**
   > Recherchefragen, die Wissen von außerhalb des Vaults brauchen, laufen über den Skill `trueffelschwein`, nicht über deep-research. Neue Kunden, Projekte, Partner und Personen auch in `.claude/skills/trueffelschwein/interne-begriffe.txt` eintragen.
3. **Dem Vault-Ordner vertrauen.** Claude Code führt die Hooks der Rollen nur in vertrauten Ordnern aus, sonst überspringt es sie stillschweigend. Dafür einmal `claude` im Vault-Ordner starten und den Dialog bestätigen. Ist ein Elternordner schon vertraut, erscheint kein Dialog. Dann in `~/.claude.json` unter `projects["<Vault-Pfad mit />"]` den Wert `hasTrustDialogAccepted` auf `true` setzen. Der Skill prüft das bei jedem Start und warnt.
4. Eine neue Claude-Code-Sitzung im Vault starten.

## Kosten (gemessen)

| Tiefe | Firecrawl-Credits | Tokens (ca.) |
|---|---|---|
| kurz | ca. 7 | 1 USD |
| mittel | ca. 64 | 2,70 USD |
| tief | ca. 103 | 5,60 USD |

Gemessen mit Fachfragen aus der Elektrotechnik im Dezember 2026. Der Skill schätzt die Kosten vor einer tiefen Recherche und kündigt sie an.

## Tests

```powershell
python -I -m unittest discover -s skills/trueffelschwein/scripts -p "test_*.py" -v
```

## Lizenz

[MIT](LICENSE). Nutzung auf eigene Verantwortung: Der Skill schreibt in das eigene Vault und nutzt kostenpflichtige Dienste (Claude, Firecrawl).
