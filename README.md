# Sistem Rekomendasi Film Berbasis Aljabar Matriks

Proyek 1 mata kuliah Aljabar Matriks, Politeknik Caltex Riau.

Aplikasi ini merekomendasikan 3 film teratas untuk seorang pengguna dari matriks rating 6 pengguna × 10 film.

**Anggota:** (Jikri Pratama Suhendra, Nim 2555301091) dan (Aurora Remita Putri, 2555301031)

## Cara menjalankan

Butuh Python 3.10 atau lebih baru.

```
git clone https://github.com/jikri25ti-ux/ProjekAljabarMatrix.git
cd ProjekAljabarMatrix
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi terbuka di http://localhost:8501. Untuk menjalankan pengujian: `python uji.py`

## Isi berkas

| Berkas | Isi |
|---|---|
| `matriks.py` | Algoritma matriks manual, tanpa `numpy.linalg` |
| `rekomendasi.py` | Mesin rekomendasi |
| `app.py` | Antarmuka Streamlit |
| `gaya.css`, `.streamlit/config.toml`, `static/` | Warna, tata letak, dan font tampilan |
| `uji.py` | Pengujian; NumPy hanya dipakai di sini sebagai pembanding |
| `data/rating.csv` | Rating sintetis skala 1-5, sel kosong = belum dirating |
| `data/genre.csv` | Genre film (1 = termasuk), disederhanakan untuk proyek ini |

## Cara kerja

1. Hitung kemiripan antar pengguna dengan cosine similarity, hanya pada film yang sama-sama dirating.
2. Untuk tiap film yang belum dirating, bentuk vektor kriteria `k`:
   - `k1`: rating pengguna lain, dibobot kemiripannya
   - `k2`: kecocokan genre dengan profil pengguna
   - `k3`: rata-rata rating film
3. Cari bobot `w` dari sistem `A·w = b` dengan OBE.
4. Hitung `skor = w1·k1 + w2·k2 + w3·k3`, lalu ambil 3 skor tertinggi.

## Penerapan tujuh materi

| Materi | Penerapan | Peran |
|---|---|---|
| Dasar matriks | Matriks rating, perkalian R₀·G untuk profil genre | Utama |
| | Transpose, penjumlahan, perkalian skalar di tab Dasar matriks | Eksplorasi |
| Determinan | Submatriks rating dan matriks A pada SPL | Eksplorasi |
| OBE | Gauss-Jordan pada [A\|b], ditampilkan per langkah | Utama |
| SPL | Mencari bobot kriteria | Utama |
| Ruang vektor | Cosine similarity | Utama |
| | Uji kebebasan linier | Eksplorasi |
| Nilai & vektor eigen | Power iteration pada matriks kemiripan | Eksplorasi |
| Transformasi linier | T: R³ → R¹ dari vektor kriteria ke skor | Utama |

## Kasus uji

| Kasus | Input | Hasil |
|---|---|---|
| Normal | A = [[4,3,5],[5,4,3],[3,5,4]], b = [3.9, 4.3, 3.8] | det = 36, w = [0.5, 0.3, 0.2] |
| Singular, konsisten | A = [[1,2],[2,4]], b = [3, 6] | det = 0, tak hingga banyak solusi |
| Singular, tidak konsisten | A = [[1,2],[2,4]], b = [3, 7] | det = 0, tidak ada solusi |
| Cosine | u = [3,4], v = [4,3] | 24/25 = 0.96 |
| Eigen | [[2,1],[1,2]] | λ dominan = 3 |

## Keterbatasan

- Data kecil dan sintetis, jadi akurasi rekomendasi belum diukur.
- Semua rating bernilai positif, sehingga cosine similarity cenderung tinggi walaupun selera berbeda. Pengembangan: kurangi rating dengan rata-rata tiap pengguna dulu.
- Jika SPL tidak punya solusi tunggal atau menghasilkan bobot negatif, aplikasi memakai bobot bawaan [0.5, 0.3, 0.2].
- Power iteration hanya mencari satu pasangan eigen dominan.
