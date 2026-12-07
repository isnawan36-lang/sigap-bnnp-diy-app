import base64
from datetime import datetime, timedelta
import os
from pathlib import Path
import time
import extra_streamlit_components as stx
import streamlit as st
from supabase import Client, create_client

# ==========================================
# 1. KONFIGURASI HALAMAN & SUPABASE
# ==========================================
st.set_page_config(
    page_title="SIGAP BNNP DIY - Responden",
    page_icon="🛡️",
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

# Inisialisasi Cookie Manager
cookie_manager = stx.CookieManager(key="sigap_responden_cookie_mgr")
RESPONDER_COOKIE_NAME = "sigap_responden_nik"

# ==========================================
# 2. CSS STYLING & LOGO BNN
# ==========================================
st.markdown(
    """
<style>
    .header-banner {
        background: linear-gradient(135deg, #0a2342 0%, #163a6c 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
        border-left: 6px solid #3b82f6;
        display: flex;
        align-items: center;
        gap: 18px;
    }
    .header-banner img.bnn-logo {
        width: 70px;
        height: 70px;
        object-fit: contain;
        flex-shrink: 0;
    }
    .header-banner h1 {
        margin: 0;
        font-size: 1.8rem;
        color: #ffffff;
    }
    .header-banner p {
        margin: 0.3rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.95rem;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
    .auth-footer {
        text-align: center;
        margin-top: 1rem;
        font-size: 0.9rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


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


def tampilkan_banner():
    b64_img, mime_ext = muat_logo_base64()
    if b64_img:
        logo_html = f'<img class="bnn-logo" src="data:image/{mime_ext};base64,{b64_img}" alt="Logo BNN">'
    else:
        logo_html = '<img class="bnn-logo" src="https://upload.wikimedia.org/wikipedia/commons/c/cf/Logo_BNN.png" alt="Logo BNN">'

    st.markdown(
        f"""
    <div class="header-banner">
        {logo_html}
        <div>
            <h1>SIGAP BNNP DIY</h1>
            <p>Sistem Integrasi Skrining dan Analisis Penggunaan Narkotika BNNP DIY</p>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


# ==========================================
# 3. FUNGSI HELPER COOKIE & SESI AMAN
# ==========================================
def simpan_sesi_responden(user_data: dict):
    nik_bersih = str(user_data.get("nik") or "").strip()
    st.session_state["responden_data"] = user_data
    st.session_state["is_logged_in"] = True
    st.session_state["just_logged_out"] = False

    if nik_bersih:
        try:
            st.query_params["resp_nik"] = nik_bersih
        except Exception:
            pass
        try:
            expires = datetime.utcnow() + timedelta(days=7)
            cookie_manager.set(
                RESPONDER_COOKIE_NAME,
                nik_bersih,
                expires_at=expires,
                key="set_cookie_login",
            )
        except Exception:
            pass


def hapus_cookie_aman(nama_cookie: str):
    try:
        cookie_manager.delete(nama_cookie, key="del_cookie_logout")
    except TypeError:
        try:
            cookie_manager.delete(nama_cookie)
        except Exception:
            pass
    except KeyError:
        pass
    except Exception:
        pass


def logout_responden():
    st.session_state["just_logged_out"] = True
    st.session_state["is_logged_in"] = False
    st.session_state["responden_data"] = None
    st.session_state["auth_mode"] = "login"
    st.session_state.pop("hasil_skrining_terakhir", None)
    try:
        if "resp_nik" in st.query_params:
            del st.query_params["resp_nik"]
    except Exception:
        pass
    hapus_cookie_aman(RESPONDER_COOKIE_NAME)


# ==========================================
# 4. RESTORE SESI DARI QUERY PARAMS / COOKIE
# ==========================================
if "is_logged_in" not in st.session_state:
    st.session_state.is_logged_in = False
if "responden_data" not in st.session_state:
    st.session_state.responden_data = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"
if "just_logged_out" not in st.session_state:
    st.session_state.just_logged_out = False

if not st.session_state.is_logged_in and not st.session_state.just_logged_out:
    nik_kandidat = None
    sumber = None

    try:
        qp_nik = st.query_params.get("resp_nik")
        if qp_nik:
            nik_kandidat = str(qp_nik).strip()
            sumber = "qp"
    except Exception:
        pass

    if not nik_kandidat:
        try:
            saved_nik = cookie_manager.get(cookie=RESPONDER_COOKIE_NAME)
            if saved_nik:
                nik_kandidat = str(saved_nik).strip()
                sumber = "cookie"
        except Exception:
            pass

    if nik_kandidat:
        try:
            res = supabase.table("responden").select("*").eq("nik", nik_kandidat).limit(1).execute()
            if res.data:
                st.session_state.responden_data = res.data[0]
                st.session_state.is_logged_in = True
                try:
                    st.query_params["resp_nik"] = nik_kandidat
                except Exception:
                    pass
                if sumber == "cookie":
                    st.rerun()
        except Exception:
            pass


# ==========================================
# 5. HALAMAN LOGIN / REGISTRASI / LUPA SANDI
# ==========================================
def tampilkan_halaman_auth():
    tampilkan_banner()

    _, col_tengah, _ = st.columns([1, 1.4, 1])

    with col_tengah:
        if st.session_state.auth_mode == "login":
            st.subheader("Masuk Akun Responden")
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
            st.subheader("Pendaftaran Responden Baru")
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

            if st.button("← Kembali ke Halaman Masuk", use_container_width=True):
                st.session_state.auth_mode = "login"
                st.rerun()

        elif st.session_state.auth_mode == "lupa_sandi":
            st.subheader("Reset Kata Sandi")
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

            if st.button("← Kembali ke Halaman Masuk", use_container_width=True):
                st.session_state.auth_mode = "login"
                st.rerun()


# ==========================================
# 6. HALAMAN UTAMA RESPONDEN (SKRINING & CHAT)
# ==========================================
def tampilkan_dashboard_responden():
    user = st.session_state.responden_data

    # --- SIDEBAR PROFIL RESPONDEN ---
    with st.sidebar:
        st.markdown("### Profil Responden")
        st.write(f"**Nama:** {user.get('nama', '-')}")
        st.write(f"**NIK:** {user.get('nik', '-')}")
        st.write(f"**No. HP:** {user.get('no_hp', '-')}")
        st.write(f"**Alamat:** {user.get('alamat', '-')}")
        st.divider()

        if st.button("Keluar / Logout", use_container_width=True, key="btn_logout_responden"):
            logout_responden()
            st.rerun()

    # --- HEADER BANNER ---
    tampilkan_banner()

    tab_skrining, tab_konsultasi = st.tabs(
        ["📋 Kuesioner Skrining", "💬 Konsultasi Klinik Seger Waras"]
    )

    # --- TAB 1: KUESIONER SKRINING (SESUAI skripsimiko2.py) ---
    with tab_skrining:
        total_score = 0

        # --- RIWAYAT PENGGUNAAN ---
        st.subheader("Riwayat Penggunaan Zat")
        st.info("Pernahkah anda menggunakan zat berikut (di luar alasan medis)?")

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

        # --- FREKUENSI PENGGUNAAN (3 BULAN TERAKHIR) ---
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
            st.write("*(Pilih 'Ya' pada daftar di atas untuk mengisi frekuensi)*")

        st.divider()

        # --- DAMPAK DAN MASALAH ---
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
                    st.info("✅ Data hasil skrining telah berhasil disimpan.")
                except Exception as e:
                    st.error(f"Gagal menyimpan ke database: {e}")

    # --- TAB 2: KONSULTASI ADMIN ---
    with tab_konsultasi:
        st.subheader("Layanan Konsultasi Rahasia dengan Petugas BNNP DIY")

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
            st.info("Belum ada riwayat konsultasi. Silakan kirim pesan pertama Anda di bawah ini.")
        else:
            for msg in pesan_list:
                pengirim = msg.get("pengirim", "responden")
                isi = msg.get("pesan", "")
                if pengirim == "admin":
                    with st.chat_message("assistant", avatar="🛡️"):
                        st.markdown(f"**Admin BNNP DIY:**\n\n{isi}")
                else:
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(isi)

        pesan_baru = st.chat_input("Tulis pertanyaan atau keluhan konsultasi Anda di sini...")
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


# ==========================================
# 7. ROUTING UTAMA
# ==========================================
if st.session_state.is_logged_in and st.session_state.responden_data:
    tampilkan_dashboard_responden()
else:
    tampilkan_halaman_auth()
