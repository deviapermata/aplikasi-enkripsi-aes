import streamlit as st
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
from html import escape
from urllib.parse import quote
import numpy as np
import hashlib
import math
import time

st.set_page_config(page_title="CryptoSafe Video | AES", page_icon="🔐", layout="centered")

# ---------- Warna doodle (ganti di sini kalau mau warna lain) ----------
WARNA_DOODLE = "#D97A98"   # warna garis utama doodle
WARNA_AKSEN = "#7FA9D6"    # warna bintang kecil


# ---------- Pembuat gambar doodle & gembok (SVG) ----------

def d_sparkle(x, y, s, warna, delay):
    return (
        f'<path transform="translate({x} {y}) scale({s})" fill="{warna}" stroke="{warna}" '
        f'stroke-width="1" stroke-linejoin="round" '
        f'd="M0 -10 C1.5 -3 3 -1.5 10 0 C3 1.5 1.5 3 0 10 C-1.5 3 -3 1.5 -10 0 C-3 -1.5 -1.5 -3 0 -10Z">'
        f'<animate attributeName="opacity" values="0.15;1;0.15" dur="2.8s" begin="{delay}s" repeatCount="indefinite"/>'
        f'</path>'
    )

def d_heart(x, y, s, warna):
    return (
        f'<path transform="translate({x} {y}) scale({s})" fill="none" stroke="{warna}" '
        f'stroke-width="2.5" stroke-linejoin="round" d="M0 7 C-14 -4 -7 -15 0 -7 C7 -15 14 -4 0 7Z"/>'
    )

def d_star(x, y, s, warna):
    return (
        f'<path transform="translate({x} {y}) scale({s})" fill="none" stroke="{warna}" '
        f'stroke-width="2.5" stroke-linejoin="round" '
        f'd="M0 -9 L2.6 -2.8 L9 -2.8 L3.9 1.3 L5.9 8 L0 4 L-5.9 8 L-3.9 1.3 L-9 -2.8 L-2.6 -2.8Z"/>'
    )

def d_asterisk(x, y, s, warna):
    return (
        f'<path transform="translate({x} {y}) scale({s})" fill="none" stroke="{warna}" '
        f'stroke-width="2.5" stroke-linecap="round" d="M0 -6 V6 M-5.2 -3 L5.2 3 M-5.2 3 L5.2 -3"/>'
    )

def d_flower(x, y, warna, s=1.0):
    kelopak = "".join(
        f'<circle cx="{10 * math.cos(i * 2 * math.pi / 5):.1f}" '
        f'cy="{10 * math.sin(i * 2 * math.pi / 5):.1f}" r="6"/>'
        for i in range(5)
    )
    return (
        f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{warna}" stroke-width="2.5">'
        f'{kelopak}<circle r="3.5"/></g>'
    )

def d_bow(x, y, warna):
    return (
        f'<g transform="translate({x} {y})" fill="none" stroke="{warna}" stroke-width="3" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M0 0 C-26 -26 -46 -8 -32 10 C-22 22 -6 12 0 0Z"/>'
        '<path d="M0 0 C26 -26 46 -8 32 10 C22 22 6 12 0 0Z"/>'
        '<circle r="6"/>'
        '<path d="M-4 6 C-8 30 -14 40 -22 52"/>'
        '<path d="M4 6 C8 30 14 40 22 52"/></g>'
    )

def corner_a(c1, c2):
    garis = (
        f'<g fill="none" stroke="{c1}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M118 26 q12 -13 24 0 t24 0 t24 0 t24 0"/>'
        '<path d="M26 118 q-13 12 0 24 t0 24 t0 24 t0 24"/></g>'
    )
    return (
        garis + d_bow(66, 66, c1)
        + d_heart(152, 94, 1.1, c1) + d_heart(94, 152, 0.9, c1)
        + d_sparkle(186, 64, 1.1, c2, 0) + d_sparkle(112, 110, 0.8, c1, 0.9)
        + d_sparkle(62, 190, 1.0, c2, 1.6) + d_sparkle(194, 152, 0.7, c1, 0.5)
        + d_asterisk(150, 54, 0.9, c1) + d_asterisk(52, 150, 0.9, c1)
    )

