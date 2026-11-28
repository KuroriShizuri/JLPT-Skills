#!/usr/bin/env bash
# run_false_positives.sh — uji positif palsu U1–U3 (ronde 4) di Python DAN Rust.
#
# Teks uji + harapan (angka = total temuan):
#   totemo-n5.txt        とても大きいです        N5 -> 0  (ても di とても)
#   yonda-n5.txt         本を読んだ              N5 -> 0  (んだ lampau, bukan のだ)
#   atara-shii-hataraku-n5.txt  あたらしい/はたらきます  N5 -> 0  (たら di dalam kata)
#   futari-n5.txt        ふたりで行きます        N5 -> 0  (たり di 二人)
#   naide-kudasai-n5.txt 食べないでください      N5 -> 0  (ないでください = N5)
#   tabakari-n4.txt      さっき食べたばかりだ    N4 -> 0  (たばかり, N4)
#   n-bakari-n4.txt      雨ばかりだ              N4 -> 0  (Nばかり, N4)
#   temitai-n4.txt       日本へ行ってみたいです  N4 -> 0  (てみたい, N4)
# Kontrol positif (harus TETAP ter-flag):
#   ikunda-n5.txt        行くんだ                N5 -> 1  (んだ penjelas)
#   futtara-n5.txt       雨が降ったら、行きません  N5 -> 1  (たら syarat)
#   minaide-n5.txt       見ないで行きます        N5 -> 1  (ないで, N4)
#   te-bakarida-n4.txt   彼は文句を言ってばかりだ  N4 -> 1  (Verb-て + ばかりだ, N3)
# v2.0.1 — guard ばかり diperluas (てばかり dalam bentuk apa pun):
#   te-bakariiru-n4.txt  彼は文句を言ってばかりいる  N4 -> 1
#   te-bakaride-n4.txt   彼は文句を言ってばかりで、仕事をしない  N4 -> 1
# v2.0.1 — guard たら diperluas (でたらめ):
#   detarame-n5.txt      でたらめです  N5 -> 0  (でたらめ, bukan syarat)
#   detarame-na-n5.txt   でたらめな話です  N5 -> 0
#   memai-n5.txt         起きたらめまいがした  N5 -> 1  (たら syarat + め, tetap 1)
# v2.0.1 — entri batang てしかたが/てしょうが (bentuk sopan/lampau):
#   teshikataga-arimasen-n4.txt  暑くてしかたがありません  N4 -> 1
#   teshouga-arimasen-n4.txt     会いたくてしょうがありません  N4 -> 1
#   teshikataganai-n4.txt        暑くてしかたがない  N4 -> 1 (bukan 2 — tanpa hitung ganda)
#   teshouganai-n4.txt           暑くてしょうがない  N4 -> 1 (bukan 2)
#   teshikataganakatta-n4.txt    暑くてしかたがなかった  N4 -> 1 (lampau, tetap 1)
# v2.0.1 — paradigma いる (kamishibai memakai ばかりいました):
#   te-bakariimashita-n4.txt  彼はいつも怠けてばかりいました  N4 -> 1
#   te-bakariita-n4.txt       彼はいつも文句を言ってばかりいた  N4 -> 1
#   te-bakariimasu-n4.txt     彼は文句を言ってばかりいます  N4 -> 1
#   te-bakariite-n4.txt       彼は文句を言ってばかりいて、仕事をしない  N4 -> 1
#   n-bakarideshita-n4.txt    仕事の失敗ばかりでした  N4 -> 0  (Nばかり + でした)
#   te-bakariinai-n4.txt      彼は文句を言ってばかりいない  N4 -> 1 (hunt: negatif いる)
#   te-bakariireba-n4.txt     彼は文句を言ってばかりいれば、困る  N4 -> 1 (hunt: kondisional いる)
#
# Pakai: bash tools/jlpt-check-rs/tests/run_false_positives.sh [biner-rust]
#   biner default: tools/jlpt-check-rs/target/release/jlpt-check
# Keluar 0 bila semua 58 pemeriksaan lolos (29 berkas x 2 alat).

set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
PY="$ROOT/jlpt/scripts/metrik.py"
BIN="${1:-$ROOT/tools/jlpt-check-rs/target/release/jlpt-check}"
VDIR="$ROOT/tools/jlpt-check-rs/tests/false-positives"

if [ ! -x "$BIN" ]; then
  echo "Biner Rust tidak ditemukan: $BIN"
  echo "Build dulu: cargo build --release (di tools/jlpt-check-rs)"
  exit 1
fi

fail=0
total_py() {
  # total_py <level> <berkas> -> angka total temuan (Python)
  python3 "$PY" "$2" --level "$1" 2>/dev/null \
    | grep -E "^total temuan" | grep -o "[0-9]*$"
}
total_rs() {
  # total_rs <level> <berkas> -> angka total temuan (Rust)
  "$BIN" --level "$1" "$2" 2>/dev/null \
    | grep -E "^total temuan" | grep -o "[0-9]*$"
}
check() {
  # check <berkas> <level> <harap>
  local f="$VDIR/$1" lvl="$2" want="$3"
  local py rs
  py=$(total_py "$lvl" "$f")
  rs=$(total_rs "$lvl" "$f")
  if [ "$py" = "$want" ] && [ "$rs" = "$want" ]; then
    echo "OK   $1 $lvl: Python=$py Rust=$rs (harap $want)"
  else
    echo "GAGAL $1 $lvl: Python=$py Rust=$rs (harap $want)"
    fail=1
  fi
}

check totemo-n5.txt N5 0
check yonda-n5.txt N5 0
check atara-shii-hataraku-n5.txt N5 0
check futari-n5.txt N5 0
check naide-kudasai-n5.txt N5 0
check tabakari-n4.txt N4 0
check n-bakari-n4.txt N4 0
check temitai-n4.txt N4 0
check ikunda-n5.txt N5 1
check futtara-n5.txt N5 1
check minaide-n5.txt N5 1
check te-bakarida-n4.txt N4 1
check te-bakariiru-n4.txt N4 1
check te-bakaride-n4.txt N4 1
check detarame-n5.txt N5 0
check detarame-na-n5.txt N5 0
check memai-n5.txt N5 1
check teshikataga-arimasen-n4.txt N4 1
check teshouga-arimasen-n4.txt N4 1
check teshikataganai-n4.txt N4 1
check teshouganai-n4.txt N4 1
check teshikataganakatta-n4.txt N4 1
check te-bakariimashita-n4.txt N4 1
check te-bakariita-n4.txt N4 1
check te-bakariimasu-n4.txt N4 1
check te-bakariite-n4.txt N4 1
check n-bakarideshita-n4.txt N4 0
check te-bakariinai-n4.txt N4 1
check te-bakariireba-n4.txt N4 1

if [ "$fail" = 0 ]; then
  echo "False positives: 58/58 LOLOS"
else
  echo "False positives: ADA YANG GAGAL"
  exit 1
fi
