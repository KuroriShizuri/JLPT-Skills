#!/usr/bin/env python3
"""
MCP server untuk JLPT-Skills (v2.0.1).

Server MCP stdio, Python stdlib saja — tanpa jaringan, tanpa AI, tanpa
API key, tanpa SDK eksternal. Protokol JSON-RPC 2.0 ditulis tangan
(newline-delimited JSON di stdin/stdout).

Alat yang disediakan:
  - analyze(text, level="N4")       -> SEMUA sekaligus dalam satu panggilan:
                                       temuan level + temuan naturalness
                                       (ID taksonomi + P1/P2/P3) + statistik.
                                       Pakai ini dulu; tool terpisah hanya
                                       bila butuh detail satu aspek.
  - check_text(text, level="N4")  -> diagnostik metrik.py (analyze())
  - vocab_level(word)             -> level kata di indeks gabungan
  - minna_lesson(word)            -> kata -> buku/bab Minna -> level JLPT
  - rewrite_guide(level)          -> aturan tulis ulang untuk level target

Pakai:
    python3 server.py
    (lalu kirim JSON-RPC per baris; lihat tests/smoke_test.py)

Lokasi data dicari relatif terhadap berkas ini: root paket adalah
induk dari folder mcp/ (berisi jlpt/, humanizer-jepang/, mcp/, ...).
Bisa di-override dengan env JLPT_SKILLS_ROOT.
"""

import csv
import importlib.util
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jlpt", "scripts"))
import metrik  # noqa: E402  (metrik.py skill jlpt)

