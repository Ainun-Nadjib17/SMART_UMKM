AGENTS.md — Panduan Pengembangan AI Coding Agent (SMART_UMKM)

Dokumen ini merupakan instruksi wajib bagi AI Coding Agent (Cursor, Windsurf, Copilot, Cline, dll.) saat bekerja pada repositori E:\smartUMKM. Baca dan patuhi seluruh aturan di bawah ini sebelum membaca, memodifikasi, atau membuat file apa pun.

1. Gambaran Umum Proyek & Konteks

SMART_UMKM adalah aplikasi web berbasis Python Flask yang awalnya berfungsi sebagai sistem AI Business Forecasting & Analysis menggunakan model Machine Learning (smartumkm_forecaster(2).pkl) dan Gemini API.

Proyek ini sedang diperluas (v2.0) untuk menambahkan Modul Operasional & Kasir Harian (Dashboard, Penjualan, Produk & Stok, Piutang, Pengeluaran, dan Daftar Belanja) menggunakan Supabase (PostgreSQL) sebagai database utama, mengacu pada spesifikasi lengkap di PRD.md.

2. Aturan Mutlak (STRICT CONSTRAINTS — DILARANG DILANGGAR)

BATASAN MODIFIKASI templates/index.html (DESIGN-ONLY):

File templates/index.html BOLEH diubah HANYA untuk kebutuhan desain visual/UI (CSS, warna, tipografi, layout visual, dan tombol navigasi ke /dashboard) agar selaras dengan desain modul baru.

Dilarang mengubah struktur fungsional, elemen <form>, atribut id, name, action, method, variabel Jinja2 ({{ ... }} / {% ... %}), maupun blok <script> / fungsi JavaScript yang sudah ada di templates/index.html.

Route / harus tetap merender templates/index.html tanpa perubahan perilaku atau fungsi sedikit pun.

JANGAN RUSAK STRUKTUR & FUNGSI LAMA DI app.py:

Dilarang mengubah nama fungsi, signature route, variabel global, pemuatan model .pkl, pembacaan .env lama, atau logika analisis AI yang sudah ada di app.py.

Untuk menambahkan modul baru, gunakan pola Flask Blueprint di file terpisah (operasional.py), lalu lakukan import dan app.register_blueprint(operasional_bp) di bagian bawah app.py (sebelum if __name__ == '__main__':).

WAJIB GUNAKAN VIRTUAL ENVIRONMENT (venv):

Lokasi proyek: E:\smartUMKM

Sebelum menjalankan perintah pip atau python, pastikan selalu menggunakan interpreter dari venv:

.\venv\Scripts\activate


Atau jalankan langsung tanpa aktivasi global:

.\venv\Scripts\python.exe app.py
.\venv\Scripts\pip.exe install supabase python-dotenv


KEAMANAN KREDENSIAL .env:

Jangan pernah menimpa isi file .env yang sudah ada. Tambahkan SUPABASE_URL dan SUPABASE_KEY pada baris baru menggunakan os.getenv(...) melalui python-dotenv.

Jangan pernah menulis hardcode URL atau API Key Supabase di dalam kode Python.

3. Arsitektur & Standar Implementasi (Supabase Stack)

3.1. Database Layer (database.py & Supabase PostgreSQL)

Gunakan library resmi supabase (from supabase import create_client, Client) yang diinisialisasi di database.py.

Pastikan database.py memanggil load_dotenv() dan membaca os.getenv("SUPABASE_URL") serta os.getenv("SUPABASE_KEY").

Tabel-tabel di Supabase PostgreSQL yang digunakan (sesuai PRD.md):

produk (id, nama, stok, harga_beli, harga_jual, created_at)

penjualan (id, tanggal, total, pembayaran, status, catatan, created_at)

penjualan_detail (id, penjualan_id, produk_id, qty, harga_satuan, subtotal)

piutang (id, pelanggan, tanggal, jatuh_tempo, awal, dibayar, sisa, status, created_at)

pengeluaran (id, tanggal, jenis, kategori, deskripsi, nominal, created_at)

daftar_belanja (id, nama_daftar, items, status, tanggal, created_at)

Seluruh query dilakukan via Supabase PostgREST client (supabase.table("nama_tabel").select/insert/update/delete...execute()) dan selalu bungkus operasi database dalam blok try ... except Exception as e: agar aplikasi tidak crash jika koneksi internet terputus sementara.

