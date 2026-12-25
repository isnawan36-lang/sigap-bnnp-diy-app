import base64
import hashlib
import io
import os
from pathlib import Path
import time
import pandas as pd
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
    page_title="Panel Admin - SIGAP BNNP DIY",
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
ADMIN_USER = baca_secret("ADMIN_USER", "admin")
ADMIN_PASS = baca_secret("ADMIN_PASS", "bnnpdiy2026")
ADMIN_TOKEN_SALT = baca_secret("ADMIN_TOKEN_SALT", "sigap-bnnp-diy-admin-session")


@st.cache_resource
def init_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()


def buat_token_admin(username: str) -> str:
    raw = f"{username}:{ADMIN_PASS}:{ADMIN_TOKEN_SALT}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def simpan_sesi_admin(username: str):
    token = buat_token_admin(username)
    st.session_state["admin_logged_in"] = True
    st.session_state["admin_user"] = username
    st.session_state["admin_just_logged_out"] = False
    try:
        st.query_params["admin_auth"] = token
    except Exception:
        pass


def logout_admin():
    st.session_state["admin_just_logged_out"] = True
    st.session_state["admin_logged_in"] = False
    st.session_state["admin_user"] = None
    try:
        if "admin_auth" in st.query_params:
            del st.query_params["admin_auth"]
    except Exception:
        pass


def pulihkan_sesi_admin():
    if st.session_state.get("admin_logged_in"):
        return
    if st.session_state.get("admin_just_logged_out"):
        return
    try:
        token_qp = str(st.query_params.get("admin_auth") or "").strip()
    except Exception:
        token_qp = ""
    if token_qp and token_qp == buat_token_admin(ADMIN_USER):
        st.session_state["admin_logged_in"] = True
        st.session_state["admin_user"] = ADMIN_USER


if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
if "admin_user" not in st.session_state:
    st.session_state.admin_user = None
if "admin_just_logged_out" not in st.session_state:
    st.session_state.admin_just_logged_out = False

pulihkan_sesi_admin()

st.markdown(
    """
<style>
    .stApp,
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.25) 0%, transparent 38%),
            radial-gradient(circle at 88% 82%, rgba(37, 99, 235, 0.4) 0%, transparent 45%),
            linear-gradient(135deg, #071936 0%, #123b7a 48%, #1d5ec4 100%) !important;
        min-height: 100vh;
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
        background: #ffffff !important;
        background-image: none !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        border-color: #cbd5e1 !important;
    }
    [data-testid="stSidebar"] button {
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] button:hover,
    [data-testid="stSidebar"] button:hover * {
        background: #e2e8f0 !important;
        background-image: none !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        border-color: #94a3b8 !important;
    }
    .sidebar-logo-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 0.4rem 0 0.8rem 0;
    }
    .sidebar-logo-wrap img {
        width: 96px;
        height: 96px;
        object-fit: contain;
        margin-bottom: 0.55rem;
        filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.35));
    }
    .sidebar-admin-title {
        font-size: 1.18rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
    }
    .admin-header-banner {
        background: linear-gradient(135deg, rgba(6, 20, 44, 0.94) 0%, rgba(15, 44, 82, 0.94) 65%, rgba(25, 71, 125, 0.92) 100%);
        padding: 1.2rem 1.65rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.35rem;
        border: 1px solid rgba(147, 197, 253, 0.25);
        border-bottom: 4px solid #38bdf8;
        box-shadow: 0 14px 32px rgba(3, 12, 28, 0.35);
    }
    .admin-header-banner h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
        color: #ffffff;
    }
    .admin-header-banner p {
        margin: 4px 0 0 0;
        color: #dbeafe;
        font-size: 1.05rem;
    }
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.97);
        padding: 1.55rem 1.65rem;
        border-radius: 16px;
        border-top: 5px solid #1d5ec4;
        box-shadow: 0 18px 40px rgba(4, 15, 36, 0.35);
    }
    div[data-baseweb="tab-list"] {
        display: flex !important;
        gap: 12px !important;
        border-bottom: none !important;
        margin-bottom: 1.15rem !important;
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
        background-color: rgba(255, 255, 255, 0.94) !important;
        border: 1.5px solid rgba(15, 23, 42, 0.3) !important;
        border-radius: 10px !important;
        padding: 0.65rem 1.25rem !important;
    }
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"]:hover {
        background-color: rgba(15, 23, 42, 0.5) !important;
    }
    button[data-baseweb="tab"]:hover p,
    button[data-baseweb="tab"]:hover span {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: rgba(255, 255, 255, 0.18) !important;
        border: 1.5px solid rgba(239, 68, 68, 0.85) !important;
        border-bottom: 4px solid #ef4444 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span {
        color: #ef4444 !important;
        -webkit-text-fill-color: #ef4444 !important;
    }
    [data-testid="stTabPanel"] h2,
    [data-testid="stTabPanel"] h3,
    [data-testid="stTabPanel"] label,
    [data-testid="stTabPanel"] p {
        color: #f8fafc !important;
    }
    [data-testid="stDownloadButton"] button {
        background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid #5eead4 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
    }
    [data-testid="stDownloadButton"] button:hover {
        background: linear-gradient(135deg, #115e59 0%, #0f766e 100%) !important;
    }
    [data-testid="stChatMessageAvatarAssistant"] img {
        object-fit: contain !important;
        background-color: #ffffff !important;
        padding: 2px !important;
        border-radius: 50% !important;
    }
    [data-testid="stDataFrame"] [data-testid="stElementToolbar"] button[title*="CSV"],
    [data-testid="stDataFrame"] [data-testid="stElementToolbar"] button[aria-label*="CSV"],
    [data-testid="stDataFrame"] [data-testid="stElementToolbar"] a[download$=".csv"],
    [data-testid="stDataFrame"] div[role="toolbar"] button[title*="CSV"],
    [data-testid="stDataFrame"] div[role="toolbar"] button[aria-label*="CSV"],
    [data-testid="stDataFrame"] div[role="toolbar"] a[download$=".csv"],
    [data-testid="stElementToolbarButton"][title*="CSV"],
    [data-testid="stElementToolbarButton"][aria-label*="CSV"] {
        display: none !important;
    }
</style>
""",
    unsafe_allow_html=True,
)


