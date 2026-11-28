#!/usr/bin/env bash
# run_routing_vectors.sh — uji routing V1 (ronde 3) di Python DAN Rust.
#
# Tiga pola yang dulu tidak pernah ter-flag di N5/N4/N3 karena bug routing
# (collect_findings cabang per-level): くせに (N2), にもかかわらず (N2),
# ものか (N2). Hasil yang diharapkan dihitung dari LEVEL HASIL V2:
#   N5 -> 1, N4 -> 1, N3 -> 1, N2 -> 0, N1 -> 0
# (ketiganya N2: ditandai di target di bawah N2, tidak di N2/N1).
# Kalimat uji dipilih supaya HANYA pola itu yang ter-flag (tidak ada pola
# lain di dalam kalimat).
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
    case "$L" in
      N5|N4|N3) exp=1 ;;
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
