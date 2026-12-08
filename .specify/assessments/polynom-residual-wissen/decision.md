# Decision: Polynom-plus-Residual-Kodierung

Slug `polynom-residual-wissen` · 2026-12-08

## Scorecard

| Kriterium | Bewertung | Begründung |
|---|---|---|
| Gültigkeit des Problems | weak | Flash nur zu 57 % belegt; das Problem ist echt, aber nicht drängend (problem.md) |
| Stärke der Belege | strong | am echten Chemie-Image gemessen (research.md) |
| Passung zu Roadmap und Constitution | adequate (B) / weak (C, D) | B themenunabhängig und einfach; C/D widersprechen Principle V |
| Nutzen | weak | ca. 4 % Flash, davon fast nichts durch Polynome |
| Aufwand | strong (B) | kleine Compiler-Erweiterung |
| Konzept vorhanden | adequate | Option B in concept.md |

## Urteil

**kill** für die Polynom-plus-Residual-Kodierung (Optionen C und D).

**Entscheidender Grund:** Das Polynom spart am Chemie-Thema nur ca. 70 B. Die ganze messbare Ersparnis
(ca. 1,3 KB) kommt aus einfachen Ableitungsregeln, und Flash ist derzeit nicht der Engpass.

## Ableger

Option B (Formel-/Alias-Regeln, `int`/`dec` binär) kommt in den Ideenspeicher von `specs/ROADMAP.md`.
Wieder aufgreifen, wenn ein Thema das Flash-Budget eng macht oder Spec 010 die Wertetypen anfasst.
Dann als kleine Spec mit `/speckit-specify` und diesem Ordner als Grundlage.
