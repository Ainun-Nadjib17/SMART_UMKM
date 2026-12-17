PRODUCT REQUIREMENTS DOCUMENT (PRD)Nama Produk: SMART_UMKM — Modul Operasional & Kasir HarianVersi: 2.0 (Expansion Release — Supabase Edition)Direktori Proyek: E:\smartUMKMEnvironment: Windows (E:\smartUMKM\venv), Python Flask, Supabase (PostgreSQL)1. Tujuan & Batasan Teknis (Strict Constraints)Pengembangan ini menambahkan sistem pencatatan operasional harian UMKM (transaksi penjualan, manajemen produk & stok, piutang pelanggan, pengeluaran toko, dan daftar belanja) ke dalam aplikasi Flask yang sudah ada tanpa mengganggu fitur Machine Learning Forecasting dan AI Analysis yang sudah berjalan.Aturan Wajib Pengembangan:Isolasi templates/index.html: File templates/index.html tidak boleh disentuh, diubah, atau ditimpa sama sekali. Halaman ini tetap menjadi halaman utama (/) untuk fitur AI Forecasting & Business Analysis (smartumkm_forecaster(2).pkl & Gemini API).Integritas app.py: Penambahan route, koneksi database, dan logika CRUD baru diperbolehkan menggunakan pola Flask Blueprint lalu di-register di app.py, tetapi dilarang mengubah struktur, nama variabel global, model loader, maupun fungsi/route yang sudah ada.Database Cloud (Supabase): Seluruh data operasional disimpan pada database PostgreSQL di Supabase melalui library supabase-py, dengan kredensial SUPABASE_URL dan SUPABASE_KEY yang disimpan aman di file .env.Environment Eksekusi: Seluruh instalasi library baru dan eksekusi aplikasi wajib dijalankan menggunakan virtual environment lokal (venv):E:\smartUMKM\venv\Scripts\activate
python app.py
2. Arsitektur Routing & NavigasiAgar tidak bentrok dengan route utama (/ yang merender templates/index.html), seluruh modul baru ditempatkan pada route terpisah yang saling terhubung melalui navigasi khusus modul operasional:HalamanRoute URLTemplate FileAkses dari DashboardAI Forecasting (Existing)/templates/index.html (Locked)Tombol navigasi "Ke AI Forecaster"Dashboard Operasional/dashboardtemplates/dashboard.htmlHalaman utama operasionalPenjualan/penjualantemplates/penjualan.htmlQuick Action: Tambah PenjualanProduk & Stok/produktemplates/produk.htmlQuick Action: Lihat StokPiutang/piutangtemplates/piutang.htmlQuick Action: PiutangPengeluaran/pengeluarantemplates/pengeluaran.htmlQuick Action: PengeluaranDaftar Belanja/belanjatemplates/belanja.htmlQuick Action: Belanja3. Spesifikasi Fitur Per Halaman3.1. Halaman Dashboard (/dashboard)Berfungsi sebagai pusat kendali harian pemilik UMKM untuk memantau ringkasan finansial dan akses cepat ke seluruh modul operasional.Summary Cards (KPI Utama):Penjualan Hari Ini: Total akumulasi nominal transaksi penjualan pada tanggal hari ini (CURRENT_DATE).Penjualan Bulan Ini: Total akumulasi nominal transaksi penjualan pada bulan dan tahun berjalan.Total Utang (Piutang Pelanggan): Total akumulasi kolom Sisa dari seluruh data piutang yang belum lunas (Status != 'Lunas').Quick Action Menu (Tombol Navigasi Cepat):Tambah Penjualan $\rightarrow$ mengarah ke /penjualan (membuka form/modal tambah penjualan).Lihat Stok $\rightarrow$ mengarah ke /produk (menampilkan indikator peringatan jika ada stok menipis/habis).Piutang $\rightarrow$ mengarah ke /piutang.Pengeluaran $\rightarrow$ mengarah ke /pengeluaran.Belanja $\rightarrow$ mengarah ke /belanja.3.2. Halaman Penjualan (/penjualan)Mencatat transaksi penjualan harian dan secara otomatis mengurangi stok produk terkait.Struktur Tabel Utama:KolomTipe DataKeteranganTanggalDateTanggal transaksi terjadi (default: hari ini).TotalCurrency (IDR)Total nominal transaksi penjualan.PembayaranEnum / StringMetode pembayaran (Tunai, QRIS, Transfer, Tempo/Kasbon).StatusBadge StatusLunas atau Belum Lunas (otomatis terhubung ke Piutang jika metode Tempo).Logika Bisnis:User memilih produk dari master Produk & Stok beserta jumlah (qty).Sistem menghitung total nominal otomatis berdasarkan Harga Jual.Saat transaksi disimpan: stok produk berkurang otomatis sesuai qty terjual. Jika pembayaran Tempo/Kasbon, sistem otomatis membuat catatan baru di halaman Piutang.3.3. Halaman Produk & Stok (/produk)Mengelola master data barang dagangan, harga modal, harga jual, dan pemantauan ketersediaan stok.Struktur Tabel Utama:KolomTipe DataKeteranganNamaStringNama produk atau varian barang.StokIntegerJumlah unit barang yang tersedia saat ini.Harga BeliCurrency (IDR)Harga modal / HPP per unit.Harga JualCurrency (IDR)Harga jual ke pelanggan per unit.StatusBadge StatusOtomatis berdasarkan jumlah stok: Tersedia (Stok > 5), Menipis (Stok 1–5), Habis (Stok = 0).AksiAction ButtonsEdit (ubah data/harga/stok), Hapus.3.4. Halaman Piutang (/piutang)Mencatat pelanggan yang berutang (kasbon/tempo), memantau tanggal jatuh tempo, dan mencatat pembayaran cicilan/pelunasan.Struktur Tabel Utama:KolomTipe DataKeteranganPelangganStringNama pelanggan atau kontak yang berutang.TanggalDateTanggal piutang dicatat.Jatuh TempoDateBatas tanggal pelunasan yang disepakati.AwalCurrency (IDR)Nominal total piutang awal.DibayarCurrency (IDR)Total nominal yang sudah dibayarkan/dicicil.SisaCurrency (IDR)Kalkulasi otomatis: Awal - Dibayar.StatusBadge StatusLunas (Sisa == 0), Belum Lunas (Sisa > 0 sebelum jatuh tempo), Jatuh Tempo (Sisa > 0 melewati tanggal jatuh tempo).AksiAction ButtonsBayar / Cicil, Edit, Hapus.3.5. Halaman Pengeluaran (/pengeluaran)Mencatat seluruh arus kas keluar operasional toko maupun pembelian stok/bahan baku.Struktur Tabel Utama:KolomTipe DataKeteranganTanggalDateTanggal pengeluaran dilakukan.JenisEnum / StringKlasifikasi utama: Operasional atau Non-Operasional / Kulakan.KategoriStringSub-kategori: Bahan Baku, Listrik & Air, Gaji, Transportasi, Lainnya.DeskripsiStringCatatan detail pengeluaran.NominalCurrency (IDR)Jumlah uang yang dikeluarkan.AksiAction ButtonsEdit, Hapus.3.6. Halaman Daftar Belanja (/belanja)Mencatat daftar rencana belanja/kulakan barang sebelum pembelian dieksekusi.Struktur Tabel Utama:KolomTipe DataKeteranganNama DaftarStringJudul rencana belanja (contoh: Kulakan Mingguan, Restock Bahan Baku).ItemsText / ListRincian item yang akan dibeli beserta jumlahnya.StatusBadge StatusBelum Dibeli, Sedang Diproses, Selesai.TanggalDateTanggal pembuatan atau target belanja.AksiAction ButtonsTandai Selesai, Edit, Hapus.4. Desain Skema Database (Supabase PostgreSQL)Skema SQL berikut dieksekusi pada SQL Editor di dashboard Supabase:-- 1. Tabel Produk & Stok
CREATE TABLE IF NOT EXISTS produk (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nama TEXT NOT NULL,
    stok INTEGER NOT NULL DEFAULT 0,
    harga_beli NUMERIC(15, 2) NOT NULL DEFAULT 0,
    harga_jual NUMERIC(15, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Tabel Penjualan
CREATE TABLE IF NOT EXISTS penjualan (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    tanggal DATE NOT NULL DEFAULT CURRENT_DATE,
    total NUMERIC(15, 2) NOT NULL DEFAULT 0,
    pembayaran TEXT NOT NULL,
    status TEXT NOT NULL,
    catatan TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Tabel Detail Item Penjualan
CREATE TABLE IF NOT EXISTS penjualan_detail (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    penjualan_id BIGINT NOT NULL REFERENCES penjualan(id) ON DELETE CASCADE,
    produk_id BIGINT NOT NULL REFERENCES produk(id) ON DELETE RESTRICT,
    qty INTEGER NOT NULL,
    harga_satuan NUMERIC(15, 2) NOT NULL,
    subtotal NUMERIC(15, 2) NOT NULL
);

-- 4. Tabel Piutang
CREATE TABLE IF NOT EXISTS piutang (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    pelanggan TEXT NOT NULL,
    tanggal DATE NOT NULL DEFAULT CURRENT_DATE,
    jatuh_tempo DATE NOT NULL,
    awal NUMERIC(15, 2) NOT NULL DEFAULT 0,
    dibayar NUMERIC(15, 2) NOT NULL DEFAULT 0,
    sisa NUMERIC(15, 2) NOT NULL DEFAULT 0,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Tabel Pengeluaran
CREATE TABLE IF NOT EXISTS pengeluaran (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    tanggal DATE NOT NULL DEFAULT CURRENT_DATE,
    jenis TEXT NOT NULL,
    kategori TEXT NOT NULL,
    deskripsi TEXT,
    nominal NUMERIC(15, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 6. Tabel Daftar Belanja
CREATE TABLE IF NOT EXISTS daftar_belanja (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    nama_daftar TEXT NOT NULL,
    items TEXT NOT NULL,
    status TEXT NOT NULL,
    tanggal DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
5. Rencana Struktur File Proyek (E:\smartUMKM)Menggunakan pola Flask Blueprint (operasional.py) dan koneksi Supabase (database.py) agar file app.py tetap bersih dan fungsi lama tetap terjaga 100%:E:\smartUMKM\
├── venv\                         # Virtual environment (WAJIB aktif)
├── templates\
│   ├── index.html                # [LOCKED] JANGAN DISENTUH / DIUBAH
│   ├── base_ops.html             # Layout dasar (Sidebar/Navbar) khusus modul operasional
│   ├── dashboard.html            # Halaman Dashboard KPI & Quick Actions
│   ├── penjualan.html            # Halaman Penjualan
│   ├── produk.html               # Halaman Produk & Stok
│   ├── piutang.html              # Halaman Piutang
│   ├── pengeluaran.html          # Halaman Pengeluaran
│   └── belanja.html              # Halaman Daftar Belanja
├── .env                          # Menyimpan GEMINI_API_KEY, SUPABASE_URL, SUPABASE_KEY
├── app.py                        # [SAFE APPEND] Hanya tambah import & register_blueprint
├── operasional.py                # File Blueprint berisi seluruh route & logika CRUD Supabase
├── database.py                   # Inisialisasi koneksi Supabase Client
├── PRD.md                        # Dokumen spesifikasi produk ini
├── AGENTS.md                     # Panduan instruksi untuk AI Coding Agent
├── smartumkm_forecaster(2).pkl   # [EXISTING] Model ML Forecasting
└── requirements.txt              # Daftar dependencies Python (termasuk supabase)
6. Kriteria Penerimaan (Acceptance Criteria)Membuka http://127.0.0.1:5000/ tetap menampilkan halaman templates/index.html persis seperti semula, dan seluruh fitur prediksi ML serta analisis AI berjalan normal tanpa error.Membuka http://127.0.0.1:5000/dashboard menampilkan angka Penjualan Hari Ini, Penjualan Bulan Ini, dan Total Utang secara akurat dari database Supabase.Seluruh tombol navigasi cepat di Dashboard mengarah ke halaman modul yang tepat (Tambah Penjualan, Lihat Stok, Piutang, Pengeluaran, Belanja).Seluruh operasi Tambah, Edit, dan Hapus (CRUD) pada 5 modul tersimpan ke Supabase dan langsung memperbarui ringkasan angka di Dashboard.Transaksi penjualan otomatis mengurangi stok produk di tabel produk, dan pembayaran cicilan piutang otomatis menghitung ulang Sisa serta mengubah status menjadi Lunas saat Sisa = 0.

7. # PRD: Integrasi Data Halaman Penjualan ke Halaman Riwayat (Format Excel)

## 1. Ringkasan Fitur
Setiap transaksi yang diinput dan disimpan melalui **Halaman Penjualan** (`/penjualan`) akan secara otomatis tercatat dan ditampilkan di **Halaman Riwayat** (`/riwayat`) dalam bentuk data **per item produk** dengan struktur dan urutan kolom persis seperti format Excel operasional: `Date`, `Product ID`, `Nama_Produk`, `Kategori_UMKM`, `Harga_IDR`, `Inventory`, dan `Units Sold`.

## 2. Latar Belakang & Masalah
Pengguna melakukan pencatatan transaksi di halaman **Penjualan**. Namun, data hasil penjualan tersebut perlu masuk ke **Halaman Riwayat** secara terstruktur per baris produk agar siap dipantau, dicocokkan, atau diolah kembali sesuai template Excel yang sudah digunakan.

## 3. Tujuan
* Menghubungkan alur penyimpanan dari halaman **Penjualan** (`/penjualan`) ke halaman **Riwayat** (`/riwayat`).
* Menyajikan riwayat penjualan per item produk (bukan sekadar total per nota/transaksi).
* Menyamakan nama dan urutan kolom di halaman Riwayat dengan format Excel standar pengguna.

## 4. Ruang Lingkup (Scope)
**Termasuk (In-Scope):**
* Alur penyimpanan transaksi dari `POST /penjualan` agar langsung muncul di halaman `/riwayat`.
* Pembuatan/pembaruan endpoint `GET /riwayat` untuk mengambil data gabungan transaksi, detail item, dan master produk.
* Pembuatan/pembaruan tampilan tabel di template halaman Riwayat (`riwayat.html`) sesuai 7 kolom Excel.

**Tidak Termasuk (Out-of-Scope):**
* Perubahan desain form input **Tambah Penjualan** maupun **Edit Penjualan** di `/penjualan`.
* Fitur export otomatis ke file `.xlsx`/`.csv` (dapat dikembangkan di iterasi berikutnya).

## 5. Spesifikasi Kolom Halaman Riwayat (`/riwayat`)

| Urutan | Nama Kolom | Sumber Data (Database) | Format / Keterangan |
| :---: | :--- | :--- | :--- |
| 1 | **Date** | `penjualan.tanggal` | Tanggal transaksi (`YYYY-MM-DD`). |
| 2 | **Product ID** | `produk.id` | ID unik produk yang terjual. |
| 3 | **Nama_Produk** | `produk.nama` | Nama produk dari tabel master `produk`. |
| 4 | **Kategori_UMKM** | `produk.kategori` | Kategori produk/UMKM *(sesuaikan nama header & kolom dengan Excel asli jika sedikit berbeda)*. |
| 5 | **Harga_IDR** | `produk.harga_jual` | Harga satuan produk (format angka/Rupiah). |
| 6 | **Inventory** | `produk.stok` | Sisa stok produk terbaru setelah pengurangan otomatis saat transaksi disimpan. |
| 7 | **Units Sold** | `penjualan_detail.qty` | Jumlah unit produk yang terjual pada transaksi tersebut. |

## 6. Alur Pengguna (User Flow)
1. Pengguna membuka halaman **Penjualan** (`/penjualan`).
2. Pengguna mengisi tanggal, metode pembayaran, catatan, dan memilih 1 atau lebih item produk beserta `qty`.
3. Pengguna menekan **Simpan Penjualan** (`POST /penjualan`).
4. Sistem memproses:
   * Menyimpan data transaksi utama ke tabel `penjualan`.
   * Menyimpan setiap baris produk ke tabel `penjualan_detail`.
   * Mengurangi `stok` masing-masing produk di tabel `produk`.
5. Pengguna membuka halaman **Riwayat** (`/riwayat`).
6. Sistem menampilkan setiap item produk yang baru saja terjual sebagai baris terpisah di urutan paling atas (`ORDER BY tanggal DESC, id DESC`) sesuai 7 kolom pada tabel spesifikasi.

## 7. Kebutuhan Teknis

### 7.1 Backend (`GET /riwayat`)
Query database untuk halaman Riwayat harus melakukan `JOIN` dari tabel `penjualan`, `penjualan_detail`, dan `produk`:

```sql
SELECT
    p.tanggal AS "Date",
    pr.id AS "Product ID",
    pr.nama AS "Nama_Produk",
    pr.kategori AS "Kategori_UMKM",
    pr.harga_jual AS "Harga_IDR",
    pr.stok AS "Inventory",
    d.qty AS "Units Sold"
FROM penjualan p
JOIN penjualan_detail d ON d.penjualan_id = p.id
JOIN produk pr ON pr.id = d.produk_id
ORDER BY p.tanggal DESC, p.id DESC