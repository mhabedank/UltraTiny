# Concept: Ternäre und 2-Bit-Gewichte

- **Slug**: subbit-gewichte
- **Created**: 2026-12-08
- **Recommended option**: A — Messfragen in Spec 011 schärfen, keine eigene Spec

## Options

### Option A — Messfragen in Spec 011 schärfen, keine eigene Spec
- **Sketch**: Der bereits geplante Board-Mikrobenchmark in Roadmap Schritt 6 wird so gefasst, dass er
  die offene Frage entscheidet: zuerst die Zeit pro Zeichen auf dem heutigen Modell aufteilen
  (Flash-Wartezeit, int8-MAC, Gleitkomma), dann eine Matrix-Zeile int8 gegen 2-Bit, ternär und
  Lookup-Tabelle bei gleicher Parameterzahl, inklusive Entpacken und Arena-Kosten. Das Ziel heißt
  „gleiche Parameter, schneller“, nicht „4× Parameter“. Ternäres Training läuft nur im Kern, den
  `rekurrenter-kern` bzw. Spec 011 wählt. Nach dem Ergebnis entscheidet eine Wiedervorlage, ob
  Sub-Bit eine eigene Spec wird.
- **Appetite**: small (Tage, innerhalb von Spec 011)
- **Trade-offs**: Gewinnt die fehlende Zahl billig und unabhängig von der Kernwahl (Matvec ist in
  Transformer und minGRU dasselbe). Opfert nichts außer etwas Laborzeit. Risiko: Spec 011 wird zu
  breit, wenn auch noch Training dazukommt — Training deshalb erst nach positivem Kernel-Ergebnis.
- **Rabbit holes**: Kernel-Optimierung in Assembler; Lookup-Varianten mit vielen Gruppengrößen;
  ternäres Training vor der Kernwahl.

### Option B — Eigene Spec „Sub-Bit-Gewichte“ auf dem heutigen Transformer
- **Sketch**: Ternäre Gewichte durchgängig: QAT ternär, neues UTNY-Format, C-Kernel, Python-Referenz,
  Parität, Board-Messung, für den heutigen 4×128-Transformer.
- **Appetite**: medium (Wochen)
- **Trade-offs**: Liefert ein echtes Modell. Aber auf einem Kern, der laut Roadmap ersetzt werden
  soll (Spec 012), mit einem Formatwechsel, den 012 erneut macht, und ohne vorher zu wissen, ob der
  Kernel überhaupt schneller ist.
- **Rabbit holes**: Format zweimal ändern; Qualitätsverlust im Training jagen; Tabellen sprengen die
  Arena bei 512er-Zeilen.

### Option C — Nichts tun
- **Sketch**: Sub-Bit ganz aus Spec 011 streichen.
- **Appetite**: none
- **Trade-offs**: Spart die Laborzeit, lässt aber die einzige mögliche Tempo-Reserve ungeprüft, obwohl
  T2 unter Budget liegt, und lässt Spec 012 ein Format ohne diese Information festlegen.

## Recommendation

Option A. Die entscheidende Unbekannte ist eine Board-Messung, die Spec 011 schon vorsieht; eine
eigene Spec würde vor dieser Zahl Format und Training festlegen (Option B) und dabei auf einem Kern
arbeiten, der ersetzt werden soll. Die Zielrichtung wird korrigiert: Flash ist für das Netz zwar
knapp (87 %), aber mehr Parameter kosten Tempo, das schon fehlt. Der realistische Nutzen ist Tempo
bei gleicher Größe.

## Out of Scope (for the recommended option)

- Größeres Netz als heute, bevor der Kernel-Vergleich positiv ist.
- Gewichte außerhalb des gemappten Megabytes.
- KV-Cache-Quantisierung.
- Assembler-Optimierung.

## Assumptions to Validate

- Die Zeit pro Zeichen wird zu einem nennenswerten Teil von Flash-Zugriffen bestimmt (sonst bringt
  Sub-Bit kein Tempo).
- Entpacken bzw. Tabellen-Aufbau kostet auf dem LX106 weniger als die gesparten Flash-Wörter und
  Multiplikationen.
- Lookup-Tabellen passen mit dem Rest in die 36-KB-Arena.
- Der Kernel-Vergleich gilt unabhängig vom Kern (Matvec dominiert in Transformer und minGRU).