ROOT = os.environ.get(
    "JLPT_SKILLS_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
JLPT_DIR = os.path.join(ROOT, "jlpt")
HUMANIZER_DIR = os.path.join(ROOT, "humanizer-jepang")


def _load_humanizer_metrik():
    path = os.path.join(HUMANIZER_DIR, "scripts", "metrik.py")
    spec = importlib.util.spec_from_file_location("metrik_humanizer", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


metrik_humanizer = _load_humanizer_metrik()

SERVER_NAME = "jlpt-skills-mcp"
SERVER_VERSION = "2.0.1"

# ---------------------------------------------------------------------------
# Data kosakata (dimuat sekali saat start)
# ---------------------------------------------------------------------------

_vocab = None  # {expression: [row, ...]}


def load_vocab():
    global _vocab
    if _vocab is not None:
        return _vocab
    _vocab = {}
    combined = os.path.join(JLPT_DIR, "data", "vocab-combined-index.csv")
    if os.path.exists(combined):
        # Indeks gabungan v2.0.0: 14.995 baris, level per sumber
        # (bluskyo/elzup/kaiwa) + kolom bab Minna/k1ng440/noken.
        with open(combined, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                expr = (row.get("expression") or "").strip()
                if expr:
                    _vocab.setdefault(expr, []).append(row)
        return _vocab
    # Fallback (pohon lama tanpa indeks gabungan): CSV ringkas N5/N4.
    for level, fname in (("N5", "vocab-n5-min.csv"), ("N4", "vocab-n4-min.csv")):
        path = os.path.join(JLPT_DIR, "data", fname)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                expr = (row.get("expression") or "").strip()
                if not expr:
                    continue
                # Level terendah menang: N5 dulu, baru N4.
                if expr not in _vocab:
                    row = dict(row)
                    row["_level_fallback"] = level
                    _vocab[expr] = [row]
    return _vocab


LEVEL_ORDER = {"N5": 5, "N4": 4, "N3": 3, "N2": 2, "N1": 1}


def majority_level(levels):
    """Level terbanyak dari daftar level per sumber.

    Seri -> level TERTINGGI (angka JLPT terkecil, mis. N2 atas N3):
    konservatif untuk pembelajar — kata dianggap belum dikuasai sampai
    sumber sepakat. Kembalikan (level, votes). Level multi-nilai
    ("N3;N4") dihitung sebagai satu suara per nilai.
    """
    votes = {}
    for lv in levels:
        for part in (lv or "").split(";"):
            part = part.strip()
            if part in LEVEL_ORDER:
                votes[part] = votes.get(part, 0) + 1
    if not votes:
        return None, {}
    top = max(votes.values())
    winners = [lv for lv, c in votes.items() if c == top]
    best = min(winners, key=lambda lv: LEVEL_ORDER[lv])
    return best, votes


def _pick_row(rows):
    """Pilih satu baris bila satu ekspresi punya beberapa bacaan:
    baris dengan sumber terbanyak; seri -> level mayoritas terendah
    (paling awal dipelajari); seri -> baris pertama."""
    def key(r):
        srcs = (r.get("sources") or "").split(";")
        n_src = len([s for s in srcs if s.strip()])
        lv, _ = majority_level([r.get("level_bluskyo", ""),
                                r.get("level_elzup", ""),
                                r.get("level_kaiwa", "")])
        return (n_src, LEVEL_ORDER.get(lv, 0))
    return max(rows, key=key)


def _lesson_numbers(row):
    """Gabung kolom bab Minna/k1ng440/noken jadi daftar nomor bab."""
    out = set()
    for col in ("minna_lesson", "k1ng440_lesson", "noken_lesson"):
        for part in (row.get(col) or "").split(";"):
            part = part.strip()
            if part.isdigit():
                out.add(int(part))
    return sorted(out)


# ---------------------------------------------------------------------------
# Alat
# ---------------------------------------------------------------------------

MINNA_MAP = {
    "N5": {"book": "Minna no Nihongo Shokyū I", "lessons": "bab 1–25"},
    "N4": {"book": "Minna no Nihongo Shokyū II", "lessons": "bab 26–50"},
}


def tool_check_text(args):
    text = args.get("text")
    level = args.get("level", "N4")
    if not isinstance(text, str) or not text:
        raise ValueError("argumen 'text' (string, tidak kosong) wajib diisi")
    if level not in ("N5", "N4", "N3", "N2", "N1"):
        raise ValueError("argumen 'level' harus N5/N4/N3/N2/N1")
    # JANGAN ratakan di sini: analyze() meratakan sendiri untuk temuan
    # (lihat metrik.py analyze: text_flat = _ratakan_teks(text)) tetapi
    # menghitung statistik + ritme dari teks mentah. Menimpa text dengan
    # teks rata (v2.0.3 lama) membuat total karakter, kalimat, paragraf,
    # dan ritme dihitung dari teks tanpa spasi/baris baru (B2).
    r = metrik.analyze(text, level)
    r["note"] = (
        "Semua angka adalah diagnostik tanpa ambang lolos/gagal; "
        "keputusan akhir ada di tangan pembaca (SKILL.md Langkah 5-6)."
    )
    return r


def tool_vocab_level(args):
    word = args.get("word")
    if not isinstance(word, str) or not word:
        raise ValueError("argumen 'word' (string, tidak kosong) wajib diisi")
    vocab = load_vocab()
    rows = vocab.get(word)
    if not rows:
        return {
            "word": word,
            "level": None,
            "note": (
                "Tidak ada di indeks gabungan yang dibundel (14.995 kata, "
                "Bluskyo + elzup + kaiwa.live + MinnaNoDS + noken + "
                "k1ng440). Bukan berarti pasti di atas level: daftar JLPT "
                "tidak mencakup semua kata umum (misalnya 剣). Periksa "
                "peta Minna (minna_lesson) dulu; kalau tetap tidak ketemu, "
                "laporkan sebagai poin konfirmasi."
            ),
        }
    row = _pick_row(rows)
    if "_level_fallback" in row:
        # Pohon lama (tanpa indeks gabungan): hanya level CSV ringkas.
        return {
            "word": word,
            "level": row["_level_fallback"],
            "reading": row.get("reading", ""),
            "meaning": row.get("meaning", ""),
            "source": "data/vocab-n5-min.csv + data/vocab-n4-min.csv (elzup/jlpt-word-list)",
        }
    levels = {
        "bluskyo": row.get("level_bluskyo", "") or None,
        "elzup": row.get("level_elzup", "") or None,
        "kaiwa": row.get("level_kaiwa", "") or None,
    }
    level, votes = majority_level(list(levels.values()))
    conflict = len(votes) > 1
    readings = sorted({(r.get("reading") or "").strip() for r in rows if r.get("reading")})
    out = {
        "word": word,
        "level": level,
        "levels_per_source": levels,
        "level_votes": votes,
        "level_conflict": conflict,
        "reading": row.get("reading", ""),
        "meaning": row.get("meaning_en", ""),
        "minna_lesson": row.get("minna_lesson", ""),
        "sources": row.get("sources", ""),
    }
    if len(readings) > 1:
        out["readings"] = readings
        out["note"] = (f"Kata ini punya {len(readings)} bacaan di indeks; "
                       "baris yang ditampilkan adalah yang sumbernya "
                       "terbanyak.")
    elif conflict:
        out["note"] = ("Sumber tidak sepakat soal level kata ini — level "
                       "di atas adalah suara terbanyak (seri -> level "
                       "tertinggi, konservatif); semua level per sumber "
                       "tercantum di levels_per_source.")
    return out


def tool_minna_lesson(args):
    word = args.get("word")
    if not isinstance(word, str) or not word:
        raise ValueError("argumen 'word' (string, tidak kosong) wajib diisi")
    info = tool_vocab_level({"word": word})
    level = info.get("level")
    lessons = []
    if "minna_lesson" in info or "levels_per_source" in info:
        rows = load_vocab().get(word, [])
        seen = set()
        for r in rows:
            for n in _lesson_numbers(r):
                if n not in seen:
                    seen.add(n)
                    lessons.append(n)
        lessons.sort()
    if lessons:
        books = sorted({("Minna no Nihongo Shokyū I" if n <= 25
                         else "Minna no Nihongo Shokyū II") for n in lessons})
        return {
            "word": word,
            "jlpt_level": level,
            "minna_lesson_numbers": lessons,
            "minna_book": books[0] if len(books) == 1 else None,
            "minna_books": books,
            "minna_lessons": "bab " + ", ".join(str(n) for n in lessons),
            "note": (
                "Nomor bab dari data yang dibundel (MinnaNoDS/k1ng440/"
                "noken). Kamishibai (Bab 1–38) = Shokyū I 1–25 + "
                "Shokyū II 26–38."
            ),
        }
    if level in MINNA_MAP:
        m = MINNA_MAP[level]
        return {
            "word": word,
            "jlpt_level": level,
            "minna_book": m["book"],
            "minna_lessons": m["lessons"],
            "note": (
                f"PERKIRAAN dari level {level} (tidak ada nomor bab kata "
                f"ini di indeks gabungan): {m['book']} {m['lessons']}. "
                "Periksa daftar kosakata di awal tiap bab buku Minna "
                "untuk nomor bab pastinya."
            ),
        }
    return {
        "word": word,
        "jlpt_level": None,
        "minna_book": None,
        "minna_lessons": None,
        "note": (
            "Kata tidak ada di indeks gabungan yang dibundel, jadi bab "
            "Minna-nya tidak bisa ditentukan dari data ini. Periksa "
            "daftar kosakata di awal tiap bab buku Minna (Shokyū I bab "
            "1–25 ≈ N5, Shokyū II bab 26–50 ≈ N4)."
        ),
        "minna_map": MINNA_MAP,
    }


REWRITE_GUIDE_FILES = {
    "N5": ("references/level-n5.md",),
    "N4": (None,),  # ringkasan bawaan + humanizer-jepang
    "N3": ("references/level-n3.md",),
    "N2": ("references/level-n2-n1.md",),
    "N1": ("references/level-n2-n1.md",),
}

N4_GUIDE = """Target N4 (default). Aturan ringkas:
- Hanya tata bahasa N5+N4 (daftar lengkap:
  humanizer-jepang/references/jlpt-n4-grammar.md).
- Pola N3+ yang wajib dihapus ada di
  humanizer-jepang/references/jlpt-n3plus-flags.md
  (misalnya 〜ものだ, 〜べきだ, 〜さえ, 〜こそ, 〜ようとする).
- Hanya kosakata dan kanji N5+N4 (sekitar 261 huruf kanji); kanji di
  atas level ditulis hiragana.
- Kosakata topik/cerita boleh di atas level; tata bahasa tidak.
- Perbaiki ritme: hapus 私は berlebih, variasi akhir kalimat
  (ね/よ/かな), pecah kalimat >60 karakter, maksimal satu penghubung
  formal per paragraf.
- Makna, angka, nama, dan tanggal tidak boleh berubah.
- Lihat SKILL.md Langkah 2-4 untuk daftar padanan lengkap."""


def tool_rewrite_guide(args):
    level = args.get("level", "N4")
    if level not in ("N5", "N4", "N3", "N2", "N1"):
        raise ValueError("argumen 'level' harus N5/N4/N3/N2/N1")
    if level == "N4":
        return {"level": level, "guide": N4_GUIDE}
    fname = REWRITE_GUIDE_FILES[level][0]
    path = os.path.join(JLPT_DIR, fname)
    try:
        with open(path, encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        raise ValueError(f"berkas panduan tidak ditemukan: {fname}")
    if len(content) > 6000:
        content = content[:6000] + "\n\n[…dipotong, baca berkas lengkapnya di " + fname + "]"
    return {"level": level, "guide": content, "source_file": fname}


def tool_analyze(args):
    """Satu panggilan untuk semua diagnostik: temuan level (jlpt,
    sadar level target) + temuan naturalness (humanizer-jepang:
    ID taksonomi geonwoo + prioritas P1/P2/P3 + rewrite_priority_score)
    + statistik. Tool terpisah (check_text dsb.) hanya bila butuh
    detail satu aspek."""
    text = args.get("text")
    level = args.get("level", "N4")
    if not isinstance(text, str) or not text:
        raise ValueError("argumen 'text' (string, tidak kosong) wajib diisi")
    if level not in ("N5", "N4", "N3", "N2", "N1"):
        raise ValueError("argumen 'level' harus N5/N4/N3/N2/N1")
    # JANGAN timpa text (B2): analyze() meratakan sendiri untuk temuan
    # tetapi menghitung statistik + ritme dari teks mentah; begitu pula
    # collect_naturalness(text, text_flat) memakai teks mentah untuk
    # detektor berbasis kalimat dan teks rata untuk detektor substring.
    # Menimpa text dengan teks rata (v2.0.3 lama) membuat semua metrik
    # non-temuan dihitung dari teks tanpa spasi/baris baru.
    r = metrik.analyze(text, level)
    text_flat = metrik_humanizer._ratakan_teks(text)
    nat, score, action, flags = metrik_humanizer.collect_naturalness(text, text_flat)
    nat_findings = []
    for n, weight, note in nat:
        # JA-CV (temuan metrik ritme) tidak bernomor — (?:-\d+)? opsional.
        m = re.match(r"\[(P[123]) (JA-[A-Z]+(?:-\d+)?)\]", note)
        nat_findings.append({
            "count": n,
            "weight": weight,
            "priority": m.group(1) if m else None,
            "taxonomy_id": m.group(2) if m else None,
            "note": note,
        })
    stats_keys = ("total_chars", "sentences", "mean_length", "sd_length",
                  "long_sentences", "long_pct", "short_sentences", "short_pct",
                  "kanji", "kana_kanji", "kanji_ratio", "watashi",
                  "watashi_per_1000", "connectors", "connectors_per_para",
                  "final_particles", "final_total")
    return {
        "level": level,
        "findings_level": r["findings"],
        "total_level_findings": r["total_findings"],
        "findings_naturalness": nat_findings,
        "total_naturalness_findings": sum(f["count"] for f in nat_findings),
        "rewrite_priority_score": score,
        "score_action": action,
        "metrics": metrik_humanizer.rhythm_metrics(text),
        "tell_word_flags": flags,
        "statistics": {k: r[k] for k in stats_keys},
        "note": (
            "Pakai analyze dulu untuk sekali jalan; tool terpisah hanya "
            "bila butuh detail satu aspek. Semua angka adalah diagnostik "
            "tanpa ambang lolos/gagal; keputusan akhir ada di tangan "
            "pembaca (SKILL.md Langkah 5-6). Temuan level memakai "
            "metrik.py jlpt (sadar level target); temuan naturalness "
            "memakai metrik.py humanizer-jepang (taksonomi 44 ID: "
            "geonwoo + tqkqt0 + gonta223 + yourbright). Metrik ritme "
            "hanya diagnostik; CV < 0,70 pada >= 10 kalimat masuk "
            "sebagai satu temuan [P1 JA-CV]."
        ),
    }


TOOLS = {
    "analyze": {
        "description": (
            "SEMUA diagnostik dalam satu panggilan: temuan level (pola di "
            "atas target + level per pola), temuan naturalness (kategori "
            "taksonomi 44 ID + prioritas P1/P2/P3 + rewrite_priority_score), "
            "metrik ritme (sent_len_cv, period_per_1k, comma_per_sent, "
            "hiragana_ratio) dan statistik (rasio kanji, panjang kalimat, "
            "私は, partikel akhir). Pakai ini dulu; tool terpisah hanya "
            "bila butuh detail satu aspek."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Teks Jepang yang diperiksa"},
                "level": {"type": "string", "enum": ["N5", "N4", "N3", "N2", "N1"], "default": "N4"},
            },
            "required": ["text"],
        },
        "fn": tool_analyze,
    },
    "check_text": {
        "description": (
            "Diagnostik teks Jepang terhadap level JLPT target: pola di atas "
            "level, rasio kanji, panjang kalimat, 私は, penghubung formal, "
            "partikel akhir. Semua angka diagnostik, bukan vonis."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Teks Jepang yang diperiksa"},
                "level": {"type": "string", "enum": ["N5", "N4", "N3", "N2", "N1"], "default": "N4"},
            },
            "required": ["text"],
        },
        "fn": tool_check_text,
    },
    "vocab_level": {
        "description": (
            "Periksa level JLPT sebuah kata Jepang di indeks gabungan yang "
            "dibundel (14.995 kata: Bluskyo + elzup + kaiwa.live + "
            "MinnaNoDS + noken + k1ng440). Mengembalikan level suara "
            "terbanyak beserta level per sumber (kalau sumber tidak "
            "sepakat, ketiganya tercantum). Null bila tidak ada di indeks."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "word": {"type": "string", "description": "Kata Jepang (kanji/kana)"},
            },
            "required": ["word"],
        },
        "fn": tool_vocab_level,
    },
    "minna_lesson": {
        "description": (
            "Petakan sebuah kata ke buku dan bab Minna no Nihongo lewat "
            "nomor bab di data yang dibundel (MinnaNoDS/k1ng440/noken); "
            "bila nomor bab tidak ada, beri perkiraan dari level JLPT-nya "
            "(Shokyū I bab 1–25 ≈ N5, Shokyū II bab 26–50 ≈ N4)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "word": {"type": "string", "description": "Kata Jepang (kanji/kana)"},
            },
            "required": ["word"],
        },
        "fn": tool_minna_lesson,
    },
    "rewrite_guide": {
        "description": (
            "Kembalikan aturan tulis ulang untuk level target (N5–N1): "
            "pola yang diizinkan/dilarang dan padanannya."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {"type": "string", "enum": ["N5", "N4", "N3", "N2", "N1"], "default": "N4"},
            },
            "required": [],
        },
        "fn": tool_rewrite_guide,
    },
}


