# CLAUDE.md

Regeln für Claude-Code-Sessions in diesem Repo. Projektprinzipien stehen in
[`.specify/memory/constitution.md`](.specify/memory/constitution.md), der Plan in
[`specs/ROADMAP.md`](specs/ROADMAP.md). Cloud-Sessions laufen in der Umgebung **UltraTiny**.

## Session-Struktur

```text
Release                         Stand, Roadmap, was fehlt zum nächsten Release
├── Assess                      Gruppe: Ideen aufnehmen und aufteilen
│   └── Assess: <slug>          eine Idee, assess-Pipeline bis decide
├── Features                    Gruppe: Spec-Nummern vergeben, Specs starten
│   └── Spec NNN: <name>        ein Feature, specify bis implement
├── Runs                        Gruppe: Spark- und Board-Läufe planen und starten
│   └── Run: <spec>-<was>       ein Lauf: trainieren oder messen, Ergebnis per PR
└── Bugs                        Gruppe: Fehler aufnehmen und aufteilen
    └── Fix: <kurz>             ein Fehler, bug-assess bis bug-test
```

Jede Session prüft beim Start anhand ihres Titels, welche Rolle sie hat, und hält sich an deren Regeln.
Passt eine Anfrage nicht zur Rolle, sagt die Session, in welche Gruppe sie gehört, statt sie selbst zu erledigen.

## Rollen

**Release** (eine dauerhafte Session)
- Beantwortet: aktueller Stand, was fehlt zum nächsten Release, wie sieht die Roadmap aus.
- Liest Dateien, nicht Gespräche: `specs/ROADMAP.md`, `.specify/assessments/*/decision.md`,
  `.specify/bugs/*/`, `specs/*/measurements.md`, `bench/results/`, offene PRs.
- Schreibt nur `specs/ROADMAP.md` und Release-Notizen. Kein Code.
- Legt die Gruppen-Sessions Assess, Features, Runs und Bugs an.

**Gruppen-Sessions** (Assess, Features, Runs, Bugs)
- Schreiben keinen Code und bleiben kurz: aufnehmen, aufteilen, Kind-Session starten, archivieren.
- Assess: `/speckit-assess-intake`. Bugs: Fehlerbericht sichten. Sind es zwei oder mehr Vorgänge,
  bekommt jeder einen eigenen Slug und eine eigene Kind-Session; die Aufnahme vermerkt die Aufteilung.
- Features startet Specs nur mit Freigabe des Nutzers (siehe Übergaben) und vergibt die
  Spec-Nummern, und nur Features. Die nächste Nummer ist die höchste unter
  `specs/` plus eins; zwei Specs mit derselben Nummer gibt es nicht.
- Runs startet nur Läufe, die eine Spec in `tasks.md` mit 🖥️ (Spark) oder 🔌 (Board) markiert hat,
  und hält die Reihenfolge ein: Ein Lauf startet erst, wenn die Läufe, von denen er abhängt, gemerged sind.
  Fehlen Daten, Configs oder Code, geht das an Features bzw. die Spec, nicht an Runs.
- Kind-Sessions startet immer die zuständige Gruppe, damit sie in der Liste unter ihr hängen.

**Kind-Sessions** (Assess: …, Spec NNN: …, Run: …, Fix: …)
- Genau ein Vorgang, ein Branch, ein PR.
- Merkt ein Kind, dass es zwei Vorgänge sind, meldet es das an seine Gruppe; es teilt nicht selbst.
- Ein Run-Kind braucht Spark oder Board und verbindet sich dafür per Remote Control mit dem Rechner
  des Nutzers (oder läuft dort lokal). Sein PR enthält Messprotokoll (`specs/NNN-*/measurements.md`),
  Ergebnisse unter `bench/results/` und die abgehakten Aufgaben in `tasks.md`.
- Nach dem Merge des PR (bei Assess: nach `decide`) wird die Session archiviert.

## Übergaben

**Assess → Features** (Urteil `go`)

Ein `go` aus `/speckit-assess-decide` ist eine Empfehlung, kein Startsignal. Eine Spec entsteht erst,
wenn der Nutzer das Go selbst gibt.
1. `/speckit-assess-decide` schreibt die Übergabe in `.specify/assessments/<slug>/decision.md`.
2. Das Assess-Kind legt dem Nutzer Urteil und Übergabe vor und wartet auf sein Go. Bis dahin schickt
   es nichts an „Features“, und Features startet keine Spec.
3. Erst nach dem Go des Nutzers schickt das Assess-Kind die Übergabe als Nachricht an „Features“ und
   vermerkt in `decision.md` Datum und Freigabe durch den Nutzer.
4. Features vergibt die Nummer und startet „Spec NNN: <name>“ mit `/speckit-specify` und der Übergabe.
   Eine Übergabe ohne vermerkte Freigabe nimmt Features nicht an, sondern fragt beim Nutzer nach.
5. Das Assess-Kind wird archiviert. Sessions lassen sich nicht unter eine andere Gruppe verschieben,
   deshalb immer eine neue Session statt Weiterarbeiten.

**Assess, Urteil `kill`:** wertvolle Ableger in den Ideenspeicher von `specs/ROADMAP.md`, dann archivieren.

**Assess, Urteil `needs-clarification`:** Session bleibt offen, bis die Fragen beantwortet sind.

## Trainingsdaten und Läufe

Trainingsdaten (Frageformen, Testmengen, Vorlagen) und Configs sind versionierte Dateien und gehören
zur Spec-Session. Runs führt nur aus, was im Repo steht: Training auf dem Spark, Messung, Parität und
Demo auf dem Board.

## Bugs

Ablauf mit der Spec-Kit-Erweiterung `bug`: `/speckit-bug-assess` → `/speckit-bug-fix` →
`/speckit-bug-test`, Berichte unter `.specify/bugs/<slug>/`.

Schwelle: Ändert der Fix ein Format (UTNY, UTKI), die Parität PC/Board (Constitution III) oder ein
Budget (Constitution I), ist es kein Bugfix, sondern ein Feature. Dann übergibt das Fix-Kind an
Features wie oben.

## Titel

| Session | Titel |
|---|---|
| Hauptsession | `Release` |
| Gruppen | `Assess`, `Features`, `Runs`, `Bugs` |
| Idee | `Assess: <slug>` (Slug wie unter `.specify/assessments/`) |
| Feature | `Spec NNN: <name>` (wie unter `specs/`) |
| Lauf | `Run: <spec>-<was>` (z. B. `Run: 006-chemie-hybrid`) |
| Fehler | `Fix: <kurz>` (Slug wie unter `.specify/bugs/`) |
