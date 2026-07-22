"""
Modul database: koneksi SQLite, skema tabel, dan fungsi CRUD + upsert.
Sengaja pakai sqlite3 langsung (bukan ORM) supaya ringan & mudah dites di Colab.
"""
import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "gudang.db")
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "data", "uploads")

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

KOLOM_MAP = {
    "no stok revisi": "no_stok_revisi",
    "kode barang": "kode_barang",
    "nama barang": "nama_barang",
    "Ukuran": "ukuran",
    "Stok": "stok",
    "Lokasi Barang": "lokasi_barang",
    "Foto Barang": "foto_barang",
    "Similiar Name": "similar_name",
}
KOLOM_WAJIB = ["kode barang", "nama barang"]


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS barang (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            no_stok_revisi TEXT,
            kode_barang TEXT UNIQUE NOT NULL,
            nama_barang TEXT NOT NULL,
            ukuran TEXT,
            stok INTEGER DEFAULT 0,
            lokasi_barang TEXT,
            foto_barang TEXT,
            similar_name TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def status_stok(stok):
    """Mengembalikan (label, warna_hex, warna_teks) sesuai jumlah stok."""
    if stok is None or stok <= 0:
        return "Stok Habis", "#C53030", "#FFFFFF"
    elif stok <= 10:
        return "Stok Menipis", "#F59E0B", "#1E293B"
    else:
        return "Tersedia", "#16A34A", "#FFFFFF"


def foto_source(foto_barang):
    """Mengembalikan sumber gambar yang bisa dipakai st.image (URL atau path lokal)."""
    if not foto_barang:
        return None
    foto = foto_barang.strip()
    if foto.startswith("http://") or foto.startswith("https://"):
        return foto
    path_lokal = os.path.join(UPLOAD_DIR, foto)
    return path_lokal if os.path.exists(path_lokal) else None


def get_semua_lokasi():
    """Daftar lokasi unik (untuk dropdown filter), diurutkan alfabet."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT DISTINCT lokasi_barang FROM barang WHERE lokasi_barang IS NOT NULL AND lokasi_barang != '' ORDER BY lokasi_barang ASC"
    ).fetchall()
    conn.close()
    return [r["lokasi_barang"] for r in rows]


def search_barang(keyword="", lokasi=None, status_filter=None):
    conn = get_conn()
    klausa = []
    param = []

    if keyword:
        kata = f"%{keyword}%"
        klausa.append(
            "(kode_barang LIKE ? COLLATE NOCASE OR nama_barang LIKE ? COLLATE NOCASE "
            "OR similar_name LIKE ? COLLATE NOCASE OR ukuran LIKE ? COLLATE NOCASE)"
        )
        param += [kata, kata, kata, kata]

    if lokasi:
        klausa.append("lokasi_barang = ?")
        param.append(lokasi)

    query = "SELECT * FROM barang"
    if klausa:
        query += " WHERE " + " AND ".join(klausa)
    query += " ORDER BY nama_barang ASC"

    rows = conn.execute(query, param).fetchall()
    conn.close()
    hasil = [dict(r) for r in rows]

    if status_filter and status_filter != "Semua":
        hasil = [h for h in hasil if status_stok(h["stok"])[0] == status_filter]

    return hasil


def get_by_id(item_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM barang WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def total_barang():
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) AS n FROM barang").fetchone()["n"]
    conn.close()
    return n


def simpan_manual(item_id, data):
    """
    Menyimpan barang secara manual (tambah baru / edit).
    data: dict dengan key no_stok_revisi, kode_barang, nama_barang, ukuran,
          stok, lokasi_barang, foto_barang, similar_name
    """
    conn = get_conn()
    if item_id:
        conn.execute(
            """
            UPDATE barang SET no_stok_revisi=?, kode_barang=?, nama_barang=?, ukuran=?,
                   stok=?, lokasi_barang=?, foto_barang=?, similar_name=?
            WHERE id=?
            """,
            (
                data.get("no_stok_revisi"), data["kode_barang"], data["nama_barang"],
                data.get("ukuran"), data.get("stok", 0), data.get("lokasi_barang"),
                data.get("foto_barang"), data.get("similar_name"), item_id,
            ),
        )
    else:
        existing = conn.execute(
            "SELECT id FROM barang WHERE kode_barang = ?", (data["kode_barang"],)
        ).fetchone()
        if existing:
            conn.execute(
                """
                UPDATE barang SET no_stok_revisi=?, nama_barang=?, ukuran=?,
                       stok=?, lokasi_barang=?, foto_barang=?, similar_name=?
                WHERE kode_barang=?
                """,
                (
                    data.get("no_stok_revisi"), data["nama_barang"], data.get("ukuran"),
                    data.get("stok", 0), data.get("lokasi_barang"), data.get("foto_barang"),
                    data.get("similar_name"), data["kode_barang"],
                ),
            )
        else:
            conn.execute(
                """
                INSERT INTO barang (no_stok_revisi, kode_barang, nama_barang, ukuran,
                                     stok, lokasi_barang, foto_barang, similar_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.get("no_stok_revisi"), data["kode_barang"], data["nama_barang"],
                    data.get("ukuran"), data.get("stok", 0), data.get("lokasi_barang"),
                    data.get("foto_barang"), data.get("similar_name"),
                ),
            )
    conn.commit()
    conn.close()


