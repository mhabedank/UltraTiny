# Decision: Bisher unbelegte Architektur-Richtungen sichten

- **Slug**: unbelegte-architekturen
- **Decided**: 2026-12-08
- **Verdict**: kill
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | weak | Es gibt keinen gemessenen Engpass, den eine der 14 Richtungen löst; das Problem ist ein ungeordneter Merkposten, kein Produktproblem (problem.md). |
| Evidence strength | weak | Für keinen Kandidaten eine Zahl im Zielregime (< 1 M Parameter, ohne FPU, ~35 KB RAM); Folgesuche nur Auszüge großer Modelle; einziger geprüfter HDC-Befund negativ (research.md). |
| Value vs. inaction | weak | Kosten des Nichtstuns gering: kein Roadmap-Schritt hängt daran; 009-Engpass ist die Abdeckung der Frageformen, nicht die Bauart (measurements.md 009). |
| Feasibility / appetite | strong | Option A (zuordnen und parken) braucht Stunden und ist in diesem Assessment erledigt. |
| Strategic fit | adequate | Constitution V verlangt Komplexität nur mit Messung; Zuordnung mit Wiederaufnahme-Bedingungen passt dazu, ein eigener Vorgang nicht. |
| Risk posture | strong | Einziges Risiko ist, einen echten Hebel zu übersehen; abgefangen durch messbare Wiederaufnahme-Bedingungen je Richtung (concept.md). |

## Verdict & Rationale

**kill** als eigenständiger Vorgang. Entscheidender Grund: Keine der 14 Richtungen trifft einen
heute gemessenen Engpass, und die Belege reichen für keinen Versuch, der mehr verspricht als die
vorhandene Lösung (Klassifikator B: 13,7 KB, Ganzzahlen, 97,2 % auf `val`). Das eigentliche Ziel
der Aufnahme – Klarheit über die Liste vor 011–013 – erfüllt die Zuordnung in `concept.md`
(Option A) bereits: 6 Richtungen gehen an die Parallel-Vorgänge `rekurrenter-kern` und
`flash-ngramm-mischer` (eine mit Nähe zu `subbit-gewichte`), 3 sind durch Spec 008/009/010
abgedeckt, 3 gestrichen, 4 kommen mit messbarer Wiederaufnahme-Bedingung in den Ideenspeicher.

Wertvolle Ableger (Ideenspeicher in `specs/ROADMAP.md`, mit Bedingung):

- **Grammatik-beschränkte Ausgabe** in Pfad A von Spec 009: wieder aufnehmen, wenn 009 Pfad A
  wählt und ungültige Ausgaben nach `<fn>` (Ansichts-Buchstabe oder Platzhalter-Klasse) ≥ 1 % der
  Fragen ausmachen. Die Zählung gehört in die offenen 009-Vergleichsläufe.
- **Tsetlin-Maschine** als Klassifikator: wenn Klassifikator B bei Flash, RAM oder Zeit zum
  Engpass wird.
- **Logikgatter-/LUT-Netze**: wenn `subbit-gewichte` zeigt, dass Multiplikationen auf dem Board
  der Engpass sind.
- **Frühes Abbrechen**: wenn der neue Kern (012) deutlich mehr Schichten hat oder T2 unter
  5 Zeichen/s fällt.

Die Bewertung lässt sich wieder öffnen, sobald eine dieser Bedingungen eintritt oder ein geprüfter
Beleg im Zielregime erscheint.

## If needs-clarification

- Entfällt.

## If go — Handoff to `/speckit-specify`

- Entfällt (kein go).
