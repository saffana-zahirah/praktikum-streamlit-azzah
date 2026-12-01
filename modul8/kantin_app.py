# modul8/kantin_app.py - Tugas Mandiri Kasir Kantin Kampus
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Kantin Kampus App", layout="centered")

# Inisialisasi riwayat transaksi pada session_state
if "riwayat_transaksi" not in st.session_state:
    st.session_state.riwayat_transaksi = []

# Sidebar: Nama kasir, shift kerja, dan tombol reset
with st.sidebar:
    st.header("Panel Kasir Kantin")
    nama_kasir = st.text_input("Nama Kasir yang Bertugas", placeholder="Masukkan nama kasir")
    shift_kerja = st.selectbox("Pilih Shift Kerja", ["Pagi", "Siang"])
    
    st.divider()
    st.subheader("Informasi Sesi")
    st.write(f"Kasir: **{nama_kasir or 'Belum diisi'}**")
    st.write(f"Shift: **{shift_kerja}**")
    st.write(f"Total Transaksi: **{len(st.session_state.riwayat_transaksi)}**")
    
    if st.button("Reset Seluruh Transaksi"):
        st.session_state.riwayat_transaksi = []
        st.rerun()

# Judul & Teks Utama
st.title("Sistem Kasir Kantin Kampus")
st.caption("Aplikasi pemesanan makanan dan minuman kantin dengan integrasi form dan session state.")

# Daftar Menu (Minimal 5 menu beserta harganya)
menu_makanan = {
    "Nasi Goreng Spesial": 15000,
    "Mie Ayam Bakso": 12000,
    "Paket Geprek + Nasi": 14000,
    "Es Teh Manis": 4000,
    "Es Jeruk Murni": 5000
}

# Formulir Pemesanan dengan clear_on_submit=True
with st.form(key="form_kantin", clear_on_submit=True):
    st.subheader("Formulir Pesanan Pembeli")
    nama_pemesan = st.text_input("Nama Pemesan", placeholder="Masukkan nama pelanggan")
    
    # Pilihan Menu dan Jumlah
    pilihan_menu = st.selectbox("Pilih Menu", list(menu_makanan.keys()))
    jumlah_porsi = st.number_input("Jumlah Porsi / Gelas", min_value=1, max_value=20, value=1)
    
    # Checkbox opsi bungkus / take-away tambahan biaya Rp 2.000
    is_takeaway = st.checkbox("Bungkus / Take-Away (Tambahan Biaya Rp 2.000)")
    
    # Tombol submit formulir sesuai ketentuan
    submitted = st.form_submit_button("Tambah Pesanan", type="primary")

# Logika Validasi dan Pemrosesan Pesanan
if submitted:
    if nama_pemesan.strip() == "":
        st.error("Gagal: Nama pemesan wajib diisi!")
    elif not nama_kasir.strip():
        st.warning("Perhatian: Nama kasir di sidebar sebaiknya diisi terlebih dahulu.")
        # Proses tetap berjalan
        harga_satuan = menu_makanan[pilihan_menu]
        biaya_bungkus = 2000 if is_takeaway else 0
        total_harga = (harga_satuan * jumlah_porsi) + biaya_bungkus
        
        st.session_state.riwayat_transaksi.append({
            "Kasir": nama_kasir,
            "Shift": shift_kerja,
            "Nama Pemesan": nama_pemesan.strip(),
            "Menu": pilihan_menu,
            "Jumlah": jumlah_porsi,
            "Take-Away": "Ya (+Rp 2.000)" if is_takeaway else "Tidak",
            "Total (Rp)": total_harga
        })
        st.success(f"Pesanan atas nama **{nama_pemesan}** berhasil ditambahkan!")
    else:
        harga_satuan = menu_makanan[pilihan_menu]
        biaya_bungkus = 2000 if is_takeaway else 0
        total_harga = (harga_satuan * jumlah_porsi) + biaya_bungkus
        
        st.session_state.riwayat_transaksi.append({
            "Kasir": nama_kasir,
            "Shift": shift_kerja,
            "Nama Pemesan": nama_pemesan.strip(),
            "Menu": pilihan_menu,
            "Jumlah": jumlah_porsi,
            "Take-Away": "Ya (+Rp 2.000)" if is_takeaway else "Tidak",
            "Total (Rp)": total_harga
        })
        st.success(f"Pesanan atas nama **{nama_pemesan}** berhasil ditambahkan!")

# Rekap & Perhitungan Pendapatan Kantin pada Shift Tersebut
st.divider()
st.subheader("Rekap & Pendapatan Kantin")

if len(st.session_state.riwayat_transaksi) > 0:
    df_transaksi = pd.DataFrame(st.session_state.riwayat_transaksi)
    
    # Hitung total seluruh pendapatan kantin pada shift tersebut
    total_pendapatan_shift = df_transaksi["Total (Rp)"].sum()
    
    # Tampilkan metrik pendapatan total
    st.metric(label=f"Total Seluruh Pendapatan Kantin (Shift {shift_kerja})", value=f"Rp {total_pendapatan_shift:,}")
    
    # Tampilkan daftar pesanan dalam tabel
    st.dataframe(df_transaksi, use_container_width=True)
else:
    st.info("Belum ada pesanan yang tercatat pada sesi ini. Silakan isi formulir di atas.")