# Intake: Polynom-plus-Residual-Kodierung für die Wissensschicht

- **Slug:** `polynom-residual-wissen`
- **Datum:** 2026-12-08
- **Quelle:** LinkedIn-Kommentar von Marc Bisson (Founder of HIVE) an Martin Habedank, Screenshot vom 2026-12-08.
- **Durchgeführt:** von Hand nach der Beschreibung der Spec-Kit-Erweiterung `assess` (nicht installiert).

## Idee (sinngemäß, Originaltext englisch)

Statt das Netz zu vergrößern, eine komprimierte mathematische Wissensschicht einführen:

1. Strukturierte Daten als Polynom plus Abweichungen über einem endlichen Körper speichern:
   `f(x) = [P(x) + r(x)] mod p`. Beispiel: 3, 7, 13, 21, 31, 44 = `x² + x + 1` für x = 1…6,
   mit einer Korrektur +1 bei x = 6. Gespeichert werden nur Koeffizienten und Ausnahmen.
2. Beliebige Fakten mit bit-gepackten Objekt-IDs, gemeinsamen Wörterbüchern und kompakten Beziehungen.
3. Alles im Flash, nur die angefragte Information im RAM rekonstruieren.
4. Das Netz versteht Fragen und formuliert Antworten; deterministische Funktionen liefern Fakten und Rechnungen.
5. Gegen normale Nachschlagetabellen messen: Flash, RAM, Latenz, Genauigkeit.

Versprechen: mehr Wissen ohne mehr Parameter.

## Erste Einordnung

Punkte 2 bis 5 beschreiben die Architektur, die Spec 008 (Wissens-Compiler, UTKI) und Spec 009
(Fragen verstehen) schon umsetzen; die Messung entspricht den KPIs R3, R4, R5, F7, T1 und R1 aus Spec 007.
**Neu ist nur Punkt 1.** Die weitere Bewertung betrachtet deshalb vor allem Punkt 1.

## Offene Fragen beim ersten Blick (hier nicht beantwortet)

- Wie viel der Wissens-Images besteht aus Zahlenfolgen mit mathematischer Struktur?
- Ist Flash überhaupt der Engpass?
- Was leistet `mod p` für Messwerte?
- Wie gehen Rückfragen („Welches Element hat die Ordnungszahl 29?“) mit berechneten Werten?
- Passt das zu Constitution III (Parität) und V (Einfachheit) und zur Themenunabhängigkeit (Roadmap-Regel 6)?
