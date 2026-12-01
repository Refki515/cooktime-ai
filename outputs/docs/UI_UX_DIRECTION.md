# CookTime AI UI/UX Design Direction

**Modern Culinary Editorial × Scientific Research Platform.** Identitasnya elegan, hangat, premium, editorial, akademis, rapi, minimalis, dan profesional. Warm Cream mendominasi halaman. Putih menampung area formulir, tabel, dan grafik. Burgundy Maroon menandai wordmark, heading utama, CTA, dan navigasi aktif. Muted Gold dipakai pada detail editorial kecil serta seri riset yang telah ditetapkan.

## Hierarki visual

- **Landing** memadukan headline Fraunces dan satu foto editorial. Letakkan CTA dan deskripsi pada bidang krem, di luar foto, agar teks tetap terbaca pada setiap crop. Skala heading dan ruang antarbagian memberi karakter premium.
- **Analyzer** menjadikan form dan hasil sebagai dua bidang kerja yang jelas. Gunakan label Manrope, panel putih, dan garis pemisah. Burgundy menandai CTA serta navigasi aktif. Warna Fast, Medium, dan Slow muncul pada indikator hasil dan batang probabilitas dengan label dan angka.
- **Research** memakai judul ringkas, struktur bagian yang padat, grafik dengan legenda, dan tabel alternatif. Basis putih menjaga keterbacaan data. Gunakan border lembut untuk pemisah dan outline lebih gelap pada penanda data yang diperlukan.
- **Methodology** memakai judul editorial, measure baca yang nyaman, dan daftar isi. Gunakan foto hanya ketika memperjelas konten. Halaman penelitian mengutamakan data, diagram bersumber, dan referensi.
- Gunakan permukaan datar, warna solid, radius moderat, dan animasi ringan. Hindari gradient merah, kilap, neon, dekorasi tanpa fungsi, atau bidang merah yang mendominasi. Garis editorial berguna untuk menandai perpindahan bagian dengan sedikit tinta.

Ritme Landing lebih lapang dan bervariasi. Analyzer dan halaman riset menahan dekorasi untuk mempertahankan fokus pada input, hasil, dan bukti. Gerak dibatasi pada umpan balik interaksi.

## Information architecture

| Route | Tujuan utama | Konten dan aksi |
|---|---|---|
| `/` | Memahami fungsi produk | Hero, CTA Analisis resep, tautan Lihat hasil penelitian, tiga langkah, kategori, model, fakta riset, dan footer. |
| `/analyze` | Menganalisis resep dan membandingkan model | Nama opsional, bahan, instruksi, pemilih model, contoh orisinal, reset, hasil per model, probabilitas, latensi, dan keterbatasan. |
| `/research` | Membaca bukti dari eksperimen | Navigasi lokal untuk A–J, held-out test sebagai tampilan utama, pemisahan validasi, grafik, tabel, dan catatan cakupan. |
| `/methodology` | Menelusuri dasar ilmiah | Daftar isi, latar belakang, RQ, dataset, preprocessing, eksperimen, arsitektur, metrik, masking, bootstrap, keterbatasan, dan referensi. |

Header desktop memuat wordmark, empat rute, dan CTA Analisis Resep. Header mobile memuat wordmark dan tombol Menu yang berlabel dengan status terbuka/tertutup. Halaman aktif memakai teks maroon, garis bawah, dan penanda semantik saat dibangun. Footer memuat identitas, navigasi riset, dan atribusi. Halaman Research dapat memakai daftar isi lokal.

## User flows dan interaction states

