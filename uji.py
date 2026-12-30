"""Pengujian. Jalankan: python uji.py

numpy.linalg hanya dipakai di sini sebagai pembanding hasil fungsi manual.
"""
import csv
import random

import numpy as np

import matriks as mx
import rekomendasi as rk

A = [[4, 3, 5], [5, 4, 3], [3, 5, 4]]
B = [3.9, 4.3, 3.8]


def baca():
    with open("data/rating.csv", encoding="utf-8") as f:
        R = [[float(x) if x else None for x in b[1:]] for b in list(csv.reader(f))[1:]]
    with open("data/genre.csv", encoding="utf-8") as f:
        G = [[int(x) for x in b[1:]] for b in list(csv.reader(f))[1:]]
    return R, G


def uji_perkalian():
    assert mx.kali_matriks([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]


def uji_determinan_normal():
    # 4(16-15) - 3(20-9) + 5(25-12) = 4 - 33 + 65 = 36
    assert mx.determinan(A) == 36


def uji_determinan_singular():
    assert mx.determinan([[1, 2], [2, 4]]) == 0


def uji_spl_tunggal():
    h = mx.selesaikan_spl(A, B)
    assert h["jenis"] == "solusi tunggal"
    assert [float(x) for x in h["x"]] == [0.5, 0.3, 0.2]


def uji_spl_tak_hingga():
    assert mx.selesaikan_spl([[1, 2], [2, 4]], [3, 6])["jenis"] == "tak hingga banyak solusi"


def uji_spl_tanpa_solusi():
    assert mx.selesaikan_spl([[1, 2], [2, 4]], [3, 7])["jenis"] == "tidak ada solusi"


def uji_spl_tukar_baris():
    h = mx.selesaikan_spl([[0, 1], [1, 0]], [2, 3])
    assert h["x"] == [3, 2] and h["langkah"][0][0].startswith("Tukar")


def uji_cosine():
    # (3*4 + 4*3) / (5 * 5) = 24/25
    assert abs(mx.cosine([3, 4], [4, 3]) - 0.96) < 1e-12


def uji_bebas_linier():
    assert mx.bebas_linier([[1, 0], [1, 1]]) and not mx.bebas_linier([[1, 2], [2, 4]])


def uji_eigen():
    # [[2,1],[1,2]] punya eigen 3 dan 1
    lam, v, _ = mx.power_iteration([[2, 1], [1, 2]])
    assert abs(lam - 3) < 1e-9
    S = rk.matriks_kemiripan(baca()[0])
    lam, v, _ = mx.power_iteration(S)
    assert max(abs(mx.dot(b, v) - lam * x) for b, x in zip(S, v)) < 1e-9
    assert abs(lam - np.linalg.eigvalsh(S)[-1]) < 1e-9


def uji_acak_lawan_numpy():
    random.seed(1)
    for _ in range(200):
        M = [[random.randint(-5, 5) for _ in range(3)] for _ in range(3)]
        b = [random.randint(-5, 5) for _ in range(3)]
        assert abs(mx.determinan(M) - np.linalg.det(M)) < 1e-6
        assert mx.rank(M) == np.linalg.matrix_rank(M)
        h = mx.selesaikan_spl(M, b)
        if h["x"]:
            assert np.allclose([float(x) for x in h["x"]], np.linalg.solve(M, b))


def uji_rekomendasi():
    R, G = baca()
    for u in range(len(R)):
        hasil = rk.rekomendasi(R, G, u, [0.5, 0.3, 0.2])
        assert len(hasil) == 3
        for j, k, skor in hasil:
            assert R[u][j] is None and 1 <= skor <= 5


def uji_pengguna_baru():
    R, G = baca()
    R.append([None] * len(R[0]))
    assert len(rk.rekomendasi(R, G, len(R) - 1, [0.5, 0.3, 0.2])) == 3


if __name__ == "__main__":
    daftar = [(n, f) for n, f in list(globals().items()) if n.startswith("uji_")]
    for nama, fungsi in daftar:
        fungsi()
        print("LOLOS", nama)
    print(f"{len(daftar)} pengujian lolos")
