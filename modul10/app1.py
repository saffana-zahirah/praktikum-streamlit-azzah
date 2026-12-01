

# Praktikum 10: Dasbor Penjualan siap deploy

from pathlib import Path

import pandas as pd
import streamlit as st


# 1. Konfigurasi halaman
st.set_page_config(
    page_title="Dasbor Penjualan",
    layout="wide"
)

VERSI = "1.1"

KOLOM_WAJIB = {
    "id_transaksi",
    "tanggal",
    "produk",
    "kategori",
    "wilayah",
    "jumlah",
    "harga_satuan"
}


# 2. Judul aplikasi
st.title("📊 Dasbor Penjualan")
st.caption(f"Praktikum 10 | Versi {VERSI}")

st.divider()



# 3. Membaca data
st.sidebar.header("Unggah Data")

file_upload = st.sidebar.file_uploader(
    "Pilih file penjualan",
    type=["xlsx", "csv"]
)

LOKASI_DATA = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "penjualan.csv"
)


@st.cache_data
def baca_data(path):
    return pd.read_csv(path)


if file_upload is None:
    data = baca_data(LOKASI_DATA)

elif file_upload.name.lower().endswith(".xlsx"):
    data = pd.read_excel(file_upload)

else:
    data = pd.read_csv(file_upload)



@st.cache_data
def baca_data(path):
    return pd.read_csv(path)


try:
    if not LOKASI_DATA.exists():
        st.error(
            f"File data tidak ditemukan: {LOKASI_DATA}"
        )
        st.stop()

    data = baca_data(LOKASI_DATA)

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


    # 12. Download data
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
# 10. Informasi Lingkungan Server
import platform

import streamlit as st
import pandas as pd

st.divider()

st.subheader("Informasi Lingkungan Server")

st.write("Sistem Operasi:", platform.system())
st.write("Versi Python:", platform.python_version())
st.write("Versi Streamlit:", st.__version__)
st.write("Versi Pandas:", pd.__version__)
