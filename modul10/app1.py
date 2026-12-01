
# Praktikum 10: Dasbor Penjualan siap deploy

import platform
from pathlib import Path

import pandas as pd
import streamlit as st


# 1. Konfigurasi halaman
st.set_page_config(
    page_title="Dasbor Penjualan (Deploy)",
    layout="wide"
)

VERSI = "1.0"

KOLOM_WAJIB = {
    "id_transaksi",
    "tanggal",
    "produk",
    "kategori",
    "wilayah",
    "jumlah",
    "harga_satuan",
}

# Lokasi file data
BERKAS_BAWAAN = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "penjualan.csv"
)


# 2. Fungsi bantu
def rahasia(nama, bawaan=None):
    try:
        return st.secrets[nama]
    except Exception:
        return bawaan


def rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def siapkan(df):
    df = df.copy()

    kurang = KOLOM_WAJIB - set(df.columns)
    if kurang:
        raise ValueError(
            "Kolom wajib tidak ditemukan: "
            + ", ".join(sorted(kurang))
        )

    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["jumlah"] = pd.to_numeric(df["jumlah"])
    df["harga_satuan"] = pd.to_numeric(df["harga_satuan"])
    df["total"] = df["jumlah"] * df["harga_satuan"]

    return df


@st.cache_data
def muat_bawaan(path):
    return siapkan(pd.read_csv(path))


# 3. Kode akses (opsional)
kode_benar = rahasia("KODE_AKSES")

if kode_benar:
    kode = st.sidebar.text_input(
        "Kode akses",
        type="password"
    )

    if kode != kode_benar:
        st.title("Dasbor Penjualan")
        st.info("Masukkan kode akses pada sidebar.")
        st.stop()


# 4. Sumber data
st.sidebar.header("Pengaturan")

unggahan = st.sidebar.file_uploader(
    "Unggah CSV/Excel (opsional)",
    type=["csv", "xlsx"]
)

try:
    if unggahan is None:
        if not BERKAS_BAWAAN.exists():
            st.error(
                f"File data tidak ditemukan: {BERKAS_BAWAAN}"
            )
            st.stop()

        df = muat_bawaan(str(BERKAS_BAWAAN))

    else:
        if unggahan.name.lower().endswith(".xlsx"):
            mentah = pd.read_excel(unggahan)
        else:
            mentah = pd.read_csv(unggahan)

        df = siapkan(mentah)

except Exception as e:
    st.error(f"Gagal membaca data: {e}")
    st.stop()


# 5. Filter sidebar
semua_kategori = sorted(df["kategori"].dropna().unique())
semua_wilayah = sorted(df["wilayah"].dropna().unique())

kategori = st.sidebar.multiselect(
    "Kategori",
    semua_kategori,
    default=semua_kategori
)

wilayah = st.sidebar.multiselect(
    "Wilayah",
    semua_wilayah,
    default=semua_wilayah
)

kata = st.sidebar.text_input(
    "Cari produk",
    placeholder="mis. buku"
)

with st.sidebar.expander("Info lingkungan"):
    st.write(f"Sistem operasi: {platform.system()}")
    st.write(f"Python: {platform.python_version()}")
    st.write(f"Streamlit: {st.__version__}")
    st.write(f"pandas: {pd.__version__}")


# 6. Proses filter
hasil = df[
    df["kategori"].isin(kategori)
    & df["wilayah"].isin(wilayah)
]

if kata:
    cocok = hasil["produk"].str.contains(
        kata,
        case=False,
        na=False,
        regex=False
    )
    hasil = hasil[cocok]


# 7. Tampilan dasbor
st.title("Dasbor Penjualan")
st.caption(f"Praktikum 10 — versi aplikasi {VERSI}")

if hasil.empty:
    st.warning("Tidak ada data yang cocok dengan filter.")
    st.stop()


# 8. Kartu informasi
k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Total Omzet",
    rupiah(hasil["total"].sum())
)

k2.metric(
    "Transaksi",
    len(hasil)
)

k3.metric(
    "Unit Terjual",
    int(hasil["jumlah"].sum())
)

k4.metric(
    "Rata-rata/Transaksi",
    rupiah(hasil["total"].mean())
)


# 9. Grafik
kiri, kanan = st.columns(2)

with kiri:
    st.subheader("Omzet per Kategori")

    per_kategori = (
        hasil.groupby("kategori", as_index=False)["total"].sum()
    )

    st.bar_chart(
        per_kategori,
        x="kategori",
        y="total"
    )

with kanan:
    st.subheader("Tren Omzet Bulanan")

    tren = (
        hasil.set_index("tanggal")["total"]
        .resample("MS")
        .sum()
        .rename("omzet")
    )

    st.line_chart(tren)


# 10. Tabel data
st.subheader("Data Terfilter")

st.dataframe(
    hasil,
    hide_index=True
)


# 11. Unduh data
st.download_button(
    "Unduh data terfilter (CSV)",
    data=hasil.to_csv(index=False).encode("utf-8"),
    file_name="penjualan_terfilter.csv",
    mime="text/csv",
)
