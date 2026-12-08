# Decision: Mobility als drittes Thema (Regelwissen)

- **Slug**: mobility-domain
- **Decided**: 2026-12-08
- **Verdict**: go
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | Echtes Anliegen des Inhabers (Fachgebiet, Prüfbarkeit, Publikum); keine belegte Endnutzer-Nachfrage, die braucht Option A aber auch nicht. |
| Evidence strength | adequate | Interne Befunde high (Baukasten ohne Codeänderung bei Schach, Budgets, Lizenzliste). Extern medium: § 5 UrhG und Kandidaten über Sekundärquellen; § 3 StVO, § 6 FeV, eKFV nicht im Wortlaut geprüft. |
| Value vs. inaction | adequate | Kleiner Einsatz, klarer Gewinn für Inhaber und Themenunabhängigkeit; Nichtstun kostet technisch nichts. |
| Feasibility / appetite | strong | Unter 300 Fakten, ca. 2 KB; Thema als Daten wie Schach; CPU-Training; ein bis zwei Wochen. |
| Strategic fit | strong | Roadmap-Regel 6 (themenunabhängig) wird mit einem zweiten, anders gebauten Thema geprüft; keine Format-, Budget- oder Lizenzänderung; Chemie-Messbasis bleibt. |
| Risk posture | adequate | Veraltung (eKFV ab 01.03.2027) durch Stand-Datum, Haftung durch Ausschluss von Rechtsfolgen und Fahrtbedienung, Lizenz durch nur gemeinfreie und eigene Fakten begrenzt. Offen: Bedingungen und Vergleichsfragen im Faktenmodell. |

## Verdict & Rationale

**go** für Option A aus `concept.md`: ein drittes Thema „Wer darf was womit wie schnell?“ mit
Regelwissen zu Kleinfahrzeugen, Führerscheinklassen, Tempolimits und EU-Fahrzeugklassen. Die Deep
Research fand einen Anwendungsfall, der zu einem Offline-Faktensystem passt (Objekt × Beziehung →
Wert, stabile Definitionen, keine Live-Daten), lizenzklar nach heutiger Liste ist und vom Inhaber
fachlich abgenommen werden kann. Er braucht keinen Eingriff in Formate, Budgets, Lizenzliste oder
Messbasis. Option B (Chemie ersetzen) ist größer, gefährdet die Vergleichbarkeit der offenen Läufe aus
006/008/009 und bleibt späteren Entscheidungen vorbehalten. Die Rechtsprüfung der Primärquellen gehört
in die Spec, nicht vor das Urteil.

Die offene Frage aus dem Intake, ob Mobility Chemie oder Schach ersetzt, ist mit Option A beantwortet:
es kommt dazu, ersetzt nichts. Ein Wechsel des Roadmap-Demo-Themas wäre eine eigene Entscheidung des
Inhabers (Release-Session, `specs/ROADMAP.md`).

**Nicht Teil dieses Vorgangs** (bei Bedarf eigenes Assess, kein Auftrag ohne Wunsch des Inhabers):
Sensor- und Fahrzeugdaten (CAN, OBD-II, GPS); Erweiterung der Lizenzliste um CC BY 4.0 und
DL-DE-BY 2.0 (Constitution IV), die Bahnhöfe, Ladesäulen und Statistiken öffnen würde.

## If go: Handoff to `/speckit-specify`

- **Problem**: Der Projektinhaber zeigt UltraTiny an Chemie, außerhalb seines Fachgebiets Mobility.
  Er kann die Antworten dort nur über Quellen prüfen, und die Ergebnisse passen nicht zu seinem
  Fachpublikum. Gesucht ist ein Mobility-Thema, das zum Offline-Faktensystem passt, lizenzklar ist und
  nicht an Live-Daten scheitert.
