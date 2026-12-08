# Concept: Polynom-plus-Residual-Kodierung

Slug `polynom-residual-wissen`. Nur Konzeptebene; Format, Code und Aufgaben gehören in eine Spec.

## Optionen

| | Option | Ersparnis Chemie | Aufwand | Risiko |
|---|---|---|---|---|
| A | **Nichts tun** | 0 | 0 | keins |
| B | **Formel-/Alias-Regeln im Compiler** (`protonen = ordnungszahl`, `neutronen = round(atommasse) − ordnungszahl`, Ausnahme als Fakt) plus `int`/`dec` binär statt als Text | ca. 1,3–1,5 KB | klein: neue Regelart, Wertetyp-Kodierung, Parität | Rückwärts-Ansichten brauchen einen Rechenweg |
| C | **Polynom plus Abweichungen** wie vorgeschlagen (ohne `mod p`), pro Zahlen-Beziehung optional | B plus ca. 70 B | mittel: Fit beim Bauen, Ganzzahl-Auswertung in C und Python | mehr Format, kaum Gewinn, schlechter erklärbar |
| D | **Wie vorgeschlagen mit `mod p`** | ≤ C | mittel | verliert Größenordnung, kein Vorteil |

## Grenzen

Budget-Gate (RAM ≤ 35 KB, Flash laut Constitution I), Parität PC/Board, themenunabhängig, Antworten byte-gleich.

## Appetit

Klein: höchstens ein Arbeitstag für B. C und D rechtfertigen keinen eigenen Schritt.

## Abwägung

B holt fast den ganzen Gewinn mit dem einfachsten Mittel und passt zu Recherche 03 §1–3 (Ableiten beim
Bauen). C fügt ein Format für ca. 70 B hinzu und widerspricht Constitution V (Einfachheit). D ist
mathematisch ungeeignet. Wichtiger als jede dieser Optionen ist der Wörterbuch-Hebel
(strings 19,4 KB) und vor allem das Fragenverstehen; beides steht schon in der Roadmap.

**Empfehlung:** B, aber erst wenn Flash knapp wird oder Spec 010 die Wertetypen ohnehin anfasst. C und D nicht weiterverfolgen.
