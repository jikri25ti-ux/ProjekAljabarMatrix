"""Bandingkan hasil program dengan hasil acuan di data/kasus_uji.json.

Jalankan: python uji_kasus.py
Tambah kasus baru cukup dengan mengedit file JSON-nya.
"""
import json
import sys
from pathlib import Path

import matriks as mx

berkas = Path(__file__).parent / "data" / "kasus_uji.json"
gagal = 0
for kasus in json.loads(berkas.read_text(encoding="utf-8")):
    det = mx.determinan(kasus["A"])
    spl = mx.selesaikan_spl(kasus["A"], kasus["b"])
    x = None if spl["x"] is None else [str(v) for v in spl["x"]]
    sesuai = (det, spl["jenis"], x) == (kasus["det"], kasus["jenis"], kasus["x"])
    gagal += not sesuai
    print(f"[{'SESUAI' if sesuai else 'BEDA'}] {kasus['nama']}")
    print(f"    acuan  : det = {kasus['det']}, {kasus['jenis']}, x = {kasus['x']}")
    print(f"    program: det = {det}, {spl['jenis']}, x = {x}")

print(f"{gagal} kasus berbeda" if gagal else "Semua kasus sesuai")
sys.exit(1 if gagal else 0)