def corner_b(c1, c2):
    garis = (
        f'<g fill="none" stroke="{c1}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M30 34 C70 8 96 66 134 36 S190 20 208 54"/>'
        '<path d="M26 92 C42 112 18 134 34 156 S28 192 52 208"/></g>'
    )
    return (
        garis + d_flower(88, 96, c1, 1.0) + d_flower(158, 150, c2, 0.8)
        + d_star(150, 92, 1.0, c1) + d_star(96, 170, 0.9, c2)
        + d_sparkle(188, 100, 1.0, c1, 0.3) + d_sparkle(60, 60, 0.9, c2, 1.2)
        + d_sparkle(120, 200, 0.8, c1, 1.9)
        + d_asterisk(60, 122, 0.9, c1) + d_heart(190, 190, 0.9, c1)
    )

def svg_uri(svg):
    return "data:image/svg+xml;utf8," + quote(svg)

def corner_uri(varian, flip_x, flip_y):
    isi = corner_a(WARNA_DOODLE, WARNA_AKSEN) if varian == "A" else corner_b(WARNA_DOODLE, WARNA_AKSEN)
    sx, sy = (-1 if flip_x else 1), (-1 if flip_y else 1)
    tx, ty = (220 if flip_x else 0), (220 if flip_y else 0)
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 220">'
        f'<g transform="translate({tx} {ty}) scale({sx} {sy})">{isi}</g></svg>'
    )

