# profil.py
import streamlit as st

# Konfigurasi halaman
st.set_page_config(page_title="Aplikasi Profil Mahasiswa", layout="centered")

st.title("Formulir Profil Mahasiswa")
st.write("Silakan masukkan data diri Anda pada kolom di bawah ini.")

# Input data menggunakan widget Streamlit
nama = st.text_input("Nama Lengkap", value="")
nim = st.text_input("Nomor Induk Mahasiswa (NIM)", value="")
pilihan_prodi = ["Informatika", "Sistem Informasi", "Sains Data"]
prodi = st.selectbox("Program Studi", pilihan_prodi)

st.markdown("---")
st.subheader("Hasil Tampilan Profil")

# Menampilkan hasil menggunakan st.columns dan st.metric
if nama != "":  # <-- Diperbaiki dari st.nama menjadi langsung variabel nama
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(label="Nama Mahasiswa", value=nama)
        st.metric(label="Program Studi", value=prodi)
    with col2:
        st.metric(label="Nomor Induk (NIM)", value=nim if nim else "-")
        st.metric(label="Status Akademik", value="Aktif")
else:
    st.info("Silakan isi nama terlebih dahulu untuk melihat hasil profil.")