def hapus_barang(item_id):
    conn = get_conn()
    conn.execute("DELETE FROM barang WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def _bersihkan(val):
    if pd.isna(val):
        return None
    if isinstance(val, str):
        val = val.strip()
        return val if val != "" else None
    return val


def import_dataframe(df):
    """Upsert massal dari DataFrame hasil baca Excel/CSV."""
    df.columns = [str(c).strip() for c in df.columns]
    hilang = [k for k in KOLOM_WAJIB if k not in df.columns]
    if hilang:
        raise ValueError(f"Kolom wajib tidak ditemukan: {', '.join(hilang)}")

    conn = get_conn()
    ditambah, diupdate, dilewati = 0, 0, 0

    for _, row in df.iterrows():
        kode = _bersihkan(row.get("kode barang"))
        if not kode:
            dilewati += 1
            continue

        data = {}
        for kolom_excel, field_db in KOLOM_MAP.items():
            if kolom_excel in df.columns:
                nilai = _bersihkan(row.get(kolom_excel))
                if field_db == "stok":
                    try:
                        nilai = int(nilai) if nilai is not None else 0
                    except (ValueError, TypeError):
                        nilai = 0
                data[field_db] = nilai

        existing = conn.execute(
            "SELECT id FROM barang WHERE kode_barang = ?", (kode,)
        ).fetchone()

        if existing:
            conn.execute(
                """
                UPDATE barang SET no_stok_revisi=?, nama_barang=?, ukuran=?,
                       stok=?, lokasi_barang=?, foto_barang=?, similar_name=?
                WHERE kode_barang=?
                """,
                (
                    data.get("no_stok_revisi"), data.get("nama_barang"), data.get("ukuran"),
                    data.get("stok", 0), data.get("lokasi_barang"), data.get("foto_barang"),
                    data.get("similar_name"), kode,
                ),
            )
            diupdate += 1
        else:
            conn.execute(
                """
                INSERT INTO barang (no_stok_revisi, kode_barang, nama_barang, ukuran,
                                     stok, lokasi_barang, foto_barang, similar_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.get("no_stok_revisi"), kode, data.get("nama_barang"),
                    data.get("ukuran"), data.get("stok", 0), data.get("lokasi_barang"),
                    data.get("foto_barang"), data.get("similar_name"),
                ),
            )
            ditambah += 1

    conn.commit()
    conn.close()
    return {"ditambah": ditambah, "diupdate": diupdate, "dilewati": dilewati, "total_baris": len(df)}


def baca_file(file_obj):
    nama = file_obj.name.lower()
    if nama.endswith(".csv"):
        return pd.read_csv(file_obj)
    return pd.read_excel(file_obj, engine="openpyxl")
