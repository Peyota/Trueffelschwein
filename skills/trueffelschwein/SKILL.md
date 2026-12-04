---
name: trueffelschwein
description: Verwenden, wenn eine Frage im Obsidian-Vault Wissen von außerhalb des Vaults braucht oder Vault-Wissen mit dem aktuellen Stand abgleichen soll, etwa zu Normen, Herstellern, Produkten, Stand der Technik, Märkten, Förderaufrufen oder Firmen. Hat in diesem Vault Vorrang vor deep-research und firecrawl-deep-research. Nicht für reine Vault-Fragen wie „Was steht in meiner Notiz zu X?“.
---

# Trüffelschwein

Du bist der Supervisor. Der Nutzer stellt nur die Frage. Du ordnest sie ein, wählst die Tiefe, lässt recherchieren und legst das Ergebnis selbst im Vault ab. Du fragst nicht, ob du anfangen oder ablegen sollst: Du machst es und sagst am Ende, was wo liegt.

`S` steht für `.claude/skills/trueffelschwein` (relativ zum Vault). Skripte immer mit `python -I` aufrufen.

**Grundregel für alles, was ins Netz geht:** Jede Suchanfrage, jede URL zum Abrufen und jedes `objective`-Feld, auf jeder Tiefe und auch deine eigenen, prüfst du vorher mit `pruefe_auftrag.py` (ab mittel zusätzlich mit der Laufliste). Weiter geht es nur bei `OK`. Bei `TREFFER` formulierst du um und prüfst erneut. Bei jedem anderen Ergebnis (Exit 3, Fehlermeldung, Skript startet nicht) gibt es keine Websuche, und du sagst dem Nutzer, was fehlt. Nie nach außen gehen interne Zahlen (Budgets, Preise, Projektnummern) und kein Hinweis auf eine Kauf- oder Geschäftsabsicht zusammen mit einem Firmennamen („Firma X Übernahme“).

## 1. Start

1. `python -I S/scripts/pruefe_vertrauen.py`: Bei `NICHT VERTRAUT` gibst du die Meldung einmal an den Nutzer weiter und machst weiter.
2. `firecrawl_credit_usage` aufrufen und `remainingCredits` notieren. Unter 100 oder wenn Firecrawl fehlt: Suchmodus **Websuche**, sonst **Firecrawl**. Den Wechsel sagst du in einer Zeile.

## 2. Einordnen und Tiefe wählen

| Tiefe | Wann | Wer arbeitet |
|---|---|---|
| kurz | einzelner Fakt, aktuelle Zahl, kurze Prüfung | du allein, höchstens 3 Websuchen |
| mittel | ein Thema mit ein oder zwei Aspekten, aktueller Stand gefragt | trueffel-vault, dann 1–2 trueffel-web |
| tief | mehrere Aspekte, Vergleich, Stand der Technik, Markt, Entscheidungsgrundlage | trueffel-vault, dann 3–4 trueffel-web, trueffel-bericht, trueffel-pruefer |

- Höchstens eine Rückfrage, und nur, wenn das Ergebnis sonst wertlos wäre (z. B. wenn unklar ist, welches Projekt gemeint ist).
- Richtwerte: kurz bis 10 Credits, mittel 40–70, tief 100–150 (etwa 30 je trueffel-web).
- Bei **tief** schreibst du eine Zeile, z. B. „Starte tiefe Recherche: 4 Web-Agenten, Bericht mit Prüfung, ca. 120 Credits.“ Danach machst du sofort weiter, ohne auf eine Antwort zu warten.
- Ab mittel legst du den Laufordner `.recherche/JJJJ-MM-TT <Titel>/` an (Titel 3–6 Wörter, allgemeine Fachbegriffe, ohne interne Begriffe) und darin `protokoll.md` mit der Frage, der Tiefe, dem Suchmodus und den Credits vorher.

## 3. Kurz

Vault mit Grep, Glob und Read durchsuchen, dann höchstens 3 Websuchen. Jede Suchanfrage prüfst du vorher, zusammen mit dem `objective`:
`echo "<Suchanfrage> <objective>" | python -I S/scripts/pruefe_auftrag.py -`
Danach weiter bei 5. Ablage.

## 4. Mittel und tief

1. **Vault:** Den Subagenten `trueffel-vault` mit der Frage und dem absoluten Pfad des Laufordners starten. Warte auf ihn. Er schreibt `vault.md` und `interne-begriffe-lauf.txt`.
2. **Web-Aufträge:** Aus den Lücken in `vault.md` machst du die Teilfragen. Je Teilfrage schreibst du `auftrag-<n>-<thema>.md` in den Laufordner:
   ```
   Thema: <allgemeine Fachfrage>
   Leitfragen:
   - <Frage>
   Quellenhinweise: <Art der Quellen, z. B. Normungsgremien, Herstellerdatenblätter, Fachaufsätze>
   Grenzen: <Zeitraum, Region, Spannungsebene …>
   Suchmodus: Firecrawl | Websuche
   Notizen nach: <absoluter Pfad>/web-<n>-<thema>.md
   ```
   Dann `python -I S/scripts/pruefe_auftrag.py <auftrag> <Laufordner>/interne-begriffe-lauf.txt`. Bei `TREFFER` formulierst du um und prüfst erneut. Ein Auftrag startet erst, wenn das Skript `OK` meldet. Geht es in der Frage selbst um einen öffentlichen Dritten, der auf der Liste steht, gibst du ihn mit `--erlaube <Name>` frei und vermerkst das im Protokoll.
