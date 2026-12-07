import base64
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import extra_streamlit_components as stx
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

st.set_page_config(
    page_title="Panel Admin - SIGAP BNNP DIY",
    page_icon="🛡️",
    layout="wide",
)

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False
if "admin_logged_out" not in st.session_state:
    st.session_state.admin_logged_out = False

cookie_manager = stx.CookieManager(key="sigap_admin_cookie_mgr")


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


def tampilkan_banner_login():
    st.markdown(
        """
        <style>
            .admin-login-banner {
                background: linear-gradient(135deg, #0a2342 0%, #163a6c 100%);
                padding: 1.5rem 2rem;
                border-radius: 12px;
                color: #ffffff;
                margin-bottom: 1.5rem;
                border-left: 6px solid #3b82f6;
                display: flex;
                align-items: center;
                gap: 18px;
            }
            .admin-login-banner img.bnn-logo {
                width: 58px;
                height: 58px;
                object-fit: contain;
                flex-shrink: 0;
            }
            .admin-login-banner h1 {
                margin: 0;
                font-size: 1.8rem;
                color: #ffffff;
            }
            .admin-login-banner p {
                margin: 0.3rem 0 0 0;
                color: #cbd5e1;
                font-size: 0.95rem;
            }
            .admin-login-card-title {
                margin-bottom: 0.25rem;
                font-weight: 700;
            }
            .admin-login-card-sub {
                color: #64748b;
                font-size: 0.9rem;
                margin-bottom: 1rem;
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
            <div>
                <h1>SIGAP BNNP DIY</h1>
                <p>Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY</p>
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
            name_label = "Responden" if sender == "responden" else "Admin BNNP"
            isi_pesan = msg.get("pesan") or msg.get("message") or ""
            with st.chat_message(role):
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

    _, col_tengah, _ = st.columns([1, 1.4, 1])
    with col_tengah:
        st.subheader("Masuk Panel Admin")
        st.markdown(
            "<div class='admin-login-card-sub'>Akses khusus petugas BNNP DIY untuk pemantauan skrining dan konsultasi.</div>",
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
else:
    st.markdown(
        """
        <style>
            /* Area konten utama biru tua sedikit lebih terang */
            .stApp,
            [data-testid="stAppViewContainer"] {
                background-color: #0f2c52 !important;
                color: #ffffff !important;
            }
            /* Sidebar admin biru tua lebih pekat agar kontras */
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
            /* Kontras jelas untuk kotak input chat admin */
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
        st.subheader("Daftar Responden Terdaftar")
        res_user = supabase.table("responden").select("id, nama, nik, no_hp, alamat, created_at").execute()
        if res_user.data:
            st.dataframe(res_user.data, use_container_width=True)
        else:
            st.info("Belum ada responden yang terdaftar.")

    with tab2:
        st.subheader("Daftar Hasil Skrining Responden")
        res_skrining = supabase.table("hasil_skrining").select("*").order("tanggal", desc=True).execute()
        if res_skrining.data:
            st.dataframe(res_skrining.data, use_container_width=True)
        else:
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
