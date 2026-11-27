from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import hashlib
import base64

def buat_kunci(password):
    # ubah password jadi kunci 32 byte (AES-256)
    return hashlib.sha256(password.encode()).digest()

def enkripsi(teks, password):
    kunci = buat_kunci(password)
    iv = get_random_bytes(16)  # nilai acak supaya hasil selalu beda
    cipher = AES.new(kunci, AES.MODE_CBC, iv)
    hasil = cipher.encrypt(pad(teks.encode(), AES.block_size))
    return base64.b64encode(iv + hasil).decode()

def dekripsi(teks_enkripsi, password):
    kunci = buat_kunci(password)
    data = base64.b64decode(teks_enkripsi)
    iv, isi = data[:16], data[16:]
    cipher = AES.new(kunci, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(isi), AES.block_size).decode()

# --- uji coba ---
pesan = "Halo dunia"
password = "rahasia123"

terenkripsi = enkripsi(pesan, password)
print("Hasil enkripsi:", terenkripsi)
print("Hasil dekripsi:", dekripsi(terenkripsi, password))