1. **Analisis resep.** Beranda → Analisis resep → isi bahan dan instruksi → pilih satu model atau Bandingkan semua model → Analisis Resep → lihat kategori, rentang, probabilitas, dan waktu inferensi. Nama resep tetap opsional untuk tampilan. Contoh dan reset berada dekat form.
2. **Perbandingan model.** Pilihan awal Bandingkan semua model → satu hasil per model dengan urutan dan skala probabilitas konsisten → tampilkan penjelasan bila kategori berbeda. Hasil individual yang berhasil tetap terlihat saat model lain gagal. Ringkasan menampilkan hasil yang tersedia dan status model masing-masing.
3. **Penelusuran hasil.** Beranda atau navigasi → Hasil Penelitian → held-out test → pilih bagian atau cakupan yang tersedia → baca grafik/tabel dan rujukan metodologi. Beri label split, skenario, perangkat, dan seed/agregasi sesuai konteks.
4. **Peninjauan metode.** Metodologi → pilih bagian di daftar isi → baca protokol dan keterbatasan → kembali ke Hasil Penelitian untuk melihat bukti terkait.

| State | Perlakuan |
|---|---|
| Awal | Panel hasil menjelaskan apa yang perlu diisi. Area riset yang belum memiliki data untuk pilihan aktif memakai pesan kosong berlabel. |
| Validasi | Pesan dekat field, terhubung ke label/input, dengan fokus pada kesalahan pertama saat submit ditolak. |
| Memuat | Status yang dapat diumumkan serta tombol submit yang mencegah pengiriman ganda. Jelaskan inisialisasi hanya jika status diketahui. |
| Sukses | Tampilkan kategori, rentang, probabilitas setiap kelas, latensi, nama serta status model. |
| Hasil berbeda atau parsial | Pertahankan hasil yang tersedia, sertakan penjelasan perbedaan atau nama model yang gagal. |
| Error atau timeout | Pertahankan input. Beri pesan spesifik serta tindakan yang relevan, misalnya Coba lagi untuk kegagalan yang dapat dipulihkan. |

## Responsivitas dan aksesibilitas

- **360 dan 390 px:** satu kolom, gutter 16–20 px, CTA berdekatan dengan tugas, form sebelum hasil, dan scroll terlokalisasi untuk tabel lebar. Label kategori, nilai, serta legenda dapat membungkus.
- **768 px:** susun ulang kolom sesuai ruang baca. Pertahankan plot dan tabel lebar dalam satu kolom ketika label mulai bertabrakan. 
- **1024 dan 1440 px:** maksimal sekitar 1280 px, grid 12 kolom bila membantu, hero dua kolom, analyzer sekitar 55–60% form dan 40–45% hasil.
- Verifikasi desain terbangun pada lima viewport tersebut dan periksa reflow WCAG pada lebar ekuivalen 320 CSS px. Gunakan navigasi keyboard, fokus terlihat dan tidak tertutup, label form eksplisit, status yang dapat diumumkan, serta alternatif tekstual untuk grafik. Target area interaksi minimum 24 × 24 CSS px saat kriteria berlaku. Gerak mengikuti preferensi reduced motion. [Reflow WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [Fokus terlihat tanpa tertutup](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) · [Ukuran target](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- Lihat [Design System](DESIGN_SYSTEM.md) untuk pasangan AA dan state, [Wireframes](WIREFRAMES.md) untuk urutan konten, dan [Visual References](VISUAL_REFERENCES.md) untuk pengarah foto dan grafik.

## Risiko desain

| Risiko | Perlakuan desain |
|---|---|
| Burgundy memenuhi bidang dan mengaburkan prioritas | Pakai krem untuk bidang besar dan putih untuk kerja. Simpan maroon untuk aksi, judul, navigasi, dan informasi yang perlu penekanan. |
| Aksen emas atau abu-abu terlalu terang | Gunakan warna tinta gelap atau outline yang sudah dihitung. Sertakan label, angka, serta tabel. |
| Foto terpotong di perangkat kecil | Pisahkan foto dari copy dan pilih crop yang masih memperlihatkan subjek utama. |
| Input panjang dan tiga hasil membuat mobile padat | Dahulukan form, tampilkan hasil per model secara vertikal, dan pertahankan urutan baca. |
| Waktu inferensi CPU belum terukur | Gunakan status proses yang jujur dan penanganan hasil parsial. Salin latensi aktual ketika tersedia. |
| Pengunjung membaca determinasi durasi atau klaim superioritas | Cantumkan target metadata dekat hasil. Tampilkan angka dengan split, seed, dan batas interpretasi bootstrap. |
