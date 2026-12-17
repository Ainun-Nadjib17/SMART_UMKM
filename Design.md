Design System --- Immersive / Interactive Experience
1. Arah Visual
Konsep: Immersive / Interactive Design --- website futuristik yang
terasa hidup melalui animasi, transisi halus, efek scroll, pencahayaan
neon, dan elemen visual 3D.

Karakter utama: - Futuristik, modern, eksperimental, dan premium. -
Dominasi warna gelap dengan aksen neon cyan, electric blue, violet, dan
magenta. - Kontras tinggi antara tipografi besar dan visual 3D. - Layout
editorial dengan komposisi berani, layering, serta elemen yang saling
bertumpuk. - Interaksi harus terasa responsif, tetapi tidak mengganggu
keterbacaan.

Kesan yang ingin dibangun: pengunjung seolah memasuki sebuah ruang
digital atau dunia virtual, bukan sekadar membaca halaman website.
2. Referensi Visual
Gunakan gambar referensi yang diberikan sebagai acuan arah desain: -
Hero section dengan headline berukuran sangat besar. - Objek utama 3D
atau ilustrasi futuristik sebagai pusat perhatian. - Background gelap,
gradient bercahaya, dan aksen partikel. - Kartu konten dengan visual
yang kuat. - Beberapa section dengan komposisi dan warna yang berubah
secara bertahap.

Referensi ini menjadi inspirasi gaya, bukan template yang harus disalin
persis.
3. Palet Warna
  Token            Warna                         Penggunaan
  background     #050711                     Latar utama
surface        #0B1020                     Panel dan kartu
surface-soft   #11182B                     Kartu sekunder
text-primary   #F5F7FF                     Judul dan teks utama
text-muted     #A5AEC4                     Deskripsi dan metadata
cyan           #19DDF2                     CTA dan highlight
blue           #426BFF                     Gradient dan aksen
violet         #8B5CF6                     Glow dan elemen dekoratif
magenta        #D946EF                     Aksen visual
border         rgba(160, 180, 255, 0.16)   Garis pembatas
Aturan penggunaan warna
- Gunakan background gelap sebagai warna dominan.
- Cyan dan violet menjadi aksen utama; magenta hanya sebagai aksen
  tambahan.
- Gradient digunakan untuk glow, tombol, garis, dan ornamen, bukan
  untuk semua permukaan.
- Pastikan teks tetap memiliki kontras yang jelas.
4. Tipografi
Pilihan font: - Heading: Space Grotesk, Sora, atau font sans-serif
geometris sejenis. - Body: Inter atau sans-serif yang mudah dibaca. -
Angka dan label teknis: gunakan weight tebal dan tracking sedikit rapat.

Skala tipografi desktop: - Display / Hero:
clamp(3.5rem, 8vw, 7.5rem) - H1: clamp(2.5rem, 5vw, 4.5rem) - H2:
clamp(2rem, 4vw, 3.25rem) - H3: 1.35rem–1.75rem - Body:
1rem–1.125rem - Caption: 0.75rem–0.875rem

Gunakan headline singkat, tegas, dan mudah dipindai. Batasi lebar
paragraf agar nyaman dibaca.
5. Layout dan Komposisi
- Gunakan container maksimal sekitar 1280px, dengan gutter
  responsif.
- Terapkan grid 12 kolom pada desktop dan satu kolom pada layar kecil.
- Beri ruang kosong yang cukup agar visual 3D tidak terasa sesak.
- Gunakan layering secara terkontrol: objek utama dapat sedikit keluar
  dari batas kolom atau kartu.
- Section memiliki ritme: hero besar, konten eksplorasi, showcase,
  lalu penutup yang kuat.
- Radius kartu berkisar 16px–24px; tombol dan chip dapat menggunakan
  radius penuh.
