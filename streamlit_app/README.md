# Sistem Pencarian & Manajemen Inventaris Gudang (Versi Streamlit)

Versi ini ditulis ulang penuh pakai **Streamlit** (bukan Flask lagi), supaya bisa
langsung dideploy gratis ke **Streamlit Community Cloud** tanpa perlu kartu
kredit/debit sama sekali.

## Struktur Proyek

```
streamlit_app/
├── app.py                     # Seluruh UI: pencarian, login admin, dashboard
├── db.py                      # Koneksi SQLite, fungsi CRUD & upsert import Excel
├── requirements.txt
├── .streamlit/
│   └── secrets.toml.example    # Contoh kredensial admin untuk Streamlit Cloud
├── sample_data/
│   └── template_import_barang.xlsx   # Contoh file Excel siap import
├── data/
│   ├── gudang.db                # Database SQLite (dibuat otomatis saat run)
│   └── uploads/                 # Foto yang diupload lewat form admin
└── COLAB_NOTEBOOK.ipynb        # Untuk uji coba di Google Colab + ngrok
```

## ⚠️ Catatan Soal Foto di Excel

Sama seperti versi sebelumnya: kalau kolom `Foto Barang` di file Excel Anda
berisi gambar yang disisipkan lewat fitur **"Insert Picture in Cell"**
(`=DISPIMG(...)`), itu **tidak bisa terbaca otomatis**. Gunakan link URL
gambar langsung di kolom itu, atau lengkapi foto satu-satu lewat tab
**"Tambah/Edit Manual"** di dashboard admin (upload file atau paste link URL).

## 1. Menjalankan di Google Colab + ngrok (Uji Coba)

1. Buka https://colab.research.google.com
2. **File → Upload notebook** → pilih `COLAB_NOTEBOOK.ipynb`
3. Jalankan cell 1, 2, 3 berurutan (Shift + Enter)
4. Siapkan **ngrok authtoken** gratis dari https://dashboard.ngrok.com/get-started/your-authtoken
5. URL publik ngrok akan muncul di output cell terakhir

Login admin default: `admin` / `admin123` (segera ganti lewat environment
variable / secrets sebelum dipakai staf lain).

> Data di Colab **hilang saat runtime restart** — hanya untuk uji coba awal.

## 2. Menjalankan di Komputer Lokal

```bash
cd streamlit_app
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Browser otomatis terbuka ke `http://localhost:8501`.

## 3. Push ke GitHub

```bash
cd streamlit_app
git init
git add .
git commit -m "Initial commit - Sistem Inventaris Gudang (Streamlit)"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```

## 4. Deploy Gratis ke Streamlit Community Cloud (Tanpa Kartu)

1. Buka https://share.streamlit.io dan login pakai akun GitHub
2. Klik **"Create app"** / **"New app"**
3. Pilih repository, branch `main`, dan **Main file path**: `app.py`
4. Klik bagian **"Advanced settings"** → **Secrets**, isi:
   ```toml
   ADMIN_USERNAME = "username_pilihan_anda"
   ADMIN_PASSWORD = "password_kuat_pilihan_anda"
   ```
5. Klik **Deploy**

Tunggu 1-3 menit, aplikasi otomatis live di URL seperti:
```
https://nama-app-anda.streamlit.app
```
URL ini yang dibagikan ke semua staf.

> **Catatan penyimpanan data:** Streamlit Community Cloud me-reset ulang
> penyimpanan disk aplikasi setiap kali app di-restart/redeploy (misalnya
> setelah `git push` baru, atau tidur karena tidak diakses lama). Artinya
> **data SQLite & foto upload bisa hilang** kalau itu terjadi. Untuk
> pemakaian jangka panjang oleh banyak staf, sangat disarankan pindahkan
> data ke database eksternal gratis seperti **Supabase (PostgreSQL)** atau
> **Turso (SQLite cloud)** — kabari saya kalau mau dibantu migrasi ke salah
> satunya nanti.

## 5. Update Aplikasi

```bash
git add .
git commit -m "Update fitur X"
git push
```
Streamlit Cloud otomatis redeploy setiap ada push baru ke branch `main`.

## 6. Alur Kerja Admin Sehari-hari

1. Buka aplikasi, pilih menu **🔐 Admin** di sidebar, login
2. Tab **📥 Import Excel/CSV** — upload file terbaru, data otomatis upsert
3. Tab **📋 Kelola Barang** — cari, edit, atau hapus barang; klik "Edit" untuk
   membuka form di tab sebelah dengan data terisi otomatis
4. Tab **➕ Tambah/Edit Manual** — lengkapi foto rak lewat upload file atau
   link URL, atau tambah barang baru satu-satu
5. Staf gudang tinggal buka menu **🔍 Cari Barang** untuk mencari kode/nama/
   ukuran/nama lain barang secara real-time
