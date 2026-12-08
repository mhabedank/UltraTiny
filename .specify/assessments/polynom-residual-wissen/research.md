# Idea Research: Polynom-plus-Residual-Kodierung als Wissensschicht

- **Slug**: polynom-residual-wissen
- **Created**: 2026-12-08
- **Evidence confidence (overall)**: high

Messbasis: Branch `claude/serene-davinci-jdj007`, `uv run ut knowledge build --topic ../topics/chemie`
(aus `training/`) und Auswertung von `topics/chemie/facts/generated/*.tsv`.

## Users & Demand

- Die Nutzer sind Themen-Autoren des Wissens-Baukastens und alle, die Images auf die NodeMCU flashen. Ein Bedarf nach mehr Flash-Platz ist nirgends dokumentiert. — [source: `specs/ROADMAP.md`, Offene Punkte und Kennzahlen] (confidence: high)
- Die Anfrage stammt von außen (LinkedIn-Kommentar), nicht aus einem gemessenen Engpass. — [source: intake.md] (confidence: high)

## Prior Art

- Bit-gepackte IDs, gemeinsames Wörterbuch, Flash-Index, deterministische Abfrage und Netz nur für Frageart sind umgesetzt: Wissens-Image UTKI. — [source: `specs/008-wissens-compiler/`, `specs/009-fragen-verstehen/`] (confidence: high)
- Der Vergleich mit Nachschlagetabellen bei Flash, RAM, Latenz und Genauigkeit existiert als KPIs R3/R4/R5, R1, T1/T2 und F1/F2/F7. — [source: `specs/007-benchmark-kpi-bericht/`, `specs/ROADMAP.md`] (confidence: high)
- Werte beim Bauen aus Regeln ableiten statt auf dem Chip, mit den Regelarten class/chain/table. — [source: Recherche 03 §1–3, `specs/008-wissens-compiler/data-model.md`, Abschnitt Rule] (confidence: high)
- Polynome über endlichen Körpern sind die Grundlage von Reed-Solomon-Codes (Fehlerkorrektur) und Secret Sharing, nicht von Kompression. — [ASSUMPTION: Standardwissen, hier nicht mit Quelle belegt] (confidence: high)

## Market & Context

- Heute stehen Zahlenwerte als Text in den Wertetabellen pro Beziehung; berechnet wird nichts. — [source: `specs/008-wissens-compiler/data-model.md`] (confidence: high)
- Kosten des Nichtstuns: Bei 57 % Budgetauslastung keine sichtbaren. — [source: Messung unten] (confidence: high)

## Data & Constraints

- Chemie-Image: **33.392 B von 58.982 B (57 %)**, F7 3.145, R5 10,62 B. Davon: strings 19.352, lexicon 3.652, lists 3.120, columns 2.560, values 1.780, objects 1.292, Rest < 700. — [source: Build-Ausgabe] (confidence: high)
- Verschiedene Werte-Strings aller Beziehungen zusammen: ca. 6,1 KB. — [source: Auswertung der Faktendateien] (confidence: high)
- protonen und elektronen sind für alle 118 Elemente gleich der Ordnungszahl, je 364 B. — [source: Auswertung] (confidence: high)
- neutronen = round(atommasse) − ordnungszahl bei 102 von 103 Elementen, 260 B. — [source: Auswertung] (confidence: high)
- atommasse in Abhängigkeit der Ordnungszahl Z (688 B): Polynom Grad 1 hat maximal 8,46 u Abweichung, Grad 3 maximal 5,25 u (σ 1,74). Als Ganzzahl in Hundertsteln 236 B, mit Grad-3-Polynom plus ca. 11-Bit-Abweichungen ca. 165 B. — [source: `numpy.polyfit` über die Faktendateien] (confidence: high)
- Gleichungen, Ionen, Nachweise, Gruppen und Zustände (ca. 3,8 KB) haben keine Zahlenfolge über einem Index. — [source: Auswertung] (confidence: high)
- Bindende Regeln: Parität PC/Board (Constitution III), Einfachheit (V), Budget-Gate und Themenunabhängigkeit (Roadmap-Regeln 4 und 6). — [source: `.specify/memory/constitution.md`, `specs/ROADMAP.md`] (confidence: high)
- Rückwärts-Ansichten (`ordnungszahl<`, `atommasse<`, `neutronen<`) nutzen Wertetabellen und Posting-Listen. — [source: `specs/008-wissens-compiler/data-model.md`, View] (confidence: high)

## Evidence Against the Idea

- Das Polynom selbst spart nur ca. 70 B (atommasse 236 B gegen ca. 165 B). Die übrige Ersparnis (ca. 1,25 KB) kommt aus der trivialen Ableitung P(x) = x und aus `round(M) − Z`, also aus einfachen Regeln. — [source: Data & Constraints] (confidence: high)
- Der Gesamtnutzen liegt bei höchstens ca. 1,3–1,5 KB, rund 4 % des Images. — [source: Data & Constraints] (confidence: high)
- Flash ist nicht der Engpass (57 %). Offen sind laut Roadmap das Fragenverstehen (Schach F8 82,4 %, Ziel 85 %) und Spec 010. — [source: `specs/ROADMAP.md`] (confidence: high)
- `mod p` verliert bei Messwerten die Größenordnung. Mit n Stützstellen lässt sich jedes Polynom vom Grad n−1 interpolieren; ohne niedrigen Grad spart das nichts. — [ASSUMPTION: Standardmathematik] (confidence: high)
- Bei berechneten Werten brauchen Rückfragen einen zweiten Lookup-Weg (alle Objekte durchrechnen) oder doch eine gespeicherte Liste. — [ASSUMPTION: aus dem Datenmodell abgeleitet, Laufzeit nicht gemessen] (confidence: medium)
- Strings dominieren das Image (19,4 KB); laut Recherche ist das Wörterbuch der größere Hebel. — [source: Recherche 02 §2, 03 §4–6] (confidence: high)
- Das zweite Thema (Schach) hat kaum Zahlenfolgen; der Nutzen ist also themenabhängig. — [ASSUMPTION: aus `topics/schach/` gesichtet, nicht gemessen] (confidence: medium)

## Gaps & Open Questions

- [NEEDS CLARIFICATION: Gibt es geplante Themen mit großen Zahlentabellen (z. B. Messreihen, Fahrpläne), bei denen das Polynom mehr bringt?]
- [NEEDS CLARIFICATION: Tempo einer berechneten Rückfrage auf dem Board (nicht gemessen)]

## Sources

- Repository-Dateien (lokal gelesen, kein Abruf): `specs/ROADMAP.md`, `specs/008-wissens-compiler/data-model.md`, `research/2026-11-architektur/02-domaenenmodell.md`, `research/2026-11-architektur/03-baukasten-potenzial.md`, `.specify/memory/constitution.md`, `topics/chemie/facts/generated/*.tsv`
- Keine Web-Quellen.
