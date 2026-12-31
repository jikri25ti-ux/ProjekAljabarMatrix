"""Antarmuka Streamlit. Jalankan: streamlit run app.py"""
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

import matriks as mx
import rekomendasi as rk

DATA = Path(__file__).parent / "data"
KRITERIA = ["Kemiripan pengguna", "Kecocokan genre", "Rata-rata film"]
BOBOT_AWAL = [0.5, 0.3, 0.2]

st.set_page_config(page_title="Rekomendasi Film", layout="wide")
st.html(Path(__file__).parent / "gaya.css")


def tabel(A, baris=None, kolom=None):
    """Tampilkan matriks; None ditulis '–' dan pecahan tetap pecahan."""
    def isi(x):
        if x is None:
            return "–"
        return f"{x:.4g}" if isinstance(x, float) else str(x)
    st.table(pd.DataFrame([[isi(x) for x in b] for b in A], index=baris, columns=kolom))


def tampil_langkah(langkah, kolom):
    for i, (keterangan, M) in enumerate(langkah, 1):
        st.markdown(f"**Langkah {i}:** {keterangan}")
        tabel(M, [f"B{k + 1}" for k in range(len(M))], kolom)


def karcis(judul, keterangan, skor):
    """Satu rekomendasi dalam bentuk karcis bioskop."""
    return (f'<div class="karcis"><div class="karcis-isi"><div class="karcis-judul">{escape(judul)}</div>'
            f'<div class="karcis-ket">{escape(keterangan)}</div></div>'
            f'<div class="karcis-skor"><b>{skor:.2f}</b><span>dari 5</span></div></div>')


def tabel_kemiripan(S, nama):
    """Matriks kemiripan; makin merah selnya, makin mirip seleranya."""
    def warna(x):
        t = max(0.0, min(1.0, (x - 0.5) / 0.5)) * 0.45  # 0.5 ke bawah tetap putih
        return f"background-color: rgba(122, 20, 32, {t:.2f})"
    st.table(pd.DataFrame(S, index=nama, columns=nama).style.map(warna).format("{:.4f}"))


def terisi(df):
    """Isi editor sebagai list angka, atau None jika ada sel kosong."""
    return None if df.isna().any().any() else df.values.tolist()


# ---------- Judul dan tab ----------
st.html("""<div class="papan"><h1>Mau nonton apa?</h1>
<p>Pilih pengguna, lalu lihat tiga film yang paling cocok dengan seleranya. Semua skor dihitung
dengan aljabar matriks dan langkahnya bisa diperiksa di tiap tab.</p></div>""")

tab_rek, tab_data, tab_bobot, tab_mirip, tab_dasar, tab_det, tab_eigen = st.tabs(
    ["Rekomendasi", "Data rating", "Bobot", "Kemiripan", "Dasar matriks", "Determinan", "Eigen"])

# ---------- Data rating ----------
genre = pd.read_csv(DATA / "genre.csv", index_col=0)
sumber = pd.read_csv(DATA / "rating.csv", index_col=0)

with tab_data:
    st.subheader("Matriks rating R")
    st.write("Baris = pengguna, kolom = film, skala 1-5. Sel kosong berarti **belum dirating**, "
             "bukan 0. Klik sel untuk mengubah nilainya. Data bawaan adalah data sintetis.")
    tempat_tabel = st.container()
    berkas = st.file_uploader("Ganti data rating (CSV)", type="csv",
                              help="Kolom film harus sama dengan data/rating.csv")
    if berkas:
        try:
            baru = pd.read_csv(berkas, index_col=0)
            angka = baru.apply(pd.to_numeric)
            if set(angka.columns) != set(genre.index):
                st.error("Nama film di CSV tidak sama dengan data/genre.csv. Data bawaan dipakai.")
            elif angka.empty or not angka.index.is_unique or angka.index.hasnans:
                st.error("Nama pengguna harus terisi dan tidak boleh kembar. Data bawaan dipakai.")
            elif ((angka < 1) | (angka > 5)).any().any():
                st.error("Rating harus 1 sampai 5. Data bawaan dipakai.")
            else:
                sumber = angka
        except Exception:
            st.error("CSV tidak bisa dibaca. Data bawaan dipakai.")

    sumber = sumber[genre.index].astype(float)
    df = tempat_tabel.data_editor(sumber, width="stretch", column_config={
        f: st.column_config.NumberColumn(min_value=1, max_value=5) for f in sumber.columns})

R = [[None if pd.isna(x) else x for x in b] for b in df.values.tolist()]
G = genre.values.tolist()
pengguna, film = [str(x) for x in df.index], list(df.columns)
if all(x is None for b in R for x in b):
    st.warning("Belum ada rating. Isi minimal satu rating di tab Data rating.")
    st.stop()

