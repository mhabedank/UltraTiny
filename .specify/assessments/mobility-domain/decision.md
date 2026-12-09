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
| 2026-12-09 | Schärfung | **go** | Inhaber: „klingt nach Template-Füller“; Übergabe umgeschrieben zur persönlichen Störungsauskunft (Fahrt bekannt, mehrere Störungen) |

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

Nachtrag 2026-12-09: Auf die Rückfrage des Inhabers („klingt eher wie ein Modell, das ein Template
ausfüllt“; „was ist mit multiplen Störungen?“; „was, wenn der Nutzer schon eine Fahrt hat?“) hat er
der Schärfung zur **persönlichen Störungsauskunft** zugestimmt. Die Übergabe unten ist die
geschärfte Fassung.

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
  lesbaren deutschen Text auf einem Mikrocontroller schreibt, aber an Chemie. Gesucht ist derselbe
  Kern in der Mobility-Domäne. Ein Satz pro Störungsdatensatz wäre zu nah an einem Vorlagen-Füller;
  der PoC muss zeigen, dass das Modell selbst auswählt, ordnet, zusammenfasst und formuliert.
- **Chosen approach**: **Persönliche Störungsauskunft** auf der NodeMCU (ESP8266).
  1. Das Gerät kennt eine Fahrt: Linie(n), Einstieg, Umstieg(e), Ziel (aus GTFS).
  2. Es hat eine Liste aktueller Störungen nach dem Schema von VDV 736 / SIRI-SX (Ursache, Linie,
     Abschnitt, Auswirkung, Empfehlung).
  3. **Deterministischer Code** (nicht das Modell) wählt die Störungen, die die Fahrt betreffen
     (Abgleich Linie und Abschnitt), höchstens 2–3, und markiert, was betroffen ist (Einstieg,
     Umstieg, Teilstrecke, Ziel). Nicht betroffene Störungen können als solche erwähnt werden.
  4. **Das Sprachmodell** schreibt daraus eine persönliche Nachricht: was für diese Fahrt wichtig ist,
     in welcher Reihenfolge, zusammengefasst, mit Bezug auf die Fahrt und der Empfehlung aus dem
     Datensatz. Optional Leichte Sprache.
  5. Namen und Zahlen kommen über Platzhalter (Linien, Halte, Minuten); eine Prüfung vergleicht sie
     mit den Eingaben und fällt sonst auf eine Vorlage zurück. Text baut sich live auf.
  Beispiel: „Ihre S2 fährt heute nur bis Messe. Dort fällt auch Ihr Umstieg weg – nehmen Sie ab Messe
  die U4. Die Störung auf der U6 betrifft Sie nicht.“
  Ersatzrouten berechnet das Gerät nicht; Empfehlungen stammen aus dem Störungsdatensatz.
  Recherche: `research/2026-12-mobility/03-text-auf-dem-chip.md` (Idee 1, Designregeln), `notes/text/`.
- **Daten**: Linien und Halte aus DELFI-GTFS (CC BY 4.0) oder einem regionalen Feed; Fahrten und
  Störungslagen synthetisch erzeugt (Code, MIT); Ursachen/Auswirkungen selbst geschrieben (MIT);
  Zielnachrichten als Satzrahmen mit Platzhaltern von einem lokalen Apache-2.0-LLM, gefiltert und
  stichprobenartig von einer Person geprüft; Fakten nie vom LLM. Nur offene Daten, ESP8266 Pflicht.
- **In scope / out of scope**: In: Fahrt- und Störungsschema, Generator für Lagen (Fahrt × 1–3
  Störungen) und Zielnachrichten, Betroffenheits-Filter in C mit Python-Referenz, Training, Export,
  Board-Befehl, Faktenprüfung mit Fallback, Parität, Benchmark-Suite, Vorlagen-Baseline, Demo mit
  10–15 Lagen, Messbericht. Out: mehr als 3 Störungen pro Nachricht; Routenberechnung; freier Dialog;
  Sprachausgabe; Echtzeit-Anbindung an SIRI/VDV; ESP32-S3; Wechsel des Demo-Themas Chemie oder der
  Baseline; Budget-Erhöhungen.
- **Success metrics**:
  - Faktentreue: nach Prüfung 100 % richtige Linien, Halte, Zahlen; Fallback-Quote gemessen.
  - Inhalt: Alle betroffenen Störungen erwähnt, keine nicht betroffene als betroffen dargestellt
    (automatisch prüfbar gegen den Filter).
  - **Nicht-Vorlage-Nachweis**: richtige Nachrichten für Lagen-Kombinationen, die im Training nicht
    vorkamen; Zahl verschiedener korrekter Formulierungen je Lage; Vergleich mit der Zahl der
    Vorlagen, die eine Vorlagen-Baseline für dieselbe Abdeckung bräuchte.
  - Grammatik ok (S3-Verfahren) auf ungesehenen Lagen; Zielwert legt die Spec fest.
  - Board: T1, T2, Nachricht von 150–200 Zeichen in ca. 30–40 s; Arena ≤ 35 KB; Parität.
  - Demo: Inhaber nimmt die Lagen fachlich ab.
- **Carried-forward open questions**:
  - **Kontext 104 Zeichen** ist der Engpass: Fahrt + 2–3 Störungen + Nachricht passen nur mit sehr
    knapper Eingabe (je Linie/Halt/Ursache ein Token) oder satzweisem Schreiben. Alternativ hängt die
    volle Fassung am längeren Kontext aus Spec 011/012. Die Spec entscheidet und misst.
  - Eingabeweg und Format (Platzhalter-Tokens aus UTNY v3?); bei Formatänderung Version, Exporter,
    Loader, Paritätsvektoren in derselben Änderung.
  - `DATA_LICENSES.md`: Erweiterung um LLM-erzeugte Satzrahmen ohne Fakten.
  - Korpusgröße (1, 3, 10 MB messen); welcher GTFS-Feed, welche Lizenz.
  - Verhältnis zu Spec 010 „Antworten bauen“.
  - LinkedIn-Claim „kleinstes dokumentiertes Gerät“ nur mit „meines Wissens“.
