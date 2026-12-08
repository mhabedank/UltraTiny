# Idea Intake: Ternäre und 2-Bit-Gewichte

- **Slug**: subbit-gewichte
- **Created**: 2026-12-08
- **Source**: pasted text; Repo-Pfade `research/2026-11-architektur/01-performance-boost.md` §3–5 und
  „Offene Fragen“, `specs/ROADMAP.md` Schritt 6 (Spec 011, Abschnitt „Ternäre Gewichte“)
- **Type**: exploration

## Idea (as captured)

> wir hatten schon ein haufen recherchiert über verschiedenste andere modell architekturen, die
> würde ich gerne noch mal evaluieren über assess

Die Anfrage umfasste die ganze Architektur-Recherche. Die Gruppen-Session „Assess“ hat sie am
2026-12-08 mit dem Nutzer in vier Vorgänge aufgeteilt: `rekurrenter-kern`, `flash-ngramm-mischer`,
`subbit-gewichte`, `unbelegte-architekturen`. Diese Aufnahme betrifft nur den hier genannten Teil.

Bezug in der Recherche (README, Kernaussage 7): „2-Bit- oder ternäre Gewichte für mehr Parameter im
Flash; […] Tempo-Gewinne durch Bit-Tricks sind auf dem ESP8266 erst zu messen.“

## Restated

Gewichte sollen statt in int8 ternär (BitNet b1.58) oder mit 2 Bit gespeichert und mit Rechenroutinen
ohne Multiplikation (Addieren/Subtrahieren, Lookup-Tabellen) ausgeführt werden. Ziel: etwa 4× so
viele Parameter im gleichen Flash und möglicherweise mehr Tempo.

## Origin & Context

- **Raised by**: Projektinhaber (Nutzer der Session „Assess“)
- **Trigger**: Erneute Bewertung der Architektur-Recherche vom November 2026 über die Assess-Pipeline,
  bevor die Roadmap-Schritte 011 bis 013 als Specs starten.
- **Bestehende Planung**: als Teil von Roadmap-Schritt 6 (Spec 011) mit Mikrobenchmark auf dem Board.
  Noch keine Spec angelegt.

## First-Glance Unknowns

- [NEEDS CLARIFICATION: Schlagen 2-Bit-, ternäre oder LUT-Kernel auf dem ESP8266 (ohne SIMD) die
  heutige int8-Multiplikation in ms pro Zeichen, oder frisst das Entpacken den Gewinn?]
- [NEEDS CLARIFICATION: Qualitätsverlust bei 60K–600K Parametern (Recherche: +5 % bis +28 %
  Fehlerwert je nach Architektur, Einzelquelle ohne Begutachtung).]
- [NEEDS CLARIFICATION: Ist Flash heute überhaupt der Engpass für die Netzgröße? Laut Assessment
  `polynom-residual-wissen` war Flash zu 57 % belegt.]
- [NEEDS CLARIFICATION: Wechselwirkung mit der Kernwahl (`rekurrenter-kern`): SSMs verloren unter
  ternär mehr als Transformer.]
- [NEEDS CLARIFICATION: Training mit Quantisierung von Anfang an auf dem Spark; Auswirkung auf
  Modellformat UTNY und Parität.]
