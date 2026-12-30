"""Algoritma inti aljabar matriks, ditulis manual tanpa numpy.linalg.

Matriks disimpan sebagai list berisi baris, contoh: [[1, 2], [3, 4]].
"""
from fractions import Fraction
from math import sqrt


# ---------- 1. Dasar matriks ----------
def ordo(A):
    """Ukuran matriks: (jumlah baris, jumlah kolom)."""
    return len(A), len(A[0])


def transpose(A):
    """Baris menjadi kolom: (A^T)_ji = A_ij."""
    m, n = ordo(A)
    return [[A[i][j] for i in range(m)] for j in range(n)]


def tambah(A, B):
    """(A + B)_ij = A_ij + B_ij, ordo harus sama."""
    if ordo(A) != ordo(B):
        raise ValueError("Ordo kedua matriks harus sama")
    m, n = ordo(A)
    return [[A[i][j] + B[i][j] for j in range(n)] for i in range(m)]


def kali_skalar(k, A):
    """(kA)_ij = k * A_ij."""
    return [[k * x for x in baris] for baris in A]


def kali_matriks(A, B):
    """(AB)_ij = jumlah dari A_ik * B_kj untuk semua k."""
    m, n = ordo(A)
    p, q = ordo(B)
    if n != p:
        raise ValueError(f"Kolom A ({n}) harus sama dengan baris B ({p})")
    C = [[0] * q for _ in range(m)]
    for i in range(m):
        for j in range(q):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C


# ---------- 2. Determinan ----------
def determinan(A):
    """Ekspansi kofaktor sepanjang baris pertama."""
    m, n = ordo(A)
    if m != n:
        raise ValueError("Determinan hanya untuk matriks persegi")
    if n == 1:
        return A[0][0]
    if n == 2:
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    total = 0
    for j in range(n):
        minor = [baris[:j] + baris[j + 1:] for baris in A[1:]]
        total += (-1) ** j * A[0][j] * determinan(minor)
    return total


# ---------- 3. Operasi Baris Elementer ----------
def ke_pecahan(A):
    """Ubah semua elemen menjadi pecahan supaya OBE bebas galat pembulatan."""
    return [[Fraction(str(x)) for x in baris] for baris in A]


def rref(A, kolom_pivot=None):
    """Eliminasi Gauss-Jordan sampai bentuk eselon baris tereduksi.

    kolom_pivot membatasi kolom yang boleh menjadi pivot. Untuk matriks
    augmented [A|b], isi dengan jumlah kolom A supaya b tidak ikut jadi pivot.
    Hasil: (matriks RREF, daftar kolom pivot, daftar langkah).
    """
    M = ke_pecahan(A)
    m, n = ordo(M)
    batas = n if kolom_pivot is None else kolom_pivot
    pivot, langkah = [], []
    r = 0  # baris tempat pivot berikutnya

    def catat(keterangan):
        langkah.append((keterangan, [baris[:] for baris in M]))

    for c in range(batas):
        if r == m:
            break
        # Cari baris dengan elemen tak nol di kolom c
        p = next((i for i in range(r, m) if M[i][c] != 0), None)
        if p is None:
            continue
        # OBE 1: tukar baris
        if p != r:
            M[r], M[p] = M[p], M[r]
            catat(f"Tukar B{r + 1} dan B{p + 1}")
        # OBE 2: kalikan baris dengan skalar supaya pivot = 1
        d = M[r][c]
        if d != 1:
            M[r] = [x / d for x in M[r]]
            catat(f"B{r + 1} = ({1 / d}) x B{r + 1}")
        # OBE 3: nolkan elemen lain di kolom pivot
        for i in range(m):
            f = M[i][c]
            if i != r and f != 0:
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
                catat(f"B{i + 1} = B{i + 1} - ({f}) x B{r + 1}")
        pivot.append(c)
        r += 1
    return M, pivot, langkah


def rank(A):
    """Rank = banyaknya pivot pada bentuk RREF."""
    return len(rref(A)[1])


# ---------- 4. Sistem Persamaan Linier ----------
def selesaikan_spl(A, b):
    """Selesaikan Ax = b dengan OBE pada matriks augmented [A|b].

    Hasil: dict berisi jenis solusi, x (None jika tidak tunggal), langkah OBE.
    """
    n = ordo(A)[1]
    augmented = [list(baris) + [bi] for baris, bi in zip(A, b)]
    M, pivot, langkah = rref(augmented, kolom_pivot=n)
    # Baris [0 0 ... 0 | c] dengan c != 0 berarti 0 = c, mustahil
    mustahil = any(all(x == 0 for x in baris[:n]) and baris[n] != 0 for baris in M)
    if mustahil:
        jenis, x = "tidak ada solusi", None
    elif len(pivot) < n:
        jenis, x = "tak hingga banyak solusi", None
    else:
        jenis, x = "solusi tunggal", [M[i][n] for i in range(n)]
    return {"jenis": jenis, "x": x, "augmented": augmented, "langkah": langkah}


# ---------- 5. Ruang vektor ----------
def dot(u, v):
    """u . v = u1*v1 + u2*v2 + ... + un*vn."""
    return sum(a * b for a, b in zip(u, v))


def norma(u):
    """Panjang vektor: akar dari u . u."""
    return sqrt(dot(u, u))


def cosine(u, v):
    """cos(theta) = (u . v) / (|u| |v|)."""
    penyebut = norma(u) * norma(v)
    return dot(u, v) / penyebut if penyebut else 0.0


def bebas_linier(vektor):
    """Kumpulan vektor bebas linier jika rank = banyaknya vektor."""
    return rank(vektor) == len(vektor)


# ---------- 6. Nilai dan vektor eigen ----------
def power_iteration(A, maks=1000, toleransi=1e-12):
    """Cari pasangan eigen dominan matriks simetris.

    Vektor dikalikan A berulang kali dan dinormalkan sampai arahnya tetap.
    Hasil: (lambda, v, jumlah iterasi).
    """
    n = len(A)
    v = [1 / sqrt(n)] * n
    for iterasi in range(1, maks + 1):
        w = [dot(baris, v) for baris in A]
        panjang = norma(w)
        if panjang == 0:
            return 0.0, v, iterasi
        baru = [x / panjang for x in w]
        selisih = max(abs(a - b) for a, b in zip(baru, v))
        v = baru
        if selisih < toleransi:
            break
    # Rayleigh quotient; |v| = 1 sehingga penyebutnya 1
    lam = dot(v, [dot(baris, v) for baris in A])
    return lam, v, iterasi


# ---------- 7. Transformasi linier ----------
def transformasi(T, x):
    """T(x) = T x, memetakan vektor x dengan matriks T."""
    return [baris[0] for baris in kali_matriks(T, [[xi] for xi in x])]
