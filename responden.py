import base64
from datetime import datetime
import io
import os
from pathlib import Path
import time
from PIL import Image
import streamlit as st
from supabase import Client, create_client


def cari_logo_bnn() -> str | None:
    base_dir = Path(__file__).resolve().parent
    kandidat_relatif = [
        "logo_bnn.png",
        "logo_bnn.jpg",
        "logo_bnn.jpeg",
        "bnn.png",
        "bnn.jpg",
        "logo.png",
        "logo.jpg",
        "assets/logo_bnn.png",
        "assets/bnn.png",
        "assets/logo.png",
        "images/logo_bnn.png",
        "images/bnn.png",
    ]
    for rel in kandidat_relatif:
        p = base_dir / rel
        if p.exists() and p.is_file():
            return str(p)

    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
        for p in base_dir.rglob(ext):
            nama_file = p.stem.lower()
            if "bnn" in nama_file or "logo" in nama_file:
                return str(p)
    return None


@st.cache_data
def muat_logo_base64() -> tuple[str | None, str]:
    logo_path = cari_logo_bnn()
    if not logo_path:
        return None, "png"
    ext = Path(logo_path).suffix.lower().lstrip(".")
    mime_ext = "jpeg" if ext == "jpg" else (ext or "png")
    try:
        with open(logo_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return encoded, mime_ext
    except Exception:
        return None, "png"


def muat_ikon_bnn():
    b64_img, _ = muat_logo_base64()
    if b64_img:
        try:
            raw_bytes = base64.b64decode(b64_img)
            return Image.open(io.BytesIO(raw_bytes))
        except Exception:
            pass
    logo_path = cari_logo_bnn()
    if logo_path:
        return logo_path
    return "https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png"


def muat_avatar_admin_bnn():
    b64_img, mime_ext = muat_logo_base64()
    if b64_img:
        return f"data:image/{mime_ext};base64,{b64_img}"
    logo_path = cari_logo_bnn()
    if logo_path:
        return logo_path
    return "https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png"


ikon_bnn_app = muat_ikon_bnn()
avatar_admin_bnn = muat_avatar_admin_bnn()

st.set_page_config(
    page_title="SIGAP BNNP DIY - Responden",
    page_icon=ikon_bnn_app,
    layout="wide",
    initial_sidebar_state="expanded",
)


def baca_secret(nama: str, fallback: str) -> str:
    try:
        if nama in st.secrets and st.secrets[nama]:
            return str(st.secrets[nama]).strip()
    except Exception:
        pass
    return os.getenv(nama, fallback).strip()


SUPABASE_URL = baca_secret("SUPABASE_URL", "https://dgtsaqfwluqpjvohhxar.supabase.co")
SUPABASE_KEY = baca_secret("SUPABASE_KEY", "sb_publishable_AKg2-10-p2l06c6-2Q2Szg_ECnSWafa")


@st.cache_resource
def init_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()

st.markdown(
    """
<style>
    .stApp,
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.28) 0%, transparent 38%),
            radial-gradient(circle at 88% 82%, rgba(37, 99, 235, 0.42) 0%, transparent 45%),
            linear-gradient(135deg, #071936 0%, #123b7a 48%, #1d5ec4 100%) !important;
        min-height: 100vh;
    }
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        inset: 0;
        background-image:
            radial-gradient(circle at 78% 15%, rgba(255, 255, 255, 0.08) 0 140px, transparent 141px),
            radial-gradient(circle at 18% 85%, rgba(125, 211, 252, 0.12) 0 190px, transparent 191px);
        pointer-events: none;
        z-index: 0;
    }
    [data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #061630 0%, #0b244a 100%) !important;
        border-right: 1px solid rgba(147, 197, 253, 0.22);
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #f8fafc !important;
    }
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] button * {
        background: linear-gradient(135deg, #134074 0%, #1d5ca3 100%) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: #60a5fa !important;
    }
    [data-testid="stSidebar"] button {
        border: 1px solid #60a5fa !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] button:hover,
    [data-testid="stSidebar"] button:hover * {
        background: linear-gradient(135deg, #1d5ca3 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: #93c5fd !important;
    }
    .header-banner {
        background: linear-gradient(135deg, rgba(6, 20, 44, 0.92) 0%, rgba(15, 44, 82, 0.92) 60%, rgba(25, 71, 125, 0.9) 100%);
        padding: 1.35rem 1.85rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(147, 197, 253, 0.25);
        border-bottom: 4px solid #38bdf8;
        box-shadow: 0 14px 32px rgba(3, 12, 28, 0.35);
        display: flex;
        align-items: center;
        gap: 20px;
        position: relative;
        z-index: 1;
    }
    .header-banner img.bnn-logo {
        width: 112px;
        height: 112px;
        object-fit: contain;
        flex-shrink: 0;
        filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.35));
    }
    .header-banner-text {
        display: flex;
        flex-direction: column;
        gap: 0px;
    }
    .header-banner h1 {
        margin: 0;
        font-size: 2.15rem;
        font-weight: 800;
        letter-spacing: 0.4px;
        line-height: 1.08;
        color: #ffffff;
    }
    .header-subtitle {
        margin: 0;
        color: #e2e8f0;
        font-size: 1.12rem;
        font-weight: 500;
        line-height: 1.2;
    }
    .header-address {
        margin: 3px 0 0 0;
        color: #cbd5e1;
        font-size: 0.86rem;
        line-height: 1.25;
    }
    .header-contacts {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 16px;
        margin-top: 4px;
        color: #f8fafc;
        font-size: 0.86rem;
        line-height: 1.25;
    }
    .contact-item {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(255, 255, 255, 0.1);
        padding: 2px 10px;
        border-radius: 999px;
    }
    .auth-shell {
        position: relative;
        z-index: 1;
    }
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.97);
        padding: 1.55rem 1.65rem;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.55);
        border-top: 5px solid #1d5ec4;
        box-shadow: 0 18px 40px rgba(4, 15, 36, 0.35);
    }
    .auth-kicker {
        display: inline-block;
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #ffffff;
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%);
        padding: 3px 11px;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .auth-title-light {
        color: #ffffff !important;
        margin-top: 0 !important;
    }
    .auth-desc {
        color: #dbeafe;
        font-size: 0.9rem;
        margin-top: -0.25rem;
        margin-bottom: 0.95rem;
    }
    div[data-baseweb="tab-list"] {
        display: flex !important;
        flex-direction: row !important;
        gap: 12px !important;
        background: transparent !important;
        border-bottom: none !important;
        margin-bottom: 1.2rem !important;
        padding: 4px 0 !important;
    }
    div[data-baseweb="tab-border"] {
        display: none !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #ef4444 !important;
        height: 4px !important;
        border-radius: 999px !important;
    }
    button[data-baseweb="tab"] {
        background-color: rgba(255, 255, 255, 0.92) !important;
        border: 1.5px solid rgba(15, 23, 42, 0.25) !important;
        border-radius: 10px !important;
        padding: 0.72rem 1.35rem !important;
        box-shadow: 0 4px 12px rgba(2, 10, 24, 0.18) !important;
        transition: all 0.16s ease !important;
    }
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span,
    button[data-baseweb="tab"] div {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
    }
    button[data-baseweb="tab"]:hover {
        background-color: rgba(15, 23, 42, 0.45) !important;
        border-color: rgba(255, 255, 255, 0.55) !important;
    }
    button[data-baseweb="tab"]:hover p,
    button[data-baseweb="tab"]:hover span,
    button[data-baseweb="tab"]:hover div {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: rgba(255, 255, 255, 0.16) !important;
        border: 1.5px solid rgba(239, 68, 68, 0.75) !important;
        border-bottom: 4px solid #ef4444 !important;
        box-shadow: 0 8px 20px rgba(2, 12, 28, 0.28) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span,
    button[data-baseweb="tab"][aria-selected="true"] div {
        color: #ef4444 !important;
        -webkit-text-fill-color: #ef4444 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"]:hover {
        background: rgba(15, 23, 42, 0.35) !important;
        border-bottom: 4px solid #ef4444 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"]:hover p,
    button[data-baseweb="tab"][aria-selected="true"]:hover span,
    button[data-baseweb="tab"][aria-selected="true"]:hover div {
        color: #ef4444 !important;
        -webkit-text-fill-color: #ef4444 !important;
    }
    [data-testid="stTabPanel"] h2,
    [data-testid="stTabPanel"] h3 {
        color: #ffffff !important;
        font-weight: 700;
    }
    [data-testid="stTabPanel"] p,
    [data-testid="stTabPanel"] label,
    [data-testid="stTabPanel"] [data-testid="stWidgetLabel"] p,
    [data-testid="stTabPanel"] [data-testid="stMarkdownContainer"] p {
        color: #f8fafc !important;
    }
    .info-box-dark {
        background: #082042;
        border: 1px solid #38bdf8;
        border-left: 5px solid #38bdf8;
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        color: #ffffff;
        font-size: 0.98rem;
        font-weight: 500;
        margin: 0.5rem 0 1rem 0;
    }
    .riwayat-card {
        background: rgba(6, 22, 48, 0.88);
        border: 1px solid rgba(125, 211, 252, 0.35);
        border-left: 5px solid #38bdf8;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        color: #ffffff;
    }
    .riwayat-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 0.35rem;
    }
    .riwayat-badge {
        display: inline-block;
        padding: 3px 11px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 700;
        color: #ffffff;
        background: #0284c7;
    }
    [data-testid="stRadio"] > div[role="radiogroup"] label {
        background: rgba(7, 25, 54, 0.55);
        border: 1px solid rgba(147, 197, 253, 0.25);
        border-radius: 8px;
        padding: 4px 10px;
        margin-right: 6px;
    }
    [data-testid="stRadio"] > div[role="radiogroup"] label p {
        color: #ffffff !important;
        font-weight: 500;
    }
    [data-testid="stSelectbox"] > div > div {
        background-color: #ffffff !important;
        color: #0f2c52 !important;
        border-radius: 8px;
    }
    [data-testid="stSelectbox"] > div > div * {
        color: #0f2c52 !important;
    }
    [data-testid="stChatMessageAvatarAssistant"] img {
        object-fit: contain !important;
        background-color: #ffffff !important;
        padding: 2px !important;
        border-radius: 50% !important;
    }
    .stButton>button[kind="primary"] {
        background: linear-gradient(135deg, #1d4ed8 0%, #0284c7 100%);
        color: #ffffff;
        border: none;
        border-radius: 9px;
        font-weight: 600;
        padding: 0.58rem 1rem;
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.35);
    }
    .stButton>button[kind="primary"]:hover {
        background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%);
    }
    .stButton>button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.94);
        color: #0f2c52;
        border: 1px solid rgba(255, 255, 255, 0.7);
        border-radius: 9px;
        font-weight: 600;
    }
    .stButton>button[kind="secondary"]:hover {
        background: #ffffff;
        color: #1d4ed8;
    }
    .auth-footer {
        margin-top: 0.85rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


def tampilkan_banner():
    b64_img, mime_ext = muat_logo_base64()
    if b64_img:
        logo_html = f'<img class="bnn-logo" src="data:image/{mime_ext};base64,{b64_img}" alt="Logo BNN">'
    else:
        logo_html = '<img class="bnn-logo" src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png" alt="Logo BNN">'

    icon_telp = """
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#93c5fd" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
    </svg>
    """

    icon_wa = """
    <svg width="14" height="14" viewBox="0 0 24 24" fill="#25D366" aria-hidden="true">
        <path d="M20.52 3.48A11.82 11.82 0 0 0 12.04 0C5.46 0 .1 5.36.1 11.94c0 2.1.55 4.15 1.6 5.96L0 24l6.27-1.64a11.9 11.9 0 0 0 5.77 1.47h.01c6.58 0 11.94-5.36 11.94-11.94 0-3.19-1.24-6.19-3.47-8.41zm-8.47 18.33h-.01a9.9 9.9 0 0 1-5.05-1.38l-.36-.21-3.72.98.99-3.63-.24-.37a9.88 9.88 0 0 1-1.52-5.26C2.14 6.48 6.58 2.04 12.05 2.04c2.64 0 5.13 1.03 7 2.9a9.84 9.84 0 0 1 2.9 7c0 5.47-4.44 9.87-9.9 9.87zm5.43-7.4c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.05 1.02-1.05 2.5s1.07 2.9 1.22 3.1c.15.2 2.11 3.22 5.11 4.52.71.31 1.27.49 1.7.63.72.23 1.37.2 1.89.12.58-.09 1.76-.72 2.01-1.41.25-.69.25-1.29.17-1.41-.07-.12-.27-.2-.57-.35z"/>
    </svg>
    """

    st.markdown(
        f"""
    <div class="header-banner">
        {logo_html}
        <div class="header-banner-text">
            <h1>SIGAP BNNP DIY</h1>
            <p class="header-subtitle">Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY</p>
            <p class="header-address">Jalan Brigjen Katamso (Komplek Perkantoran Selatan Purawisata), Mergangsan, Yogyakarta 55165</p>
            <div class="header-contacts">
                <span class="contact-item">{icon_telp}<span>(0274) 385-378</span></span>
                <span class="contact-item">{icon_wa}<span>085-200-800-300</span></span>
            </div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def simpan_sesi_responden(user_data: dict):
    st.session_state["responden_data"] = user_data
    st.session_state["is_logged_in"] = True
    st.session_state["just_logged_out"] = False
    nik_val = str(user_data.get("nik") or "").strip()
    if nik_val:
        try:
            st.query_params["nik"] = nik_val
        except Exception:
            pass


def logout_responden():
    st.session_state["just_logged_out"] = True
    st.session_state["is_logged_in"] = False
    st.session_state["responden_data"] = None
    st.session_state["auth_mode"] = "login"
    st.session_state.pop("hasil_skrining_terakhir", None)
    try:
        if "nik" in st.query_params:
            del st.query_params["nik"]
    except Exception:
        pass


def pulihkan_sesi_responden():
    if st.session_state.get("is_logged_in") and st.session_state.get("responden_data"):
        return
    if st.session_state.get("just_logged_out"):
        return
    try:
        nik_qp = str(st.query_params.get("nik") or "").strip()
    except Exception:
        nik_qp = ""
    if nik_qp and len(nik_qp) == 16 and nik_qp.isdigit():
        try:
            res = supabase.table("responden").select("*").eq("nik", nik_qp).execute()
            if res.data:
                st.session_state["responden_data"] = res.data[0]
                st.session_state["is_logged_in"] = True
        except Exception:
            pass


if "is_logged_in" not in st.session_state:
    st.session_state.is_logged_in = False
if "responden_data" not in st.session_state:
    st.session_state.responden_data = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"
if "just_logged_out" not in st.session_state:
    st.session_state.just_logged_out = False

pulihkan_sesi_responden()


def tampilkan_halaman_auth():
    tampilkan_banner()

    _, col_tengah, _ = st.columns([1, 1.35, 1])

    with col_tengah:
        st.markdown("<div class='auth-shell'>", unsafe_allow_html=True)
        if st.session_state.auth_mode == "login":
            st.markdown("<div class='auth-kicker'>Portal Layanan Peserta</div>", unsafe_allow_html=True)
            st.markdown("<h3 class='auth-title-light'>Masuk Portal Skrining</h3>", unsafe_allow_html=True)
            st.markdown(
                "<div class='auth-desc'>Masukkan NIK dan kata sandi untuk mengisi skrining mandiri serta berkonsultasi.</div>",
                unsafe_allow_html=True,
            )
            with st.form("form_login_responden"):
                nik_login = st.text_input("NIK (16 Digit)", max_chars=16, placeholder="Masukkan NIK Anda")
                password_login = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi")
                submit_login = st.form_submit_button("Masuk", use_container_width=True, type="primary")

                if submit_login:
                    if not nik_login or not password_login:
                        st.warning("Harap isi NIK dan Kata Sandi.")
                    else:
                        try:
                            res = (
                                supabase.table("responden")
                                .select("*")
                                .eq("nik", nik_login.strip())
                                .eq("password", password_login)
                                .execute()
                            )
                            if res.data:
                                simpan_sesi_responden(res.data[0])
                                st.success("Login berhasil! Mengalihkan...")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("NIK atau Kata Sandi tidak sesuai.")
                        except Exception as e:
                            st.error(f"Terjadi kesalahan koneksi database: {e}")

            st.markdown("<div class='auth-footer'>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Lupa Kata Sandi?", use_container_width=True):
                    st.session_state.auth_mode = "lupa_sandi"
                    st.rerun()
            with c2:
                if st.button("Belum punya akun? Daftar", use_container_width=True):
                    st.session_state.auth_mode = "daftar"
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        elif st.session_state.auth_mode == "daftar":
            st.markdown("<div class='auth-kicker'>Registrasi Peserta Baru</div>", unsafe_allow_html=True)
            st.markdown("<h3 class='auth-title-light'>Daftar Akun Baru</h3>", unsafe_allow_html=True)
            st.markdown(
                "<div class='auth-desc'>Lengkapi data identitas untuk membuat akun layanan skrining BNNP DIY.</div>",
                unsafe_allow_html=True,
            )
            with st.form("form_daftar_responden"):
                nama = st.text_input("Nama Lengkap", placeholder="Contoh: Raja Jatmiko")
                nik = st.text_input("NIK (16 Digit)", max_chars=16, placeholder="3402xxxxxxxxxxxx")
                no_hp = st.text_input("No. HP / WhatsApp", placeholder="08xxxxxxxxxx")
                alamat = st.text_area("Alamat Lengkap", placeholder="Contoh: Kotagede Yogyakarta")
                password = st.text_input("Buat Kata Sandi", type="password")
                konfirmasi = st.text_input("Konfirmasi Kata Sandi", type="password")
                submit_daftar = st.form_submit_button("Daftar Sekarang", use_container_width=True, type="primary")

                if submit_daftar:
                    if not all([nama, nik, no_hp, alamat, password]):
                        st.warning("Semua kolom wajib diisi.")
                    elif len(nik.strip()) != 16 or not nik.strip().isdigit():
                        st.warning("NIK harus terdiri dari 16 digit angka.")
                    elif password != konfirmasi:
                        st.error("Konfirmasi kata sandi tidak cocok.")
                    else:
                        try:
                            cek = supabase.table("responden").select("nik").eq("nik", nik.strip()).execute()
                            if cek.data:
                                st.error("NIK sudah terdaftar. Silakan masuk menggunakan akun Anda.")
                            else:
                                payload = {
                                    "nama": nama.strip(),
                                    "nik": nik.strip(),
                                    "no_hp": no_hp.strip(),
                                    "alamat": alamat.strip(),
                                    "password": password,
                                }
                                supabase.table("responden").insert(payload).execute()
                                st.success("Pendaftaran berhasil! Silakan masuk.")
                                st.session_state.auth_mode = "login"
                                time.sleep(0.8)
                                st.rerun()
                        except Exception as e:
                            st.error(f"Gagal mendaftar: {e}")

            st.markdown("<div class='auth-footer'>", unsafe_allow_html=True)
            if st.button("← Kembali ke Halaman Masuk", use_container_width=True):
                st.session_state.auth_mode = "login"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        elif st.session_state.auth_mode == "lupa_sandi":
            st.markdown("<div class='auth-kicker'>Pemulihan Akun</div>", unsafe_allow_html=True)
            st.markdown("<h3 class='auth-title-light'>Reset Kata Sandi</h3>", unsafe_allow_html=True)
            st.markdown(
                "<div class='auth-desc'>Verifikasi NIK dan nomor HP terdaftar untuk mengatur ulang kata sandi.</div>",
                unsafe_allow_html=True,
            )
            with st.form("form_lupa_sandi"):
                nik_reset = st.text_input("NIK Terdaftar", max_chars=16)
                hp_reset = st.text_input("No. HP Terdaftar")
                sandi_baru = st.text_input("Kata Sandi Baru", type="password")
                submit_reset = st.form_submit_button("Simpan Kata Sandi Baru", use_container_width=True, type="primary")

                if submit_reset:
                    if not all([nik_reset, hp_reset, sandi_baru]):
                        st.warning("Lengkapi semua data verifikasi.")
                    else:
                        try:
                            cek = (
                                supabase.table("responden")
                                .select("*")
                                .eq("nik", nik_reset.strip())
                                .eq("no_hp", hp_reset.strip())
                                .execute()
                            )
                            if cek.data:
                                supabase.table("responden").update({"password": sandi_baru}).eq(
                                    "nik", nik_reset.strip()
                                ).execute()
                                st.success("Kata sandi berhasil diperbarui. Silakan masuk.")
                                st.session_state.auth_mode = "login"
                                time.sleep(0.8)
                                st.rerun()
                            else:
                                st.error("Data NIK dan No. HP tidak cocok.")
                        except Exception as e:
                            st.error(f"Gagal memperbarui kata sandi: {e}")

            st.markdown("<div class='auth-footer'>", unsafe_allow_html=True)
            if st.button("← Kembali ke Halaman Masuk", use_container_width=True):
                st.session_state.auth_mode = "login"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def tampilkan_dashboard_responden():
    user = st.session_state.responden_data
    simpan_sesi_responden(user)

    with st.sidebar:
        st.markdown("### Informasi Peserta")
        st.write(f"**Nama:** {user.get('nama', '-')}")
        st.write(f"**NIK:** {user.get('nik', '-')}")
        st.write(f"**No. HP:** {user.get('no_hp', '-')}")
        st.write(f"**Alamat:** {user.get('alamat', '-')}")
        st.divider()

        if st.button("Keluar / Logout", use_container_width=True, key="btn_logout_responden"):
            logout_responden()
            st.rerun()

    tampilkan_banner()

    tab_skrining, tab_riwayat, tab_konsultasi = st.tabs(
        [
            "📋 Skrining",
            "📜 Riwayat Hasil",
            "💬 Konsultasi",
        ]
    )

    with tab_skrining:
        total_score = 0

        st.subheader("Riwayat Penggunaan Zat")
        st.markdown(
            "<div class='info-box-dark'>ℹ️ Pernahkah anda menggunakan zat berikut (di luar alasan medis)?</div>",
            unsafe_allow_html=True,
        )

        list_zat = [
            "Tembakau",
            "Minuman Beralkohol",
            "Kanabis (Ganja)",
            "Kokain",
            "Stimulan (Shabu/Ekstasi)",
            "Inhalansia (Lem/Tiner)",
            "Sedativa (Obat Tidur)",
            "Halusinogens",
        ]

        answers_b1 = []
        cols_riwayat = st.columns(4)
        for i, zat in enumerate(list_zat):
            with cols_riwayat[i % 4]:
                ans = st.radio(f"{zat}?", ("Ya", "Tidak"), index=1, key=f"b1_{i}")
                answers_b1.append(ans)
                if ans == "Ya":
                    total_score += 1

        st.divider()

        st.subheader("Frekuensi Penggunaan (3 Bulan Terakhir)")

        freq_map = {
            "Tidak Pernah": 0,
            "1-2x": 2,
            "Tiap Bulan": 3,
            "Tiap Minggu": 4,
            "Hampir Selalu": 6,
        }

        ada_zat_aktif = False
        for i, zat in enumerate(list_zat):
            if answers_b1[i] == "Ya":
                ada_zat_aktif = True
                freq_ans = st.selectbox(
                    f"Seberapa sering menggunakan {zat}?",
                    list(freq_map.keys()),
                    key=f"b2_{i}",
                )
                total_score += freq_map[freq_ans]

        if not ada_zat_aktif:
            st.markdown(
                "<p style='color:#e2e8f0; font-style:italic;'>Pilih 'Ya' pada daftar di atas untuk mengisi frekuensi.</p>",
                unsafe_allow_html=True,
            )

        st.divider()

        st.subheader("Dampak dan Masalah")

        questions_b3 = [
            "Berdampak pada kesehatan, sosial, hukum, atau keuangan?",
            "Merasa sakit jika tidak menggunakan zat tersebut?",
            "Orang terdekat mengeluhkan perubahan sifat anda?",
            "Membawa/menyimpan zat di tempat berisiko tinggi?",
            "Pernah terjerat pidana masalah narkotika?",
            "Uang habis untuk zat dibanding kebutuhan pokok?",
        ]

        for i, q in enumerate(questions_b3):
            ans_b3 = st.radio(f"{i+1}. {q}", ("Ya", "Tidak"), index=1, key=f"b3_{i}")
            if ans_b3 == "Ya":
                total_score += 1

        st.divider()

        if st.button("Analisis Hasil Skrining", type="primary", use_container_width=True):
            nama_resp = user.get("nama", "")
            nik_resp = user.get("nik", "")
            hp_resp = user.get("no_hp", "")
            alamat_resp = user.get("alamat", "")

            if not (nama_resp and nik_resp and hp_resp and alamat_resp):
                st.error("⚠️ Data Belum Lengkap! Mohon lengkapi profil responden terlebih dahulu.")
            else:
                if total_score <= 3:
                    kat = "Risiko Rendah"
                    msg = (
                        "Hasil skrining menunjukkan adanya risiko ringan terkait penggunaan zat. "
                        "Disarankan untuk mendapatkan edukasi, pemantauan, dan intervensi awal guna "
                        "mencegah peningkatan risiko penggunaan zat."
                    )
                    icon_func = st.success
                elif 4 <= total_score <= 26:
                    kat = "Risiko Sedang"
                    msg = (
                        "Hasil skrining menunjukkan adanya risiko sedang terkait penggunaan zat. "
                        "Disarankan untuk mendapatkan asesmen lebih lanjut dan intervensi rehabilitasi "
                        "sesuai kebutuhan guna mendukung perubahan perilaku dan mencegah risiko "
                        "penggunaan zat berlanjut di Klinik Seger Waras BNNP D.I.Yogyakarta"
                    )
                    icon_func = st.warning
                else:
                    kat = "Risiko Tinggi"
                    msg = (
                        "Hasil skrining menunjukkan adanya risiko berat terkait penggunaan zat. "
                        "Disarankan untuk mendapatkan asesmen komprehensif dan penanganan rehabilitasi "
                        "yang lebih intensif sesuai kebutuhan, termasuk evaluasi medis dan psikososial "
                        "di Klinik Seger Waras BNNP D.I.Yogyakarta."
                    )
                    icon_func = st.error

                st.subheader(f"Hasil Analisis: {nama_resp}")
                icon_func(f"**Total Skor: {total_score}**\n\nKategori: **{kat}**\n\n{msg}")

                data_simpan = {
                    "nama": nama_resp,
                    "alamat": alamat_resp,
                    "nik": nik_resp,
                    "no_hp": hp_resp,
                    "skor": total_score,
                    "kategori": kat,
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }

                try:
                    supabase.table("hasil_skrining").insert(data_simpan).execute()
                    st.markdown(
                        "<div class='info-box-dark'>✅ Data hasil skrining telah berhasil disimpan.</div>",
                        unsafe_allow_html=True,
                    )
                except Exception as e:
                    st.error(f"Gagal menyimpan ke database: {e}")

    with tab_riwayat:
        st.subheader("Riwayat Hasil Skrining Anda")

        try:
            riwayat_skrining = (
                supabase.table("hasil_skrining")
                .select("tanggal, skor, kategori, nama, alamat")
                .eq("nik", user.get("nik"))
                .order("tanggal", desc=True)
                .execute()
            )
            daftar_riwayat = riwayat_skrining.data if riwayat_skrining.data else []
        except Exception as e:
            daftar_riwayat = []
            st.error(f"Gagal memuat riwayat hasil skrining: {e}")

        if not daftar_riwayat:
            st.markdown(
                "<div class='info-box-dark'>ℹ️ Belum ada riwayat hasil skrining yang tersimpan. Silakan isi tab <b>Skrining</b> terlebih dahulu.</div>",
                unsafe_allow_html=True,
            )
        else:
            terbaru = daftar_riwayat[0]
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Pengisian", f"{len(daftar_riwayat)}x")
            m2.metric("Skor Terakhir", terbaru.get("skor", "-"))
            m3.metric("Kategori Terakhir", terbaru.get("kategori", "-"))

            st.divider()

            for item in daftar_riwayat:
                tgl = item.get("tanggal", "-")
                skor = item.get("skor", "-")
                kat = item.get("kategori", "-")
                badge_bg = "#15803d" if "Rendah" in str(kat) else ("#b45309" if "Sedang" in str(kat) else "#0369a1")
                st.markdown(
                    f"""
                    <div class='riwayat-card'>
                        <div class='riwayat-card-header'>
                            <strong>Tanggal: {tgl}</strong>
                            <span class='riwayat-badge' style='background:{badge_bg};'>{kat}</span>
                        </div>
                        <div>Skor Skrining: <strong>{skor}</strong></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.dataframe(daftar_riwayat, use_container_width=True)

    with tab_konsultasi:
        st.subheader("Ruang Konsultasi Klinik Seger Waras BNNP DIY")

        try:
            riwayat = (
                supabase.table("konsultasi")
                .select("*")
                .eq("nik", user.get("nik"))
                .order("created_at", desc=False)
                .execute()
            )
            pesan_list = riwayat.data if riwayat.data else []
        except Exception as e:
            pesan_list = []
            st.warning(f"Tidak dapat memuat riwayat pesan: {e}")

        if not pesan_list:
            st.markdown(
                "<div class='info-box-dark'>ℹ️ Belum ada riwayat konsultasi. Silakan kirim pesan pertama Anda di bawah ini.</div>",
                unsafe_allow_html=True,
            )
        else:
            for msg in pesan_list:
                pengirim = msg.get("pengirim", "responden")
                isi = msg.get("pesan", "")
                if pengirim == "admin":
                    with st.chat_message("assistant", avatar=avatar_admin_bnn):
                        st.markdown(f"**Admin BNNP DIY:**\n\n{isi}")
                else:
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(isi)

        pesan_baru = st.chat_input(
            "Tulis pertanyaan atau keluhan konsultasi Anda di sini..."
        )
        if pesan_baru:
            try:
                supabase.table("konsultasi").insert({
                    "nik": user.get("nik"),
                    "nama": user.get("nama"),
                    "pengirim": "responden",
                    "pesan": pesan_baru.strip(),
                }).execute()
                st.rerun()
            except Exception as e:
                st.error(f"Gagal mengirim pesan: {e}")


if st.session_state.is_logged_in and st.session_state.responden_data:
    tampilkan_dashboard_responden()
else:
    tampilkan_halaman_auth()