6. Struktur Halaman yang Disarankan
A. Navigation
- Navbar transparan atau semi-transparan.
- Logo di kiri, menu ringkas di tengah/kanan, CTA di sisi kanan.
- Saat scroll, navbar dapat berubah menjadi background blur dengan
  border tipis.
- Mobile menggunakan menu yang ringkas dan mudah diakses.
B. Hero --- Digital First Impression
- Eyebrow kecil, misalnya NEXT-GEN DIGITAL EXPERIENCE.
- Headline besar dengan maksimal 2--3 baris.
- Deskripsi singkat yang menjelaskan produk atau layanan.
- CTA utama berwarna cyan dan CTA sekunder berbentuk outline.
- Visual 3D menjadi focal point, misalnya robot futuristik, objek
  abstrak, portal digital, atau produk.
- Tambahkan glow dan partikel secara halus di belakang objek.
C. Featured Experience
- Tampilkan 3--4 kartu pengalaman atau fitur.
- Setiap kartu berisi visual, kategori, judul singkat, dan deskripsi.
- Gunakan hover lift, border glow, atau perubahan intensitas cahaya.
- Hindari terlalu banyak teks di dalam kartu.
D. Showcase / Interactive Gallery
- Tampilkan proyek, produk, atau fitur dalam komposisi asimetris.
- Gunakan gambar lebar atau kartu dengan rasio yang bervariasi.
- Saat hover, tampilkan detail tambahan atau perubahan visual yang
  ringan.
E. About / Technology
- Jelaskan teknologi, pendekatan, atau cerita produk.
- Kombinasikan teks dengan diagram, angka, atau visual abstrak.
- Gunakan layout dua kolom pada desktop dan susun vertikal pada
  mobile.
F. Social Proof
- Testimoni, logo mitra, atau statistik.
- Gunakan panel sederhana agar tidak bersaing dengan hero.
- Animasi angka hanya jika nilainya benar-benar relevan.
G. Final CTA dan Footer
- Buat CTA penutup dengan headline kuat dan satu tindakan utama.
- Footer memuat navigasi penting, kontak, dan media sosial.
- Pertahankan palet gelap dan aksen neon secara konsisten.
7. Motion dan Interaksi
Animasi adalah bagian dari pengalaman, bukan hiasan yang dipasang di
setiap elemen.
  Interaksi                           Perilaku
  Page load                           Konten muncul bertahap dengan fade
dan slight translate

  Scroll reveal                       Section masuk dengan opacity dan
pergeseran kecil

  Hero visual                         Gerakan floating atau parallax yang
sangat halus

  Card hover                          Naik sedikit, border menyala, dan
gambar mengalami zoom ringan

  Button hover                        Glow bertambah dan posisi berubah
tipis

  Navigation                          Background blur muncul setelah
halaman digulir
Page transition                     Crossfade singkat jika navigasi
multi-halaman digunakan
Pedoman motion: - Durasi umum: 180–700ms. - Gunakan easing lembut
seperti cubic-bezier(0.22, 1, 0.36, 1). - Hindari animasi yang terus
bergerak tanpa tujuan. - Jangan membuat scroll terkunci atau memaksa
pengguna mengikuti animasi. - Hormati preferensi
prefers-reduced-motion. - Pastikan semua informasi tetap dapat diakses
tanpa animasi.
8. Efek Visual
- Glow: radial gradient cyan/violet dengan opacity rendah.
- Glass effect: panel semi-transparan dengan blur secukupnya.
- Particles: titik kecil atau garis tipis sebagai tekstur latar.
- 3D object: gunakan sebagai focal point, bukan memenuhi seluruh
  viewport.
- Gradient: perpaduan navy, blue, violet, dan sedikit magenta.
- Grid/noise: tekstur tipis untuk memberi kedalaman.
Jaga performa. Hindari terlalu banyak blur besar, video autoplay berat,
atau objek 3D kompleks pada perangkat dengan kemampuan terbatas.
9. Komponen UI
Buttons
- Primary: background cyan atau gradient cyan-blue, teks gelap dengan
  kontras tinggi.
