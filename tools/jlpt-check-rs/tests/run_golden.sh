#!/usr/bin/env bash
# run_golden.sh — uji jlpt-check (Rust) melawan golden file Python.
#
# Metode rust-anything: bandingkan output Rust vs output Python yang
# direkam di tests/golden/. Satu-satunya baris yang boleh berbeda adalah
# baris pertama (header — nama alatnya beda, isinya sama); baris itu
# dikecualikan dari diff.
#
# Pakai: bash tests/run_golden.sh [biner]
#   biner default: target/release/jlpt-check (relatif terhadap root crate)
#   Variabel env yang dipakai untuk menemukan berkas vektor uji:
#     UJI_AI, UJI_N4, KAMISHIBAI, UJI_N1
#   (default: /tmp/uji-ai.txt, /tmp/uji-n4.txt,
#    ~/workspace/tmp/kamishibai-kanji.txt, /tmp/uji-n1.txt)
#
# Keluar 0 bila semua vektor IDENTICAL, 1 bila ada yang berbeda.

set -u
cd "$(dirname "$0")/.." || exit 1

BIN="${1:-target/release/jlpt-check}"
if [ ! -x "$BIN" ]; then
  echo "Biner tidak ditemukan: $BIN"
  echo "Build dulu: cargo build --release"
  exit 1
fi

UJI_AI="${UJI_AI:-/tmp/uji-ai.txt}"
UJI_N4="${UJI_N4:-/tmp/uji-n4.txt}"
KAMISHIBAI="${KAMISHIBAI:-$HOME/workspace/tmp/kamishibai-kanji.txt}"
UJI_N1="${UJI_N1:-/tmp/uji-n1.txt}"

fail=0
run_case() {
  local level="$1" file="$2" golden="$3"
  if [ ! -f "$file" ]; then
    echo "SKIP (berkas vektor tidak ada): $golden <- $file"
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
  echo "ADA VEKTOR YANG BERBEDA — lihat diff di atas."
  exit 1
fi
