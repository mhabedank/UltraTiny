# Problem Definition: Polynom-plus-Residual-Kodierung als Wissensschicht

- **Slug**: polynom-residual-wissen
- **Created**: 2026-12-08
- **Inputs used**: intake.md | research.md

## Problem Statement

Zahlenwerte, die aus anderen Fakten folgen oder einer einfachen Formel gehorchen, belegen heute
Flash und müssen in den Faktendateien doppelt gepflegt werden. Im Chemie-Image sind das höchstens
ca. 1,5 KB von 33,4 KB, bei derzeit 43 % freiem Budget.

## Affected Users & Stakeholders

- **Users**: Themen-Autoren — pflegen redundante Werte (z. B. protonen neben ordnungszahl); Nutzer auf dem Board — merken nichts, solange das Budget reicht.
- **Stakeholders**: Projektinhaber (Martin Habedank) — entscheidet über die Roadmap; Kommentator (Marc Bisson) — Ideengeber, ohne Entscheidungsrecht.

## Goals

- Mehr beantwortbare Fakten pro Byte (R5 runter), wenn Flash knapp wird.
- Weniger redundante Pflege in den Themendaten.

## Non-Goals

- Mehr Netzparameter oder ein neuer Modellkern.
- Verlustbehaftete Speicherung.
- Kompression von Texten, Gleichungen und Namen (eigenes Problem: Wörterbuch).

## Success Metrics

- R3 (Flash Wissen) beim Chemie-Thema mindestens 1 KB kleiner (baseline: 33.392 B).
- F7 unverändert (baseline: 3.145), alle Antworten byte-gleich.
- T1 auf dem Board nicht schlechter als die Rauschschwelle der Suite (baseline: 178 ms aus Spec 007).

## Cost of Inaction

Gering. Das Image passt mit 43 % Reserve. Es bleiben ca. 1,3–1,5 KB ungenutzt und einige redundante
Faktenzeilen.

## Open Questions

- [NEEDS CLARIFICATION: Kommen Themen mit großen Zahlentabellen, die Flash knapp machen?]
- [NEEDS CLARIFICATION: Board-Tempo berechneter Rückfragen]
