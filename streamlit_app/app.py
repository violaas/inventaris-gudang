import os
import uuid
import streamlit as st

import db

# ---------------------------------------------------------------------------
# KONFIGURASI HALAMAN & PALET WARNA (sesuai brief awal)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Stok Gudang — Sistem Pencarian & Manajemen",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

WARNA_CRIMSON = "#C53030"
WARNA_CRIMSON_DEEP = "#DC2626"
WARNA_NAVY = "#1E293B"
WARNA_NAVY_DEEP = "#1E40AF"
WARNA_AMBER = "#F59E0B"
WARNA_AMBER_DEEP = "#D97706"
WARNA_BG = "#F8FAFC"


def _ambil_config(key, default):
    """Ambil konfigurasi dari st.secrets (Streamlit Cloud) atau environment variable."""
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key, default)


ADMIN_USERNAME = _ambil_config("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = _ambil_config("ADMIN_PASSWORD", "admin123")

db.init_db()

# ---------------------------------------------------------------------------
# CSS — tema terang sesuai brief, tata letak mengikuti referensi
#       (header sticky, hero search, filter row, grid kartu vertikal)
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    html, body, [class*="css"] {{ font-family: 'Source Sans Pro', sans-serif; }}
    .stApp {{ background-color: {WARNA_BG}; }}

    /* Sembunyikan sidebar & header bawaan Streamlit (navigasi kita pakai header custom) */
    section[data-testid="stSidebar"] {{ display: none; }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    div[data-testid="stToolbar"] {{ visibility: hidden; }}
    .block-container {{ padding-top: 1.2rem; max-width: 1180px; }}

    /* ---- Header / Navbar ---- */
    .navbar {{
        background: linear-gradient(90deg, {WARNA_NAVY} 0%, {WARNA_CRIMSON} 140%);
        padding: 16px 24px; border-radius: 16px; margin-bottom: 24px;
        display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 8px 20px -8px rgba(30,41,59,0.35);
    }}
    .navbar .brand {{ display: flex; align-items: center; gap: 12px; }}
    .navbar .logo-box {{
        width: 42px; height: 42px; border-radius: 12px;
        background: rgba(255,255,255,0.15); display: flex;
        align-items: center; justify-content: center; font-size: 20px;
    }}
    .navbar h1 {{ color: white; font-size: 19px; font-weight: 800; margin: 0; line-height: 1.2; }}
    .navbar p {{ color: rgba(255,255,255,0.75); font-size: 12px; margin: 0; }}

    /* ---- Hero search ---- */
    .hero-title {{ font-size: 26px; font-weight: 800; color: {WARNA_NAVY}; margin-bottom: 2px; }}
    .hero-subtitle {{ color: #64748B; font-size: 13.5px; margin-bottom: 18px; }}

    .stTextInput > div > div > input {{
        border: 2px solid {WARNA_NAVY} !important; border-radius: 14px !important;
        padding: 12px 16px !important; font-size: 15px !important;
        background: white !important;
    }}
    .stTextInput > div > div > input:focus {{
        border-color: {WARNA_CRIMSON} !important;
        box-shadow: 0 0 0 3px rgba(197,48,48,0.15) !important;
    }}

    /* ---- Selectbox filter ---- */
    .stSelectbox > div > div {{
        border-radius: 10px !important; border: 1px solid #CBD5E1 !important;
    }}

    /* ---- Tombol ---- */
    div.stButton > button, div.stFormSubmitButton > button {{
        background-color: {WARNA_CRIMSON_DEEP}; color: white; border: none;
        font-weight: 700; border-radius: 10px; padding: 8px 16px;
        transition: opacity .12s ease;
    }}
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {{
        opacity: 0.88; color: white;
    }}
    .btn-navbar button {{
        background: rgba(255,255,255,0.15) !important;
        border: 1px solid rgba(255,255,255,0.3) !important;
    }}

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
    .stTabs [data-baseweb="tab"] {{
        background: white; border-radius: 10px 10px 0 0; color: {WARNA_NAVY};
        font-weight: 600; border: 1px solid #E2E8F0; border-bottom: none;
    }}
    .stTabs [aria-selected="true"] {{
        background: {WARNA_CRIMSON} !important; color: white !important;
    }}

    /* ---- Expander (kelola barang) ---- */
    [data-testid="stExpander"] {{
        background: white; border: 1px solid {WARNA_NAVY}; border-radius: 12px;
        overflow: hidden;
    }}

    /* ---- Kartu barang (grid vertikal, foto di atas) ---- */
    .kartu-barang {{
        border: 2px solid {WARNA_NAVY}; border-radius: 14px; padding: 14px;
        background: white; margin-bottom: 16px;
        transition: box-shadow .15s ease, transform .15s ease;
    }}
    .kartu-barang:hover {{
        box-shadow: 0 12px 26px -8px rgba(30,41,59,0.25);
        transform: translateY(-3px);
    }}
    .badge {{
        display: inline-block; padding: 4px 12px; border-radius: 999px;
        font-size: 11px; font-weight: 800; margin-bottom: 6px;
    }}
    .nama-barang {{ color: {WARNA_NAVY}; font-size: 16px; font-weight: 800; margin: 2px 0 6px 0; }}
    .label-field {{ color: #64748B; font-size: 12.5px; }}

    hr {{ border-color: #E2E8F0 !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# STATE NAVIGASI (tanpa sidebar — tombol di header, seperti referensi)
# ---------------------------------------------------------------------------
if "halaman" not in st.session_state:
    st.session_state.halaman = "cari"
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

st.markdown('<div class="navbar">', unsafe_allow_html=True)
col_brand, col_aksi = st.columns([5, 1.4])
with col_brand:
    st.markdown(
        """
        <div class="brand">
            <div class="logo-box">📦</div>
            <div>
                <h1>Stok Gudang</h1>
                <p>Sistem Pencarian &amp; Manajemen Inventaris</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_aksi:
    st.markdown('<div class="btn-navbar">', unsafe_allow_html=True)
    if st.session_state.halaman == "cari":
        if st.button("🔐 Admin", use_container_width=True):
            st.session_state.halaman = "admin"
            st.rerun()
    else:
        if st.button("🔍 Kembali Cari", use_container_width=True):
            st.session_state.halaman = "cari"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# MODAL LIGHTBOX FOTO
# ---------------------------------------------------------------------------
@st.dialog("Foto Rak Barang")
def tampilkan_lightbox(sumber_foto, nama_barang):
    st.image(sumber_foto, caption=nama_barang, use_container_width=True)


def render_kartu(item):
    label, warna_bg, warna_teks = db.status_stok(item["stok"])
    sumber_foto = db.foto_source(item.get("foto_barang"))

    with st.container():
        st.markdown('<div class="kartu-barang">', unsafe_allow_html=True)

        if sumber_foto:
            st.image(sumber_foto, use_container_width=True)
        else:
            st.image(
                "https://placehold.co/400x260/F1F5F9/94A3B8?text=Foto+Belum+Tersedia",
                use_container_width=True,
            )

        if st.button("🔍 Lihat Foto Rak", key=f"btn_foto_{item['id']}", use_container_width=True):
            sumber_tampil = sumber_foto or "https://placehold.co/600x400/F1F5F9/94A3B8?text=Foto+Belum+Tersedia"
            tampilkan_lightbox(sumber_tampil, item["nama_barang"])

        st.markdown(
            f'<span class="badge" style="background:{warna_bg};color:{warna_teks};">{label}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="nama-barang">{item["nama_barang"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<span class="label-field">Kode:</span> {item["kode_barang"]}', unsafe_allow_html=True)
        st.markdown(f'<span class="label-field">Ukuran:</span> {item.get("ukuran") or "-"}', unsafe_allow_html=True)
        st.markdown(f'<span class="label-field">Lokasi:</span> {item.get("lokasi_barang") or "-"}', unsafe_allow_html=True)
        if item.get("similar_name"):
            st.markdown(f'<span class="label-field">Nama lain:</span> {item["similar_name"]}', unsafe_allow_html=True)
        st.markdown(f'<span class="label-field">Sisa Stok:</span> <b>{item["stok"]}</b>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# HALAMAN: CARI BARANG (PUBLIK) — hero section + filter row + grid
# ---------------------------------------------------------------------------
if st.session_state.halaman == "cari":
    st.markdown('<div class="hero-title">Cari barang di gudang</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">Ketik kode barang, nama barang, ukuran, atau nama lain (similar name).</div>',
        unsafe_allow_html=True,
    )

    keyword = st.text_input(
        "Cari",
        placeholder="🔎  Contoh: GFA77, GEARBOX, atau ukuran spesifik...",
        label_visibility="collapsed",
        key="kw_cari",
    )

    daftar_lokasi = db.get_semua_lokasi()
    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])
    with col_f1:
        filter_lokasi = st.selectbox("Lokasi", ["Semua Lokasi"] + daftar_lokasi, key="filter_lokasi")
    with col_f2:
        filter_status = st.selectbox(
            "Status", ["Semua", "Tersedia", "Stok Menipis", "Stok Habis"], key="filter_status"
        )
    with col_f3:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        if st.button("↺ Reset", use_container_width=True):
            for k in ["kw_cari", "filter_lokasi", "filter_status"]:
                st.session_state.pop(k, None)
            st.rerun()

    lokasi_pilih = None if filter_lokasi == "Semua Lokasi" else filter_lokasi
    hasil = db.search_barang(keyword, lokasi=lokasi_pilih, status_filter=filter_status)

    if not hasil:
        st.markdown(
            """
            <div style="text-align:center; padding:70px 0; color:#94A3B8;">
                <div style="font-size:44px;">📭</div>
                <p style="font-weight:600; margin-top:8px;">Barang tidak ditemukan</p>
                <p style="font-size:13px;">Coba kata kunci lain, atau hubungi admin gudang.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.caption(f"Ditemukan {len(hasil)} barang")
        kolom = st.columns(3)
        for i, item in enumerate(hasil):
            with kolom[i % 3]:
                render_kartu(item)

# ---------------------------------------------------------------------------
# HALAMAN: ADMIN
# ---------------------------------------------------------------------------
else:
    if not st.session_state.is_admin:
        st.markdown('<div class="hero-title">Login Admin</div>', unsafe_allow_html=True)
        with st.form("form_login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Masuk")

        if submit:
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                st.session_state.is_admin = True
                st.rerun()
            else:
                st.error("Username atau password salah.")

    else:
        col_judul, col_logout = st.columns([5, 1])
        with col_judul:
            st.markdown(
                f'<div class="hero-title">Dashboard Admin — Total barang: {db.total_barang()}</div>',
                unsafe_allow_html=True,
            )
        with col_logout:
            if st.button("Logout", use_container_width=True):
                st.session_state.is_admin = False
                st.session_state.halaman = "cari"
                st.rerun()

        tab_import, tab_kelola, tab_tambah = st.tabs(
            ["📥 Import Excel/CSV", "📋 Kelola Barang", "➕ Tambah/Edit Manual"]
        )

        # --- TAB IMPORT ---
        with tab_import:
            st.markdown(
                "Header wajib persis: `no stok revisi, kode barang, nama barang, Ukuran, "
                "Stok, Lokasi Barang, Foto Barang, Similiar Name`. Kode barang yang sudah "
                "ada otomatis di-**update** (upsert), bukan ditimpa/reset."
            )
            file_upload = st.file_uploader("Pilih file Excel (.xlsx) atau CSV", type=["xlsx", "csv"])
            if file_upload and st.button("Upload & Import"):
                try:
                    df = db.baca_file(file_upload)
                    hasil = db.import_dataframe(df)
                    st.success(
                        f"Import selesai. Ditambah: {hasil['ditambah']}, "
                        f"Diupdate: {hasil['diupdate']}, Dilewati: {hasil['dilewati']} "
                        f"dari total {hasil['total_baris']} baris."
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal import: {e}")

        # --- TAB KELOLA (tabel + edit/hapus) ---
        with tab_kelola:
            q = st.text_input("Cari di tabel", key="cari_tabel")
            daftar = db.search_barang(q)

            if not daftar:
                st.info("Belum ada data barang.")
            else:
                for item in daftar:
                    with st.expander(f"{item['nama_barang']} — {item['kode_barang']} (Stok: {item['stok']})"):
                        sumber_foto = db.foto_source(item.get("foto_barang"))
                        c1, c2 = st.columns([1, 3])
                        with c1:
                            if sumber_foto:
                                st.image(sumber_foto, use_container_width=True)
                            else:
                                st.caption("Belum ada foto")
                        with c2:
                            st.write(f"**Ukuran:** {item.get('ukuran') or '-'}")
                            st.write(f"**Lokasi:** {item.get('lokasi_barang') or '-'}")
                            st.write(f"**Nama lain:** {item.get('similar_name') or '-'}")

                        col_edit, col_hapus = st.columns(2)
                        with col_edit:
                            if st.button("✏️ Edit barang ini", key=f"edit_{item['id']}"):
                                st.session_state["edit_item_id"] = item["id"]
                                st.info("Buka tab '➕ Tambah/Edit Manual' — form sudah terisi otomatis.")
                        with col_hapus:
                            if st.button("🗑️ Hapus", key=f"hapus_{item['id']}"):
                                db.hapus_barang(item["id"])
                                st.success(f"Barang '{item['nama_barang']}' dihapus.")
                                st.rerun()

        # --- TAB TAMBAH / EDIT MANUAL ---
        with tab_tambah:
            edit_id = st.session_state.get("edit_item_id")
            item_edit = db.get_by_id(edit_id) if edit_id else None

            if item_edit:
                st.info(f"Mode edit: **{item_edit['nama_barang']}** ({item_edit['kode_barang']})")
                if st.button("Batal edit / Tambah baru"):
                    st.session_state["edit_item_id"] = None
                    st.rerun()

            with st.form("form_barang", clear_on_submit=False):
                no_stok = st.text_input("No Stok Revisi", value=(item_edit or {}).get("no_stok_revisi") or "")
                kode = st.text_input("Kode Barang *", value=(item_edit or {}).get("kode_barang") or "")
                nama = st.text_input("Nama Barang *", value=(item_edit or {}).get("nama_barang") or "")
                col_a, col_b = st.columns(2)
                with col_a:
                    ukuran = st.text_input("Ukuran", value=(item_edit or {}).get("ukuran") or "")
                with col_b:
                    stok = st.number_input("Stok", min_value=0, value=int((item_edit or {}).get("stok") or 0))
                lokasi = st.text_input("Lokasi Barang", value=(item_edit or {}).get("lokasi_barang") or "")
                similar = st.text_input("Similiar Name", value=(item_edit or {}).get("similar_name") or "")

                st.markdown("**Foto Rak (opsional)**")
                nilai_foto_url = (item_edit or {}).get("foto_barang") or ""
                foto_url = st.text_input(
                    "Link URL gambar langsung",
                    value=nilai_foto_url if nilai_foto_url.startswith("http") else "",
                )
                foto_file = st.file_uploader("Atau upload file gambar (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])

                simpan = st.form_submit_button("💾 Simpan Barang")

            if simpan:
                if not kode or not nama:
                    st.error("Kode barang dan nama barang wajib diisi.")
                else:
                    foto_barang_final = (item_edit or {}).get("foto_barang")
                    if foto_url:
                        foto_barang_final = foto_url
                    if foto_file is not None:
                        ext = foto_file.name.rsplit(".", 1)[-1].lower()
                        nama_unik = f"{uuid.uuid4().hex}.{ext}"
                        with open(os.path.join(db.UPLOAD_DIR, nama_unik), "wb") as f:
                            f.write(foto_file.getbuffer())
                        foto_barang_final = nama_unik

                    data = {
                        "no_stok_revisi": no_stok or None,
                        "kode_barang": kode.strip(),
                        "nama_barang": nama.strip(),
                        "ukuran": ukuran or None,
                        "stok": int(stok),
                        "lokasi_barang": lokasi or None,
                        "similar_name": similar or None,
                        "foto_barang": foto_barang_final,
                    }
                    db.simpan_manual(edit_id, data)
                    st.session_state["edit_item_id"] = None
                    st.success(f"Barang '{nama}' berhasil disimpan.")
                    st.rerun()

st.markdown("---")
st.caption("Sistem Pencarian & Manajemen Inventaris Gudang · Data tersimpan lokal (SQLite)")
