# Decision: Lesbarer Mobility-Text auf dem Chip

- **Slug**: mobility-domain
- **Decided**: 2026-12-09
- **Verdict**: go (Idee 1, Störungs-Anzeiger; Freigabe des Inhabers vom 2026-12-09)
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Verlauf

| Datum | Fassung | Urteil | Was geschah |
|---|---|---|---|
| 2026-12-08 | Regelwissen als Faktenthema | go | Übergabe an Features (Spec 014); Inhaber: zu eng, angehalten |
| 2026-12-08 | Sieben GenAI-Vorschläge | go Fahrprofil-Generator | Inhaber wählte Option 3; Spec 014 „fahrprofil“ gestartet |
| 2026-12-09 | Text auf dem Chip, fünf Ideen | needs-clarification | Inhaber: Kern bleibt lesbarer Text vom Sprachmodell; Spec 014 angehalten |
| 2026-12-09 | Freigabe Idee 1 | **go** | Inhaber wählt den Störungs-Anzeiger; neue Übergabe an Features |

Die Begründungen der früheren Fassungen stehen in der Git-Historie dieser Datei.

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | strong | Inhaber hat den Kern selbst benannt: lesbarer Text auf dem MCU wirkte auf LinkedIn am stärksten; Mobility ist sein Fach. |
| Evidence strength | adequate | Textsorten und Schmerzpunkte belegt (VDV 736, DB-Programm, Ladeerfolg 86 %); Größen-Grenzen aus TinyStories und Data-to-Text; mehrere Primärseiten gesperrt. |
| Value vs. inaction | adequate | Mobility-Demo mit demselben Kern wie der erfolgreiche Beitrag; Nichtstun kostet technisch nichts. |
| Feasibility / appetite | adequate | Idee 3 small; 1, 4, 5 medium; 2 medium bis large. Alle auf dem ESP8266. |
| Strategic fit | strong | Nutzt Faktentabelle, Lexikon und Platzhalter (008/009) und Spec 010 „Antworten bauen“; ändert den Kern der Roadmap nicht. |
| Risk posture | adequate | Bekannt: synthetischer Korpus, 104 Zeichen Kontext, Faktentreue (Prüfung mit Fallback), LLM-Regel in `DATA_LICENSES.md`. |

## Freigabe

Am 2026-12-09 hat der Inhaber **Idee 1, Störungs-Anzeiger**, freigegeben (Auswahl unter den fünf
Ideen aus `concept.md`). Das Urteil ist damit **go**.

## Verdict & Rationale (vor der Freigabe)

**needs-clarification.** Die fünf Ideen sind geformt; der Inhaber hat ausdrücklich eine Auswahl
verlangt. Nach seiner Wahl wird diese Datei auf **go** gesetzt, die Freigabe hier vermerkt und die
Übergabe an „Features“ (Spec 014, reserviert) geschickt.

## If needs-clarification

- **Blocking questions**:
  - [NEEDS CLARIFICATION: Welche Idee: 1 Störungs-Anzeiger, 2 Ladesäule erklärt den Abbruch,
    3 Auskunft-Stele, 4 Reiseführer an der Strecke, 5 Fahrtbericht/Coach?]
- **Bereits geklärt**: ESP8266 bleibt Pflicht; nur offene Datensätze (beides 2026-12-08);
  Rechtsfragen kein Kriterium.
- **Revisit stage**: decide.

## If go: Handoff to `/speckit-specify`

- **Problem**: Der erfolgreichste LinkedIn-Beitrag des Inhabers zeigte ein Sprachmodell, das
  lesbaren deutschen Text auf einem Mikrocontroller schreibt, aber an Chemie, außerhalb seines
  Fachs. Gesucht ist derselbe Kern in der Mobility-Domäne, an einem echten Schmerzpunkt.
