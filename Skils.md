SKILLS.md — Standar Desain UI/UX & Prinsip Pengembangan Minimalis (SMART_UMKM)

Dokumen ini menjadi acuan gaya desain visual (UI/UX) dan disiplin rekayasa (Engineering Discipline) bagi AI Coding Agent maupun developer saat membangun antarmuka dan logika modul operasional SMART_UMKM.

1. Filosofi Utama: "Ponytail Principle" (Ringkas, Rapi, Langsung ke Inti)

Setiap halaman dan fitur harus mengikuti prinsip Ponytail: tidak berantakan, tidak melebar ke mana-mana, dan hanya memuat apa yang benar-benar dibutuhkan oleh pengguna UMKM.

Aturan Anti-Feature Creep (DILARANG KERAS):

Jangan Buat Fitur Tambahan di Luar PRD.md:

Dilarang menambahkan fitur yang tidak diminta seperti sistem login/register kompleks, export PDF/Excel bertingkat, grafik analitik berat (Chart.js/ApexCharts yang tidak diminta), sistem barcode scanner, dark mode toggle, atau notifikasi pop-up berlebihan.

Jika di PRD.md sebuah tabel hanya butuh kolom [Tanggal, Total, Pembayaran, Status], maka tampilkan persis kolom tersebut. Jangan menambah kolom dekoratif yang tidak perlu.

Satu Aksi Utama Per Layar:

Setiap halaman fokus pada satu tugas utama: melihat daftar data dalam tabel yang bersih dan melakukan aksi CRUD (Tambah, Edit, Hapus) secara langsung.

Kode Ringkas & Mudah Dibaca:

Hindari abstraksi berlebihan, library JavaScript eksternal yang berat, atau CSS kustom ratusan baris. Gunakan utility classes standar (Tailwind CSS CDN / Bootstrap 5 CDN) dengan struktur HTML yang lurus dan mudah dipelihara.

2. Sistem Desain & Palet Warna (Soft, Neutral & Eye-Friendly)

Antarmuka harus terasa tenang, profesional, bersih, dan nyaman dipandang mata pemilik toko selama berjam-jam (tidak mencolok, tidak neon, dan tidak kontras berlebihan).

2.1. Palet Warna Wajib (Muted / Soft Palette)

Gunakan nuansa off-white, abu-abu lembut (slate/zinc), dan satu warna aksen kalem (muted slate-blue atau soft sage/teal):

Peran Warna

Deskripsi Visual

Kode Hex / Referensi Tailwind

Background Utama

Putih gading / abu-abu sangat muda (tidak putih silau #FFFFFF penuh)

#F8FAFC (bg-slate-50)

Surface / Card / Tabel

Putih bersih dengan garis tepi tipis

#FFFFFF (bg-white) + border #E2E8F0 (border-slate-200)

Teks Utama

Abu-abu arang gelap (lebih lembut dari hitam pekat #000000)

#1E293B (text-slate-800)

Teks Sekunder / Label

Abu-abu sedang yang tenang

#64748B (text-slate-500)

Aksen Utama (Tombol Utama)

Biru batu tulis / hijau sage kalem (tidak neon/terang)

#334155 (bg-slate-700) atau #2F6F6D (Muted Teal)

Hover Aksen Utama

Sedikit lebih gelap dari aksen utama

#1E293B (hover:bg-slate-800) atau #245856

2.2. Warna Status / Badge (Pastel Lembut, Tidak Mencolok)

Untuk status seperti Lunas, Tersedia, Menipis, Belum Lunas, atau Jatuh Tempo, dilarang menggunakan latar belakang merah menyala (#FF0000) atau hijau neon (#00FF00). Gunakan kombinasi latar pastel lembut dengan teks gelap senada:

Positif (Lunas, Tersedia, Selesai):

Background: #ECFDF5 (bg-emerald-50) | Teks: #065F46 (text-emerald-800) | Border: #A7F3D0

Peringatan (Menipis, Sedang Diproses):

Background: #FFFBEB (bg-amber-50) | Teks: #92400E (text-amber-800) | Border: #FDE68A

Perhatian / Negatif (Habis, Belum Lunas, Jatuh Tempo):

Background: #FEF2F2 (bg-rose-50) | Teks: #991B1B (text-rose-800) | Border: #FECACA

Netral (Belum Dibeli, Draft):

Background: #F1F5F9 (bg-slate-100) | Teks: #475569 (text-slate-700) | Border: #CBD5E1

3. Tata Letak (Layout) & Tipografi

Tipografi Bersih & Terbaca:

Gunakan font sans-serif sistem/modern (Inter, Plus Jakarta Sans, atau system-ui, -apple-system, sans-serif).

Angka & Nominal Rupiah: Wajib rata kanan (text-right) pada kolom tabel dan gunakan tabular-nums agar deretan nominal sejajar rapi dari atas ke bawah.

Struktur Layout (base_ops.html):

Gunakan navigasi atas (top navbar) yang ringkas atau sidebar ramping dengan lebar tetap (w-56 / 220px) berlatar putih/abu lembut (bg-white border-r border-slate-200).

Hindari bayangan (drop-shadow) tebal yang dramatis. Gunakan garis batas tipis (border border-slate-200) dan shadow-xs / shadow-sm seperlunya untuk memisahkan kartu dan tabel.

Berikan ruang napas (whitespace) yang cukup (p-6, gap-4) agar layar terasa lega dan tidak penuh sesak.

Interaksi Form & Modal:

Untuk aksi Tambah dan Edit, gunakan modal sederhana atau form ringkas di bagian atas halaman yang hanya memuat input sesuai kolom tabel di PRD.md.

Untuk aksi Hapus, cukup gunakan konfirmasi standar browser (onsubmit="return confirm('Yakin ingin menghapus data ini?')") tanpa perlu library modal konfirmasi tambahan.

4. Checklist Kepatuhan Sebelum Selesai (Self-Review)

Sebelum menyelesaikan pembuatan template atau kode fitur, pastikan seluruh poin berikut terpenuhi:

[ ] Tidak ada warna cerah/neon atau gradasi mencolok di seluruh halaman.

[ ] Tidak ada fitur tambahan di luar spesifikasi PRD.md.

[ ] Seluruh tabel memiliki kolom yang 100% identik dengan daftar kolom di PRD.md.

[ ] Format angka Rupiah rapi, rata kanan, dan mudah dibaca.

[ ] Halaman responsif di layar laptop maupun ponsel tanpa CSS rumit.