# ---------- Bobot dari SPL (fitur utama) ----------
with tab_bobot:
    st.subheader("Mencari bobot dengan SPL")
    st.caption("Fitur utama. Bobot dari tab ini dipakai untuk menghitung skor rekomendasi.")
    st.write("Tiap baris adalah contoh film dengan tiga nilai kriteria dan skor akhir yang "
             "diinginkan. Bobot w dicari dari sistem **A·w = b**.")
    awal = pd.DataFrame([[4, 3, 5, 3.9], [5, 4, 3, 4.3], [3, 5, 4, 3.8]],
                        index=["Contoh 1", "Contoh 2", "Contoh 3"],
                        columns=KRITERIA + ["Skor target (b)"], dtype=float)
    isi = terisi(st.data_editor(awal, width="stretch", key="spl"))
    w, pesan = BOBOT_AWAL, None
    if isi is None:
        pesan = "Masih ada sel kosong."
    else:
        A, b = [x[:3] for x in isi], [x[3] for x in isi]
        spl = mx.selesaikan_spl(A, b)
        st.write(f"det(A) = **{mx.determinan(mx.ke_pecahan(A))}**, jenis solusi: **{spl['jenis']}**")
        if spl["x"] is None:
            pesan = "Sistem tidak punya solusi tunggal."
        else:
            x = [float(v) for v in spl["x"]]
            tabel([spl["x"], x], ["w (pecahan)", "w (desimal)"], KRITERIA)
            if min(x) < 0 or sum(x) == 0:
                pesan = "Ada bobot negatif atau semua bobot nol, jadi tidak masuk akal sebagai bobot."
            else:
                w = [v / sum(x) for v in x]
                st.write("Artinya, pengaruh tiap kriteria pada skor: "
                         + ", ".join(f"{k} **{v:.0%}**" for k, v in zip(KRITERIA, w)) + ".")
                if abs(sum(x) - 1) > 1e-9:
                    st.warning(f"Jumlah bobot = {sum(x):.4g}, jadi dinormalkan (dibagi jumlahnya) "
                               "supaya skor tetap di skala 1-5.")
        with st.expander("Langkah OBE pada matriks augmented [A|b]", expanded=False):
            kol = ["w1", "w2", "w3", "b"]
            st.markdown("**Matriks awal**")
            tabel(mx.ke_pecahan(spl["augmented"]), ["B1", "B2", "B3"], kol)
            tampil_langkah(spl["langkah"], kol)
    if pesan:
        st.warning(f"{pesan} Aplikasi memakai bobot bawaan {BOBOT_AWAL}.")

# ---------- Rekomendasi (fitur utama) ----------
with tab_rek:
    nama = st.selectbox("Rekomendasi untuk", pengguna, width=260)
    u = pengguna.index(nama)
    hasil = rk.rekomendasi(R, G, u, w)
    if not hasil:
        st.info("Tidak ada film yang bisa direkomendasikan untuk pengguna ini.")
    else:
        if len(hasil) < 3:
            st.info(f"Hanya {len(hasil)} film yang belum dirating dan bisa diprediksi.")
        st.html('<div class="karcis-baris">' + "".join(
            karcis(film[j], ", ".join(g for g, ada in zip(genre.columns, G[j]) if ada), skor)
            for j, _, skor in hasil) + "</div>")

        st.subheader("Dari mana skornya?")
        st.write("Transformasi linier T: R³ → R¹ memetakan vektor kriteria film menjadi satu skor.")
        st.latex(r"skor = \begin{bmatrix} w_1 & w_2 & w_3 \end{bmatrix}"
                 r"\begin{bmatrix} k_1 \\ k_2 \\ k_3 \end{bmatrix}")
        st.write("**Sebelum:** vektor kriteria di R³. **Sesudah:** skor di R¹.")
        tabel([k + [s] for _, k, s in hasil], [film[j] for j, _, _ in hasil], KRITERIA + ["Skor"])
        for j, k, s in hasil:
            st.write(f"{film[j]}: " + " + ".join(f"{a:.3g} × {b:.3f}" for a, b in zip(w, k))
                     + f" = **{s:.3f}**")

    st.subheader(f"Selera {nama} per genre")
    st.write("Rata-rata rating per genre, dari (R₀·G) dibagi (M·G). Tanda '–' berarti belum ada data.")
    tabel([rk.profil_genre(R, G)[u]], [nama], list(genre.columns))

# ---------- Kemiripan (fitur utama) ----------
S = rk.matriks_kemiripan(R)
with tab_mirip:
    st.subheader("Seberapa mirip selera dua pengguna?")
    st.caption("Fitur utama. Kemiripan ini menjadi bobot pada kriteria pertama.")
    st.latex(r"\cos\theta = \frac{u \cdot v}{\|u\|\,\|v\|}")
    st.write("Hanya film yang dirating kedua pengguna yang dihitung, minimal "
             f"{rk.MIN_IRISAN} film. Jika kurang, kemiripan diisi 0.")
    tabel_kemiripan(S, pengguna)
    st.caption("Makin merah selnya, makin mirip selera kedua pengguna.")
    if len(pengguna) >= 2:
        k1, k2 = st.columns(2)
        a = pengguna.index(k1.selectbox("Pengguna u", pengguna, index=0))
        c = pengguna.index(k2.selectbox("Pengguna v", pengguna, index=1))
        idx = rk.irisan(R[a], R[c])
        if not idx:
            st.warning("Tidak ada film yang sama-sama dirating.")
        else:
            uu, vv = [R[a][j] for j in idx], [R[c][j] for j in idx]
            tabel([uu, vv], ["u", "v"], [film[j] for j in idx])
            st.write(f"u · v = {mx.dot(uu, vv):.4g}, |u| = {mx.norma(uu):.4f}, "
                     f"|v| = {mx.norma(vv):.4f}, cos θ = **{mx.cosine(uu, vv):.4f}**")
            st.subheader("Kebebasan linier")
            st.caption("Modul eksplorasi.")
            st.write(f"rank = {mx.rank([uu, vv])}, jadi u dan v "
                     + ("**bebas linier**: tidak ada yang merupakan kelipatan vektor lainnya."
                        if mx.bebas_linier([uu, vv]) else
                        "**bergantung linier**: salah satunya kelipatan vektor lainnya."))

