
# Praktikum 10: Dasbor Penjualan siap deploy

from pathlib import Path
import platform

import pandas as pd
import streamlit as st


# 1. Konfigurasi halaman
st.set_page_config(
    page_title="Dasbor Penjualan",
    layout="wide"
)

VERSI = "1.2"

KOLOM_WAJIB = {
    "id_transaksi",
    "tanggal",
    "produk",
    "kategori",
    "wilayah",
    "jumlah",
    "harga_satuan"
}


# 2. Login Admin dan Tamu
st.title("📊 Dasbor Penjualan")
st.caption(f"Praktikum 10 | Versi {VERSI}")

st.divider()

if "peran" not in st.session_state:
    st.session_state.peran = None

kode = st.text_input(
    "Masukkan kode akses",
    type="password"
)

if st.button("Masuk"):
    if kode == st.secrets["kode_akses"]["admin"]:
        st.session_state.peran = "admin"
        st.rerun()

    elif kode == st.secrets["kode_akses"]["tamu"]:
        st.session_state.peran = "tamu"
        st.rerun()

    else:
        st.error("Kode akses salah!")

if st.session_state.peran is None:
    st.info("Silakan masukkan kode akses untuk membuka dashboard.")
    st.stop()

st.sidebar.success(
    f"Login sebagai: {st.session_state.peran.upper()}"
)

if st.sidebar.button("Keluar"):
    st.session_state.peran = None
    st.rerun()


# 3. Membaca data
if st.session_state.peran == "admin":
    st.sidebar.header("Unggah Data")

    file_upload = st.sidebar.file_uploader(
        "Pilih file penjualan",
        type=["xlsx", "csv"]
    )
else:
    file_upload = None


LOKASI_DATA = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "penjualan.csv"
)


@st.cache_data
def baca_data(path):
    return pd.read_csv(path)


try:
    if file_upload is None:
        if not LOKASI_DATA.exists():
            st.error(f"File data tidak ditemukan: {LOKASI_DATA}")
            st.stop()

        data = baca_data(str(LOKASI_DATA))

    elif file_upload.name.lower().endswith(".xlsx"):
        data = pd.read_excel(file_upload)

    else:
        data = pd.read_csv(file_upload)

except Exception as e:
    st.error(f"Gagal membaca data: {e}")
    st.stop()


# 4. Validasi kolom
kolom_hilang = KOLOM_WAJIB - set(data.columns)

if kolom_hilang:
    st.error(
        f"Kolom berikut tidak ditemukan: {kolom_hilang}"
    )
    st.stop()


# 5. Mengolah data
data["tanggal"] = pd.to_datetime(
    data["tanggal"],
    errors="coerce"
)

data["jumlah"] = pd.to_numeric(
    data["jumlah"],
    errors="coerce"
)

data["harga_satuan"] = pd.to_numeric(
    data["harga_satuan"],
    errors="coerce"
)

data = data.dropna(
    subset=["tanggal", "jumlah", "harga_satuan"]
).copy()

data["total_penjualan"] = (
    data["jumlah"] * data["harga_satuan"]
)

data["bulan"] = data["tanggal"].dt.to_period(
    "M"
).astype(str)


# 6. Filter pada sidebar
st.sidebar.header("Filter Data")

kategori = st.sidebar.multiselect(
    "Pilih Kategori",
    options=sorted(data["kategori"].dropna().unique()),
    default=sorted(data["kategori"].dropna().unique())
)

wilayah = st.sidebar.multiselect(
    "Pilih Wilayah",
    options=sorted(data["wilayah"].dropna().unique()),
    default=sorted(data["wilayah"].dropna().unique())
)

cari_produk = st.sidebar.text_input(
    "Cari Produk"
)


# 7. Menerapkan filter
data_filter = data[
    data["kategori"].isin(kategori)
    & data["wilayah"].isin(wilayah)
].copy()

if cari_produk:
    data_filter = data_filter[
        data_filter["produk"].astype(str).str.contains(
            cari_produk,
            case=False,
            na=False
        )
    ]


# 8. Menampilkan ringkasan
st.subheader("Ringkasan Penjualan")

if data_filter.empty:
    st.warning("Tidak ada data sesuai filter.")

else:
    total_penjualan = data_filter[
        "total_penjualan"
    ].sum()

    total_transaksi = data_filter[
        "id_transaksi"
    ].nunique()

    total_produk = data_filter[
        "produk"
    ].nunique()

    total_barang = data_filter["jumlah"].sum()

    kolom1, kolom2, kolom3, kolom4 = st.columns(4)

    kolom1.metric(
        "Total Penjualan",
        f"Rp {total_penjualan:,.0f}"
    )

    kolom2.metric(
        "Total Transaksi",
        f"{total_transaksi:,}"
    )

    kolom3.metric(
        "Jumlah Produk",
        f"{total_produk:,}"
    )

    kolom4.metric(
        "Total Barang Terjual",
        f"{total_barang:,.0f}"
    )


    # 9. Grafik penjualan berdasarkan kategori
    st.divider()
    st.subheader("Penjualan Berdasarkan Kategori")

    penjualan_kategori = (
        data_filter.groupby("kategori")[
            "total_penjualan"
        ].sum().sort_values(ascending=False)
    )

    st.bar_chart(penjualan_kategori)


    # 10. Grafik penjualan bulanan
    st.divider()
    st.subheader("Tren Penjualan Bulanan")

    penjualan_bulanan = (
        data_filter.groupby("bulan")[
            "total_penjualan"
        ].sum().sort_index()
    )

    st.line_chart(penjualan_bulanan)


    # 11. Tabel data
    st.divider()
    st.subheader("Data Penjualan")

    st.dataframe(
        data_filter,
        use_container_width=True
    )


    # 12. Download khusus Admin
    if st.session_state.peran == "admin":
        csv = data_filter.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Data CSV",
            data=csv,
            file_name="data_penjualan_filter.csv",
            mime="text/csv"
        )


# 13. Informasi aplikasi
st.sidebar.divider()

st.sidebar.caption(
    f"Dasbor Penjualan | Versi {VERSI}"
)
# 14. Informasi lingkungan
st.divider()

st.subheader("Informasi Lingkungan")

if "LINGKUNGAN" in st.secrets:
    st.success("MODE SERVER")
else:
    st.info("MODE LOKAL")

st.write("Sistem Operasi:", platform.system())
st.write("Versi Python:", platform.python_version())
st.write("Versi Streamlit:", st.__version__)
st.write("Versi Pandas:", pd.__version__)