# Concept: Mobility als Regelwissen-Thema

- **Slug**: mobility-domain
- **Created**: 2026-12-08
- **Recommended option**: A — Drittes Thema „Wer darf was womit wie schnell?“

## Options

### Option A — Drittes Thema „Wer darf was womit wie schnell?“

- **Sketch**: Ein neues Thema unter `topics/` mit Regelwissen zu Fahrzeugtypen: Fahrrad, Pedelec,
  S-Pedelec, E-Scooter, Mofa, Moped, Lastenrad, dazu Führerscheinklassen, Tempolimits nach Fahrzeug-
  und Straßenart und die EU-Fahrzeugklassen M/N/O/L. Zusammen unter 300 Fakten (ca. 2 KB). Quellen sind
  StVO, FeV, eKFV und EU-Verordnungen (gemeinfrei nach § 5 UrhG) sowie eigene Fakten des
  Projektinhabers; jede Zeile trägt eine heute erlaubte Quelle. Das Thema nennt sein Stand-Datum (etwa
  in der Begrüßung: „Stand: Regeln ab 01.03.2027“). Fragen, Synonyme („E-Roller“, „Speedpedelec“) und
  eine Benchmark-Suite kommen wie bei Schach dazu, ohne Codeänderung. Auf dem Board entsteht eine
  Demo mit 10–15 Fragen, die der Projektinhaber fachlich abnimmt. Chemie bleibt Demo- und Messbasis
  der Roadmap, Schach bleibt Testthema.
- **Appetite**: small bis medium (ein bis zwei Wochen; Faktenarbeit und Prüfung durch den Inhaber
  sind der größte Teil, Training wie Schach auf der CPU).
- **Trade-offs**: Gewinnt ein Thema im Fachgebiet des Inhabers, das er prüfen und zeigen kann; testet
  die Themenunabhängigkeit mit einem zweiten, anders gebauten Thema (Ja/Nein-Werte, Zahlen, Regeln).
  Ändert keine Lizenzliste, kein Format, keine Messbasis. Opfert: wenig Wissen (300 statt 3.145
  Fakten), also keine Aussage zu Wissensdichte; Regeln veralten (eKFV ab 01.03.2027, EU-Führerschein
  bis ca. 2030), das Thema braucht Pflege.
- **Rabbit holes**:
  - Fragen, die Rechnen verlangen („Darf ich mit 15 Mofa fahren?“) sind Vergleiche, keine
    Nachschlagefragen. Das System beantwortet „Mindestalter Mofa: 15“; echtes Folgern wäre neue Logik.
  - Fälle mit Bedingungen („Radweg nur, wenn freigegeben“, „Helm empfohlen, nicht Pflicht“) passen
    schlecht in einen einzelnen Wert. Grenze: Text-Werte statt Regel-Logik.
  - Primärquellen (§ 3 StVO, § 6 FeV, eKFV-Novelle) sind noch nicht im Wortlaut geprüft.
  - Fragen-Verstehen: Schach verfehlt F8 85 % noch; ein neues Thema kann dasselbe Problem zeigen.
  - Rechtsfolgen (Bußgeld, Punkte, Grenzwerte) würden Haftung und Änderungstakt stark erhöhen.

### Option B — Mobility ersetzt Chemie als Demo-Thema

- **Sketch**: Wie A, aber Mobility wird das Haupt-Demo-Thema der Roadmap: Demo-Skripte, Baseline-
  Vergleiche und Berichte laufen künftig auf Mobility. Damit das Thema groß genug ist, kämen
  Verkehrszeichen (500–1.000 Fakten), Ladestecker, Reifen, Warnleuchten dazu; für Bahnhöfe oder
  Statistiken müsste die Lizenzliste um CC BY 4.0 und DL-DE-BY 2.0 wachsen.
- **Appetite**: large (Monate): neue Baseline, neue Testmengen für alle KPIs (F1–F9, S1–S3), neue
  Board-Messungen, evtl. Constitution-Änderung.
