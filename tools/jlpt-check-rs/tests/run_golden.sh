#!/usr/bin/env bash
# run_golden.sh — uji jlpt-check (Rust) melawan golden file Python.
#
# Metode rust-anything: bandingkan output Rust vs output Python yang
# direkam di tests/golden/. Satu-satunya baris yang boleh berbeda adalah
# baris pertama (header — nama alatnya beda, isinya sama); baris itu
# dikecualikan dari diff.
#
# Vektor uji DIBUNDEL di tests/vectors/ (4 berkas input) — skrip ini
# jalan dari fresh clone tanpa berkas di luar repo. Bila satu berkas
# vektor hilang, skrip GAGAL KERAS (exit 1), bukan SKIP: hijau palsu
# (0 vektor diuji tapi exit 0) adalah bug yang diperbaiki di v2.0.2.
#
# Pakai: bash tests/run_golden.sh [biner]
#   biner default: target/release/jlpt-check (relatif terhadap root crate)
#   Variabel env untuk menimpa berkas vektor (opsional):
#     UJI_AI, UJI_N4, KAMISHIBAI, UJI_N1
#   (default: tests/vectors/uji-ai.txt, tests/vectors/uji-n4.txt,
#    tests/vectors/kamishibai-kanji.txt, tests/vectors/uji-n1.txt)
#
# Keluar 0 bila semua 7 vektor IDENTICAL, 1 bila ada yang berbeda
# ATAU ada berkas vektor yang hilang.

set -u
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/.." || exit 1

BIN="${1:-target/release/jlpt-check}"
if [ ! -x "$BIN" ]; then
  echo "Biner tidak ditemukan: $BIN"
  echo "Build dulu: cargo build --release"
  exit 1
fi

UJI_AI="${UJI_AI:-$SCRIPT_DIR/vectors/uji-ai.txt}"
UJI_N4="${UJI_N4:-$SCRIPT_DIR/vectors/uji-n4.txt}"
KAMISHIBAI="${KAMISHIBAI:-$SCRIPT_DIR/vectors/kamishibai-kanji.txt}"
UJI_N1="${UJI_N1:-$SCRIPT_DIR/vectors/uji-n1.txt}"

fail=0
run_case() {
  local level="$1" file="$2" golden="$3"
  if [ ! -f "$file" ]; then
    echo "GAGAL: berkas vektor tidak ditemukan: $file (untuk $golden)"
    echo "Vektor uji dibundel di tests/vectors/ — pulihkan berkas itu dari repo."
    fail=1
    return
  fi
  # Bandingkan semua baris kecuali baris pertama (header nama alat).
  if "$BIN" --level "$level" "$file" | tail -n +2 | diff -q - <(tail -n +2 "tests/golden/$golden") > /dev/null; then
    echo "IDENTICAL: $golden (level $level)"
  else
    echo "DIFFERS:   $golden (level $level)"
    echo "  --- diff (Rust vs golden, tanpa baris header) ---"
    "$BIN" --level "$level" "$file" | tail -n +2 | diff - <(tail -n +2 "tests/golden/$golden") | head -20
    fail=1
  fi
}

run_case N4 "$UJI_AI" uji-ai-n4.txt
run_case N4 "$UJI_N4" uji-n4-n4.txt
run_case N4 "$KAMISHIBAI" kamishibai-n4.txt
run_case N5 "$KAMISHIBAI" kamishibai-n5.txt
run_case N3 "$KAMISHIBAI" kamishibai-n3.txt
run_case N2 "$UJI_N1" uji-n1-n2.txt
run_case N1 "$UJI_N1" uji-n1-n1.txt

if [ "$fail" -eq 0 ]; then
  echo "SEMUA VEKTOR IDENTICAL."
  exit 0
else
  echo "ADA VEKTOR YANG BERBEDA ATAU HILANG — lihat di atas."
  exit 1
fi
