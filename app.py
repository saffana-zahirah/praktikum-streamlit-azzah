# app.py - Praktikum 7 Pemrograman Web
# 1. Impor pustaka
import streamlit as st
import pandas as pd

# 2. Konfigurasi halaman (harus menjadi perintah Streamlit pertama)
st.set_page_config(page_title="Praktikum 7 - Streamlit - azzah", layout="centered")
# 3. Judul dan teks
st.title("Aplikasi Streamlit Pertama")
st.caption("Mata Kuliah Pemrograman Web - Praktikum 7")
st.write("Aplikasi ini ditulis sepenuhnya dengan Python, tanpa HTML maupun JavaScript.")

# 4. Sidebar: widget masukan
st.sidebar.header("Pengaturan")
nama = st.sidebar.text_input("Nama Anda", value="Mahasiswa")
semester = st.sidebar.slider("Semester", min_value=1, max_value=8, value=3)
prodi = st.sidebar.selectbox("Program Studi", ["Informatika", "Sistem Informasi", "Sains Data"])

# 5. Area utama: menampilkan hasil dari widget
st.header(f"Halo, {nama}!")
st.write(f"Anda terdaftar pada program studi **{prodi}** semester **{semester}**.")

# 6. Tombol dan status sesi
if "klik" not in st.session_state:
    st.session_state.klik = 0
if st.button("Tekan saya"):
    st.session_state.klik += 1
st.write("Jumlah klik:", st.session_state.klik)

# 7. Tabel dan grafik
st.subheader("Data Contoh")
data = pd.DataFrame({
    "Pertemuan": [1, 2, 3, 4, 5],
    "Nilai": [70, 75, 72, 80, 85],
})
st.dataframe(data)
st.line_chart(data, x="Pertemuan", y="Nilai")

