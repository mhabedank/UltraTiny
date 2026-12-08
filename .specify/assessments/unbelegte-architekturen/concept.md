# Concept: Bisher unbelegte Architektur-Richtungen sichten

- **Slug**: unbelegte-architekturen
- **Created**: 2026-12-08
- **Recommended option**: A — Zuordnen und mit Wiederaufnahme-Bedingung parken

## Options

### Option A — Zuordnen und mit Wiederaufnahme-Bedingung parken

- **Sketch**: Jede der 14 Richtungen bekommt eine Zeile: wohin sie gehört (Parallel-Vorgang,
  bestehende Spec, Ideenspeicher, gestrichen) und unter welcher messbaren Bedingung sie wieder
  aufgenommen wird. Die Zuordnung steht in diesem Assessment; der Ideenspeicher in
  `specs/ROADMAP.md` bekommt die verbleibenden Punkte mit ihrer Bedingung statt einer losen Liste.
  Kein Code, kein Versuch.
- **Appetite**: small (Stunden)
- **Trade-offs**: Erfüllt das Ziel „keine offene Frage mehr bei 011–013“ sofort und ohne Risiko.
  Liefert keinen neuen Beleg; wer später doch messen will, fängt bei null an.
- **Rabbit holes**: Versuchung, die Zuordnung mit eigener Recherche zu untermauern (→ Option D).

### Option B — Zuordnen plus ein CPU-Kleinversuch zur Klassifikation

- **Sketch**: Wie A, zusätzlich ein Vergleich auf den vorhandenen 009-Daten: ein Tsetlin- oder
  Logikgatter-Klassifikator gegen den heutigen Klassifikator B, gemessen an `val`, an den
  zurückgehaltenen Frage-Familien, an F1/F8 der Schach-Suite sowie an Flash und RAM.
- **Appetite**: small bis medium (Tage)
- **Trade-offs**: Liefert den ersten echten Beleg im Zielregime. Aber der Engpass in 009 ist die
  Generalisierung auf neue Frageformen, und dafür spricht nichts für einen anderen
  Klassifikator-Typ; die Messlatte (13,7 KB, Ganzzahlen, 97,2 %) lässt kaum Gewinnraum. Ein
  Gewinn an Größe oder Tempo hilft nicht, weil beides heute kein Engpass ist.
- **Rabbit holes**: Tsetlin-Bibliotheken sind Python/C ohne Bitgenauigkeit zu unserer Referenz;
  Hyperparameter-Suche; Board-Port und Paritätstests (Constitution III), falls es „ein bisschen
  besser“ wird.

### Option C — Zuordnen plus beschränkte Dekodierung in Pfad A

- **Sketch**: Wie A. Zuerst aus vorhandenen Bench-Läufen auszählen, wie oft Pfad A nach `<fn>`
  einen ungültigen Ansichts-Buchstaben oder eine unpassende Platzhalter-Klasse ausgibt. Nur wenn
  das nennenswert ist, werden ungültige Fortsetzungen bei der Ausgabe ausgeschlossen.
- **Appetite**: small (Tage)
- **Trade-offs**: Billig, direkt am heutigen Produkt, keine neue Bauart. Aber es ist eine
  Verbesserung an Spec 009, keine Architektur; der Nutzen ist ohne die Zählung unbekannt, und die
  bekannten Schach-Fehler sind gültige, aber falsche Ansichten, die eine Beschränkung nicht behebt.
  Literatur warnt vor Genauigkeitsverlust durch harte Beschränkung.
- **Rabbit holes**: Änderung am Rechenweg der Konsole → Paritätstests PC/Board; Kopplung an die
  noch offene Wahl A/B in 009 (wird B gewählt, entfällt der Nutzen).

### Option D — Gezielte Folgerecherche zu allen 14 Richtungen (nicht empfohlen)

- **Sketch**: Ein weiterer Deep-Research-Lauf nur für die ungeprüften Aussagen.
- **Appetite**: medium
- **Trade-offs**: Die Stichproben-Suche (research.md) zeigt, dass es für keinen Kandidaten Zahlen
  im Zielregime gibt; ein weiterer Lauf würde wieder nur Extrapolationen aus großen Modellen
  liefern.
