# Problem Definition: UltraTiny in der Mobilität zeigen

- **Slug**: mobility-domain
- **Created**: 2026-12-08 (überarbeitet am selben Tag nach Rückmeldung des Inhabers)
- **Inputs used**: intake.md, research.md (zwei Runden, `research/2026-12-mobility/`)

## Problem Statement

Der Projektinhaber zeigt UltraTiny heute an Chemie, außerhalb seines Fachgebiets Mobility. Dort kann
er Ergebnisse nur über Quellen beurteilen, und sie passen nicht zu seinem Fachpublikum. Es fehlt ein
Mobility-Anwendungsfall, der zeigt, was generative KI auf einem Chip für wenige Euro kann. Der Fall
muss nicht Frage-Antwort und nicht Text sein: Das Modell soll als generatives Modell über Folgen
gedacht werden.

## Affected Users & Stakeholders

- **Users**:
  - Projektinhaber als Prüfer und Erzähler: kann Mobility-Ergebnisse aus eigener Fachkenntnis
    beurteilen und zeigen. [source: intake.md]
  - Fachpublikum auf LinkedIn (Mobility-Fachleute). [NEEDS CLARIFICATION: welches Segment zuerst:
    ÖPNV, Sharing/Mikromobilität, E-Mobilität/Laden, Logistik, Fahrzeug?]
- **Stakeholders**:
  - Projektinhaber: entscheidet Anwendungsfall, Demo-Thema, Hardware.
  - Roadmap: 006/008/009 messen auf Chemie; 011–013 (Kern-Labor, neuer Kern, Flash-Gedächtnis mit
    Mischer) sind fachlich nah an Kompression und Sensorströmen. [source: specs/ROADMAP.md]

## Goals

- Ein Mobility-PoC, den der Inhaber fachlich beurteilen und zeigen kann.
- Generative KI im weiteren Sinn zeigen: vorhersagen, erzeugen, komprimieren, Überraschung bewerten,
  Text ↔ Code. Nicht auf ein Frage-Antwort-Sprachmodell beschränkt.
- Ein messbares Ergebnis neben der Demo (etwa Bits pro Fix, Trefferquote, Fehlalarme), passend zu
  Roadmap-Regel 3 und 5 (Benchmark, ehrliche Messung).
- Läuft offline auf dem Board, mit bitgenauer PC-Referenz (Constitution III).

## Non-Goals

- Live-Daten aus dem Netz zur Laufzeit (Fahrplan-Echtzeit, Verspätungen, Ladesäulen-Status).
- Rechtliche und Haftungsfragen: PoC, laut Inhaber kein Kriterium. Lizenzen werden nur notiert.
- Echtzeit-Prüfung am CAN-Bus (vier Größenordnungen zu langsam).
- Produktreife (Gehäuse, Zertifizierung, Flottenbetrieb).

## Success Metrics

- Der Inhaber wählt einen Vorschlag und beurteilt das Ergebnis fachlich als überzeugend. (baseline:
  kein Mobility-PoC)
- Je nach Vorschlag eine Kennzahl gegen eine einfache Baseline, über der Rauschschwelle aus Spec 007:
  Bits pro Fix gegen LZ4/Heatshrink/Bit-Packing, F1 und Fehlalarme pro Stunde gegen feste Schwelle,
  Top-k gegen Markov-Kette, Verteilungsabstand erzeugter Fahrzyklen. (baseline: je Vorschlag offen)
- Lauf auf der NodeMCU mit Budget-Gate (Roadmap-Regel 4) und Parität PC/Board.
- Qualitativ: LinkedIn-Beiträge. [NEEDS CLARIFICATION: Erfolgsmaß nicht genannt.]

## Cost of Inaction

Chemie bleibt das einzige Schaufenster. Technisch geht nichts verloren. Der Inhaber zeigt aber nur
Ergebnisse aus einem fremden Fach, und das Projekt bleibt als „Sprachmodell auf einem Chip“
wahrgenommen, obwohl dieselbe Technik in seinem Fach (Telemetrie, Laden, Tracker) messbaren Nutzen
haben könnte.

## Open Questions

- [NEEDS CLARIFICATION: Welcher der sieben Vorschläge (oder welche Kombination)?]
- [NEEDS CLARIFICATION: Bleibt der ESP8266 Pflicht, oder darf ein PoC den ESP32-S3 nutzen?]
- [NEEDS CLARIFICATION: Eigene Messdaten (Fahrten, Akku, Wallbox) möglich, oder nur offene Datensätze?]
- [NEEDS CLARIFICATION: Ersetzt Mobility Chemie als Demo-Thema oder kommt es dazu?]
- [NEEDS CLARIFICATION: Zielgruppe und Erfolgsmaß der LinkedIn-Beiträge.]
