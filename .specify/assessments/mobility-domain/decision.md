# Decision: Lesbarer Mobility-Text auf dem Chip

- **Slug**: mobility-domain
- **Decided**: 2026-12-09
- **Verdict**: needs-clarification (Wahl einer der fünf Ideen durch den Inhaber)
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Verlauf

| Datum | Fassung | Urteil | Was geschah |
|---|---|---|---|
| 2026-12-08 | Regelwissen als Faktenthema | go | Übergabe an Features (Spec 014); Inhaber: zu eng, angehalten |
| 2026-12-08 | Sieben GenAI-Vorschläge | go Fahrprofil-Generator | Inhaber wählte Option 3; Spec 014 „fahrprofil“ gestartet |
| 2026-12-09 | Text auf dem Chip, fünf Ideen | needs-clarification | Inhaber: Kern bleibt lesbarer Text vom Sprachmodell; Spec 014 angehalten |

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

## Verdict & Rationale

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
