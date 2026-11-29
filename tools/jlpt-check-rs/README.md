# jlpt-check — CLI Rust (port dari metrik.py)

Port Rust dari `jlpt/scripts/metrik.py` (skill jlpt v1.1). Hasilnya
**identik** dengan Python pada vektor uji yang sama — dibuktikan dengan
golden file (lihat `tests/`).

## Kenapa Rust

- **Ringan:** std-only, tanpa dependensi, tanpa jaringan, tanpa AI/LLM/
  API. Biner release kecil, jalan di laptop tua (butuh libc saja).
- **Cepat:** sekali build, langsung jalan tanpa interpreter Python.
- **Sama:** logika dan daftar pola disalin 1:1 dari `metrik.py` —
  termasuk guard positif-palsu (misalnya `いもうと`/`とうとう` pada
  regex 〜ようとする) dan NOTE batas level.

## Metode (rust-anything)

Diadopsi dari erkamyaman/rust-anything: output Python direkam sebagai
golden file pada vektor uji, lalu port sedikit demi sedikit dengan kunci
diff output Rust vs golden file. Satu-satunya baris yang boleh berbeda
adalah baris pertama (header — nama alatnya beda, isinya sama); harness
`tests/run_golden.sh` mengecualikan baris itu dari diff.

## Build

```bash
# Butuh Rust stable (cargo). Kalau belum ada, pasang toolchain Rust
# stable lewat rustup dulu, lalu:
export PATH="$HOME/.cargo/bin:$PATH"

# Build
cargo build --release
# Biner: target/release/jlpt-check
```

Tidak perlu jaringan saat build (nol dependensi — `cargo build` offline).

## Pakai

```bash
./target/release/jlpt-check --level N4 berkas.txt
./target/release/jlpt-check --level N5 berkas.txt
cat teks.txt | ./target/release/jlpt-check --level N3 -
./target/release/jlpt-check --help
```

Default level: N4. Keluaran sama persis dengan `metrik.py` (kecuali
baris header).

## Uji golden

```bash
# Build dulu, lalu:
bash tests/run_golden.sh
# Harus mencetak IDENTICAL untuk semua 7 vektor (jalan dari fresh
# clone; vektor dibundel di tests/vectors/).
```

Vektor uji dibundel di repo (input di `tests/vectors/`, output Python
yang direkam di `tests/golden/`). Bila satu berkas vektor hilang,
`run_golden.sh` gagal keras (exit 1) — tidak pernah di-skip diam-diam.

| Golden file | Vektor | Temuan yang diharapkan |
|---|---|---|
| `tests/golden/uji-ai-n4.txt` | teks AI, level N4 | 4 |
| `tests/golden/uji-n4-n4.txt` | teks N4, level N4 | 0 |
| `tests/golden/kamishibai-n4.txt` | naskah kamishibai, N4 | 19 |
| `tests/golden/kamishibai-n5.txt` | naskah kamishibai, N5 | 53 |
| `tests/golden/kamishibai-n3.txt` | naskah kamishibai, N3 | 4 (〜てたまらない ×1 + 〜させん ×1 + 〜さねえ ×2) |
| `tests/golden/uji-n1-n2.txt` | teks N1 sintetis, N2 | 3 (〜なり asli ×2 + 〜べし ×1) |
| `tests/golden/uji-n1-n1.txt` | teks N1 sintetis, N1 | 0 (〜べし = N1, diizinkan di target N1) |

Golden file dibuat dari `metrik.py` v2.0.1 (Python) pada 29 November 2026;
diregenerasi di fix1 (29 November 2026) setelah 7 putusan level berubah.
Kalau `metrik.py` berubah (misalnya putusan bundle baru mengubah
penempatan pola), regenerate golden file dari Python dulu, baru jalankan
harness ini — jangan pernah mengubah golden file supaya cocok dengan Rust.

Isi hit kamishibai (naskah dialog N4, diverifikasi dari run vektor):
N5 = 53, N4 = 19, N3 = 4 (〜てたまらない ×1 + slang させん ×1 +
さねえ ×2; 〜に決まっている tidak lagi terhitung di N3 sejak v2.0.1
fix1 karena putusannya N3), N2 = 3, N1 = 3. Hit di N2 dan N1 semuanya
slang/lisan yang sengaja dipertahankan di dialog, bukan temuan level:
させん 1× + ねえ 2× (label "lisan/slang, di luar JLPT").

## Catatan batas level

Penempatan level semua pola mengikuti tabel per-sumber (Bunpro sebagai
penentu; per-sumber di `jlpt/data/level-per-source.csv`). Jangan
pindahkan sepihak; perubahan level harus lewat putusan bundle baru,
lalu golden file diregenerasi.
