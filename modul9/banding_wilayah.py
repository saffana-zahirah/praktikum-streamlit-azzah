# banding_wilayah.py - Tugas Mandiri 6.5: Perbandingan Antarwilayah
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Perbandingan Wilayah", layout="wide")


@st.cache_data
def muat_data():
    df = pd.read_csv("data/penjualan.csv", parse_dates=["tanggal"])
    df["total"] = df["jumlah"] * df["harga_satuan"]
    return df


df = muat_data()
st.title("Perbandingan Kinerja Antarwilayah")

semua_wilayah = sorted(df["wilayah"].unique())
wilayah_pilih = st.multiselect(
    "Pilih wilayah yang dibandingkan", semua_wilayah, default=semua_wilayah
)

if not wilayah_pilih:
    st.warning("Pilih minimal satu wilayah.")
    st.stop()

df_wil = df[df["wilayah"].isin(wilayah_pilih)]

# Tabel perbandingan wilayah
st.subheader("Ringkasan per Wilayah")
ringkas_wil = (
    df_wil.groupby("wilayah", as_index=False)
    .agg(
        transaksi=("id_transaksi", "count"),
        unit_terjual=("jumlah", "sum"),
        omzet=("total", "sum"),
        rata_transaksi=("total", "mean"),
    )
    .sort_values("omzet", ascending=False)
)
st.dataframe(ringkas_wil, hide_index=True)

# Grafik batang omzet per wilayah
st.subheader("Grafik Omzet per Wilayah")
st.bar_chart(ringkas_wil, x="wilayah", y="omzet")

# Grafik omzet wilayah dipecah per kategori
st.subheader("Omzet Wilayah per Kategori")
silang = df_wil.groupby(["wilayah", "kategori"], as_index=False)["total"].sum()
st.bar_chart(silang, x="wilayah", y="total", color="kategori")