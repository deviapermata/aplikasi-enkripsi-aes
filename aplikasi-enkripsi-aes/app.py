import streamlit as st
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import hashlib
import base64

def buat_kunci(password):
    return hashlib.sha256(password.encode()).digest()

def enkripsi(teks, password):
    kunci = buat_kunci(password)
    iv = get_random_bytes(16)
    cipher = AES.new(kunci, AES.MODE_CBC, iv)
    hasil = cipher.encrypt(pad(teks.encode(), AES.block_size))
    return base64.b64encode(iv + hasil).decode()

def dekripsi(teks_enkripsi, password):
    kunci = buat_kunci(password)
    data = base64.b64decode(teks_enkripsi)
    iv, isi = data[:16], data[16:]
    cipher = AES.new(kunci, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(isi), AES.block_size).decode()

st.title("🔐 Aplikasi Enkripsi & Dekripsi Teks (AES)")
st.write("Tugas Besar Kriptografi")

tab1, tab2 = st.tabs(["Enkripsi", "Dekripsi"])

with tab1:
    pesan = st.text_area("Pesan asli", key="pesan")
    pw1 = st.text_input("Password", type="password", key="pw1")
    if st.button("Enkripsi"):
        if pesan and pw1:
            st.success("Hasil enkripsi:")
            st.code(enkripsi(pesan, pw1))
        else:
            st.warning("Isi pesan dan password dulu.")

with tab2:
    cipher_teks = st.text_area("Teks terenkripsi", key="cipher")
    pw2 = st.text_input("Password", type="password", key="pw2")
    if st.button("Dekripsi"):
        try:
            st.success("Hasil dekripsi:")
            st.code(dekripsi(cipher_teks, pw2))
        except Exception:
            st.error("Gagal dekripsi. Password salah atau teks tidak valid.")