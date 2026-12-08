# Problem: Polynom-plus-Residual-Kodierung

Slug `polynom-residual-wissen`.

## Betroffene Nutzer

Themen-Autorinnen und -Autoren des Wissens-Baukastens (`topics/`) und alle, die ein Wissens-Image auf
die NodeMCU flashen.

## Problem

Zahlenwerte mit Struktur (z. B. protonen = ordnungszahl) liegen heute als Text in Wertetabellen,
obwohl sie aus anderen Fakten folgen. Das kostet Flash und macht Daten doppelt pflegbar.

## Ziele

- Weniger Bytes pro Fakt (R5) bei gleichen Antworten (byte-gleich zu heute).
- Themenunabhängig (Roadmap-Regel 6), bitgleich auf PC und Board (Constitution III).

## Nicht-Ziele

- Mehr Parameter oder ein neuer Modellkern.
- Verlustbehaftete Kodierung.
- Kodierung von Texten, Gleichungen oder Namen (anderes Problem: Wörterbuch-Kompression).

## Erfolgsmaßstab

- R3 sinkt um mindestens 1 KB beim Chemie-Thema, F7 gleich, alle Antworten byte-gleich.
- T1 auf dem Board nicht schlechter als die Rauschschwelle aus `bench/suites/*/suite.toml`.

## Kosten, wenn nichts passiert

Gering. Das Image hat noch 43 % Platz im Budget. Es bleiben ca. 1,3 KB ungenutztes Sparpotenzial und
leicht redundante Faktendateien.