3. **Web:** Alle `trueffel-web` in **einer** Nachricht starten. Ihr Prompt ist der Text der geprüften Auftragsdatei: Sie können keine Dateien lesen.
4. **Mittel:** Du liest `vault.md` und die `web-*.md`, schreibst die Antwort und legst ab.
5. **Tief:** `trueffel-bericht` mit Frage und Laufordner starten, dann `trueffel-pruefer` mit Frage und Laufordner. Steht in `pruefung.md` `Urteil: Mängel`, startest du den `trueffel-bericht` ein zweites Mal mit dem Hinweis auf `pruefung.md`. Er schreibt `korrektur.md`. Eine dritte Runde gibt es nicht. Du gleichst `korrektur.md` Punkt für Punkt mit `pruefung.md` ab: Was nicht eindeutig behoben ist, legst du nicht ab und nennst es unter „Offen“. Nach dem Prüfer ergänzt niemand mehr Inhalte. Neue Fakten, die dir danach auffallen, kommen unter „Offen“.

## 5. Ablage

Abgelegt wird, was neu und dauerhaft relevant ist. Ort und Form folgen den Regeln der Vault-CLAUDE.md. Hat ein Thema dort eigene Regeln (z. B. M&A-Notizen), gelten diese. Bei tief führst du `ablageplan.md` aus.

- **Bestehende Notiz:** nur mit dem Edit-Werkzeug ergänzen, nie per Skript. Neues kommt mit Datum und Quelle in den passenden Abschnitt. Gibt es zum selben Thema schon einen Abschnitt `## Recherche …`, ergänzt du diesen. Sonst legst du einen neuen Abschnitt `## Recherche JJJJ-MM-TT: <Thema>` an. Beim Edit steht der alte Text unverändert im neuen Text, du fügst nur hinzu.
- **Neues Thema:** eine eigene Notiz im passenden Ordner, mit Frontmatter und Wikilinks auf die Notizen aus `vault.md`.
- **Bericht (nur tief):** `bericht.md` als Notiz `Recherche <Titel>.md` in den passenden Ordner, verlinkt aus den Themennotizen.
- **PDFs:** Geladen werden nur URLs aus den `## PDFs`-Abschnitten der Web-Notizen:
  1. `Invoke-WebRequest -Uri <URL> -OutFile "<Laufordner>/pdf/<Name>.pdf"`
  2. `python -I S/scripts/pruefe_pdf.py <Datei>`
  3. Nur bei `OK` in den Anhänge-Ordner verschieben, den die CLAUDE.md vorgibt, und in der Notiz verlinken.
  4. Heruntergeladene Dateien öffnest oder liest du nie. Sie werden nur abgelegt.
- **Folgeaufgaben:** Was zwingend getan werden muss, damit das Thema stimmt oder weitergeht (z. B. eine Prüfung beauftragen, eine Angabe beim Hersteller klären), trägst du als To-do `- [ ] …` in die Projekt- oder Bereichsnotiz ein. Bloße Bemerkungen (Hinweise, Ideen, ungeprüfte Quellen) kommen unter „Offene Punkte“.
- Aussagen ohne Quelle legst du nicht ab. Sie kommen im Chat unter „Offen“.
- Hilfsskripte und Zwischendateien legst du nur im Laufordner an, nie daneben.

## 6. Abschluss

Credits erneut abfragen. Ab mittel schreibst du die Differenz ins Protokoll. Dann antwortest du im Chat genau so:

```
<Antwort: bei kurz wenige Sätze, sonst Kernaussagen; bei tief mit Link zum Bericht>

**Abgelegt**
- `<Pfad>`: <warum hier>

**Credits:** <verbraucht> (vorher <x>, jetzt <y>)
**Offen:** <Lücken oder „nichts“>
```

## Fehlerfälle

- Ein trueffel-web fällt aus oder liefert nichts: Mach mit den übrigen weiter und nenne die Lücke unter „Offen“.
- Bleiben nach der Korrekturrunde Mängel, legst du nur das Geprüfte ab.

## Typische Fehler

| Versuchung | Richtig |
|---|---|
| „Soll ich so loslegen?“ | Loslegen. Bei tief reicht die Ankündigungszeile. |
| „Soll ich das ablegen?“ | Ablegen und unter „Abgelegt“ sagen, wo. |
| Einem trueffel-web einen Projekt- oder Kundennamen „für den Kontext“ mitgeben | Nur die allgemeine Fachfrage. Das Skript prüft. |
| deep-research oder firecrawl-deep-research starten | In diesem Vault gilt dieser Skill. |
| Bericht und Prüfer schon bei mittel | Nur bei tief. |