- **Chosen approach**: Ein neues Thema unter `topics/` (Arbeitsname `mobilitaet`), nur Daten wie
  Schach: Fahrzeugtypen Fahrrad, Pedelec, S-Pedelec, E-Scooter, Mofa, Moped, Lastenrad mit Regeln
  (Führerscheinklasse, Mindestalter, Helmpflicht, Versicherungskennzeichen, Höchstgeschwindigkeit,
  Radwegnutzung), Führerscheinklassen (Mindestalter, Fahrzeuge, Leistungs- und Gewichtsgrenzen),
  Tempolimits nach Fahrzeug- und Straßenart, EU-Fahrzeugklassen M/N/O/L. Unter 300 Fakten. Quellen:
  StVO, FeV, eKFV, VO (EU) 2018/858 (gemeinfrei nach § 5 Abs. 1 UrhG) und eigene Fakten; jede Zeile
  mit Quelle nach `DATA_LICENSES.md`. Stand-Datum des Themas in Begrüßung bzw. Themen-Konfiguration.
  Dazu Fragen und Synonyme (Spec 009), ein eigenes kleines Modell auf der CPU, eine Benchmark-Suite
  (Spec 007) und ein Demo-Skript mit 10–15 Fragen für das Board, vom Inhaber fachlich abgenommen.
  Recherche: `research/2026-12-mobility/README.md`, Bewertung: `.specify/assessments/mobility-domain/`.
- **In scope / out of scope**: In: Themen-Daten, Fragen, Synonyme, Suite, Modell, Board-Demo,
  Primärprüfung von § 3 StVO, § 6 FeV und eKFV-Novelle 2026, Zeile in `topics/README.md` bzw.
  `DATA_LICENSES.md` für das Thema. Out: Live-Daten (Fahrplan, Verspätung, Ladesäulen, Preise,
  Routen); Sensor- und Fahrzeugdaten; Rechtsfolgen (Bußgeld, Punkte, Grenzwerte); Verkehrszeichen,
  Warnleuchten, Bahnhöfe; Daten unter CC BY, DL-DE-BY, ODbL, KBA, BASt; Änderungen an Code,
  Formaten (UTKI, UTNY), Budgets, Lizenzliste oder Constitution; Wechsel des Roadmap-Demo-Themas oder
  der Baseline `chemie-nodemcu`. Braucht die Spec doch Code oder ein Format, ist das ein Befund für
  den Baukasten und gehört gemeldet, nicht still umgesetzt.
- **Success metrics**:
  - Keine Codeänderung nötig, um das Thema zu bauen (wie Schach); `ut knowledge check` fehlerfrei.
  - Alle Demo-Fragen vom Inhaber fachlich als richtig abgenommen; Demo läuft auf der NodeMCU.
  - Auf der Mobility-Suite: F2 ≤ 1 %; F1 und F8 mindestens auf Schach-Niveau (F1 70,7 %, F8 82,4 %);
    F3 für fachfremde Fragen und Live-Fragen („Wann fährt die nächste S-Bahn?“) gemessen.
  - Budget-Gate (Roadmap-Regel 4) eingehalten; Wissen ca. 2 KB.
- **Carried-forward open questions**:
  - Welcher Quellen-Präfix für Gesetzestexte: `public-domain` (heute nur für Evaluationstext belegt)
    oder `own` mit Rechtsgrundlage als Hinweis? Klärt die Spec mit `DATA_LICENSES.md`.
  - Stand der Fakten: Regeln ab 01.03.2027 (eKFV-Novelle) oder heutiger Stand oder beide?
  - Wie gehen Bedingungen („Radweg nur, wenn freigegeben“) und Vergleichsfragen („Darf ich mit 15 …?“)
    in Objekt × Beziehung → Wert? Grenze: Text-Werte und ehrliches Abweisen statt neuer Logik.
  - Tragen Lexikon und Ansichten aus Spec 009 Ja/Nein-, Alters- und Geschwindigkeitswerte ohne
    Codeänderung?
  - Spec-Nummer: Die Roadmap reserviert 010–013. Ob Mobility eine eigene Nummer bekommt oder als
    Thema in einer laufenden Spec läuft, entscheidet „Features“.
  - Zielgruppe und Erfolgsmaß der LinkedIn-Beiträge (vom Inhaber nicht genannt).
