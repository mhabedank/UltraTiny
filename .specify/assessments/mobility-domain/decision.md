# Decision: UltraTiny in der Mobilität zeigen

- **Slug**: mobility-domain
- **Decided**: 2026-12-08
- **Verdict**: needs-clarification
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Verlauf

Eine erste Fassung dieser Datei (gleicher Tag) lautete **go** für Option 7 (Regelwissen-Auskunft als
drittes Faktenthema) und wurde an „Features“ übergeben (Spec 014 reserviert, inzwischen angehalten).
Der Inhaber fand das zu eng: Er will generative KI allgemein denken, nicht nur ein Frage-Antwort-
Sprachmodell, und mehrere Vorschläge zur Auswahl. Rechtliche Fragen sind kein Kriterium (PoC). Eine
zweite Recherche-Runde hat sieben Vorschläge geliefert (`concept.md`).

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | Anliegen des Inhabers (Fachgebiet, Publikum); breiter gefasst als in der ersten Fassung. |
| Evidence strength | adequate | Prinzip (Vorhersage = Kompression = Überraschung) gut belegt; MCU-Lücke „nicht gefunden“; mehrere Zahlen aus Such-Auszügen (arxiv gesperrt). |
| Value vs. inaction | adequate | Messbarer Mobility-PoC statt fremdem Fach; Nichtstun kostet technisch nichts. |
| Feasibility / appetite | adequate | Optionen 3, 4, 7 small; 1, 2, 6 medium; 5 medium bis large (Daten fehlen). |
| Strategic fit | strong | Optionen 1 und 2 decken sich mit Roadmap 011–013 (rekurrente Kerne, n-Gramm plus Mischer = Context Mixing) und Constitution III (bitgenaue Parität). |
| Risk posture | adequate | Hauptrisiken bekannt: Bitgenauigkeit (1), CAN-Echtzeit (2), Spielerei-Eindruck (3), Datenmangel (5). |

## Verdict & Rationale

**needs-clarification.** Die Vorschläge sind geformt und tragfähig, aber der Inhaber hat ausdrücklich
die Auswahl für sich verlangt. Ohne seine Wahl würde eine Übergabe wieder an ihm vorbei entscheiden.
Sobald er gewählt hat, wird diese Datei auf **go** gesetzt und die Übergabe an „Features“ (Spec 014)
neu geschrieben.

## If needs-clarification

- **Blocking questions**:
  - [NEEDS CLARIFICATION: Welcher Vorschlag oder welche Kombination (1 Funk-Kompressor, 2 Überraschungs-
    Alarm, 3 Fahrprofil-Generator, 4 nächster Halt, 5 Ladesäule erklärt sich, 6 Freitext → LoRa-Befehl,
    7 Regelwissen)?]
  - [NEEDS CLARIFICATION: ESP8266 Pflicht, oder darf der PoC einen ESP32-S3 nutzen?]
  - [NEEDS CLARIFICATION: Eigene Messdaten möglich (Fahrten, E-Bike-Akku, Wallbox-Logs)?]
- **Nicht blockierend** (klärt die Spec): Ersetzt Mobility Chemie als Demo-Thema? Zielgruppe und
  Erfolgsmaß der LinkedIn-Beiträge.
- **Revisit stage**: decide (nach der Wahl), ggf. shape bei einer Kombination.

## Hinweis zur Aufteilung

Wählt der Inhaber mehrere Vorschläge, die nicht auf demselben Modell laufen (etwa 1 + 5), sind das
getrennte Vorgänge. Dann meldet diese Session das an „Assess“, statt selbst zu teilen (CLAUDE.md).
Optionen 1 und 2 gelten als ein Vorgang (dasselbe Modell, dieselben Daten).
