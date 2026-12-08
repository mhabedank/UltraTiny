# Decision: Ternäre und 2-Bit-Gewichte

- **Slug**: subbit-gewichte
- **Decided**: 2026-12-08
- **Verdict**: kill (als eigener Vorgang; die Messfrage bleibt in Roadmap Schritt 6 / Spec 011)
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | adequate | Netz kann bei int8 nicht wachsen (Modellbereich 87 % belegt), T2 4,8 < 5 Zeichen/s; aber kein Schritt verlangt ein größeres Netz (problem.md) |
| Evidence strength | weak | Keine Messung ohne SIMD gegen int8; Zeitaufteilung pro Zeichen auf dem Board nie gemessen (research.md) |
| Value vs. inaction | weak | Nichtstun kostet kurzfristig nichts; „4× Parameter“ widerspricht dem Tempo-Budget (problem.md) |
| Feasibility / appetite | strong | Die Messung ist klein und steht schon in Spec 011 (concept.md, Option A) |
| Strategic fit | weak | Roadmap legt Wissen in Struktur, nicht in Gewichte; Spec 012 ersetzt den Kern, an dem eine eigene Spec arbeiten würde |
| Risk posture | adequate | Risiken bekannt (Tempo, Arena, Qualität bei SSM/RNN); Option A trägt keins davon |

## Verdict & Rationale

**kill als eigene Spec.** Entscheidend: Die einzige offene Frage, ob Sub-Bit-Kernel auf dem ESP8266
schneller sind als int8, ist eine Board-Messung, die Roadmap Schritt 6 (Spec 011) schon vorsieht.
Eine eigene Spec würde vorher Format und Training festlegen, auf dem Transformer, den Spec 012
ersetzen soll. Die ursprüngliche Zielrichtung „4× so viele Parameter“ trägt nicht: Mehr Parameter
machen jedes Zeichen langsamer, und das Tempo-Budget ist schon gerissen (T2 4,8 Zeichen/s).

Korrektur zur Aufnahme: Die 57 % Flash-Auslastung aus `polynom-residual-wissen` betreffen das
Wissens-Image. Für das Netz ist der gemappte Modellbereich der Engpass (601 KB von 672 KB, 87 %).

**Ableger für Spec 011** (in `specs/ROADMAP.md` Schritt 6 verlinkt):

1. Zuerst die ca. 200 ms pro Zeichen auf dem Board aufteilen: Flash-Wartezeit, int8-MAC,
   Software-Gleitkomma. Ist der Flash-Anteil klein, entfällt der Tempo-Grund für Sub-Bit.
2. Dann Matvec einer 128er- und einer 512er-Zeile: int8 gegen 2-Bit, ternär (Addieren/Subtrahieren)
   und Lookup-Tabelle, gleiche Parameterzahl, inklusive Entpacken, Tabellen-Aufbau und Arena-Bedarf.
3. Ziel heißt „gleiche Parameter, schneller“, nicht „4× Parameter“. Ternäres Training nur im
   gewählten Kern und erst nach positivem Kernel-Ergebnis.

**Wiedervorlage** als neues Assessment oder direkt `/speckit-specify`, wenn Punkt 2 auf dem Board
mindestens 1,5× Tempo pro Zeichen bei gleicher Parameterzahl zeigt, oder wenn ein Schritt ein Netz
braucht, das bei int8 nicht in den 672-KB-Bereich passt.

**Bezüge:** `rekurrenter-kern` (SSMs verloren unter ternär mehr als Transformer; ternär im Kern-
Vergleich nur nach Punkt 2), `flash-ngramm-mischer` (teilt sich das Tempo-Budget pro Zeichen;
liegt außerhalb des gemappten Fensters, konkurriert also nicht um den Modellbereich),
`unbelegte-architekturen` (Logikgatter- und LUT-Netze sind die Extremform von Sub-Bit).

## If needs-clarification

- **Blocking questions**: —
- **Revisit stage**: —

## If go — Handoff to `/speckit-specify`

- Entfällt (kill). Keine Übergabe an „Features“.