- **Chosen approach**: **Störungs-Anzeiger** auf der NodeMCU (ESP8266). Eingabe ist ein
  Störungsdatensatz nach dem Schema von VDV 736 / SIRI-SX (Ursache, betroffene Linie, Abschnitt von
  Halt bis Halt, Auswirkung wie Ausfall/Takt/Umleitung, Empfehlung wie Alternativlinie oder
  Ersatzbus). Das Sprachmodell schreibt daraus einen Fahrgastsatz von etwa 60–130 Zeichen, auf
  Wunsch zusätzlich in Leichter Sprache. Linien, Halte, Zahlen kommen über Platzhalter aus dem
  Datensatz, nie frei vom Modell. Eine Prüfung vergleicht jede Zahl und jeden Namen im Satz mit dem
  Datensatz und fällt sonst auf eine Vorlage zurück. Text baut sich live in der seriellen Konsole
  auf. Beispiel: „Wegen einer Weichenstörung fährt die S2 zwischen Ostbahnhof und Messe nur alle 20
  Minuten. Bitte nutzen Sie die U4.“ / Leichte Sprache: „Die S2 hat eine Störung. Sie fährt nur alle
  20 Minuten. Bitte nehmen Sie die U4.“ Recherche: `research/2026-12-mobility/03-text-auf-dem-chip.md`
  (Idee 1, Designregeln, Viralität), Notizen `notes/text/`.
- **Daten**: Linien und Halte einer echten Stadt aus DELFI-GTFS (CC BY 4.0, Vermerk „DELFI e.V.“)
  oder einem regionalen Feed; Ursachen- und Auswirkungslisten selbst geschrieben (MIT); Satzrahmen
  mit Platzhaltern synthetisch von einem lokalen Apache-2.0-LLM (Gemma 4, Qwen3, gpt-oss), gefiltert
  und von einer Person stichprobenartig geprüft. Fakten nie vom LLM. Nur offene Daten, ESP8266
  Pflicht (Vorgaben des Inhabers vom 2026-12-08).
- **In scope / out of scope**: In: Datensatz-Schema (Teilmenge VDV 736), Generator für Trainings-
  datensätze und Satzrahmen, Training auf CPU bzw. Spark, Export, Board-Befehl „Störung → Satz“,
  Leichte-Sprache-Stil, Faktenprüfung mit Fallback, Parität PC/Board, Benchmark-Suite, Demo mit
  10–15 Störungsfällen, Messbericht. Out: mehrere Störungen in einem Text; freier Dialog;
  Sprachausgabe; Echtzeit-Anbindung an SIRI/VDV-Schnittstellen; ESP32-S3; Wechsel des
  Roadmap-Demo-Themas Chemie oder der Baseline `chemie-nodemcu`; Budget-Erhöhungen.
- **Success metrics**:
  - Faktentreue: 100 % der ausgegebenen Sätze (nach Prüfung) mit richtigen Linien, Halten, Zahlen;
    Fallback-Quote gemessen und berichtet (Ziel: niedrig, Wert legt die Spec fest).
  - Grammatik ok (S3-Verfahren aus Spec 007) auf einer Stichprobe ungesehener Datensätze; Ziel
    mindestens auf heutigem Niveau, Zielwert legt die Spec fest.
  - Leichte Sprache: kürzere Sätze, keine Nebensätze (automatisch zählbar).
  - Board: Zeit bis zum ersten Zeichen und Zeichen/s (T1, T2), Satz in ca. 12–26 s; Budget-Gate
    (Arena ≤ 35 KB) und Parität eingehalten.
  - Demo: Inhaber nimmt die 10–15 Demo-Fälle fachlich ab.
- **Carried-forward open questions**:
  - Eingabeweg: Wie kommt der Datensatz ins Modell (kodierte Eingabezeile vor `<sep>`, Platzhalter-
    Tokens aus UTNY v3)? Ändert das ein Format, gehören Versionsnummer, Exporter, Loader und
    Paritätsvektoren in dieselbe Änderung.
  - Kontext 104 Zeichen: passen Eingabe und Satz zusammen? Sonst Datensatz kompakt kodieren oder auf
    Spec 011/012 (längerer Kontext) warten.
  - `DATA_LICENSES.md`: Erweiterung um LLM-erzeugte Satzrahmen ohne Fakten (heute nur Fragen).
  - Korpusgröße: 1, 3, 10 MB messen (Faustregel aus der Recherche, nicht belegt).
  - Welche Stadt/welcher GTFS-Feed; Lizenz des Feeds prüfen.
  - Verhältnis zu Spec 010 „Antworten bauen“ (Grammatik-Vorlagen): Teilen sie Bausteine?
  - Claim für LinkedIn: „kleinstes dokumentiertes Gerät, das lesbaren deutschen Text schreibt“ nur mit
    „meines Wissens“ (Recherche konnte Vorgänger nicht ausschließen).