3.2. Backend Routing (operasional.py)

Seluruh route operasional didefinisikan di operasional.py menggunakan Blueprint('operasional', __name__):

GET /dashboard $\rightarrow$ Merender dashboard.html dengan data agregasi:

penjualan_hari_ini (Total kolom total dari penjualan pada tanggal hari ini date.today().isoformat())

penjualan_bulan_ini (Total kolom total dari penjualan pada bulan & tahun berjalan)

total_utang (Total kolom sisa dari tabel piutang di mana status != 'Lunas')

Jumlah produk dengan stok menipis/habis (stok <= 5) untuk indikator peringatan.

GET/POST /penjualan (+ endpoint edit/hapus) $\rightarrow$ CRUD Penjualan.

Aturan Bisnis: Saat transaksi penjualan baru disimpan (insert ke penjualan & penjualan_detail), ambil stok produk saat ini lalu update kolom stok pada tabel produk (stok_baru = max(0, stok_lama - qty)). Jika metode pembayaran adalah Tempo / Belum Lunas, otomatis insert entri baru pada tabel piutang.

GET/POST /produk (+ endpoint edit/hapus) $\rightarrow$ CRUD Produk & Stok.

Aturan Status Otomatis: Habis jika stok <= 0, Menipis jika 1 <= stok <= 5, Tersedia jika stok > 5.

GET/POST /piutang (+ endpoint cicil/edit/hapus) $\rightarrow$ CRUD Piutang.

Aturan Bisnis: sisa = awal - dibayar. Jika sisa <= 0, set sisa = 0 dan status = 'Lunas'. Jika sisa > 0 dan jatuh_tempo < hari_ini, set status = 'Jatuh Tempo', selain itu 'Belum Lunas'.

GET/POST /pengeluaran (+ endpoint edit/hapus) $\rightarrow$ CRUD Pengeluaran.

GET/POST /belanja (+ endpoint toggle status/edit/hapus) $\rightarrow$ CRUD Daftar Belanja.

3.3. Frontend Templates (templates/)

Gunakan Tailwind CSS (via CDN) atau Bootstrap 5 (via CDN) agar tampilan modern, bersih, responsif, dan tanpa perlu proses build Node.js/npm.

Buat templates/base_ops.html sebagai parent template (menggunakan {% extends "base_ops.html" %}) yang memuat:

Sidebar/Navbar navigasi ke: Dashboard (/dashboard), Penjualan (/penjualan), Produk & Stok (/produk), Piutang (/piutang), Pengeluaran (/pengeluaran), Daftar Belanja (/belanja), serta tombol kembali ke AI Forecaster (/).

Custom Jinja2 filter untuk format mata uang Rupiah (contoh: Rp 150.000).

4. Alur Kerja Agent (Execution Workflow)

Saat diminta mengimplementasikan fitur dari PRD.md, ikuti urutan langkah berikut:

Inspeksi Awal: Baca app.py (hanya untuk melihat inisialisasi app = Flask(__name__), secret_key, dan port yang digunakan), requirements.txt, serta templates/index.html (hanya untuk memetakan struktur DOM, atribut id/name, dan script yang wajib dipertahankan saat redesign).

Cek Dependencies: Pastikan supabase dan python-dotenv terpasang di venv dan tercatat di requirements.txt.

Buat Layer Database (database.py): Buat modul koneksi Supabase Client yang mengambil kredensial dari .env.

Buat Blueprint Operasional (operasional.py): Implementasikan seluruh route CRUD dan logika bisnis menggunakan supabase.table(...).

Buat Template HTML: Buat templates/base_ops.html, dashboard.html, penjualan.html, produk.html, piutang.html, pengeluaran.html, dan belanja.html. Perbarui desain templates/index.html hanya pada tampilan visual/CSS tanpa mengubah struktur dan fungsi yang ada.

Integrasi Aman ke app.py: Tambahkan from operasional import operasional_bp dan app.register_blueprint(operasional_bp) di app.py tanpa menyentuh kode lama. Pastikan app.secret_key tersedia untuk Flask flash().

Verifikasi: Jalankan .\venv\Scripts\python.exe app.py dan pastikan tidak ada SyntaxError, ImportError, atau error koneksi Supabase.