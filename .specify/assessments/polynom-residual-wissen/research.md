# Research: Polynom-plus-Residual-Kodierung

Slug `polynom-residual-wissen`. Belege mit Quelle und Sicherheit; nicht belegte Aussagen sind als
`ASSUMPTION` markiert.

## Messung am Chemie-Image (Stand 2026-12-08, Branch `claude/serene-davinci-jdj007`)

Nachvollziehbar mit:

```bash
cd training && uv run ut knowledge build --topic ../topics/chemie --out /tmp/chemie.utki
```

Ergebnis: **33.392 B von 58.982 B (57 %)**, F7 3.145, R5 10,62 B. Abschnitte: strings 19.352,
lexicon 3.652, lists 3.120, columns 2.560, values 1.780, objects 1.292, Rest < 700 B.
(Die 23.420 B aus Spec 008 stammen aus der Zeit vor dem Lexikon in Spec 009.)

Verschiedene Werte-Strings pro Beziehung aus `topics/chemie/facts/generated/*.tsv` (ca. 6,1 KB insgesamt):

| Beziehung | Fakten | verschieden | Bytes | Struktur | Sicherheit |
|---|---|---|---|---|---|
| ordnungszahl, protonen, elektronen | je 118 | je 118 | je 364 | protonen und elektronen sind für alle 118 gleich der Ordnungszahl | hoch (gemessen) |
| neutronen | 103 | 80 | 260 | gleich `round(atommasse) − ordnungszahl` bei 102 von 103 | hoch (gemessen) |
| atommasse | 118 | 114 | 688 | Polynom in Z: Grad 1 max. Abweichung 8,46 u, Grad 3 max. 5,25 u (σ 1,74) | hoch (gemessen) |
| ion, gleichung, nachweis, molare_masse, gruppe, … | – | – | ca. 3.800 | keine Zahlenfolge über einem Index | hoch |

## Belege für die Idee

- Ein Teil der Daten ist exakt aus anderen Werten berechenbar: ca. 1,0 KB (protonen/elektronen) und ca. 0,25 KB (neutronen). Sicherheit hoch.
- Werte beim Bauen auszurechnen statt sie zu speichern, empfiehlt auch Recherche 03 §1–3 (Regeln am PC ausrechnen). Sicherheit hoch (Projektrecherche).
- Ein Polynom lässt sich mit Ganzzahl-Arithmetik auf PC und Board bitgleich auswerten (Constitution III). `ASSUMPTION`: nicht gemessen, aber wahrscheinlich.

## Belege gegen die Idee

- **Geringer Gewinn durch das Polynom selbst.** Atommasse als Ganzzahl in Hundertsteln: 236 B. Mit Polynom 3. Grades plus Abweichung (±525 Hundertstel, ca. 11 Bit): ca. 165 B. Das Polynom spart also nur ca. 70 B. Die Ersparnis bei protonen/elektronen/neutronen kommt aus einfachen Ableitungsregeln (P(x) = x), nicht aus Polynomen.
- **Gesamtnutzen ca. 1,3 bis 1,5 KB von 33,4 KB (ca. 4 %).** Sicherheit hoch.
- **Flash ist nicht der Engpass.** Das Image nutzt 57 % des Budgets. Laut `specs/ROADMAP.md` liegen die offenen Ziele beim Fragenverstehen (Schach F8 82,4 %, Ziel 85 %) und bei Spec 010 (Antworten bauen). Sicherheit hoch.
- **`mod p` bringt nichts.** Polynome über endlichen Körpern dienen der Fehlerkorrektur (Reed-Solomon) und der Interpolation. Für Messwerte wirft `mod p` die Größenordnung weg, und mit n Werten lässt sich ohnehin jedes Polynom vom Grad n−1 interpolieren, ohne etwas zu sparen. Sicherheit hoch (Standardmathematik).
- **Rückfragen werden schwieriger.** Rückwärts-Ansichten (`ordnungszahl<`, `atommasse<`, `neutronen<`) nutzen heute Wertetabellen und Posting-Listen. Bei berechneten Werten muss das Board alle Objekte durchrechnen oder die Liste trotzdem speichern. Sicherheit mittel: Bei 118 Objekten ist das Durchrechnen wohl schnell genug (`ASSUMPTION`), aber es ist ein zweiter Lookup-Weg.
- **Strings dominieren.** Laut Recherche 02 §2 und 03 §4–6 ist das Wörterbuch (Namen, Texte) der größte Kostenpunkt; dort liegt der größere Hebel. Hier: strings 19.352 B gegen ca. 1,8 KB Zahlenwerte.
- **Das Beispiel ist konstruiert.** Die meisten Themen (Schach, Spielregeln, Handbücher) haben kaum Zahlenfolgen über einem Index. `ASSUMPTION` für künftige Themen; für Schach im Repo zutreffend (nur kleine Aufzählungen).

## Was der Kommentar sonst vorschlägt

Bit-gepackte IDs, gemeinsame Wörterbücher, Flash-Speicher, deterministisches Nachschlagen und der
Vergleich mit Nachschlagetabellen sind umgesetzt (Spec 008/009, KPIs aus Spec 007). Daraus ergibt sich
nichts Neues.
