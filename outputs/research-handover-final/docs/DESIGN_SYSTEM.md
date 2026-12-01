# Sistem desain CookTime AI

Versi sumber lokal memakai kanvas putih, identitas Burgundy Maroon, dan Sora Variable pada judul, teks, serta data. Beranda menampilkan judul tiga baris di sebelah foto bumbu Indonesia. Mask dan gradasi putih menyatukan tepi foto dengan kanvas. Atribusi foto tampil di bawah gambar. [Tampilan versi lokal](../screenshots/SCREENSHOTS.md)

`frontend/src/App.tsx` membaca palet dari `outputs/docs/DESIGN_TOKENS.json` di proyek sumber. Tipografi, ukuran, breakpoint, dan gerak efektif berasal dari `frontend/src/styles.css`, `frontend/src/pages/research.css`, `frontend/src/usePageMotion.ts`, dan komponen React. Entri tipografi Fraunces/Manrope pada JSON sumber merekam arah desain sebelumnya. Salinan token dalam handover mencatat nilai yang efektif di aplikasi saat ini. [Token desain handover](DESIGN_TOKENS.json)

## Palet dan kategori

| Peran | Warna | Pemakaian |
|---|---|---|
| Kanvas dan permukaan | `#FFFFFF` | Latar aplikasi, formulir, dan bidang grafik |
| Warm Cream | `#FAF7F2` | Permukaan sekunder, termasuk kartu pendamping di Beranda |
| Maroon, Burgundy, Wine | `#4A101D`, `#722F37`, `#923D4C` | Judul, kontrol utama dan fokus, serta hover kontrol utama |
| Rose | `#EAD5D8` | Sorotan, status informasional, dan permukaan kelas Slow |
| Teks utama dan sekunder | `#262124`, `#74686B` | Isi, label data, dan teks pendukung |
| Pemisah dan batas kontrol | `#E4DBD8`, `#8B7C80` | Garis tata letak dan batas yang membuat input terbaca |
| Muted Gold dan tinta aksen | `#B9975B`, `#765A2B` | Isi seri Text Length + LR dan aksen yang membutuhkan kontras lebih kuat |
| Kesalahan | `#B42318` pada `#FCEBE8` | Teks, garis, dan permukaan pesan kesalahan |

| ID | Kelas dan rentang metadata | Tinta atau batang | Permukaan |
|---|---|---|---|
| 0 | Fast · ≤30 menit | `#4B647D` | `#E7EEF4` |
| 1 | Medium · >30 hingga 60 menit | `#76551F` | `#F4E6C9` |
| 2 | Slow · >60 menit | `#722F37` | `#EAD5D8` |

Batang probabilitas memakai track `#F3EBE8` dengan label kelas dan nilai numerik terlihat. Warna seri riset adalah Graphite `#52525B` untuk TF-IDF + LR, biru `#52749C` untuk BiLSTM, dan Burgundy `#722F37` untuk IndoBERT. Text Length + LR memakai isi `#B9975B` dan outline `#59401D`. Majority Classifier memakai isi `#A39A9C` dan outline `#50484B`. Confusion matrix memakai `#F7EDF0`, `#D5A3AB`, dan `#722F37` dengan isi sel, label prediksi, serta label kelas aktual. Forest plot menampilkan garis nol dan CI 95%. Visualisasi dilengkapi nama model, cakupan/split, satuan yang relevan, dan alternatif tabel.

## Tipografi dan tata letak efektif

| Elemen | Nilai CSS |
|---|---|
| Font | `Sora Variable`, `Sora`, `system-ui`, `sans-serif`. Font aktif dimuat dari `@fontsource-variable/sora` 5.3.0 dan tersaji sebagai aset WOFF2 lokal. |
| Ukuran dasar | `16.5px` |
| Judul hero | `clamp(2.45rem, 5.3vw, 4.3rem)` |
| Judul halaman umum | `clamp(2.2rem, 4.25vw, 3.2rem)` untuk `.page-intro h1` |
| Judul halaman riset dan metode | `clamp(2rem, 4.2vw, 2.5rem)` untuk `.research-intro h1` |
| Paragraf pembuka | `clamp(1.06rem, 1.7vw, 1.24rem)` |
| Paragraf dan tabel riset | `.9375rem` untuk paragraf isi dan `.875rem` untuk tabel pada aturan dasarnya |
| Angka | `tabular-nums` pada angka ringkasan, probabilitas, dan area riset |

Kontainer utama berlebar maksimum 1.240 px, dengan gutter per sisi 40 px pada aturan default, 28 px hingga lebar 1.000 px, dan 18 px hingga 760 px. Pada lebar hingga 760 px, hero dan Analyzer menggunakan satu kolom, navigasi masuk ke menu, dan beberapa tombol tambahan memakai target sentuh 44 px. Dashboard menggulir tabel lebar di kontainer berlabel dan dapat menerima fokus. Header serta angka tabel utama mempertahankan satu baris, dengan aturan tersendiri untuk confusion matrix.

## Animasi dan status

| Cakupan | Implementasi |
|---|---|
| Rute | Motion melalui `motion/react` mengatur transisi masuk berdasarkan pathname. App menggunakan `MotionConfig reducedMotion="user"`. |
| Beranda | GSAP mengatur kemunculan judul dan foto. `ScrollTrigger` menampilkan bagian saat memasuki viewport. Motion memberi respons hover dan tap pada tautan serta beberapa kartu. |
| Analyzer | Rute dan kartu hasil masuk dengan translasi Motion dan opacity tetap 1. Mode reduced motion melewati translasi awal keduanya. Anjuran persiapan muncul saat metadata menunjukkan model pilihan belum siap atau statusnya belum terbaca. |
| Riset dan Metodologi | `usePageMotion` mengatur intro dan daftar isi, lalu `ScrollTrigger` untuk bagian halaman. |

GSAP mengaktifkan animasi hanya saat `prefers-reduced-motion: no-preference` dan membersihkan konteks saat komponen dilepas. `MotionConfig` mengikuti preferensi pengguna dan dapat mempertahankan perubahan opacity. CSS juga mempersingkat transisi dan animasi CSS serta mengatur scroll otomatis saat `prefers-reduced-motion: reduce`.

Ikon tab memakai simbol CookingPot Burgundy yang sama dengan identitas merek. `frontend/public/favicon.ico` memuat raster 16, 32, dan 48 px. [Bukti aset](../evidence/final-verification/targeted-browser.json)

## Aksesibilitas visual dan interaksi

Tautan loncat dan fokus terlihat menggunakan outline Burgundy 3 px. `Escape` menutup menu mobile dan mengembalikan fokus ke tombol. Field Analyzer mempunyai label terlihat, deskripsi kesalahan, serta target minimum 44 px pada input dan select. Status memuat, kosong, sukses, parsial, dan error mempunyai teks tersendiri. Nama kelas serta angka tetap terbaca tanpa mengandalkan warna. [Pemeriksaan aksesibilitas](ACCESSIBILITY_REVIEW.md)

Rasio pasangan warna datar pada acuan desain mencakup 5,34:1 untuk teks sekunder pada putih, 9,65:1 untuk putih pada Burgundy, dan 3,97:1 untuk batas kontrol pada putih. Pasangan ini mengacu pada ambang WCAG AA 4,5:1 untuk teks biasa dan 3:1 untuk batas kontrol esensial. Tabel hasil pengujian mencatat cakupan pemeriksaan otomatis dan manual pada browser aktual. [Laporan pengujian](TESTING_REPORT.md)