# ---------------------------------------------------------------------------
# JSON-RPC 2.0 di atas stdio (newline-delimited JSON)
# ---------------------------------------------------------------------------

def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def error_response(req_id, code, message):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle(msg):
    if not isinstance(msg, dict):
        return error_response(None, -32600, "Invalid Request: harus objek JSON")
    method = msg.get("method")
    req_id = msg.get("id")
    is_notification = "id" not in msg

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "notifications/initialized":
        return None  # notifikasi: tanpa balasan
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        tools = [
            {"name": name, "description": t["description"], "inputSchema": t["inputSchema"]}
            for name, t in TOOLS.items()
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        args = params.get("arguments") or {}
        if name not in TOOLS:
            return error_response(req_id, -32602, f"Tool tidak dikenal: {name!r}")
        try:
            result = TOOLS[name]["fn"](args)
        except ValueError as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(e)}, ensure_ascii=False)}],
                    "isError": True,
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
            },
        }
    if is_notification:
        return None
    return error_response(req_id, -32601, f"Method tidak dikenal: {method!r}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            send(error_response(None, -32700, "Parse error"))
            continue
        try:
            resp = handle(msg)
        except Exception as e:  # noqa: BLE001 — jangan matikan server
            resp = error_response(msg.get("id") if isinstance(msg, dict) else None, -32603, f"Internal error: {e}")
        if resp is not None:
            send(resp)


if __name__ == "__main__":
    main()
