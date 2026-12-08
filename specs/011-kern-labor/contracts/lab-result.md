# Contract: lab result files

JSON, UTF-8, keys sorted, 1-space indent, final newline. `format` field versioned.

## PC run (`format: "lab-run/1"`)

```json
{
 "format": "lab-run/1",
 "run": {"topic": "schach", "task": "qa", "core": "G", "size": "200k", "seed": 1,
         "budget": 1, "weights": "int8", "force_gate": false, "status": "ok"},
 "shape": {"d_model": 104, "n_layers": 3, "d_ff": 312, "n_heads": 0, "ctx_len": 104,
           "head": 0, "rank": 0, "vocab": 101, "params": 201376},
 "train": {"steps": 6000, "final_loss": 0.41, "wall_time_s": 812.3, "device": "cpu",
           "git_commit": "…", "data_sha256": "…", "torch": "2.x", "threads": 4},
 "threshold": {"threshold": 1.25, "…": "…"},
 "costs": {"weight_bytes": 0, "state_bytes": 0, "arena_bytes": 0, "macs": 0,
           "flash_bytes_per_char": 0, "table_lookups": 0, "float_ops": {}, "max_question": "state",
           "us_per_char": {"status": "not_measured"},
           "eligible": {"flash": "ok", "arena": "ok", "time": "pending"}},
 "float": {"F1": {"value": 70.7, "n": 41}, "F2": {}, "F3": {}, "F4": {}, "S1": {}, "S2": {}},
 "int": {"F1": {}, "F2": {}, "F3": {}, "F4": {}, "S1": {}, "S2": {}, "saturations": 0,
         "bench": {"…": "spec 007 result (format of bench/pc.py), items included"}},
 "env": {"commit": "…", "date": "2026-12-09", "host": "…"}
}
```

KPI blocks use spec 007's `{value, n, status}` convention; a KPI that was not measured is
`{"status": "not_measured", "reason": "…"}` and never a number (FR-023). `task: lm` runs fill only
S1 (topic, general) and S2.

## Hybrid (`format: "lab-hybrid/1"`)

`bench/results/lab/hybrid/<core>.json`: `core`, `size` (of the partner LM run), `seeds`, `corpus`,
`tables` (per table size in MB: `size_bytes`, `rows`, `orders`, `sha256`, `corpus_sha256`,
`settings`), `core_s1` (S1 topic half per seed), `ppm` (per MB: one value, seed-independent),
`mix` (per MB: one value per seed), `mixer_params`, `arena_core`, `arena_mix`, `env`.

## Board (`format: "lab-board/1"`)

`bench/results/lab/board/<YYYY-MM-DD>-<command>[-<image>].json`: `board` (from the ready line),
`image` (`{"kind":"utny|utlb","sha256":…,"size":…,"core":…,"params":…}`), `entries` (contract
lab-serial.md entry lines plus `host_checksum_ok`), `lost` (names not measured), `env`.

## Report inputs

`ut lab report` reads only these three kinds of files. It ignores unknown `format` values with a
warning line in the report's "open measurements" section.
