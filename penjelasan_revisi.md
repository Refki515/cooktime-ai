# Penjelasan Revisi CookTime AI (Phase 08)

Dokumen ini merangkum seluruh revisi, perbaikan bug, pembaruan antarmuka, validasi ilmiah, serta hasil verifikasi yang telah dilakukan pada proyek **CookTime AI**.

---

## 1. Perbaikan Bug Hasil QA (`BUG-001` s.d. `BUG-004`)

### BUG-001 — Tabel Riset Mobile (`/research`)
- **Masalah sebelumnya:** Pada viewport `360×800` dan `390×844`, kolom numerik seperti `Macro F1 (%)` dan `Seed` tertekan hingga ~`31.7px`, menyebabkan angka membungkus satu karakter per baris dan tinggi tabel membengkak hingga `1.514px`.
- **Revisi yang dilakukan:** Di [frontend/src/pages/research.css](frontend/src/pages/research.css), menghapus aturan `td:nth-child(2) { white-space: normal; }` dan `td:last-child { white-space: normal; }`, serta menerapkan `white-space: nowrap` pada `th` dan `td` (kecuali `.research-matrix` yang memakai `table-layout: fixed`).
- **Hasil verifikasi:** Tinggi semua baris tabel di `390×844` dan `360×800` turun menjadi `37.51px`, seluruh kolom terbaca utuh dengan scroll horizontal di dalam `.research-table-scroll`, dan dokumen utama memiliki `0` horizontal overflow.

### BUG-002 — Pemotongan Header Tabel Desktop (`/research`)
- **Masalah sebelumnya:** Pada `1440×900`, beberapa header dan sel tabel terpotong di tengah kata (`See/d`, `Presis/i`, `M/e/d/i/u/m`).
- **Revisi yang dilakukan:** Menambahkan `overflow-wrap: normal; word-break: normal;` pada `.research-table` serta `white-space: nowrap;` pada `th` di [frontend/src/pages/research.css](frontend/src/pages/research.css).
- **Hasil verifikasi:** Header `Seed`, `Presisi`, `Medium`, `ms/resep`, dan `Resep` tampil utuh dalam satu baris.

### BUG-003 — Menu Navigasi Mobile Tidak Menutup dengan `Escape`
- **Masalah sebelumnya:** Saat menu mobile terbuka di `<=760px`, menekan tombol `Escape` tidak menutup menu karena listener `onKeyDown` hanya terpasang pada `<nav>`, bukan saat fokus berada di tombol toggle.
- **Revisi yang dilakukan:** Di [frontend/src/App.tsx](frontend/src/App.tsx), menambahkan `useEffect` yang memasang listener `keydown` pada `window` hanya ketika `menuOpen === true` (beserta cleanup), menutup menu saat `Escape` ditekan, dan mengembalikan fokus ke tombol `.menu-toggle` menggunakan `menuToggleRef`.
- **Hasil verifikasi:** `aria-expanded` berubah dari `"true"` ke `"false"` dan fokus kembali ke `.menu-toggle`.

### BUG-004 — Layout Dropdown `Model penelitian` (`/analyze`)
- **Masalah sebelumnya:** `<select id="model">` memiliki tinggi `70.5px` karena panah dropdown (`▼`) turun ke baris kedua.
- **Revisi yang dilakukan:** Di [frontend/src/styles.css](frontend/src/styles.css), mengubah `.field select` menjadi `display: inline-block; height: 44px; appearance: none; -webkit-appearance: none;` dengan ikon chevron SVG berwarna burgundy (`#722F37`) di sisi kanan serta menaikkan target sentuh `.button.text-button` di mobile menjadi `min-height: 44px`.
- **Hasil verifikasi:** Tinggi `<select id="model">` menjadi `44px` pada `1440×900` dan `390×844` dalam satu baris rapi.

---

## 2. Peningkatan Pengalaman *Cold Start* (`/analyze`)

- **Masalah sebelumnya:** Inferensi pertama saat model belum dimuat ke memori memakan waktu sekitar `51 detik`, sehingga pengguna membutuhkan informasi status yang lebih jelas.
- **Revisi yang dilakukan:**
  - Di [frontend/src/pages/Analyzer.tsx](frontend/src/pages/Analyzer.tsx), memeriksa status aktual `metadata` model yang dipilih: jika ada model yang belum berstatus `ready`, UI menampilkan `"Model sedang disiapkan. Analisis pertama dapat membutuhkan waktu lebih lama."`; jika seluruh model yang dipilih sudah `ready`, UI menampilkan `"Analisis sedang berjalan…"`.
  - Tidak ada fake progress bar maupun fake countdown.
  - Memperbarui assertion pada [frontend/src/pages/Analyzer.test.tsx](frontend/src/pages/Analyzer.test.tsx) agar selaras dengan pesan loading tersebut.

---

## 3. Desain Ulang Landing Page (Kanvas Putih & Gambar Blend)

