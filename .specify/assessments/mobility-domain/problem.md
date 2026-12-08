# Problem Definition: Demo-Thema außerhalb des Fachgebiets

- **Slug**: mobility-domain
- **Created**: 2026-12-08
- **Inputs used**: intake.md, research.md (mit Deep-Research-Bericht `research/2026-12-mobility/`)

## Problem Statement

Der Projektinhaber zeigt UltraTiny heute an Chemie, einem Thema außerhalb seines Fachgebiets. Er kann
die Antworten dort nur begrenzt fachlich beurteilen, und die Ergebnisse passen nicht zu seinem
beruflichen Publikum (Mobility, LinkedIn). Für Mobility fehlt ein Anwendungsfall, der zu einem
Offline-Faktensystem passt, lizenzklar ist und nicht an Live-Daten scheitert.

## Affected Users & Stakeholders

- **Users**:
  - Projektinhaber als Prüfer der Antworten — kann Chemie-Fakten nur mit Quellen prüfen, Mobility-
    Fakten aus eigener Fachkenntnis. [source: intake.md]
  - Fachpublikum auf LinkedIn (Mobility-Fachleute) — sieht Demos und Messberichte. Wer genau und mit
    welchem Interesse: [NEEDS CLARIFICATION: Zielgruppe der Beiträge (Verkehrsplanung, Fahrzeugtechnik,
    ÖPNV, Ladeinfrastruktur …)?]
  - Mögliche Endnutzer eines Geräts an festen Orten (Verleihstation, Radladen, Fahrschule, Messe) —
    nur als Einschätzung der Recherche, keine Nachfrage belegt. [source: research.md, Users & Demand]
- **Stakeholders**:
  - Projektinhaber — entscheidet über Demo-Thema, Lizenzliste und Constitution.
  - Laufende Specs 006, 008, 009 und die Benchmark-Baseline `chemie-nodemcu` — hängen an Chemie.
    [source: specs/ROADMAP.md]

## Goals

- Ein Mobility-Thema, dessen Antworten der Projektinhaber aus eigener Fachkenntnis prüfen kann.
- Ergebnisse (Demo auf dem Board, Messwerte), die sich einem Mobility-Fachpublikum zeigen lassen.
- Lizenzklar nach Constitution IV und `DATA_LICENSES.md`; jeder Fakt mit erlaubter Quelle.
- Ehrlich über die Grenzen: veraltete Regeln sind erkennbar, unbekannte Fragen werden abgewiesen.
- Der Baukasten bleibt themenunabhängig (Roadmap-Regel 6): Mobility steckt nur in Daten.

## Non-Goals

- Live-Daten: Fahrplan, Verspätungen, Ladesäulen-Status, Preise, Routen.
- Sensor- oder Fahrzeugdaten (CAN, OBD-II, GPS). Das ist ein eigener Vorgang mit anderem Datenmodell
  und anderer Hardware. [source: research.md, Data & Constraints]
- Rechtsberatung im Einzelfall und Bedienung während der Fahrt (§ 23 Abs. 1a StVO).
- Änderungen an Modellkern, Formaten oder Budgets um des Themas willen.
- Ersatz der Messbasis `chemie-nodemcu`, solange 006/008/009 noch Chemie-Läufe offen haben.

## Success Metrics

- Antworten, die der Projektinhaber fachlich prüft und als richtig bestätigt: Anteil der Demo-Fragen
  (Ziel analog Roadmap-Regel 2: festes Demo-Skript mit 10–15 Fragen). (baseline: keine Mobility-Fragen)
- F2 falsche Fakten ≤ 1 % auf einer Mobility-Suite (Roadmap-KPI). (baseline: Chemie-Hybrid nahe 0
  erwartet, Mobility unbekannt)
- F1, F3, F8 auf einer Mobility-Suite mindestens auf dem Niveau von Schach (F1 70,7 %, F8 82,4 %).
  (baseline: Schach-Werte aus Spec 009)
- Jeder Fakt hat eine Quelle aus `DATA_LICENSES.md`; `ut knowledge check` läuft ohne Fehler.
  (baseline: n/a)
- Keine Codeänderung nötig, um das Thema zu bauen (wie bei Schach). (baseline: Schach ohne Codeänderung)
- Qualitativ: Beiträge auf LinkedIn mit diesem Thema. [NEEDS CLARIFICATION: Welche Wirkung zählt als
  Erfolg? Der Nutzer hat kein Maß genannt.]

## Cost of Inaction

Chemie bleibt Demo-Thema. Technisch geht nichts verloren; Messungen und Roadmap laufen weiter. Der
Projektinhaber zeigt aber Ergebnisse in einem fremden Fach, prüft Antworten nur über Quellen und
nutzt das Projekt kaum für sein berufliches Profil. Das Thema der Themenunabhängigkeit wäre weiter nur
mit Schach (38 Fakten) belegt.

## Open Questions

- [NEEDS CLARIFICATION: Ersetzt Mobility Chemie als Demo-Thema, kommt es als drittes Thema dazu, oder
  ersetzt es Schach als Testthema?]
- [NEEDS CLARIFICATION: Welcher Ausschnitt von Mobility? Die Recherche empfiehlt Regelwissen zu
  Fahrzeugtypen („Wer darf was womit wie schnell?“), andere Kandidaten sind Verkehrszeichen,
  Ladestecker, Fahrzeugklassen.]
- [NEEDS CLARIFICATION: Sollen CC BY 4.0 und DL-DE-BY 2.0 erlaubt werden (Constitution IV,
  `DATA_LICENSES.md`)?]
- [NEEDS CLARIFICATION: Rechtsfolgen (Bußgeld, Grenzwerte) ausschließen?]
- [NEEDS CLARIFICATION: Stand-Datum pro Thema oder pro Fakt?]
- [NEEDS CLARIFICATION: Zielgruppe und Erfolgsmaß der LinkedIn-Beiträge.]