- **Rabbit holes**: Breite; Doppelarbeit mit den drei Parallel-Vorgängen.

## Zuordnung der 14 Richtungen (Kern von Option A)

| Richtung | Zuordnung | Wieder aufnehmen, wenn … |
|---|---|---|
| Liquid-/CfC-Netze | `rekurrenter-kern` (Spec 011) | dort entschieden |
| Reservoir Computing (ESN) | `rekurrenter-kern` (Spec 011) | dort entschieden |
| Hopfield-Netze | gestrichen als Sprachkern; als Speicher → `flash-ngramm-mischer` | – |
| HDC-Sprachmodelle | gestrichen (einziger geprüfter HDC-Speicherbefund negativ) | ein geprüfter Beleg für HDC-LMs < 1 M Parameter auftaucht |
| Logikgatter-/LUT-Netze | Ideenspeicher; Nähe zu `subbit-gewichte` | ein Versuch aus `subbit-gewichte` zeigt, dass Multiplikationen auf dem Board der Engpass sind |
| Product-Key-Speicher | `flash-ngramm-mischer` (Spec 013) | dort entschieden |
| Experten aus dem Flash | `flash-ngramm-mischer` (Spec 013) | dort entschieden |
| Frühes Abbrechen | Ideenspeicher | der neue Kern (012) hat deutlich mehr Schichten oder T2 verfehlt 5 Zeichen/s |
| Grammatik-beschränkte Ausgabe | Ideenspeicher, an Spec 009 Pfad A gekoppelt | 009 wählt Pfad A und die Zählung ungültiger Ausgaben nach `<fn>` ergibt ≥ 1 % der Fragen |
| Tsetlin-Maschinen | Ideenspeicher (Klassifikator) | Klassifikator B wird zum Engpass bei Flash, RAM oder Zeit, oder ein zweiter Klassifikator für ein weiteres Thema passt nicht mehr ins Budget |
| Absichtserkennung auf MCUs | erledigt durch Spec 009 (Lexikon + Klassifikator B) | – |
| Deutsche Antworten aus Grammatiken | Spec 010 | dort |
| Fallbasiertes Schließen | gestrichen (kein Einsatz erkennbar) | – |
| Methoden zum Domänenschema | erledigt durch Spec 008 (Schema-Dateien, zwei Themen) | ein drittes Thema scheitert an der Schema-Erstellung |

## Recommendation

**Option A.** Sie erfüllt alle drei Ziele aus problem.md (14/14 zugeordnet, Kandidaten mit
Bezug zu 009 haben eine Messgröße und Schwelle, keine offene Frage mehr für 011–013) mit dem
kleinsten Aufwand. B und C würden Aufwand in Richtungen stecken, für die kein gemessener Bedarf
besteht (Constitution V: kleinste Bauart, Komplexität nur mit Messung). C bleibt als
Wiederaufnahme-Bedingung erhalten: Die Zählung ungültiger Ausgaben gehört in die ohnehin
offenen 009-Vergleichsläufe und entscheidet, ob daraus je ein Vorgang wird.

Daraus folgt kein neues Feature. Für decide ist das ein `kill` als eigenständiger Vorgang mit
Ablegern im Ideenspeicher.

## Out of Scope (for the recommended option)

- Jeder Code, jeder Versuch, jede Änderung an Formaten, Konsole oder Budgets.
- Bewertung der Richtungen, die den Parallel-Vorgängen zugeordnet sind.
- Spec 010 (Grammatik-Antworten).

## Assumptions to Validate

- Die drei Parallel-Vorgänge übernehmen die ihnen zugeordneten Richtungen (Liquid/ESN; Product-Keys,
  Flash-Experten, Hopfield als Speicher; Nähe Logikgatter ↔ Sub-Bit). Falls einer `kill` wird,
  wandern seine Richtungen mit in dessen Ideenspeicher-Eintrag.
- Der Engpass in 009 ist die Abdeckung der Frageformen, nicht der Klassifikator-Typ
  (Messprotokoll 009, Schach).
- Ungültige Ausgaben nach `<fn>` sind selten (nicht gemessen).
