# tests/vectors/ — Berkas Input Uji Golden (dibundel, v2.0.2)

Empat berkas input untuk `run_golden.sh`. Dibundel di repo sejak v2.0.2
supaya uji golden jalan dari fresh clone; berkas yang hilang gagal keras
(exit 1), tidak pernah di-skip diam-diam.

| Berkas | Ukuran | Sumber |
|---|---|---|
| `uji-ai.txt` | 331 B | Berkas input uji golden, dibuat saat pengembangan v2.0.0 (teks uji deteksi level). |
| `uji-n4.txt` | 376 B | Berkas input uji golden, dibuat saat pengembangan v2.0.0 (teks uji level N4). |
| `uji-n1.txt` | 217 B | Berkas input uji golden, dibuat saat pengembangan v2.0.0 (teks uji level N1/N2). |
| `kamishibai-kanji.txt` | 38.621 B | Ekstraksi teks (kanji + furigana) dari PDF "Naskah Kamishibai — Terjemahan Bahasa Jepang (Minna no Nihongo Bab 1–38)", 17 halaman, naskah kelas fiksi. Lisensi tidak tercantum di sumber. |

Output golden yang direkam dari berkas-berkas ini ada di `tests/golden/`
(`uji-ai-n4.txt`, `uji-n4-n4.txt`, `kamishibai-n5.txt`,
`kamishibai-n4.txt`, `kamishibai-n3.txt`, `uji-n1-n2.txt`,
`uji-n1-n1.txt` — 7 vektor).
