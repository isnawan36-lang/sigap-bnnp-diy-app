import base64
from datetime import datetime, timedelta
import hashlib
import io
from pathlib import Path
from PIL import Image
import extra_streamlit_components as stx
import pandas as pd
import streamlit as st
from supabase import Client, create_client

SUPABASE_URL = "https://dgtsaqfwluqpjvohhxar.supabase.co"
SUPABASE_KEY = "sb_publishable_AKg2-10-p2l06c6-2Q2Szg_ECnSWafa"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
ADMIN_COOKIE_NAME = "sigap_bnnp_admin_session"
ADMIN_SESSION_TOKEN = hashlib.sha256(
    f"sigap-bnnp-diy-admin|{ADMIN_USERNAME}|{ADMIN_PASSWORD}".encode("utf-8")
).hexdigest()

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    st.error(f"Gagal inisialisasi Supabase: {e}")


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
        img_bytes = Path(logo_path).read_bytes()
        return base64.b64encode(img_bytes).decode("utf-8"), mime_ext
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

st.set_page_config(
    page_title="Panel Admin - SIGAP BNNP DIY",
    page_icon=ikon_bnn_app,
    layout="wide",
)

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
if "admin_logged_out" not in st.session_state:
    st.session_state.admin_logged_out = False

cookie_manager = stx.CookieManager(key="sigap_admin_cookie_mgr")


def buat_file_excel(rows: list[dict], sheet_name: str) -> tuple[bytes, str, str]:
    df = pd.DataFrame(rows)
    output = io.BytesIO()
    try:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
        return (
            output.getvalue(),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "xlsx",
        )
    except Exception:
        csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
        return csv_bytes, "text/csv", "csv"


def render_tabel_dengan_download(rows: list[dict], judul: str, sheet_name: str, prefix_file: str, key_suffix: str):
    col_judul, col_dl = st.columns([4.5, 1.5])
    with col_judul:
        st.subheader(judul)
    with col_dl:
        excel_bytes, mime_type, ext = buat_file_excel(rows, sheet_name)
        tgl = datetime.now().strftime("%Y%m%d_%H%M")
        nama_file = f"{prefix_file}_{tgl}.{ext}"
        st.download_button(
            label="Download Excel",
            data=excel_bytes,
            file_name=nama_file,
            mime=mime_type,
            use_container_width=True,
            key=f"dl_{key_suffix}",
        )
    st.dataframe(rows, use_container_width=True)


