# MCP Server — JLPT-Skills

Server MCP stdio untuk paket JLPT-Skills (v2.0.1). Python stdlib saja —
tanpa jaringan, tanpa AI, tanpa API key, tanpa SDK MCP. Protokol
JSON-RPC 2.0 ditulis tangan (newline-delimited JSON di stdin/stdout).

## Alat

| Alat | Argumen | Fungsi |
|---|---|---|
| `analyze` | `text`, `level` (default N4) | **Pakai ini dulu.** SEMUA diagnostik dalam satu panggilan: temuan level (pola di atas target + level per pola) + temuan naturalness (ID taksonomi geonwoo + prioritas P1/P2/P3 + `rewrite_priority_score`) + statistik (rasio kanji, panjang kalimat, 私は, partikel akhir) |
| `check_text` | `text`, `level` (default N4) | Diagnostik `metrik.py` (`analyze()`): pola di atas level, rasio kanji, panjang kalimat, 私は, penghubung formal, partikel akhir |
| `vocab_level` | `word` | Level kata di indeks gabungan (14.995 kata); suara terbanyak + level per sumber; `null` bila tidak ada di indeks |
| `minna_lesson` | `word` | Kata → nomor bab Minna dari data yang dibundel (MinnaNoDS/k1ng440/noken); perkiraan dari level bila nomor bab tidak ada |
| `rewrite_guide` | `level` (default N4) | Aturan tulis ulang untuk level target |

Tool terpisah (`check_text`, `vocab_level`, `minna_lesson`,
`rewrite_guide`) hanya dipakai bila butuh detail satu aspek; untuk
sekali jalan, `analyze` sudah mencakup level + naturalness + statistik.

## Pakai

```bash
# Jalankan server (berhenti dengan Ctrl-C / EOF di stdin)
python3 mcp/server.py

# Uji cepat (smoke test — menjalankan server, memanggil semua alat)
python3 mcp/tests/smoke_test.py
```

Server mencari data relatif terhadap lokasinya: root paket adalah induk
folder `mcp/` (berisi `jlpt/`, `humanizer-jepang/`, `mcp/`, ...). Bisa
di-override dengan env `JLPT_SKILLS_ROOT`.

## Contoh sesi (JSON-RPC per baris)

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"analyze","arguments":{"text":"これは曖昧な問題です。","level":"N4"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"check_text","arguments":{"text":"これは曖昧な問題です。","level":"N4"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"vocab_level","arguments":{"word":"尊敬"}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"minna_lesson","arguments":{"word":"会う"}}}
{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"rewrite_guide","arguments":{"level":"N5"}}}
```

## Catatan

- `analyze` menggabungkan `jlpt/scripts/metrik.py` (temuan level,
  sadar target) dan `humanizer-jepang/scripts/metrik.py`
  (`collect_naturalness`: ID taksonomi + P1/P2/P3 +
  `rewrite_priority_score`). Angkanya identik dengan kedua CLI.
- `vocab_level` memeriksa indeks gabungan (`vocab-combined-index.csv`,
  14.995 kata). Level yang dikembalikan adalah suara terbanyak dari
  Bluskyo/elzup/kaiwa.live (seri -> level tertinggi, konservatif);
  kalau sumber tidak sepakat, semua level per sumber tercantum di
  `levels_per_source`. Kata yang tidak ketemu **bukan** berarti pasti
  di atas level (daftar JLPT tidak mencakup semua kata umum, misalnya
  剣) — alat mengembalikan `null` beserta catatan itu.
- `minna_lesson` memakai nomor bab dari data yang dibundel
  (`jlpt/data/minna/minna-no-ds.yaml` + kolom bab k1ng440/noken di
  indeks gabungan). Bila nomor bab tidak ada di data (mis. 会う —
  tidak ada di YAML MinnaNoDS), alat memberi perkiraan dari level
  JLPT kata itu dan menandainya sebagai perkiraan.
- **Bab → pola bunpou** (baru di v2.0.3, tanpa alat baru): daftar pola
  tiap bab Shokyū II ada di `jlpt/data/minna/minna-grammar-syllabus.csv`
  (93 pola, Bab 18 + 26–50). Alur scan offline: `minna_lesson` (kata → nomor
  bab) lalu cari pola bab itu di tabel silabus — lihat
  `jlpt/references/minna-lesson-map.md` (§ Silabus bunpou per bab).
- `check_text` memakai fungsi `analyze()` yang sama dengan
  `jlpt/scripts/metrik.py`, jadi angkanya identik dengan CLI.
