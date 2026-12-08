# Idea Intake: Flash-N-Gramm-Gedächtnis mit Mischer

- **Slug**: flash-ngramm-mischer
- **Created**: 2026-12-08
- **Source**: pasted text; Repo-Pfade `research/2026-11-architektur/04-architekturen.md` §4–6 und
  „Offene Fragen“ (Minimal-Experimente 2 und 3), `specs/ROADMAP.md` Schritt 8 (Spec 013)
- **Type**: exploration

## Idea (as captured)

> wir hatten schon ein haufen recherchiert über verschiedenste andere modell architekturen, die
> würde ich gerne noch mal evaluieren über assess

Die Anfrage umfasste die ganze Architektur-Recherche. Die Gruppen-Session „Assess“ hat sie am
2026-12-08 mit dem Nutzer in vier Vorgänge aufgeteilt: `rekurrenter-kern`, `flash-ngramm-mischer`,
`subbit-gewichte`, `unbelegte-architekturen`. Diese Aufnahme betrifft nur den hier genannten Teil.

Bezug in der Recherche (README, Kernaussage 6): „Neue Bauart, bisher unerforscht: kleiner
rekurrenter Kern im RAM, gehashtes N-Gramm-Gedächtnis im Flash, winziger Mischer (unter 1 000
Parameter). Mischformen aus zählendem und neuronalem Modell schlagen das Netz allein, am stärksten
bei Daten zum Thema.“

## Restated

Neben einem kleinen Netz im RAM soll ein gehashtes Zeichen-N-Gramm- oder PPM-Modell im Flash
liegen; ein winziger Mischer (unter 1 000 Parameter, Zähl-Merkmale) kombiniert beide Vorhersagen.
Das ist ein Kompressions-Hybrid nach dem Vorbild von Context-Mixing.

## Origin & Context

- **Raised by**: Projektinhaber (Nutzer der Session „Assess“)
- **Trigger**: Erneute Bewertung der Architektur-Recherche vom November 2026 über die Assess-Pipeline,
  bevor die Roadmap-Schritte 011 bis 013 als Specs starten.
- **Bestehende Planung**: Roadmap-Schritt 8 (Spec 013) und Vorversuch „Kompressions-Hybrid“ in
  Schritt 6 (Spec 011). Noch keine Spec angelegt.

## First-Glance Unknowns

- [NEEDS CLARIFICATION: Kosten zufällige 32-Byte-Flash-Zugriffe pro Zeichen auf dem ESP8266 mehr,
  als die eingesparte Rechnung bringt?]
- [NEEDS CLARIFICATION: Gibt es für ein schmales Thema genug Text, damit ein N-Gramm-Modell trägt,
  und wie groß wird die Tabelle (0,5–3 MB laut Recherche) im Verhältnis zum Flash-Budget?]
- [NEEDS CLARIFICATION: Hängt der Nutzen vom Kern ab (Transformer heute vs. rekurrenter Kern aus
  `rekurrenter-kern`)?]
- [NEEDS CLARIFICATION: Welche Kennzahl soll steigen (S1 Bit pro Zeichen, Antwortqualität,
  Fragen-Erkennung), nachdem Fakten schon aus der Wissenstabelle kommen?]
- [NEEDS CLARIFICATION: Neues Flash-Format neben UTNY/UTKI und Parität PC/Board.]
