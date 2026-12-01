# analisis_nilai.py - Tugas Mandiri 6.5: Analisis Nilai Mahasiswa
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Analisis Nilai Mahasiswa", layout="wide")


def tentukan_grade(nilai):
    if nilai >= 85:
        return "A"
    elif nilai >= 75:
        return "B"
    elif nilai >= 65:
        return "C"
    elif nilai >= 55:
        return "D"
    return "E"


@st.cache_data
def muat_nilai():
    df = pd.read_csv("data/nilai_mahasiswa.csv")
    df["nilai_akhir"] = (0.3 * df["tugas"] + 0.3 * df["uts"] + 0.4 * df["uas"]).round(2)
    df["grade"] = df["nilai_akhir"].apply(tentukan_grade)
    return df


df = muat_nilai()
st.title("Analisis Nilai Mahasiswa (30 Data)")

# Filter kelas di sidebar
semua_kelas = sorted(df["kelas"].unique())
kelas_pilih = st.sidebar.multiselect("Pilih Kelas", semua_kelas, default=semua_kelas)
min_nilai = st.sidebar.slider("Nilai Akhir Minimum", 0.0, 100.0, 0.0, step=5.0)

hasil = df[df["kelas"].isin(kelas_pilih) & (df["nilai_akhir"] >= min_nilai)]

if hasil.empty:
    st.warning("Tidak ada data mahasiswa yang cocok dengan filter.")
    st.stop()

# KPI Statistik Nilai
k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah Mahasiswa", len(hasil))
k2.metric("Rata-rata Nilai Akhir", f"{hasil['nilai_akhir'].mean():.2f}")
k3.metric("Nilai Tertinggi", f"{hasil['nilai_akhir'].max():.2f}")
k4.metric("Nilai Terendah", f"{hasil['nilai_akhir'].min():.2f}")

# Grafik Distribusi Grade & Rata-rata per Kelas
kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Sebaran Grade Mahasiswa")
    sebaran_grade = hasil["grade"].value_counts().reindex(["A", "B", "C", "D", "E"], fill_value=0)
    st.bar_chart(sebaran_grade)

with kanan:
    st.subheader("Rata-rata Nilai Akhir per Kelas")
    rata_kelas = hasil.groupby("kelas", as_index=False)["nilai_akhir"].mean()
    st.bar_chart(rata_kelas, x="kelas", y="nilai_akhir")

# Tabel Data & Ringkasan
st.subheader("Daftar Nilai Mahasiswa")
st.dataframe(hasil.sort_values("nilai_akhir", ascending=False), hide_index=True)