def tampilkan_banner_login():
    st.markdown(
        """
        <style>
            .stApp,
            [data-testid="stAppViewContainer"] {
                background:
                    radial-gradient(circle at 15% 20%, rgba(14, 165, 233, 0.25) 0%, transparent 40%),
                    radial-gradient(circle at 86% 80%, rgba(29, 78, 216, 0.42) 0%, transparent 45%),
                    linear-gradient(135deg, #051329 0%, #0d2a56 50%, #16448a 100%) !important;
                min-height: 100vh;
            }
            [data-testid="stAppViewContainer"]::before {
                content: "";
                position: fixed;
                inset: 0;
                background-image:
                    radial-gradient(circle at 82% 18%, rgba(255, 255, 255, 0.07) 0 150px, transparent 151px),
                    radial-gradient(circle at 16% 84%, rgba(56, 189, 248, 0.12) 0 185px, transparent 186px);
                pointer-events: none;
                z-index: 0;
            }
            [data-testid="stHeader"] {
                background: transparent !important;
            }
            .admin-login-banner {
                background: linear-gradient(135deg, rgba(5, 19, 41, 0.92) 0%, rgba(13, 42, 86, 0.92) 60%, rgba(22, 68, 138, 0.9) 100%);
                padding: 1.35rem 1.85rem;
                border-radius: 16px;
                color: #ffffff;
                margin-bottom: 1.5rem;
                border: 1px solid rgba(125, 211, 252, 0.25);
                border-bottom: 4px solid #38bdf8;
                box-shadow: 0 14px 32px rgba(2, 10, 24, 0.38);
                display: flex;
                align-items: center;
                gap: 20px;
                position: relative;
                z-index: 1;
            }
            .admin-login-banner img.bnn-logo {
                width: 112px;
                height: 112px;
                object-fit: contain;
                flex-shrink: 0;
                filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.35));
            }
            .admin-login-banner-text {
                display: flex;
                flex-direction: column;
                gap: 0px;
            }
            .admin-login-banner h1 {
                margin: 0;
                font-size: 2.15rem;
                font-weight: 800;
                letter-spacing: 0.4px;
                line-height: 1.08;
                color: #ffffff;
            }
            .admin-login-subtitle {
                margin: 0;
                color: #e2e8f0;
                font-size: 1.12rem;
                font-weight: 500;
                line-height: 1.2;
            }
            .admin-login-address {
                margin: 3px 0 0 0;
                color: #cbd5e1;
                font-size: 0.86rem;
                line-height: 1.25;
            }
            .admin-auth-shell {
                position: relative;
                z-index: 1;
            }
            div[data-testid="stForm"] {
                background: rgba(255, 255, 255, 0.97);
                padding: 1.55rem 1.65rem;
                border-radius: 16px;
                border: 1px solid rgba(255, 255, 255, 0.55);
                border-top: 5px solid #0f2c52;
                box-shadow: 0 18px 40px rgba(3, 12, 28, 0.38);
            }
            .admin-kicker {
                display: inline-block;
                font-size: 0.76rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.8px;
                color: #ffffff;
                background: linear-gradient(90deg, #0f2c52 0%, #1d5ca3 100%);
                padding: 3px 11px;
                border-radius: 999px;
                margin-bottom: 0.45rem;
            }
            .admin-title-light {
                color: #ffffff !important;
                margin-top: 0 !important;
            }
            .admin-login-card-sub {
                color: #dbeafe;
                font-size: 0.9rem;
                margin-top: -0.25rem;
                margin-bottom: 0.95rem;
            }
            .stButton>button[kind="primary"] {
                background: linear-gradient(135deg, #071b33 0%, #1d5ca3 100%);
                color: #ffffff;
                border: none;
                border-radius: 9px;
                font-weight: 600;
                padding: 0.58rem 1rem;
                box-shadow: 0 6px 16px rgba(7, 27, 51, 0.32);
            }
            .stButton>button[kind="primary"]:hover {
                background: linear-gradient(135deg, #0f2c52 0%, #2563eb 100%);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    b64_img, mime_ext = muat_logo_base64()
    if b64_img:
        logo_html = f'<img class="bnn-logo" src="data:image/{mime_ext};base64,{b64_img}" alt="Logo BNN">'
    else:
        logo_html = '<img class="bnn-logo" src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png" alt="Logo BNN">'

    st.markdown(
        f"""
        <div class="admin-login-banner">
            {logo_html}
            <div class="admin-login-banner-text">
                <h1>SIGAP BNNP DIY</h1>
                <p class="admin-login-subtitle">Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY</p>
                <p class="admin-login-address">Jalan Brigjen Katamso (Komplek Perkantoran Selatan Purawisata), Mergangsan, Yogyakarta 55165</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def set_admin_session():
    st.session_state.admin_logged_in = True
    st.session_state.admin_logged_out = False
    try:
        st.query_params["admin_auth"] = ADMIN_SESSION_TOKEN
    except Exception:
        pass
    try:
        expires = datetime.utcnow() + timedelta(days=7)
        cookie_manager.set(
            ADMIN_COOKIE_NAME,
            ADMIN_SESSION_TOKEN,
            expires_at=expires,
            key="set_admin_auth_cookie",
        )
    except Exception:
        pass


def clear_admin_session():
    st.session_state.admin_logged_in = False
    st.session_state.admin_logged_out = True
    try:
        if "admin_auth" in st.query_params:
            del st.query_params["admin_auth"]
    except Exception:
        pass
    try:
        cookie_manager.delete(ADMIN_COOKIE_NAME, key="del_admin_auth_cookie")
    except Exception:
        pass


def restore_admin_session():
    if st.session_state.admin_logged_in or st.session_state.admin_logged_out:
        return

    try:
        qp_token = st.query_params.get("admin_auth")
        if qp_token == ADMIN_SESSION_TOKEN:
            st.session_state.admin_logged_in = True
            return
    except Exception:
        pass

    try:
        cookie_token = cookie_manager.get(ADMIN_COOKIE_NAME)
        if cookie_token == ADMIN_SESSION_TOKEN:
            st.session_state.admin_logged_in = True
            try:
                st.query_params["admin_auth"] = ADMIN_SESSION_TOKEN
            except Exception:
                pass
            st.rerun()
    except Exception:
        pass


def ambil_semua_konsultasi():
    for kolom_urut in ("created_at", "id"):
        try:
            res = supabase.table("konsultasi").select("*").order(kolom_urut, desc=False).execute()
            if res.data is not None:
                return res.data
        except Exception:
            continue
    res = supabase.table("konsultasi").select("*").execute()
    return res.data or []


def render_chat_box(responden_id, responden_nik, responden_nama=""):
    nik_bersih = str(responden_nik or "").strip()
    messages = []
    admin_avatar = muat_avatar_admin_bnn()

    try:
        semua_pesan = ambil_semua_konsultasi()
        for m in semua_pesan:
            m_nik = str(m.get("nik") or "").strip()
            m_resp_id = m.get("responden_id")
            cocok_nik = bool(nik_bersih) and (m_nik == nik_bersih)
            cocok_id = (
                (responden_id is not None)
                and (m_resp_id is not None)
                and (str(m_resp_id).strip() == str(responden_id).strip())
            )
            if cocok_nik or cocok_id:
                messages.append(m)
    except Exception as e:
        st.error(f"Gagal memuat riwayat percakapan: {e}")
        messages = []

    chat_container = st.container(height=350)
    with chat_container:
        if not messages:
            st.info("Belum ada riwayat percakapan.")
        for msg in messages:
            sender = (msg.get("sender") or msg.get("pengirim") or "responden").lower()
            role = "user" if sender == "responden" else "assistant"
            avatar_role = "👤" if role == "user" else admin_avatar
            name_label = "Responden" if sender == "responden" else "Admin BNNP"
            isi_pesan = msg.get("pesan") or msg.get("message") or ""
            with st.chat_message(role, avatar=avatar_role):
                st.write(f"**{name_label}:** {isi_pesan}")

    prompt = st.chat_input(
        "Tulis balasan konsultasi di sini...",
        key=f"chat_admin_{nik_bersih}_{responden_id}",
    )
    if prompt and prompt.strip():
        payload = {
            "nik": nik_bersih,
            "nama": responden_nama,
            "sender": "admin",
            "pengirim": "admin",
            "pesan": prompt.strip(),
        }
        if responden_id is not None:
            payload["responden_id"] = responden_id

        try:
            supabase.table("konsultasi").insert(payload).execute()
            st.rerun()
        except Exception as e:
            st.error(f"Gagal mengirim balasan: {e}")


restore_admin_session()

if not st.session_state.admin_logged_in:
    tampilkan_banner_login()

    _, col_tengah, _ = st.columns([1, 1.35, 1])
    with col_tengah:
        st.markdown("<div class='admin-auth-shell'>", unsafe_allow_html=True)
        st.markdown("<div class='admin-kicker'>Akses Petugas BNNP DIY</div>", unsafe_allow_html=True)
        st.markdown("<h3 class='admin-title-light'>Masuk Akun Petugas</h3>", unsafe_allow_html=True)
        st.markdown(
            "<div class='admin-login-card-sub'>Kelola data responden, rekap hasil skrining, dan balasan konsultasi.</div>",
            unsafe_allow_html=True,
        )
        with st.form("form_login_admin"):
            username_admin = st.text_input("Username Admin", placeholder="Masukkan username admin")
            password_admin = st.text_input("Password Admin", type="password", placeholder="Masukkan password admin")
            submit_admin = st.form_submit_button("Login Admin", type="primary", use_container_width=True)

        if submit_admin:
            if username_admin == ADMIN_USERNAME and password_admin == ADMIN_PASSWORD:
                set_admin_session()
                st.success("Login Admin Berhasil!")
                st.rerun()
            else:
                st.error("Username atau Password Admin salah!")
        st.markdown("</div>", unsafe_allow_html=True)
else:
    st.markdown(
        """
        <style>
            .stApp,
            [data-testid="stAppViewContainer"] {
                background-color: #0f2c52 !important;
                color: #ffffff !important;
            }
            [data-testid="stSidebar"] {
                background-color: #071b33 !important;
                color: #ffffff !important;
                border-right: 1px solid #1e3f6b;
            }
            [data-testid="stHeader"] {
                background-color: #0f2c52 !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {
                color: #ffffff;
            }
            .sigap-title {
                color: #ffffff !important;
            }
            .sigap-subtitle {
                color: #cbd5e1 !important;
            }
            [data-testid="stSidebar"] button {
                background-color: #134074 !important;
                color: #ffffff !important;
                border: 1px solid #3a7ca5 !important;
            }
            [data-testid="stSidebar"] button:hover {
                background-color: #1d5ca3 !important;
                color: #ffffff !important;
                border: 1px solid #81c3d7 !important;
            }
            [data-testid="stDownloadButton"] button {
                background: linear-gradient(135deg, #1d5ca3 0%, #2563eb 100%) !important;
                color: #ffffff !important;
                border: 1px solid #60a5fa !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
            }
            [data-testid="stDownloadButton"] button:hover {
                background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%) !important;
                color: #ffffff !important;
            }
            [data-testid="stElementToolbarButton"][aria-label*="Fullscreen"],
            [data-testid="stElementToolbarButton"][title*="Fullscreen"] {
                display: none !important;
            }
            [data-testid="stChatMessageAvatarAssistant"] img {
                object-fit: contain !important;
                background-color: #ffffff !important;
                padding: 2px !important;
                border-radius: 50% !important;
            }
            [data-testid="stChatInput"],
            [data-testid="stChatInput"] > div,
            [data-testid="stChatInput"] div[data-baseweb="textarea"] {
                background-color: #102a4c !important;
                color: #f8fafc !important;
                border-color: #3a7ca5 !important;
            }
            [data-testid="stChatInput"] textarea,
            [data-testid="stChatInput"] input {
                color: #f8fafc !important;
                -webkit-text-fill-color: #f8fafc !important;
                background-color: #102a4c !important;
                caret-color: #ffffff !important;
            }
            [data-testid="stChatInput"] textarea::placeholder,
            [data-testid="stChatInput"] input::placeholder {
                color: #94a3b8 !important;
                -webkit-text-fill-color: #94a3b8 !important;
                opacity: 1 !important;
            }
            [data-testid="stChatInputSubmitButton"] button {
                color: #ffffff !important;
                background-color: #1d5ca3 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    logo_base64, _ = muat_logo_base64()

    with st.sidebar:
        st.markdown(
            f"""
            <div style="
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                text-align: center;
                margin-bottom: 1.2rem;
            ">
                <img src="data:image/png;base64,{logo_base64}" width="110" style="margin-bottom: 0.5rem;" />
                <div style="font-size: 1.25rem; font-weight: 700; line-height: 1.3; color: #ffffff;">
                    Admin BNNP DIY
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Logout Admin", use_container_width=True):
            clear_admin_session()
            st.rerun()

    st.markdown(
        """
        <div style="margin-bottom: 1rem;">
            <h1 class="sigap-title" style="margin-bottom: 0.2rem;">SIGAP BNNP DIY</h1>
            <p class="sigap-subtitle" style="font-size: 1.05rem; margin-top: 0;">
                Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(["👥 Data Responden", "📊 Hasil Skrining", "💬 Balas Konsultasi"])

    with tab1:
        res_user = supabase.table("responden").select("id, nama, nik, no_hp, alamat, created_at").execute()
        if res_user.data:
            render_tabel_dengan_download(
                rows=res_user.data,
                judul="Rekap Data Responden",
                sheet_name="Data Responden",
                prefix_file="rekap_data_responden",
                key_suffix="responden",
            )
        else:
            st.subheader("Rekap Data Responden")
            st.info("Belum ada responden yang terdaftar.")

    with tab2:
        res_skrining = supabase.table("hasil_skrining").select("*").order("tanggal", desc=True).execute()
        if res_skrining.data:
            render_tabel_dengan_download(
                rows=res_skrining.data,
                judul="Rekap Hasil Skrining",
                sheet_name="Hasil Skrining",
                prefix_file="rekap_hasil_skrining",
                key_suffix="skrining",
            )
        else:
            st.subheader("Rekap Hasil Skrining")
            st.info("Belum ada riwayat pengisian kuisioner.")

    with tab3:
        st.subheader("Balas Chat Konsultasi")
        res_user = supabase.table("responden").select("id, nama, nik").execute()
        responden_list = res_user.data or []

        if responden_list:
            options = {f"{r['nama']} (NIK: {r['nik']})": r for r in responden_list}
            selected_label = st.selectbox("Pilih Responden untuk berkonsultasi:", list(options.keys()))
            selected_resp = options[selected_label]
            selected_id = selected_resp.get("id")
            selected_nik = selected_resp.get("nik")
            selected_nama = selected_resp.get("nama", "")

            st.divider()
            render_chat_box(selected_id, selected_nik, selected_nama)
        else:
            st.info("Belum ada responden terdaftar untuk melakukan konsultasi.")
