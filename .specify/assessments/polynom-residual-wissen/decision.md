# Decision: Polynom-plus-Residual-Kodierung als Wissensschicht

- **Slug**: polynom-residual-wissen
- **Decided**: 2026-12-08
- **Verdict**: kill
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | weak | Flash zu 57 % belegt; Ersparnis höchstens ca. 4 % (problem.md) |
| Evidence strength | strong | Am echten Chemie-Image gemessen, reproduzierbar (research.md) |
| Value vs. inaction | weak | Nichtstun kostet derzeit nichts Sichtbares (problem.md, Cost of Inaction) |
| Feasibility / appetite | adequate | Option B klein und machbar; Option C mittel bei ca. 70 B Mehrgewinn (concept.md) |
| Strategic fit | weak | Roadmap-Engpass ist Fragenverstehen/Antworten; C widerspricht Constitution V (research.md) |
| Risk posture | adequate | Risiken (Rückfragen, Parität) bekannt; bei A keine |

## Verdict & Rationale

**kill.** Entscheidend: Die Polynom-Kodierung spart am Chemie-Thema nur ca. 70 B. Die ganze messbare
Ersparnis von ca. 1,3 KB kommt aus einfachen Ableitungsregeln, und Flash ist derzeit nicht der
Engpass. Die übrigen Vorschläge des Kommentars (bit-gepackte IDs, Wörterbuch, Flash-Image,
deterministisches Nachschlagen, Benchmark) sind mit Spec 007–009 schon umgesetzt.

Option B (Ableitungsregeln für Zahlenwerte) wird nicht verfolgt, aber als Idee festgehalten
(`specs/ROADMAP.md`, Ideenspeicher). Wiedervorlage: wenn ein Thema das Flash-Budget eng macht oder
Spec 010 die Wertetypen anfasst; dann neues Assessment oder direkt `/speckit-specify`.

## If needs-clarification

- **Blocking questions**: —
- **Revisit stage**: —

## If go — Handoff to `/speckit-specify`

- Entfällt (kill).
