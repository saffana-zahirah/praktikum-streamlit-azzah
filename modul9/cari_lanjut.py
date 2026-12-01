# cari_lanjut.py - Tugas Mandiri 6.5: Pencarian Lanjutan
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pencarian Lanjutan", layout="wide")


@st.cache_data
def muat_data():
    df = pd.read_csv("data/penjualan.csv", parse_dates=["tanggal"])
    df["total"] = df["jumlah"] * df["harga_satuan"]
    return df


df = muat_data()
st.title("Pencarian Lanjutan Data Penjualan")

kata = st.text_input("Kata kunci pencarian", placeholder="mis. buku, jakarta, python")
kolom_opsi = ["Semua kolom teks", "id_transaksi", "produk", "kategori", "wilayah"]
kolom = st.selectbox("Kolom target", kolom_opsi)
persis = st.checkbox("Cocok persis (case-insensitive)")

kategori_filter = st.multiselect(
    "Filter kategori", sorted(df["kategori"].unique()), default=sorted(df["kategori"].unique())
)
min_total = st.slider("Total transaksi minimum (Rp)", 0, 1250000, 0, step=50000)

hasil = df[df["kategori"].isin(kategori_filter) & (df["total"] >= min_total)]

if kata.strip():
    kunci = kata.strip().lower()
    daftar = ["produk", "kategori", "wilayah", "id_transaksi"] if kolom == "Semua kolom teks" else [kolom]
    if persis:
        cocok = hasil[daftar].apply(lambda s: s.astype(str).str.lower() == kunci)
    else:
        cocok = hasil[daftar].apply(
            lambda s: s.astype(str).str.contains(kunci, case=False, na=False, regex=False)
        )
    hasil = hasil[cocok.any(axis=1)]

st.write(f"Menampilkan **{len(hasil)}** baris hasil pencarian & filter.")

if hasil.empty:
    st.warning("Tidak ada data yang sesuai kriteria.")
else:
    omzet = "Rp " + f"{hasil['total'].sum():,.0f}".replace(",", ".")
    st.metric("Total Omzet Hasil", omzet)
    st.dataframe(hasil, hide_index=True)
    st.download_button(
        "Unduh hasil pencarian (CSV)",
        data=hasil.to_csv(index=False).encode("utf-8"),
        file_name="hasil_cari_lanjut.csv",
        mime="text/csv",
    )