# Idea Intake: Rekurrenter Kern statt Transformer

- **Slug**: rekurrenter-kern
- **Created**: 2026-12-08
- **Source**: pasted text; Repo-Pfade `research/2026-11-architektur/04-architekturen.md` §1–3,
  `research/2026-11-architektur/01-performance-boost.md` §1, `specs/ROADMAP.md` Schritte 6–7 (Spec 011/012)
- **Type**: exploration

## Idea (as captured)

> wir hatten schon ein haufen recherchiert über verschiedenste andere modell architekturen, die
> würde ich gerne noch mal evaluieren über assess

Die Anfrage umfasste die ganze Architektur-Recherche. Die Gruppen-Session „Assess“ hat sie am
2026-12-08 mit dem Nutzer in vier Vorgänge aufgeteilt: `rekurrenter-kern`, `flash-ngramm-mischer`,
`subbit-gewichte`, `unbelegte-architekturen`. Diese Aufnahme betrifft nur den hier genannten Teil.

Bezug in der Recherche (README, Kernaussage 5): „minGRU/minLSTM erreichen im Zeichenmodell praktisch
Transformer-Niveau mit festem Zustand von etwa 512 Werten; RWKV-4 und sLSTM passen ebenfalls. RWKV-7
und mLSTM haben zu große Matrix-Zustände für 35 KB.“

## Restated

Der heutige Transformer-Sprachteil (4×128, MQA, Kontext 104 Zeichen) soll durch einen rekurrenten
Kern mit festem Zustand ersetzt werden, etwa minGRU/minLSTM, sLSTM oder RWKV. Ziel laut Recherche:
längerer Kontext und weniger RAM bei gleicher Qualität.

## Origin & Context

- **Raised by**: Projektinhaber (Nutzer der Session „Assess“)
- **Trigger**: Erneute Bewertung der Architektur-Recherche vom November 2026 über die Assess-Pipeline,
  bevor die Roadmap-Schritte 011 bis 013 als Specs starten.
- **Bestehende Planung**: Roadmap-Schritt 6 (Spec 011, Kern-Labor) und Schritt 7 (Spec 012, neuer
  Kern auf dem Board, Arbeitshypothese minGRU). Noch keine Spec angelegt.

## First-Glance Unknowns

- [NEEDS CLARIFICATION: Hält minGRU/sLSTM/RWKV bei 60K–600K Parametern, deutsch, zeichenweise, int8
  mit dem Transformer mit? Keine Quelle hat unter 1M Parametern oder auf einem Chip ohne FPU gemessen.]
- [NEEDS CLARIFICATION: Welcher Nutzen bleibt, seit Fakten aus der Wissenstabelle kommen (Spec 008/009)
  und das Netz nur noch Frageart und Smalltalk trägt? Ist Kontextlänge (S2) dort noch ein Engpass?]
- [NEEDS CLARIFICATION: Tempo auf dem ESP8266 – sind sequentielle Gates (Sigmoid-Tabelle) schneller
  als die heutige Attention?]
- [NEEDS CLARIFICATION: Neues Modellformat mit Architektur-Feld berührt UTNY und Parität
  (Constitution III); welche Messungen verlangen Principle II und V?]
- [NEEDS CLARIFICATION: Soll das Kern-Labor (011) und der Board-Einbau (012) eine Bewertung bleiben
  oder getrennt entschieden werden?]
