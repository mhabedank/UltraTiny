# Problem Definition: Bisher unbelegte Architektur-Richtungen sichten

- **Slug**: unbelegte-architekturen
- **Created**: 2026-12-08
- **Inputs used**: intake.md, research.md

## Problem Statement

Die Architektur-Recherche vom November 2026 führt 14 Richtungen als „offen und unbelegt“. Der
Projektinhaber kann deshalb nicht sagen, ob darunter etwas ist, das UltraTiny messbar weiterbringt
oder das vor den Roadmap-Schritten 011–013 berücksichtigt werden müsste; die Liste bleibt ein
ungeordneter Merkposten, der bei jeder Planung neu Unsicherheit erzeugt.

Die Sichtung (research.md) zeigt: „unbelegt“ heißt „aus Budgetgründen nicht geprüft“, nicht
„ohne Literatur“; die Liste mischt Sprachkern-Kandidaten, Klassifikator-Kandidaten, eine
Dekodier-Technik und Nicht-Architekturen.

## Affected Users & Stakeholders

- **Users**: Projektinhaber als Planer der Roadmap — braucht eine klare Antwort, welche Richtungen
  verfolgt, verschoben oder gestrichen werden. (research.md, Users & Demand)
- **Stakeholders**: Session „Release“ (pflegt Ideenspeicher in `specs/ROADMAP.md`); die
  Parallel-Vorgänge `rekurrenter-kern`, `subbit-gewichte`, `flash-ngramm-mischer`, in deren
  Bereich ein Teil der Liste fällt; Spec 009/010 als heutige Nutzer von Klassifikation und Ausgabe.

## Goals

- Jede der 14 Richtungen hat eine Zuordnung: zu einem Parallel-Vorgang, zu einer bestehenden
  Spec, in den Ideenspeicher mit konkreter Wiederaufnahme-Bedingung, oder gestrichen.
- Für die Richtungen, die direkt einen heutigen Engpass berühren (Ansichtswahl und Ausgabe in
  Spec 009), ist bekannt, ob ein messbarer Nutzen zu erwarten ist.
- Die Liste „Offen und unbelegt“ erzeugt bei der Planung von 011–013 keine offene Frage mehr.

## Non-Goals

- Kein neuer Modellkern, kein Kern-Vergleich (das ist `rekurrenter-kern` / Spec 011).
- Keine Flash-Tabellen, Product-Keys, Experten aus dem Flash (das ist `flash-ngramm-mischer` / 013).
- Keine Sub-Bit-/ternären Gewichte (das ist `subbit-gewichte`).
- Keine deutschen Grammatik-Antworten (das ist Spec 010).
- Keine vollständige Literaturrecherche zu allen 14 Richtungen.
- Keine Änderung an UTNY/UTKI-Formaten oder Budgets.

## Success Metrics

- Anteil der 14 Richtungen mit dokumentierter Zuordnung und Begründung: Ziel 14/14
  (baseline: 0/14, nur Sammelvermerk in README und Ideenspeicher).
- Für in Spec 009 wirksame Kandidaten: Messgröße festgelegt, gegen die ein Versuch zählen würde —
  F1, F8, Genauigkeit auf zurückgehaltenen Frage-Familien (baseline: Chemie B 62 %, Schach A/B
  70,7 %/68,3 % F1, Ziel SC-006 85 %), dazu Flash/RAM des Klassifikators (baseline 13,7 KB / ~350 B).
- Anteil ungültiger Ausgaben nach `<fn>` in Pfad A (ungültiger Ansichts-Buchstabe oder
  unpassende Platzhalter-Klasse) (baseline: unbekannt, nicht gemessen).

## Cost of Inaction

Gering und vor allem organisatorisch: Kein Roadmap-Schritt hängt an diesen Richtungen. Die Liste
bliebe aber ein unaufgelöster Merkposten, der bei jeder Neubewertung wieder auftaucht, und
Überschneidungen mit den drei Parallel-Vorgängen würden doppelt bewertet.

## Open Questions

- [NEEDS CLARIFICATION: Soll ein unbelegter Kandidat, der einen heutigen Engpass berührt (z. B.
  beschränkte Dekodierung in Pfad A), als eigener Vorgang weiterlaufen, oder genügt der Eintrag im
  Ideenspeicher mit Wiederaufnahme-Bedingung?]
- [NEEDS CLARIFICATION: Rate ungültiger Ausgaben nach `<fn>` in Pfad A – aus vorhandenen
  Bench-Läufen auszählbar, bisher nicht erhoben.]
- [NEEDS CLARIFICATION: Soll ein weiterer Klassifikator-Typ erst nach Abschluss von Spec 009
  (Spark-Läufe, Wahl A/B) verglichen werden?]
