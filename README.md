# SMART_UMKM

Aplikasi web Flask untuk UMKM. Ada dua bagian:

1. **AI Forecaster** (`/`) — prediksi stok dan analisis bisnis dengan model ML dan Gemini API.
2. **Modul Operasional** (v2.0) — kasir harian dan pencatatan operasional dengan database Supabase.

## Persiapan

### 1. Virtual environment

Semua perintah jalankan dengan venv:

```bash
.\venv\Scripts\activate
```

### 2. Isi file `.env`

```env
GEMINI_API_KEY=...
SUPABASE_URL=...
SUPABASE_KEY=...
```

Ambil `SUPABASE_URL` dan `SUPABASE_KEY` dari dashboard Supabase (Project Settings > API).

### 3. Buat tabel database

Buka SQL Editor di dashboard Supabase, tempel isi `schema.sql`, lalu jalankan.

### 4. Jalankan aplikasi

```bash
.\venv\Scripts\python.exe app.py
```

Aplikasi berjalan di `http://127.0.0.1:5000`.

## Halaman dan Cara Masuk

| Halaman | URL | Fungsi |
|---|---|---|
| AI Forecaster | `http://127.0.0.1:5000/` | Halaman utama. Prediksi stok dan AI Business Advisor. |
| Dashboard | `http://127.0.0.1:5000/dashboard` | Ringkasan: penjualan hari ini, penjualan bulan ini, total utang, jumlah stok menipis, dan tombol aksi cepat. |
| Penjualan | `http://127.0.0.1:5000/penjualan` | Catat transaksi penjualan. Stok berkurang otomatis. Pembayaran Tempo/Kasbon membuat piutang otomatis. |
| Produk & Stok | `http://127.0.0.1:5000/produk` | Kelola produk, harga beli, harga jual, dan stok. Status otomatis: Tersedia, Menipis, Habis. |
| Piutang | `http://127.0.0.1:5000/piutang` | Catat utang pelanggan dan cicilan. Status otomatis: Belum Lunas, Jatuh Tempo, Lunas. |
| Pengeluaran | `http://127.0.0.1:5000/pengeluaran` | Catat arus kas keluar operasional dan kulakan. |
| Daftar Belanja | `http://127.0.0.1:5000/belanja` | Rencana belanja. Tandai selesai, edit, atau hapus. |

Dari halaman lain, semua halaman modul operasional bisa dibuka lewat menu sidebar di kiri. Untuk kembali ke AI Forecaster, klik **AI Forecaster** di sidebar atau buka `/`.

## Aksi di Setiap Halaman

- **Tambah**: isi form di bagian atas halaman, lalu klik **Simpan**.
- **Edit**: klik **Edit** pada baris tabel. Form di atas akan terisi data. Klik **Simpan** atau **Batal**.
- **Hapus**: klik **Hapus** pada baris tabel, lalu setujui konfirmasi.
- **Bayar cicilan (Piutang)**: isi nominal di kolom **Bayar** pada baris piutang, lalu klik **Bayar**.
- **Tandai selesai (Daftar Belanja)**: klik **Tandai Selesai** pada baris tabel.
- **Tambah item penjualan**: klik **+ Tambah Item** di form penjualan. Total dihitung otomatis.

## Struktur File

```
smartUMKM/
├── app.py                  # Aplikasi utama (AI Forecaster) + register blueprint
├── database.py             # Koneksi Supabase dari .env
├── operasional.py          # Route dan logika CRUD modul operasional
├── schema.sql              # SQL tabel Supabase
├── requirements.txt        # Daftar library Python
├── templates/
│   ├── index.html          # Halaman AI Forecaster (jangan diubah)
│   ├── base_ops.html       # Layout modul operasional (sidebar)
│   ├── dashboard.html
│   ├── penjualan.html
│   ├── produk.html
│   ├── piutang.html
│   ├── pengeluaran.html
│   └── belanja.html
├── PRD.md                  # Spesifikasi produk
├── AGENTS.md               # Panduan pengembangan
└── Skils.md                # Panduan gaya UI/UX
```