def buat_buffer_excel(df: pd.DataFrame, nama_sheet: str = "Data") -> tuple[bytes | None, str]:
    try:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name=nama_sheet[:31])
        return output.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    except Exception:
        return None, ""


def tampilkan_login_admin():
    b64_img, mime_ext = muat_logo_base64()
    logo_html = (
        f'<img src="data:image/{mime_ext};base64,{b64_img}" alt="Logo BNN" style="width:92px;height:92px;object-fit:contain;">'
        if b64_img
        else '<img src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png" alt="Logo BNN" style="width:92px;height:92px;object-fit:contain;">'
    )

    st.markdown(
        f"""
        <div class="admin-header-banner" style="display:flex;align-items:center;gap:18px;">
            {logo_html}
            <div>
                <h1>SIGAP BNNP DIY</h1>
                <p>Panel Administrasi Skrining &amp; Konsultasi Klinik Seger Waras</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, col_mid, _ = st.columns([1, 1.2, 1])
    with col_mid:
        st.markdown("<h3 style='color:#ffffff;'>Login Admin BNNP DIY</h3>", unsafe_allow_html=True)
        with st.form("form_login_admin"):
            username = st.text_input("Username Admin", placeholder="Masukkan username admin")
            password = st.text_input("Kata Sandi Admin", type="password", placeholder="Masukkan kata sandi")
            submit = st.form_submit_button("Masuk Panel Admin", type="primary", use_container_width=True)

            if submit:
                if username.strip() == ADMIN_USER and password == ADMIN_PASS:
                    simpan_sesi_admin(username.strip())
                    st.success("Login admin berhasil!")
                    time.sleep(0.4)
                    st.rerun()
                else:
                    st.error("Username atau kata sandi admin salah.")


def tampilkan_dashboard_admin():
    b64_img, mime_ext = muat_logo_base64()
    logo_html = (
        f'<img src="data:image/{mime_ext};base64,{b64_img}" alt="Logo BNN">'
        if b64_img
        else '<img src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png" alt="Logo BNN">'
    )

    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-logo-wrap">
                {logo_html}
                <p class="sidebar-admin-title">Admin BNNP DIY</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()
        if st.button("Logout Admin", use_container_width=True, key="btn_logout_admin"):
            logout_admin()
            st.rerun()

    st.markdown(
        """
        <div class="admin-header-banner">
            <h1>SIGAP BNNP DIY</h1>
            <p>Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_responden, tab_skrining, tab_konsultasi = st.tabs(
        [
            "👥 Data Responden",
            "📊 Hasil Skrining",
            "💬 Balas Konsultasi",
        ]
    )

    with tab_responden:
        col_title, col_dl = st.columns([4, 1.3])
        with col_title:
            st.subheader("Data Responden")
        try:
            res_resp = (
                supabase.table("responden")
                .select("id, nama, nik, no_hp, alamat")
                .order("id", desc=True)
                .execute()
            )
            data_resp = res_resp.data if res_resp.data else []
        except Exception as e:
            data_resp = []
            st.error(f"Gagal memuat data responden: {e}")

        df_resp = pd.DataFrame(data_resp)
        with col_dl:
            if not df_resp.empty:
                excel_resp, mime_resp = buat_buffer_excel(df_resp, "Data Responden")
                if excel_resp:
                    st.download_button(
                        label="Download Excel",
                        data=excel_resp,
                        file_name="data_responden_bnnp_diy.xlsx",
                        mime=mime_resp,
                        use_container_width=True,
                        key="dl_excel_responden",
                    )
                else:
                    st.caption("Install openpyxl untuk ekspor Excel.")

        if df_resp.empty:
            st.info("Belum ada data responden.")
        else:
            st.dataframe(df_resp, use_container_width=True, hide_index=True)

    with tab_skrining:
        col_title, col_dl = st.columns([4, 1.3])
        with col_title:
            st.subheader("Rekap Hasil Skrining")
        try:
            res_skr = (
                supabase.table("hasil_skrining")
                .select("id, responden_id, nama, nik, skor, kategori, tanggal, alamat")
                .order("id", desc=True)
                .execute()
            )
            data_skr = res_skr.data if res_skr.data else []
        except Exception as e:
            data_skr = []
            st.error(f"Gagal memuat hasil skrining: {e}")

        df_skr = pd.DataFrame(data_skr)
        with col_dl:
            if not df_skr.empty:
                excel_skr, mime_skr = buat_buffer_excel(df_skr, "Hasil Skrining")
                if excel_skr:
                    st.download_button(
                        label="Download Excel",
                        data=excel_skr,
                        file_name="rekap_hasil_skrining_bnnp_diy.xlsx",
                        mime=mime_skr,
                        use_container_width=True,
                        key="dl_excel_skrining",
                    )
                else:
                    st.caption("Install openpyxl untuk ekspor Excel.")

        if df_skr.empty:
            st.info("Belum ada data hasil skrining.")
        else:
            cari = st.text_input("Cari nama / NIK / kategori", placeholder="Ketik kata kunci...")
            df_tampil = df_skr.copy()
            if cari.strip():
                q = cari.strip().lower()
                mask = df_tampil.apply(
                    lambda row: any(q in str(val).lower() for val in row.values),
                    axis=1,
                )
                df_tampil = df_tampil[mask]
            st.dataframe(df_tampil, use_container_width=True, hide_index=True)

    with tab_konsultasi:
        st.subheader("Balas Konsultasi Responden")
        try:
            res_kons = supabase.table("konsultasi").select("*").order("created_at", desc=False).execute()
            pesan_semua = res_kons.data if res_kons.data else []
        except Exception as e:
            pesan_semua = []
            st.error(f"Gagal memuat data konsultasi: {e}")

        if not pesan_semua:
            st.info("Belum ada pesan konsultasi dari responden.")
        else:
            daftar_nik = []
            label_map = {}
            for row in pesan_semua:
                nik_val = str(row.get("nik") or "").strip()
                nama_val = str(row.get("nama") or "Peserta").strip()
                if nik_val and nik_val not in label_map:
                    daftar_nik.append(nik_val)
                    label_map[nik_val] = f"{nama_val} ({nik_val})"

            nik_terpilih = st.selectbox(
                "Pilih Responden",
                options=daftar_nik,
                format_func=lambda x: label_map.get(x, x),
            )

            pesan_resp = [p for p in pesan_semua if str(p.get("nik") or "").strip() == nik_terpilih]
            for msg in pesan_resp:
                pengirim = msg.get("pengirim", "responden")
                isi = msg.get("pesan", "")
                if pengirim == "admin":
                    with st.chat_message("assistant", avatar=avatar_admin_bnn):
                        st.markdown(f"**Admin BNNP DIY:**\n\n{isi}")
                else:
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(f"**{msg.get('nama', 'Responden')}:**\n\n{isi}")

            balasan = st.chat_input("Tulis balasan konsultasi untuk responden ini...")
            if balasan:
                nama_target = label_map.get(nik_terpilih, "").split(" (")[0] or "Responden"
                try:
                    supabase.table("konsultasi").insert(
                        {
                            "nik": nik_terpilih,
                            "nama": nama_target,
                            "pengirim": "admin",
                            "pesan": balasan.strip(),
                        }
                    ).execute()
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal mengirim balasan: {e}")


if st.session_state.admin_logged_in:
    tampilkan_dashboard_admin()
else:
    tampilkan_login_admin()
