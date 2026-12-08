# Idea Intake: Mehr Tempo auf dem Board durch Low-Level-Optimierung

- **Slug**: tempo-lowlevel
- **Created**: 2026-12-08
- **Source**: pasted text (Nachricht des Nutzers in der Session „Assess“); Bezug: Branch
  `claude/spec-011-kern-labor`, PR #27, `bench/results/lab/report.md`
- **Type**: improvement

## Idea (as captured)

> folgende dinge wollen wir optimieren: Korrektheit (das ist klar), Komplexität (mäglchst große
> modelle um möglichst komplexe sachverhalte zu bauen), geschwindigkiet (momentan unter 5
> zeichen/s). wir habenin spec 0011 schon ein labor gebaut. scheinbar kommen wir da in probleme.
> zwar können wir mit weniger flash speicher mehr komplexität oder mir korrektheit unterbringen,
> aber die geschwindigkeit ist ein problem. wir müssen recherchieren wie wir die geschwindigkeit
> hier hochbekommen. vermiutlich - da wir so lowlevel sind brauchen wir ordentliche lowlevel hacks.

## Restated

Neben Korrektheit und Modellgröße (Komplexität) soll die Geschwindigkeit auf dem Board steigen, die
heute unter 5 Zeichen/s liegt. Gesucht werden per Recherche Wege, sie zu erhöhen, vermutlich durch
Optimierungen nah an der Hardware.

## Origin & Context

- **Raised by**: Projektinhaber
- **Trigger**: Erfahrungen aus dem Kern-Labor (Spec 011, PR #27, offen). Laut Nutzer lässt sich mit
  weniger Flash mehr Komplexität oder Korrektheit unterbringen, aber das Tempo wird zum Problem.
- **Stand im Repo** (nur zur Einordnung, nicht bewertet):
  - Heutiges Modell auf dem Board: 4,8 Zeichen/s, ca. 208 ms pro Zeichen (Roadmap, Spec 007).
  - Laborbericht 011: Tempo der neuen Kerne nur grob geschätzt, nicht gemessen; Zeitaufteilung auf
    dem Board („Stufenprofil“) und Kernel-Vergleich (int8, 2 Bit, ternär, LUT) noch offen.
  - Frühere Bewertung `subbit-gewichte`: Modellbereich im Flash zu 87 % belegt; erst die ca. 200 ms
    pro Zeichen aufteilen (Flash-Wartezeit, int8-MAC, Software-Gleitkomma).

## First-Glance Unknowns

- [NEEDS CLARIFICATION: Wohin gehen die Millisekunden pro Zeichen heute (Flash-Lesen, Multiplikation,
  Gleitkomma in Software, Tabellen)? Ohne diese Aufteilung ist unklar, welcher Trick wirkt.]
- [NEEDS CLARIFICATION: Welche Low-Level-Mittel kommen auf dem ESP8266 in Frage (z. B. Code im IRAM,
  Takt 160 MHz, Flash-Modus und -Takt, Assembler-Kernel, Gleitkomma vermeiden)? Wie viel bringen sie
  jeweils?]
- [NEEDS CLARIFICATION: Welches Ziel gilt – ≥ 5 Zeichen/s (Laborbericht) oder deutlich mehr? Und für
  welche Modellgröße?]
- [NEEDS CLARIFICATION: Überschneidung mit Spec 011: Das Labor sieht Board-Profil und
  Kernel-Messungen schon vor. Ist das hier ein eigener Vorgang oder ein Zusatz zu 011?]
- [NEEDS CLARIFICATION: Gefährden Tricks die bitgenaue Parität PC/Board (Constitution III) oder die
  Budgets (Constitution I, z. B. IRAM)?]
- [NEEDS CLARIFICATION: Wie stehen die drei Ziele gegeneinander (größeres Modell = langsamer pro
  Zeichen)?]
