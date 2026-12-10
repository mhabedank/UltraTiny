# Contract: measuring firmware serial protocol (`nodemcu-lab`)

115200 baud, 8N1. After reset the firmware prints `{"lab":1,"ready":true,…}` (board info: MHz,
free heap, model area content `utny` / `utlb` / `none`, firmware commit). Commands are one ASCII
line ending in `\n`. Every answer is a sequence of JSON lines; the last line is
`{"done":"<command>","n":<entries>}`. Errors: `{"error":"<text>","bench":"<name>"}` and the
command continues with the next benchmark.

| Command | Needs | Entries |
|---------|-------|---------|
| `info` | – | board, layout, image header |
| `profile` | UTNY in model area | `stage/<name>@<pos>` for pos ∈ {2, 52, ctx_len} (pos 1 is `<bos>`) and `total@<pos>` (R10.1) |
| `split` | UTNY in model area | `split/matvec128_flash`, `split/matvec128_ram`, `split/matvec128_noscale`, `split/quantize`, `split/rmsnorm`, `split/softmax104` (R10.2–3) |
| `kernels` | UTLB with test section | `matvec/<int8\|bit2\|tern\|lut>/<rows>x128`, `table/<sigmoid\|tanh>`, `float/<sigmoid\|tanh>` (+ `maxdiff`) |
| `cores` | UTLB | `core/<G\|S\|R>/<params>@<pos>` one step at positions 1 and 50 (+ `params`, `pos`); the collector adds `core` and `size` from the image |
| `flash` | – | `flash/rand32x8` (8 random 32-byte `ESP.flashRead` per simulated character from 0x120000–0x2FFFFF; refuses other ranges) |
| `all` | – | every command that the image allows |

Entry line: `{"bench":"<name>","us_median":<f>,"us_worst":<f>,"reps":<n>,"arena":<bytes>,"checksum":"<crc32 hex>"}`;
`checksum` absent for `flash/*` and `stage/*`. Repetitions ≥ 5 (FR-003); `yield()` between
repetitions keeps the watchdog quiet; times by `micros()`.

`utlab-host` prints the same lines for every benchmark that does not need the board (`kernels`,
`cores`, `split/quantize|rmsnorm|softmax104`), with host times; the collector compares checksums
only.