# ---------- Dasar matriks ----------
with tab_dasar:
    st.subheader("Ordo, transpose, dan operasi matriks")
    st.caption("Modul eksplorasi, kecuali perkalian matriks yang juga dipakai untuk profil genre.")
    m, n = mx.ordo(R)
    st.write(f"Ordo R = **{m} × {n}**, elemen R₁₁ = **{'–' if R[0][0] is None else R[0][0]}**")
    st.markdown("**Transpose Rᵀ** (baris = film)")
    tabel(mx.transpose(R), film, pengguna)
    st.markdown("**Operasi dua matriks 2×2**")
    k1, k2, k3 = st.columns(3)
    with k1:
        P = terisi(st.data_editor(pd.DataFrame([[1., 2.], [3., 4.]]), key="P", hide_index=True))
    with k2:
        Q = terisi(st.data_editor(pd.DataFrame([[5., 6.], [7., 8.]]), key="Q", hide_index=True))
    skalar = k3.number_input("Skalar k", value=2.0)
    if P is None or Q is None:
        st.warning("Lengkapi semua sel.")
    else:
        for kol, judul, H in zip(st.columns(3), ["P + Q", "k · P", "P · Q"],
                                 [mx.tambah(P, Q), mx.kali_skalar(skalar, P), mx.kali_matriks(P, Q)]):
            with kol:
                st.markdown(f"**{judul}**")
                tabel(H)

# ---------- Determinan ----------
with tab_det:
    st.subheader("Determinan submatriks rating")
    st.caption("Modul eksplorasi. Determinan bukan ukuran kualitas rekomendasi.")
    st.write("Pilih 2 atau 3 pengguna, lalu film dengan jumlah yang sama, untuk membentuk submatriks R.")
    k1, k2 = st.columns(2)
    pu = k1.multiselect("Pengguna", pengguna, pengguna[1:4:2], max_selections=3)
    pf = k2.multiselect("Film", film, film[1:3], max_selections=3)
    if len(pu) != len(pf) or len(pu) < 2:
        st.warning("Jumlah pengguna dan film harus sama, 2 atau 3.")
    else:
        sub = [[R[pengguna.index(a)][film.index(f)] for f in pf] for a in pu]
        tabel(sub, pu, pf)
        if any(x is None for b in sub for x in b):
            st.warning("Submatriks memuat rating kosong. Pilih kombinasi lain.")
        else:
            sub = mx.ke_pecahan(sub)
            d = mx.determinan(sub)
            if len(sub) == 2:
                (p, q), (r, s) = sub
                st.write(f"det = ({p})({s}) - ({q})({r}) = **{d}**")
            else:
                st.write(f"Ekspansi kofaktor baris pertama: det = **{d}**")
            st.write("det ≠ 0: **non-singular**. Baris-barisnya bebas linier dan matriks punya invers."
                     if d != 0 else
                     "det = 0: **singular**. Pola rating pengguna ini bergantung linier dan "
                     "matriks tidak punya invers.")

# ---------- Eigen ----------
with tab_eigen:
    st.subheader("Nilai dan vektor eigen")
    st.caption("Modul eksplorasi. Hasil eigen tidak dipakai untuk menghitung rekomendasi.")
    st.write("Pasangan eigen dominan dari matriks kemiripan S, dicari dengan power iteration.")
    lam, v, iterasi = mx.power_iteration(S)
    Sv = mx.transformasi(S, v)
    st.write(f"λ = **{lam:.6f}** ({iterasi} iterasi)")
    tabel(mx.transpose([v, Sv, [lam * x for x in v]]), pengguna, ["v", "S·v", "λ·v"])
    galat = max(abs(a - lam * x) for a, x in zip(Sv, v))
    st.write(f"Selisih terbesar S·v dan λ·v = {galat:.2e}")
    if galat < 1e-6:
        st.write("Jadi terbukti **S·v ≈ λ·v**.")
    else:
        st.error("Iterasi belum konvergen, jadi S·v belum sama dengan λ·v.")
    st.write("Komponen v yang besar menandakan pengguna yang seleranya paling mirip dengan pengguna lain.")