- Secondary: transparan dengan border tipis.
- Tinggi target minimal 44px.
- Berikan state hover, focus-visible, active, dan disabled.
Cards
- Background surface.
- Border tipis dan radius 20px.
- Gambar atau ilustrasi menjadi bagian dominan.
- Hover menggunakan transform kecil, bukan gerakan berlebihan.
Chips / Badges
- Bentuk pill.
- Background transparan atau tint warna aksen.
- Teks ringkas dan tidak terlalu banyak.
Inputs
- Background gelap yang sedikit lebih terang dari halaman.
- Border jelas saat focus.
- Label selalu terlihat; jangan hanya mengandalkan placeholder.
10. Responsiveness
Desktop - Manfaatkan komposisi asimetris dan visual besar. - Hero
dapat menggunakan dua kolom atau visual yang overlap.

Tablet - Kurangi ukuran objek 3D dan jarak antar-section. - Ubah
grid menjadi dua kolom jika diperlukan.

Mobile - Susun konten menjadi satu kolom. - Headline tetap besar
tetapi tidak menyebabkan horizontal overflow. - Sederhanakan parallax,
partikel, dan animasi. - Pastikan CTA mudah dijangkau dan menu mudah
digunakan. - Jangan menyembunyikan konten penting hanya demi efek
visual.
11. Accessibility
- Jaga kontras teks dan background.
- Semua kontrol dapat digunakan dengan keyboard.
- Sediakan focus indicator yang terlihat.
- Gunakan alt text yang bermakna untuk gambar informatif.
- Jangan menyampaikan informasi hanya melalui warna atau animasi.
- Sediakan alternatif untuk konten bergerak dan hormati
  prefers-reduced-motion.
- Gunakan struktur heading yang berurutan dan label form yang jelas.
12. Performance
- Optimalkan gambar ke WebP/AVIF dan gunakan ukuran responsif.
- Lazy-load gambar di luar viewport.
- Hindari memuat banyak font weight.
- Batasi penggunaan video background dan WebGL.
- Gunakan transform dan opacity untuk animasi yang lebih ringan.
- Siapkan fallback statis jika efek 3D tidak didukung.
- Uji performa pada perangkat mobile kelas menengah.
13. Design Principles
1. Immersive, not confusing --- pengalaman harus terasa mendalam
   tetapi navigasi tetap jelas.
2. Motion with purpose --- setiap animasi mendukung hierarki atau
   feedback.
3. Visual hierarchy first --- headline, objek utama, dan CTA harus
   mudah dikenali.
4. Contrast creates focus --- gunakan warna neon secara terukur.
5. Responsive by default --- pengalaman tetap nyaman di semua
   ukuran layar.
6. Performance is part of design --- visual yang bagus harus tetap
   cepat dan stabil.
14. Checklist Implementasi
- [ ] Tema gelap dan palet neon diterapkan konsisten.
- [ ] Hero memiliki headline kuat, CTA, dan visual utama.
- [ ] Section memiliki ritme layout yang bervariasi.
- [ ] Hover dan scroll animation terasa halus.
- [ ] Tidak ada animasi yang mengganggu pembacaan.
- [ ] Tampilan mobile tidak mengalami horizontal overflow.
- [ ] Keyboard navigation dan focus state berfungsi.
- [ ] prefers-reduced-motion dihormati.
- [ ] Gambar dan aset sudah dioptimalkan.
- [ ] Ada fallback saat efek 3D tidak tersedia.
Ringkasan arah desain: website futuristik dengan background navy
gelap, aksen neon cyan-violet, tipografi besar, visual 3D sebagai pusat
perhatian, kartu modern, serta motion yang halus dan terarah. Hasil
akhirnya harus terasa immersive, interaktif, premium, dan tetap mudah
digunakan.