def padlock_uri(mode):
    # mode: "animasi" (header), "tertutup", "terbuka"
    warna = "#C25678"
    shackle = (
        f'<path d="M44 68 V46 C44 18 76 18 76 46 V68" fill="none" stroke="{warna}" '
        f'stroke-width="7" stroke-linecap="round"/>'
    )
    if mode == "animasi":
        shackle = (
            '<g><animateTransform attributeName="transform" type="rotate" '
            'values="0 44 68;0 44 68;-26 44 68;0 44 68;0 44 68" keyTimes="0;0.55;0.68;0.82;1" '
            'dur="6s" repeatCount="indefinite"/>' + shackle + '</g>'
        )
    elif mode == "terbuka":
        shackle = f'<g transform="rotate(-26 44 68)">{shackle}</g>'
    badan = (
        f'<path d="M60 134 C20 106 14 76 34 68 C46 63 56 70 60 78 C64 70 74 63 86 68 C106 76 100 106 60 134Z" '
        f'fill="#FBD9E3" stroke="{warna}" stroke-width="4" stroke-linejoin="round"/>'
        f'<path d="M60 122 C30 100 26 82 38 77 C47 74 56 79 60 86 C64 79 73 74 82 77 C94 82 90 100 60 122Z" '
        f'fill="none" stroke="#E9A9BD" stroke-width="2"/>'
        f'<circle cx="60" cy="96" r="6.5" fill="{warna}"/>'
        f'<path d="M56.5 100 L53.5 116 H66.5 L63.5 100Z" fill="{warna}"/>'
        f'<circle cx="43" cy="88" r="2.2" fill="#E9A9BD"/><circle cx="77" cy="88" r="2.2" fill="#E9A9BD"/>'
    )
    extra = ""
    if mode == "animasi":
        extra = d_sparkle(12, 44, 0.9, WARNA_AKSEN, 0) + d_sparkle(110, 30, 0.8, WARNA_DOODLE, 1.1)
    return svg_uri(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 140">{shackle}{badan}{extra}</svg>')

URI_TL = corner_uri("A", False, False)
URI_TR = corner_uri("B", True, False)
URI_BL = corner_uri("B", False, True)
URI_BR = corner_uri("A", True, True)
URI_LOCK = padlock_uri("animasi")
URI_CLOSED = padlock_uri("tertutup")
URI_OPEN = padlock_uri("terbuka")


# ---------- CSS utama ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Pinyon+Script&family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&family=Quicksand:wght@400;500;600;700&family=Caveat:wght@500;700&display=swap');

html { color-scheme: light; }
html, body, [class*="css"], .stApp { font-family: 'Quicksand', sans-serif; }

.stApp {
    background-color: #F7F1E5;
    background-image:
        radial-gradient(#EBD9CB 1.2px, transparent 1.2px),
        radial-gradient(#F3D9E1 1.2px, transparent 1.2px);
    background-size: 28px 28px;
    background-position: 0 0, 14px 14px;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2.4rem; max-width: 760px; position: relative; z-index: 1; }

/* warna teks umum (aman untuk dark mode) */
.stApp, .stApp p, .stApp li, .stApp label,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] { color: #5B4147; }

/* ---------- Header ---------- */
.hero {
    position: relative;
    background: repeating-linear-gradient(90deg, #FBDDE6 0 16px, #FFF1F5 16px 32px);
    border: 2px dashed #D97A98; border-radius: 26px;
    padding: 20px 22px 28px 22px; margin: 18px 0 8px 0; text-align: center;
    box-shadow: 0 10px 24px rgba(181, 84, 111, 0.15);
}
.hero .clip { position: absolute; top: -20px; right: 34px; font-size: 2.2rem; transform: rotate(12deg); z-index: 4; }
.hero .bow  { position: absolute; top: -16px; left: 24px; font-size: 2.1rem; transform: rotate(-10deg); z-index: 4;
              animation: wiggle 3.5s ease-in-out infinite; }
.letter {
    position: relative; background: #FFFAF1; border: 2px solid #EAD9BF; border-radius: 18px;
    padding: 30px 16px 22px 16px; box-shadow: 0 6px 14px rgba(91, 65, 71, 0.12);
    outline: 2px dashed #E9A9BD; outline-offset: -10px;
}
.letter .title {
    font-family: 'Pinyon Script', cursive; font-size: clamp(2.5rem, 9vw, 3.8rem);
    color: #4E6B47; line-height: 1.15;
}
.letter .sub { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 1.2rem; color: #8A5A68; margin-top: 6px; }
.sticker {
    display: inline-block; background: #FFFDF9; border: 2px dashed #A9BC8A; color: #4E6B47;
    font-family: 'Caveat', cursive; font-weight: 700; font-size: 1.2rem;
    padding: 3px 18px; border-radius: 999px; transform: rotate(-3deg); margin-top: 12px;
}
.divider { text-align: center; color: #D97A98; letter-spacing: 10px; margin: 8px 0 12px 0; }

.feat { display: flex; gap: 12px; flex-wrap: wrap; margin: 4px 0 22px 0; }
.feat .card { flex: 1 1 180px; background: #FFFDF9; border: 2px dashed #E9A9BD; border-radius: 16px; padding: 12px 14px; }
.feat .card b {
    display: block; color: #D97A98; font-family: 'Cormorant Garamond', serif;
    font-style: italic; font-size: 1.3rem; font-weight: 600;
}
.feat .card span { display: block; font-size: 0.85rem; }

/* ---------- Tab ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 10px; }
.stTabs [data-baseweb="tab"] { background: #FBE3EA; border-radius: 999px; padding: 10px 24px; border: 2px dashed #E9A9BD; }
.stTabs [data-baseweb="tab"] p { font-weight: 600; }
.stTabs [aria-selected="true"] { background: #D97A98 !important; border: 2px solid #D97A98 !important; }
.stTabs [aria-selected="true"] p { color: #FFFFFF !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- Input (aman untuk dark mode) ---------- */
[data-baseweb="input"] { background: #FFFDF9 !important; border: 2px dashed #E9A9BD !important; border-radius: 16px !important; }
[data-baseweb="input"] div { background: transparent !important; border: none !important; }
.stTextInput input { background: transparent !important; color: #5B4147 !important; }
[data-baseweb="input"] button, [data-baseweb="input"] svg { color: #D97A98 !important; fill: #D97A98 !important; }

[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section {
    background: #FFFDF9 !important; border: 2px dashed #E9A9BD !important; border-radius: 16px !important;
}
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploader"] section * { color: #5B4147 !important; }
[data-testid="stFileUploaderDropzone"] button { background: #F4C9D6 !important; border: none !important; border-radius: 999px !important; }
[data-testid="stFileUploaderFile"] * { color: #5B4147 !important; }

/* ---------- Tombol ---------- */
.stButton > button, .stDownloadButton > button {
    background: #D97A98; border: none; border-radius: 999px; padding: 0.6rem 1.9rem;
    box-shadow: 0 4px 0 #B5546F; transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stButton > button p, .stDownloadButton > button p { color: #FFFFFF !important; font-weight: 700; }
.stButton > button:hover { background: #E48CA8; transform: translateY(-2px); box-shadow: 0 6px 0 #B5546F; border: none; }
.stDownloadButton > button { background: #8FAA72; box-shadow: 0 4px 0 #6F8A55; }
.stDownloadButton > button:hover { background: #9DB881; transform: translateY(-2px); box-shadow: 0 6px 0 #6F8A55; border: none; }

/* ---------- Metrik, notifikasi, kode, expander, media ---------- */
[data-testid="stMetric"] { background: #FFFDF9; border: 2px dashed #E9A9BD; border-radius: 16px; padding: 12px 16px; }
[data-testid="stMetricValue"] { color: #B5546F !important; font-family: 'Cormorant Garamond', serif; font-weight: 600; }
[data-testid="stMetricLabel"] p { color: #8A6A72 !important; }

[data-testid="stAlert"] { background: #FFF6F8 !important; border: 2px dashed #E9A9BD !important; border-radius: 16px !important; }
[data-testid="stAlert"] * { color: #5B4147 !important; }

[data-testid="stCode"], [data-testid="stCode"] pre { background: #FFFDF9 !important; border-radius: 14px !important; }
[data-testid="stCode"] { border: 2px dashed #EAD3B8; }
[data-testid="stCode"] code, [data-testid="stCode"] span { color: #5B4147 !important; }

[data-testid="stExpander"] { background: #FFFDF9; border: 2px dashed #E9A9BD !important; border-radius: 16px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary *, [data-testid="stExpander"] p { color: #5B4147 !important; }

video { border-radius: 14px; }
[data-testid="stImage"] img { border-radius: 12px; border: 6px solid #FFFDF9; box-shadow: 0 6px 16px rgba(91, 65, 71, 0.15); }

/* ---------- Tab Info & detail teknis ---------- */
.sec {
    font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 600; font-size: 1.7rem;
    color: #4E6B47; margin: 20px 0 8px 0; border-bottom: 2px dotted #E9A9BD; padding-bottom: 2px;
}
.para { font-size: 0.95rem; line-height: 1.65; }
.steps { display: flex; flex-direction: column; gap: 10px; }
.step { display: flex; gap: 12px; align-items: flex-start; background: #FFFDF9; border: 2px dashed #E9A9BD; border-radius: 16px; padding: 10px 14px; }
.step i {
    flex: 0 0 30px; height: 30px; border-radius: 50%; background: #D97A98; color: #FFFFFF;
    font-style: normal; font-weight: 700; display: flex; align-items: center; justify-content: center;
}
.step b { display: block; color: #A83E63; }
.step span { display: block; font-size: 0.88rem; }
.flow { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 8px 0; }
.pill {
    background: #FBE3EA; color: #A83E63; border: 2px solid #FFFFFF; box-shadow: 0 2px 6px rgba(91, 65, 71, 0.15);
    border-radius: 999px; padding: 4px 14px; font-weight: 600; font-size: 0.85rem;
}
.arr { color: #D97A98; font-weight: 700; }
.kvbox { background: #FFFDF9; border: 2px dashed #E9A9BD; border-radius: 16px; padding: 6px 16px; }
.kv { display: flex; justify-content: space-between; gap: 16px; padding: 8px 0; border-bottom: 1px dotted #E9A9BD; font-size: 0.88rem; }
.kv:last-child { border-bottom: none; }
.kv span { color: #8A6A72; }
.kv b { color: #5B4147; text-align: right; word-break: break-all; font-weight: 600; }
.note { background: #EEF3E6; border: 2px dashed #A9BC8A; border-radius: 16px; padding: 12px 16px; font-size: 0.9rem; line-height: 1.65; }
.note b { color: #4E6B47; }

.lockrow { display: flex; align-items: center; gap: 12px; margin: 6px 0 4px 0; }
.lockrow span.txt { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 1.4rem; color: #A83E63; }

.footer { text-align: center; font-family: 'Caveat', cursive; font-size: 1.3rem; color: #B5546F; margin-top: 34px; }
</style>
""", unsafe_allow_html=True)

# ---------- CSS gerak: doodle pojok & gembok ----------

st.markdown(f"""
<style>
.deco {{
    position: fixed; width: 210px; height: 210px; z-index: -1; pointer-events: none;
    background-repeat: no-repeat; background-size: contain;
}}
.deco.tl {{ top: 8px; left: 8px; background-image: url("{URI_TL}"); transform-origin: top left; animation: sway 7s ease-in-out infinite; }}
.deco.tr {{ top: 8px; right: 8px; background-image: url("{URI_TR}"); animation: floaty 6s ease-in-out infinite; }}
.deco.bl {{ bottom: 8px; left: 8px; background-image: url("{URI_BL}"); animation: floaty 7s ease-in-out infinite 1s; }}
.deco.br {{ bottom: 8px; right: 8px; background-image: url("{URI_BR}"); transform-origin: bottom right; animation: sway 8s ease-in-out infinite 0.5s; }}

.padlock {{
    position: relative; z-index: 3; width: 100px; height: 114px; margin: 0 auto -16px auto;
    background-image: url("{URI_LOCK}"); background-repeat: no-repeat; background-size: contain; background-position: center;
    filter: drop-shadow(0 6px 6px rgba(181, 84, 111, 0.25)); animation: floaty 4s ease-in-out infinite;
}}
.lockico {{ display: inline-block; width: 44px; height: 52px; background-repeat: no-repeat; background-size: contain; background-position: center; }}
.lockico.closed {{ background-image: url("{URI_CLOSED}"); }}
.lockico.open {{ background-image: url("{URI_OPEN}"); }}

@keyframes sway {{ 0%, 100% {{ transform: rotate(-2.5deg); }} 50% {{ transform: rotate(2.5deg); }} }}
@keyframes floaty {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-8px); }} }}
@keyframes wiggle {{ 0%, 100% {{ transform: rotate(-14deg); }} 50% {{ transform: rotate(-4deg); }} }}

@media (max-width: 760px) {{ .deco {{ width: 110px; height: 110px; opacity: 0.5; }} }}
@media (prefers-reduced-motion: reduce) {{ .deco, .padlock, .hero .bow {{ animation: none; }} }}
</style>
<div class="deco tl"></div><div class="deco tr"></div><div class="deco bl"></div><div class="deco br"></div>
""", unsafe_allow_html=True)


# ---------- Fungsi kriptografi ----------

def buat_kunci(password):
    # password -> kunci 32 byte (AES-256)
    return hashlib.sha256(password.encode()).digest()

def enkripsi_video(data, nama, password):
    sha = hashlib.sha256(data).hexdigest()           # sidik jari video asli
    isi = nama.encode() + b"\x00" + sha.encode() + data
    iv = get_random_bytes(16)                         # nilai acak
    cipher = AES.new(buat_kunci(password), AES.MODE_CBC, iv)
    return iv + cipher.encrypt(pad(isi, AES.block_size)), sha

def dekripsi_video(data, password):
    iv, isi = data[:16], data[16:]
    cipher = AES.new(buat_kunci(password), AES.MODE_CBC, iv)
    plain = unpad(cipher.decrypt(isi), AES.block_size)
    nama, sisa = plain.split(b"\x00", 1)
    sha_asli = sisa[:64].decode()
    video = sisa[64:]
    if hashlib.sha256(video).hexdigest() != sha_asli:
        raise ValueError("Integritas tidak cocok")
    return nama.decode(), video, sha_asli

def visualisasi_noise(data):
    # ubah 64 KB pertama data terenkripsi jadi gambar 256x256
    n = 256 * 256
    potong = data[:n].ljust(n, b"\x00")
    return np.frombuffer(potong, dtype=np.uint8).reshape(256, 256)

def ukuran(b):
    return f"{b / (1024 * 1024):.2f} MB"

def kv_html(baris):
    isi = "".join(f'<div class="kv"><span>{k}</span><b>{v}</b></div>' for k, v in baris)
    return f'<div class="kvbox">{isi}</div>'

def lock_badge(terbuka, teks):
    kelas = "open" if terbuka else "closed"
    return f'<div class="lockrow"><span class="lockico {kelas}"></span><span class="txt">{teks}</span></div>'


# ---------- Header ----------

st.markdown("""
<div class="hero">
<span class="clip">📎</span><span class="bow">🎀</span>
<div class="padlock"></div>
<div class="letter">
<div class="title">CryptoSafe Video</div>
<div class="sub">kunci rahasia untuk videomu ♡<br>Tugas Besar Kriptografi</div>
<span class="sticker">AES-256 ✿ Mode CBC ✿ Video</span>
</div>
</div>
<div class="divider">✿ ❀ ✿</div>
<div class="feat">
<div class="card"><b>terkunci rapat</b><span>Video diacak dengan AES-256 memakai kunci dari passwordmu.</span></div>
<div class="card"><b>utuh &amp; terverifikasi</b><span>Sidik jari SHA-256 dicek lagi saat dekripsi.</span></div>
<div class="card"><b>diproses lokal</b><span>Video diolah di komputer yang menjalankan aplikasi ini.</span></div>
</div>
""", unsafe_allow_html=True)

tab_enk, tab_dek, tab_info = st.tabs(["Enkripsi Video", "Dekripsi Video", "Info"])

# ---------- Tab Enkripsi ----------

with tab_enk:
    video = st.file_uploader(
        "Pilih video yang akan dienkripsi",
        type=["mp4", "mov", "avi", "mkv", "webm"],
        key="up_enk",
    )
    pw1 = st.text_input("Password (kunci)", type="password", key="pw1")
    if video is not None:
        st.caption("Pratinjau video asli:")
        st.video(video)

    if st.button("Enkripsi Video", key="btn_enk"):
        if video is not None and pw1:
            mulai = time.perf_counter()
            data = video.getvalue()
            hasil, sha = enkripsi_video(data, video.name, pw1)
            durasi = time.perf_counter() - mulai
            st.session_state["enk"] = {
                "hasil": hasil, "nama": video.name + ".enc",
                "sha": sha, "asli": len(data), "durasi": durasi,
            }
        else:
            st.warning("Pilih video dan isi password terlebih dahulu.")

    if "enk" in st.session_state:
        h = st.session_state["enk"]
        st.markdown(lock_badge(False, "video terkunci rapat"), unsafe_allow_html=True)
        st.success("Video berhasil dienkripsi.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Ukuran asli", ukuran(h["asli"]))
        c2.metric("Ukuran terenkripsi", ukuran(len(h["hasil"])))
        c3.metric("Waktu proses", f'{h["durasi"]:.2f} dtk')
        st.caption("SHA-256 video asli:")
        st.code(h["sha"], language=None)
        st.image(
            visualisasi_noise(h["hasil"]),
            caption="Visualisasi 64 KB pertama data terenkripsi (tampak seperti noise acak)",
        )
        with st.expander("Detail teknis enkripsi"):
            st.markdown(kv_html([
                ("Algoritma", "AES-256 mode CBC"),
                ("Panjang kunci", "256 bit (32 byte), dari SHA-256 password"),
                ("IV acak (16 byte)", h["hasil"][:16].hex()),
                ("Padding", "PKCS7, blok 16 byte"),
                ("Jumlah blok AES", str((len(h["hasil"]) - 16) // 16)),
                ("Isi file .enc", "IV + (nama file, SHA-256, video) terenkripsi"),
            ]), unsafe_allow_html=True)
        st.download_button("Unduh file terenkripsi (.enc)", h["hasil"],
                           file_name=h["nama"], key="dl_enk")

# ---------- Tab Dekripsi ----------

with tab_dek:
    enc = st.file_uploader("Pilih file terenkripsi (.enc)", type=["enc"], key="up_dek")
    pw2 = st.text_input("Password (kunci)", type="password", key="pw2")

    if st.button("Dekripsi Video", key="btn_dek"):
        if enc is not None and pw2:
            try:
                mulai = time.perf_counter()
                nama, video_asli, sha_asli = dekripsi_video(enc.getvalue(), pw2)
                durasi = time.perf_counter() - mulai
                st.session_state["dek"] = {
                    "video": video_asli, "nama": nama,
                    "sha": sha_asli, "durasi": durasi,
                }
            except Exception:
                st.session_state.pop("dek", None)
                st.error("Gagal dekripsi. Password salah atau file tidak valid.")
        else:
            st.warning("Pilih file .enc dan isi password terlebih dahulu.")

    if "dek" in st.session_state:
        h = st.session_state["dek"]
        st.markdown(lock_badge(True, "video terbuka kembali"), unsafe_allow_html=True)
        st.success("Video berhasil didekripsi. SHA-256 cocok, video kembali utuh.")
        st.video(h["video"])
        st.caption(f'Waktu proses: {h["durasi"]:.2f} detik • SHA-256 hasil dekripsi:')
        st.code(h["sha"], language=None)
        with st.expander("Detail teknis dekripsi"):
            st.markdown(kv_html([
                ("Nama file asli", escape(h["nama"])),
                ("Ukuran video", ukuran(len(h["video"]))),
                ("Verifikasi integritas", "SHA-256 cocok"),
                ("Algoritma", "AES-256 mode CBC"),
            ]), unsafe_allow_html=True)
        st.download_button("Unduh video hasil dekripsi", h["video"],
                           file_name=h["nama"], key="dl_dek")

# ---------- Tab Info ----------

with tab_info:
    st.markdown("""
<div class="sec">tentang aplikasi</div>
<div class="para">CryptoSafe Video adalah aplikasi untuk mengunci (enkripsi) dan membuka (dekripsi) file video dengan algoritma AES-256. Video diubah menjadi file .enc yang tidak bisa diputar, dan hanya bisa dikembalikan dengan password yang sama.</div>
<div class="sec">cara pakai</div>
<div class="steps">
<div class="step"><i>1</i><div><b>Unggah video</b><span>Di tab Enkripsi Video, pilih file video (mp4, mov, avi, mkv, atau webm).</span></div></div>
<div class="step"><i>2</i><div><b>Isi password</b><span>Password ini menjadi kuncinya. Ingat baik-baik, karena tanpa password yang sama video tidak bisa dibuka.</span></div></div>
<div class="step"><i>3</i><div><b>Enkripsi dan unduh</b><span>Klik Enkripsi Video, lalu unduh file .enc hasilnya.</span></div></div>
<div class="step"><i>4</i><div><b>Buka kembali</b><span>Di tab Dekripsi Video, unggah file .enc, isi password yang sama, lalu klik Dekripsi Video.</span></div></div>
</div>
<div class="sec">alur enkripsi</div>
<div class="flow"><span class="pill">password</span><span class="arr">→</span><span class="pill">SHA-256</span><span class="arr">→</span><span class="pill">kunci 256 bit</span></div>
<div class="flow"><span class="pill">video + nama + sidik jari</span><span class="arr">→</span><span class="pill">AES-256 CBC + IV acak</span><span class="arr">→</span><span class="pill">file .enc</span></div>
<div class="sec">istilah penting</div>
""", unsafe_allow_html=True)

    st.markdown(kv_html([
        ("AES", "Algoritma enkripsi simetris standar. Mengacak data per blok 16 byte."),
        ("Kunci 256 bit", "Panjang kunci AES. Semakin panjang, semakin sulit ditebak."),
        ("Mode CBC", "Tiap blok dicampur dengan blok sebelumnya, jadi pola berulang tidak terlihat."),
        ("IV", "Nilai acak 16 byte supaya hasil selalu berbeda walau video dan password sama."),
        ("Padding PKCS7", "Byte pengisi supaya panjang data pas kelipatan 16."),
        ("SHA-256", "Fungsi hash. Dipakai mengubah password jadi kunci dan membuat sidik jari video."),
    ]), unsafe_allow_html=True)

    st.markdown("""
<div class="sec">catatan keamanan</div>
<div class="note"><b>Kekuatan bergantung pada password.</b> Password pendek atau mudah ditebak melemahkan enkripsi, seberapa kuat pun AES-nya.<br><b>Pengembangan lanjutan:</b> password sebaiknya diubah jadi kunci dengan PBKDF2, scrypt, atau Argon2 (bukan SHA-256 saja), dan mode AES-GCM bisa dipakai karena otomatis mendeteksi data yang diubah.<br><b>Ukuran video:</b> seluruh file diproses di memori, jadi cocok untuk video pendek.</div>
<div class="sec">spesifikasi</div>
""", unsafe_allow_html=True)

    st.markdown(kv_html([
        ("Bahasa", "Python 3"),
        ("Library", "pycryptodome, Streamlit, NumPy"),
        ("Algoritma", "AES-256 mode CBC, SHA-256"),
        ("Format video", "MP4, MOV, AVI, MKV, WEBM"),
        ("Batas ukuran", "200 MB per file (bawaan Streamlit)"),
    ]), unsafe_allow_html=True)

st.markdown('<div class="footer">made with love ♡ Tugas Besar Kriptografi</div>',
            unsafe_allow_html=True)