- **Trade-offs**: Gewinnt eine durchgehende Mobility-Geschichte. Opfert die Vergleichbarkeit mit
  `chemie-nodemcu` und den offenen Läufen aus 006/008/009, die alle auf Chemie messen; verschiebt die
  Roadmap. Lizenz-Erweiterung ist ein eigener Vorgang.
- **Rabbit holes**: Baseline neu messen ohne Mobility-Vorgängermodell; Verkehrszeichen ohne Bild;
  NOTICE-Pflichten bei CC BY im Binary; Haftung bei größerem Rechtsumfang.

### Option C — Nichts bauen

- **Sketch**: Chemie und Schach bleiben. Der Projektinhaber erzählt auf LinkedIn mit Chemie-
  Ergebnissen und zieht die Verbindung zu Mobility nur im Text.
- **Appetite**: none.
- **Trade-offs**: Kein Aufwand, Roadmap unverändert. Opfert das Ziel aus dem Intake: fachlich
  prüfbare, berufsnahe Ergebnisse.
- **Rabbit holes**: keine.

## Recommendation

**Option A.** Sie erfüllt die Ziele aus `problem.md` mit kleinem Einsatz: Der Inhaber kann jede
Antwort fachlich prüfen (Erfolgsmaß Demo-Abnahme), die Daten sind nach heutiger Liste lizenzklar,
und der Baukasten muss sich ohne Codeänderung bewähren (Roadmap-Regel 6). Sie berührt weder Formate
noch Budgets noch die Chemie-Messbasis; offene Läufe in 006/008/009 bleiben vergleichbar. Option B
hat denselben Nutzen erst nach Monaten und gefährdet die Vergleichbarkeit; sie kann später folgen,
wenn A zeigt, dass das Thema trägt und Chemie-Läufe abgeschlossen sind.

## Out of Scope (for the recommended option)

- Live-Daten (Fahrplan, Verspätung, Ladesäulen-Status, Preise, Routen).
- Sensor- und Fahrzeugdaten (CAN, OBD-II, GPS): eigener Vorgang, falls gewünscht.
- Rechtsfolgen: Bußgelder, Punkte, Promille- und THC-Grenzwerte.
- Daten unter CC BY 4.0, DL-DE-BY 2.0, ODbL; KBA- und BASt-Daten. Keine Änderung an
  `DATA_LICENSES.md` oder Constitution.
- Verkehrszeichen, Warnleuchten, Bahnhöfe (spätere Erweiterung möglich).
- Neue Logik für Vergleiche oder Bedingungen; Formatänderungen (Stand-Datum pro Fakt).
- Wechsel des Roadmap-Demo-Themas oder der Baseline.

## Assumptions to Validate

- Die Regeln zu Kleinfahrzeugen, Führerscheinklassen und Tempolimits lassen sich als Objekt ×
  Beziehung → Wert ausdrücken, ohne Bedingungen zu verlieren, die für richtige Antworten nötig sind.
- Lexikon und Ansichten aus Spec 009 tragen Ja/Nein-Werte, Altersangaben und Geschwindigkeiten ohne
  Codeänderung (Schach nutzt bereits `int`, `text`, `enum ja/nein`).
- Ein Stand-Datum pro Thema (Begrüßung, `topic.toml`) reicht; Fakten pro Zeile brauchen keins.
- Gesetzestexte sind gemeinfrei (§ 5 Abs. 1 UrhG) und dürfen als `public-domain` oder als `own`
  (selbst formuliert, mit Rechtsgrundlage) geführt werden; welcher Quellen-Präfix passt, klärt die Spec.
- Die eKFV-Novelle (Rest ab 01.03.2027) ist im Wortlaut verfügbar; die Fakten bilden den Stand ab
  dem 01.03.2027 ab oder nennen beide Stände.
- Der Projektinhaber hat Zeit, die Fakten und das Demo-Skript fachlich abzunehmen.
- Als drittes Thema muss nicht jede spätere Spec Mobility mitpflegen; Schach bleibt das Pflicht-
  Testthema.
