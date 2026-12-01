# kalkulator.py
import streamlit as st

st.set_page_config(page_title="Kalkulator Sederhana Streamlit", layout="centered")

st.title("Kalkulator Sederhana")
st.write("Aplikasi kalkulator interaktif menggunakan Python dan Streamlit.")

# Input angka
angka1 = st.number_input("Masukkan angka pertama", value=0.0)
angka2 = st.number_input("Masukkan angka kedua", value=0.0)

# Pilihan operasi matematika
operasi = st.selectbox("Pilih Operasi Matematika", ["+", "-", "x", ":", "pangkat"])

# Tombol hitung
if st.button("Hitung"):
    hasil = None
    error_terjadi = False
    
    if operasi == "+":
        hasil = angka1 + angka2
    elif operasi == "-":
        hasil = angka1 - angka2
    elif operasi == "x":
        hasil = angka1 * angka2
    elif operasi == ":":
        if angka2 == 0:
            st.error("Kesalahan: Pembagian dengan angka nol (0) tidak diperbolehkan!")
            error_terjadi = True
        else:
            hasil = angka1 / angka2
    elif operasi == "pangkat":
        hasil = angka1 ** angka2
        
    if not error_terjadi and hasil is not None:
        st.success(f"Hasil dari {angka1} {operasi} {angka2} adalah **{hasil}**")