- **Revisi yang dilakukan:**
  - Di [frontend/src/styles.css](frontend/src/styles.css), mengubah latar belakang utama `.shell` menjadi putih bersih (`var(--surface)` / `#FFFFFF`) dengan tetap mempertahankan palet sistem desain maroon (`#4A101D`, `#722F37`, `#923D4C`, `#EAD5D8`, `#B9975B`, `#262124`, `#74686B`).
  - Di [frontend/src/pages/Home.tsx](frontend/src/pages/Home.tsx), menata ulang struktur Landing Page:
    1. **Hero Editorial:** Judul bertumpuk 3 baris (`Kenali / Durasi / Memasak.`) dengan aksen burgundy di kiri, dan foto rempah Indonesia (`/rempah-indonesia.jpg`) di kanan yang menyatu halus (*blend*) ke latar putih menggunakan CSS `mask-image` dan overlay gradasi putih.
    2. **Ringkasan Penelitian:** Menampilkan angka aktual dari `/api/v1/research/overview` dan `/api/v1/models` (`1.400` resep, `3` kategori, `3` model, `203` resep held-out test).
    3. **Tentang Penelitian:** Tata letak asimetris yang menjelaskan 3 pendekatan model (`TF-IDF + LR`, `BiLSTM`, `IndoBERT`) serta informasi deployment seed 42.
    4. **Cara Kerja & Kategori Durasi:** Kartu interaktif dengan hover/tap *micro-interaction*.
    5. **Quote Band Integritas:** Penegasan bahwa prediksi merujuk pada kategori durasi metadata resep, bukan waktu memasak aktual.

---

## 4. Penerapan Animasi Interaktif di Seluruh Halaman

- **Dependensi yang ditambahkan:** `gsap` dan `motion` (`motion/react`) di [frontend/package.json](frontend/package.json).
- **Helper bersama:** Membuat [frontend/src/usePageMotion.ts](frontend/src/usePageMotion.ts) yang membungkus `gsap.matchMedia()` untuk `(prefers-reduced-motion: no-preference)` dan memeriksa ketersediaan `window.matchMedia` agar aman pada environment test (`jsdom`).
- **Cakupan halaman:**
  - [frontend/src/App.tsx](frontend/src/App.tsx): Transisi antar-rute menggunakan `<MotionConfig reducedMotion="user">` dan `<motion.div key={location.pathname}>`.
  - [frontend/src/pages/Home.tsx](frontend/src/pages/Home.tsx): Animasi masuk hero, *scroll reveal* (`ScrollTrigger`), dan interaksi hover/tap.
  - [frontend/src/pages/Analyzer.tsx](frontend/src/pages/Analyzer.tsx): Animasi masuk form & panel hasil, serta animasi muncul pada setiap kartu hasil prediksi (`motion.article`).
  - [frontend/src/pages/Research.tsx](frontend/src/pages/Research.tsx): Animasi masuk header/daftar isi dan *scroll reveal* untuk seluruh bagian `A`–`J`.
  - [frontend/src/pages/Methodology.tsx](frontend/src/pages/Methodology.tsx): Animasi masuk header/daftar isi dan *scroll reveal* untuk seluruh bagian metodologi.

---

## 5. Pembaruan Font ke **Sora** & Skala Tipografi Lebih Besar

- **Dependensi yang ditambahkan:** `@fontsource-variable/sora` (self-hosted).
- **Revisi yang dilakukan:**
  - Di [frontend/src/main.tsx](frontend/src/main.tsx), mengganti import `@fontsource-variable/fraunces` dan `@fontsource-variable/manrope` dengan `@fontsource-variable/sora`.
  - Di [frontend/src/styles.css](frontend/src/styles.css) dan [frontend/src/pages/research.css](frontend/src/pages/research.css), menerapkan `'Sora Variable', Sora, system-ui, sans-serif` untuk seluruh teks, judul, brand, angka metrik, dan kutipan, serta menaikkan skala ukuran huruf (`16.5px` base, `h1` hingga `4.3rem`, `.lede` hingga `1.24rem`, paragraf riset `0.9375rem`, tabel riset `0.875rem`).

---

## 6. Validasi Kesetaraan Model (`VAL-001`) & Verifikasi Akhir

- **Model Equivalence (`scripts/validate_inference.py --artifacts artifacts/runtime --threads 4`):**
  - `tfidf_lr`: **206/206** label cocok vs pipeline Joblib ekspor (`max_probability_difference = 0.0`); catatan `reference_gaps` bahwa prediksi per-resep Colab untuk TF-IDF tidak tersedia di arsip.
  - `bilstm` (`E3_combined`, seed 42): **206/206** label cocok vs `robustness_validation/validation_predictions.csv`.
  - `indobert` (`E3_combined`, seed 42): **206/206** label cocok vs `robustness_validation/validation_predictions.csv`.
- **Verifikasi Build & Test Frontend:**
  - `npm.cmd --prefix frontend test`: **4/4** passed (`exit 0`).
  - `npm.cmd --prefix frontend run lint`: passed (`exit 0`).
  - `npm.cmd --prefix frontend run build`: `tsc --noEmit && vite build` passed (`exit 0`).
- **Verifikasi Browser (`/`, `/analyze`, `/research`, `/methodology`):**
  - `0` console error, `0` horizontal overflow, seluruh bagian tampil penuh (`opacity: 1`), dan inferensi 3 model di `/analyze` berjalan normal (`236.02 ms` warm inference).
