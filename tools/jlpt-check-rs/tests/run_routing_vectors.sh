#!/usr/bin/env bash
# run_routing_vectors.sh — uji routing V1 (ronde 3) di Python DAN Rust.
#
# Tiga pola yang dulu tidak pernah ter-flag di N5/N4/N3 karena bug routing
# (collect_findings cabang per-level): くせに (N3 sejak v2.0.1 fix1),
# にもかかわらず (N2), ものか (N2). Hasil yang diharapkan dihitung
# dari LEVEL HASIL:
#   くせに (N3) -> N5: 2, N4: 2, N3: 0, N2: 0, N1: 0 (+1 = けち N3, kata CSV)
#   にもかかわらず, ものか (N2) -> N5: 1, N4: 1, N3: 1, N2: 0, N1: 0
# (ditandai di target di bawah levelnya, tidak di levelnya sendiri / di atas).
# Kalimat uji dipilih supaya HANYA pola itu yang ter-flag (tidak ada pola
# lain di dalam kalimat).
# v2.0.3: kalimat kuseni juga mengandung けち (N3, kata CSV) — harapan
#   N5/N4 naik 1 -> 2; temuan sah, bukan bug routing.
#
# Pakai: bash tools/jlpt-check-rs/tests/run_routing_vectors.sh [biner-rust]
#   biner default: tools/jlpt-check-rs/target/release/jlpt-check
# Keluar 0 bila semua 30 pemeriksaan lolos (3 berkas x 5 level x 2 alat).

set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
PY="$ROOT/jlpt/scripts/metrik.py"
BIN="${1:-$ROOT/tools/jlpt-check-rs/target/release/jlpt-check}"
VDIR="$ROOT/tools/jlpt-check-rs/tests/routing-vectors"

if [ ! -x "$BIN" ]; then
  echo "Biner Rust tidak ditemukan: $BIN"
  echo "Build dulu: cargo build --release (di tools/jlpt-check-rs)"
  exit 1
fi

fail=0
total_py() {
  # total_py <level> <berkas> -> angka total temuan (Python)
  local out
  out="$(python3 "$PY" --level "$1" "$2" 2>/dev/null | grep -E '^total temuan di atas' | sed 's/.*: //')"
  echo "${out:-?}"
}
total_rs() {
  # total_rs <level> <berkas> -> angka total temuan (Rust)
  local out
  out="$("$BIN" --level "$1" "$2" 2>/dev/null | grep -E '^total temuan di atas' | sed 's/.*: //')"
  echo "${out:-?}"
}

for f in kuseni nimokakawarazu monoka; do
  for L in N5 N4 N3 N2 N1; do
    case "$f/$L" in
      kuseni/N5|kuseni/N4) exp=2 ;;
      nimokakawarazu/N5|nimokakawarazu/N4|nimokakawarazu/N3|monoka/N5|monoka/N4|monoka/N3) exp=1 ;;
      *) exp=0 ;;
    esac
    py=$(total_py "$L" "$VDIR/$f.txt")
    rs=$(total_rs "$L" "$VDIR/$f.txt")
    if [ "$py" = "$exp" ] && [ "$rs" = "$exp" ]; then
      echo "OK   $f $L: Python=$py Rust=$rs (harap $exp)"
    else
      echo "GAGAL $f $L: Python=$py Rust=$rs (harap $exp)"
      fail=1
    fi
  done
done

if [ "$fail" = 0 ]; then
  echo "Routing vectors: 30/30 LOLOS"
else
  echo "Routing vectors: ADA YANG GAGAL"
fi
exit "$fail"
