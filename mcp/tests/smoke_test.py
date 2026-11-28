#!/usr/bin/env python3
"""Smoke test untuk mcp/server.py.

Menjalankan server sebagai subprocess, mengirim handshake + tools/list +
satu panggilan untuk tiap alat, lalu memeriksa isi balasannya.
Keluar 0 bila semua pemeriksaan lolos, 1 bila ada yang gagal.

Pakai: python3 mcp/tests/smoke_test.py
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "..", "server.py")

failures = []


def check(name, cond, detail=""):
    status = "OK  " if cond else "GAGAL"
    print(f"[{status}] {name} {detail}")
    if not cond:
        failures.append(name)


def main():
    proc = subprocess.Popen(
        [sys.executable, SERVER],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )

    def send(obj):
        proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
        proc.stdin.flush()

    def recv():
        line = proc.stdout.readline()
        return json.loads(line) if line else None

    # 1. initialize
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                     "clientInfo": {"name": "smoke", "version": "0"}}})
    r = recv()
    check("initialize", r and r.get("result", {}).get("serverInfo", {}).get("name") == "jlpt-skills-mcp",
          str((r or {}).get("result", {}).get("serverInfo")))

    # 2. notifikasi (tanpa balasan) + tools/list (v2.0.1: 5 alat)
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    r = recv()
    names = sorted(t["name"] for t in (r or {}).get("result", {}).get("tools", []))
    check("tools/list", names == ["analyze", "check_text", "minna_lesson", "rewrite_guide", "vocab_level"],
          str(names))

    # 3. analyze — satu panggilan: level 4 + naturalness 3 + statistik.
    # Teks: 曖昧/実施/不可欠/検討 (level N3) + さらにx2 (JA-AI-11) +
    # ことができる (JA-TL-05) + 検討を行う (JA-TL-04).
    send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
          "params": {"name": "analyze",
                     "arguments": {"text": "さらに、これは曖昧な問題です。実施することが不可欠です。さらに、検討を行うことができます。",
                                   "level": "N4"}}})
    r = recv()
    try:
        payload = json.loads(r["result"]["content"][0]["text"])
    except Exception:
        payload = {}
    check("analyze total_level_findings=4", payload.get("total_level_findings") == 4,
          f"total={payload.get('total_level_findings')}")
    check("analyze total_naturalness_findings=3", payload.get("total_naturalness_findings") == 3,
          f"total={payload.get('total_naturalness_findings')}")
    tids = sorted(f.get("taxonomy_id") for f in payload.get("findings_naturalness", []))
    check("analyze taxonomy IDs", tids == ["JA-AI-11", "JA-TL-04", "JA-TL-05"], str(tids))
    check("analyze score=88/full_pass", payload.get("rewrite_priority_score") == 88
          and payload.get("score_action") == "full_pass",
          f"score={payload.get('rewrite_priority_score')}")
    stats = payload.get("statistics", {})
    check("analyze statistics lengkap",
          all(k in stats for k in ("kanji_ratio", "mean_length", "watashi_per_1000", "final_particles")),
          str(sorted(stats.keys())))

    # 4. check_text — kalimat dengan 3 temuan N3+ (曖昧, 実施, 不可欠)
    send({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
          "params": {"name": "check_text",
                     "arguments": {"text": "これは曖昧な問題です。実施することが不可欠です。",
                                   "level": "N4"}}})
    r = recv()
    try:
        payload = json.loads(r["result"]["content"][0]["text"])
    except Exception:
        payload = {}
    check("check_text total_findings=3", payload.get("total_findings") == 3,
          f"total={payload.get('total_findings')}")
    check("check_text level=N4", payload.get("level") == "N4")

    # 5. vocab_level — 会う ada di N5; 尊敬 = N3 (suara terbanyak
    # Bluskyo N3 + kaiwa N3 atas elzup N2); 剣 tidak ada di indeks mana pun.
    send({"jsonrpc": "2.0", "id": 5, "method": "tools/call",
          "params": {"name": "vocab_level", "arguments": {"word": "会う"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("vocab_level 会う=N5", payload.get("level") == "N5", str(payload.get("level")))

    send({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
          "params": {"name": "vocab_level", "arguments": {"word": "尊敬"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("vocab_level 尊敬=N3", payload.get("level") == "N3", str(payload.get("level")))
    check("vocab_level 尊敬 per-sumber",
          payload.get("levels_per_source") == {"bluskyo": "N3", "elzup": "N3", "kaiwa": "N3"},
          str(payload.get("levels_per_source")))

    send({"jsonrpc": "2.0", "id": 7, "method": "tools/call",
          "params": {"name": "vocab_level", "arguments": {"word": "剣"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("vocab_level 剣=null", payload.get("level") is None, str(payload.get("level")))

    # 6. minna_lesson — 会う (N5, tanpa nomor bab di data) -> perkiraan
    # Shokyū I bab 1-25; 学生 -> bab 1 dari data (MinnaNoDS/k1ng440/noken).
    send({"jsonrpc": "2.0", "id": 8, "method": "tools/call",
          "params": {"name": "minna_lesson", "arguments": {"word": "会う"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("minna_lesson 会う=Shokyū I 1–25 (perkiraan)",
          payload.get("minna_book") == "Minna no Nihongo Shokyū I"
          and payload.get("minna_lessons") == "bab 1–25",
          str(payload.get("minna_lessons")))

    send({"jsonrpc": "2.0", "id": 9, "method": "tools/call",
          "params": {"name": "minna_lesson", "arguments": {"word": "学生"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("minna_lesson 学生=bab 1 (data)",
          payload.get("minna_lesson_numbers") == [1]
          and payload.get("minna_book") == "Minna no Nihongo Shokyū I",
          str(payload.get("minna_lesson_numbers")))

    # 7. rewrite_guide — N5 memuat aturan N5
    send({"jsonrpc": "2.0", "id": 10, "method": "tools/call",
          "params": {"name": "rewrite_guide", "arguments": {"level": "N5"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("rewrite_guide N5", payload.get("level") == "N5" and "N5" in payload.get("guide", ""),
          f"len={len(payload.get('guide', ''))}")

    # 8. tool tidak dikenal -> error -32602
    send({"jsonrpc": "2.0", "id": 11, "method": "tools/call",
          "params": {"name": "tidak_ada", "arguments": {}}})
    r = recv()
    check("unknown tool -> -32602", (r or {}).get("error", {}).get("code") == -32602,
          str((r or {}).get("error")))

    # 9. agent-proof: argumen salah -> isError dengan pesan jelas
    # (bukan traceback / crash server).
    send({"jsonrpc": "2.0", "id": 12, "method": "tools/call",
          "params": {"name": "analyze", "arguments": {"level": "N4"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("analyze tanpa text -> isError + pesan jelas",
          r.get("result", {}).get("isError") is True and "text" in payload.get("error", ""),
          str(payload))

    send({"jsonrpc": "2.0", "id": 13, "method": "tools/call",
          "params": {"name": "analyze", "arguments": {"text": "これはテストです。", "level": "N9"}}})
    r = recv()
    payload = json.loads(r["result"]["content"][0]["text"])
    check("analyze level tidak valid -> isError + pesan jelas",
          r.get("result", {}).get("isError") is True and "N5/N4/N3/N2/N1" in payload.get("error", ""),
          str(payload))

    proc.stdin.close()
    proc.wait(timeout=10)

    print()
    if failures:
        print(f"SMOKE TEST GAGAL: {len(failures)} pemeriksaan: {failures}")
        sys.exit(1)
    print("SMOKE TEST LOLOS (semua pemeriksaan).")
    sys.exit(0)


if __name__ == "__main__":
    main()
