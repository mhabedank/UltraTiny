#!/usr/bin/env bash
# Bit-exact parity of training runs, C runtime against the Python reference:
#   UTNY v1/v2 runs: golden vectors (golden.json; hybrid runs with their knowledge.utki),
#   UTNY v3 runs (specs/009): question cases qcases.tsv, and bqcases.tsv with model.utqc (design B).
#
#   tools/spark/parity.sh <utiny-host> <run dir>...
set -euo pipefail

host="$1"
shift
fail=0
for d in "$@"; do
    d="${d%/}"
    [ -f "$d/model.utny" ] || continue
    facts=()
    [ -f "$d/knowledge.utki" ] && facts=(--facts "$d/knowledge.utki")
    if [ -f "$d/golden.json" ]; then
        printf '%s: ' "$d"
        "$host" --model "$d/model.utny" "${facts[@]}" --golden "$d/golden.json" || fail=1
    elif [ -f "$d/qcases.tsv" ]; then
        printf '%s (A): ' "$d"
        "$host" --model "$d/model.utny" "${facts[@]}" --q-cases "$d/qcases.tsv" || fail=1
        if [ -f "$d/bqcases.tsv" ]; then
            printf '%s (B): ' "$d"
            "$host" --model "$d/model.utny" "${facts[@]}" --qc "$d/model.utqc" \
                --q-cases "$d/bqcases.tsv" || fail=1
        fi
    else
        echo "$d: no golden.json or qcases.tsv"
        fail=1
    fi
done
exit "$fail"
