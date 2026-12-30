"""Mesin rekomendasi film. Item yang belum dirating disimpan sebagai None."""
from matriks import cosine, kali_matriks, transformasi, transpose

MIN_IRISAN = 2  # irisan 1 film selalu menghasilkan cosine = 1, jadi tidak bermakna


def irisan(u, v):
    """Indeks film yang sama-sama sudah dirating oleh dua pengguna."""
    return [j for j in range(len(u)) if u[j] is not None and v[j] is not None]


def kemiripan(u, v):
    """Cosine similarity, hanya pada film yang sama-sama dirating."""
    idx = irisan(u, v)
    if len(idx) < MIN_IRISAN:
        return 0.0
    return cosine([u[j] for j in idx], [v[j] for j in idx])


def matriks_kemiripan(R):
    """Matriks simetris S, S_ij = kemiripan pengguna i dan j, diagonal = 1."""
    n = len(R)
    return [[1.0 if i == j else kemiripan(R[i], R[j]) for j in range(n)]
            for i in range(n)]


def rata(nilai):
    """Rata-rata dengan mengabaikan None. Hasil None jika kosong."""
    isi = [x for x in nilai if x is not None]
    return sum(isi) / len(isi) if isi else None


def profil_genre(R, G):
    """Rata-rata rating tiap pengguna untuk tiap genre.

    R0 = rating dengan None diganti 0, M = penanda (1 = sudah dirating).
    R0 x G = jumlah rating per genre, M x G = banyaknya film per genre.
    Angka 0 aman di sini karena pembaginya hanya menghitung film yang dirating.
    """
    R0 = [[0 if x is None else x for x in baris] for baris in R]
    M = [[0 if x is None else 1 for x in baris] for baris in R]
    jumlah, banyak = kali_matriks(R0, G), kali_matriks(M, G)
    return [[a / b if b else None for a, b in zip(p, q)]
            for p, q in zip(jumlah, banyak)]


def kriteria_film(R, G, u):
    """Vektor fitur [k1, k2, k3] untuk tiap film yang belum dirating pengguna u.

    k1 = rating pengguna lain, dibobot kemiripannya dengan u
    k2 = kecocokan genre film dengan profil genre u
    k3 = rata-rata rating film dari semua pengguna
    """
    S = matriks_kemiripan(R)
    profil = profil_genre(R, G)[u]
    semua = rata([x for baris in R for x in baris])
    rata_u = rata(R[u])
    cadangan = semua if rata_u is None else rata_u  # untuk data yang kosong
    hasil = {}
    for j, kolom in enumerate(transpose(R)):
        if R[u][j] is not None:
            continue
        k3 = rata(kolom)
        if k3 is None:
            continue  # belum ada satu pun rating, tidak bisa diprediksi
        tetangga = [(S[u][i], kolom[i]) for i in range(len(R))
                    if i != u and kolom[i] is not None and S[u][i] > 0]
        bobot = sum(s for s, _ in tetangga)
        k1 = sum(s * r for s, r in tetangga) / bobot if bobot else k3
        cocok = rata([profil[g] for g in range(len(profil)) if G[j][g] == 1])
        k2 = cadangan if cocok is None else cocok
        hasil[j] = [k1, k2, k3]
    return hasil


def rekomendasi(R, G, u, w, n=3):
    """Transformasi linier R^3 -> R^1: skor = w1*k1 + w2*k2 + w3*k3."""
    fitur = kriteria_film(R, G, u)
    skor = [(j, k, transformasi([w], k)[0]) for j, k in fitur.items()]
    return sorted(skor, key=lambda x: -x[2])[:n]
