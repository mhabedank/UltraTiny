# Concept: Polynom-plus-Residual-Kodierung als Wissensschicht

- **Slug**: polynom-residual-wissen
- **Created**: 2026-12-08
- **Recommended option**: Option A — Nichts tun (jetzt); Option B als Ideenspeicher-Eintrag

## Options

### Option A — Nichts tun
- **Sketch**: Wissens-Image bleibt wie es ist; Aufwand fließt in Fragenverstehen (009) und Antworten bauen (010).
- **Appetite**: small (null)
- **Trade-offs**: kostet nichts; ca. 1,3–1,5 KB bleiben ungenutzt, redundante Faktenzeilen bleiben.
- **Rabbit holes**: keine.

### Option B — Ableitungsregeln für Zahlenwerte (kleinste Lösung)
- **Sketch**: Themen-Autoren können eine Zahl als Formel anderer Fakten angeben (z. B. „protonen = ordnungszahl“), Ausnahmen bleiben normale Fakten; Zahlen werden kompakt statt als Text abgelegt. Für Nutzer ändert sich keine Antwort.
- **Appetite**: small (Tage)
- **Trade-offs**: holt fast den ganzen messbaren Gewinn (ca. 1,3–1,5 KB), themenunabhängig, passt zu Recherche 03 §1–3; Rückfragen brauchen einen zweiten Weg, Parität muss neu geprüft werden.
- **Rabbit holes**: Rückwärts-Ansichten auf berechnete Werte; Rundungsregeln, die auf PC und Board gleich sein müssen.

### Option C — Polynom plus Abweichungen wie vorgeschlagen
- **Sketch**: Für Zahlenbeziehungen sucht der Compiler beim Bauen ein Polynom über dem Ordnungsindex und speichert nur Koeffizienten und Abweichungen; mit oder ohne `mod p`.
- **Appetite**: medium (Wochen)
- **Trade-offs**: ca. 70 B mehr als B beim Chemie-Thema; mehr Format und Code, schwerer erklärbar (Constitution V); `mod p` verliert Größenordnung.
- **Rabbit holes**: Fit-Auswahl und Gradwahl, Ganzzahl-Auswertung bitgleich, Rückfragen, Themen ohne Ordnungsindex.

## Recommendation

**Jetzt nicht umsetzen (Option A).** Kein Erfolgsmaßstab aus problem.md ist dringend, weil Flash nicht
knapp ist. Option C bringt gegenüber B kaum etwas und widerspricht der Einfachheit. Option B in den
Ideenspeicher der Roadmap aufnehmen und wieder aufgreifen, sobald ein Thema das Budget eng macht oder
Spec 010 die Wertetypen anfasst.

## Out of Scope (for the recommended option)

- Jede Änderung am Image-Format oder Compiler.
- Polynom- und `mod p`-Kodierung.

## Assumptions to Validate

- Flash bleibt für die nächsten Themen unkritisch (prüfen bei jedem neuen Thema über R3 und Budget-Gate).
- Der Hebel liegt beim Wörterbuch und beim Fragenverstehen, nicht bei Zahlenwerten.
