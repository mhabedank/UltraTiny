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
- Legt die Gruppen-Sessions Assess, Features und Bugs an.

**Gruppen-Sessions** (Assess, Features, Bugs)
- Schreiben keinen Code und bleiben kurz: aufnehmen, aufteilen, Kind-Session starten, archivieren.
- Assess: `/speckit-assess-intake`. Bugs: Fehlerbericht sichten. Sind es zwei oder mehr Vorgänge,
  bekommt jeder einen eigenen Slug und eine eigene Kind-Session; die Aufnahme vermerkt die Aufteilung.
- Features vergibt die Spec-Nummern, und nur Features. Die nächste Nummer ist die höchste unter
  `specs/` plus eins; zwei Specs mit derselben Nummer gibt es nicht.
- Kind-Sessions startet immer die zuständige Gruppe, damit sie in der Liste unter ihr hängen.

**Kind-Sessions** (Assess: …, Spec NNN: …, Fix: …)
- Genau ein Vorgang, ein Branch, ein PR.
- Merkt ein Kind, dass es zwei Vorgänge sind, meldet es das an seine Gruppe; es teilt nicht selbst.
- Nach dem Merge des PR (bei Assess: nach `decide`) wird die Session archiviert.

## Übergaben

**Assess → Features** (Urteil `go`)
1. `/speckit-assess-decide` schreibt die Übergabe in `.specify/assessments/<slug>/decision.md`.
2. Das Assess-Kind schickt diese Übergabe als Nachricht an die Session „Features“.
3. Features vergibt die Nummer und startet „Spec NNN: <name>“ mit `/speckit-specify` und der Übergabe.
4. Das Assess-Kind wird archiviert. Sessions lassen sich nicht unter eine andere Gruppe verschieben,
   deshalb immer eine neue Session statt Weiterarbeiten.

**Assess, Urteil `kill`:** wertvolle Ableger in den Ideenspeicher von `specs/ROADMAP.md`, dann archivieren.

**Assess, Urteil `needs-clarification`:** Session bleibt offen, bis die Fragen beantwortet sind.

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
| Gruppen | `Assess`, `Features`, `Bugs` |
| Idee | `Assess: <slug>` (Slug wie unter `.specify/assessments/`) |
| Feature | `Spec NNN: <name>` (wie unter `specs/`) |
| Fehler | `Fix: <kurz>` (Slug wie unter `.specify/bugs/`) |
