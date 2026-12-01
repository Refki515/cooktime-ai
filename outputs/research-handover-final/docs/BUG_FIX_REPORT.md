# Perbaikan bug CookTime AI

## Perbaikan terarah final

| ID | Gejala dan penyebab | Perubahan | Bukti setelah perubahan |
|---|---|---|---|
| BUG-005 | Tujuh skenario lama berhenti pada `/Kenali durasi/`. Tiga span berurutan membentuk `KenaliDurasiMemasak.` di `textContent`, meski tiap kata tampak di baris berbeda. | `Home.tsx` menyisipkan spasi nyata antar-span pada H1. Tes memeriksa frasa utuh sesuai konten, termasuk kapitalisasi, titik, dan nama aksesibel. Animasi GSAP dan susunan tiga baris dipertahankan. | Teks DOM serta nama aksesibel cocok secara tepat. Seluruh 12 skenario Playwright lulus. |
| BUG-006 | Browser meminta `/favicon.ico` tanpa aset yang dapat disajikan. | `index.html` mendeklarasikan ikon dari aset ICO 16, 32, dan 48 px di `frontend/public`. Simbol dan warna menggunakan CookingPot Burgundy yang sudah ada. | HTTP 200 dengan `image/x-icon`. Build membawa berkas yang sama. |
| BUG-007 | Fade pada pembungkus rute, efek GSAP Analyzer, dan fade kartu membuat konten dapat menjadi transparan saat muncul. Motion masih menerapkan opacity ketika reduced motion aktif. | Analyzer melepas fade GSAP. Pembungkus rute dan kartu hasil menggunakan translasi singkat dengan opacity tetap. Kedua translasi dilewati saat reduced motion aktif. | Opacity efektif minimum 1 pada kedua preferensi. Translasi 0 px pada mode `reduce`. Axe mencatat nol temuan kontras pada panel dan kartu yang diuji. |

[Regresi pra-perbaikan](../evidence/final-verification/playwright-red.txt) · [Pemeriksaan Chrome setelah perbaikan](../evidence/final-verification/targeted-browser.json) · [Suite Playwright final](../evidence/final-verification/playwright-final.json)

## Riwayat perbaikan Phase 08

Tabel mencatat gejala, perubahan dalam implementasi Phase 08, dan hasil yang dilaporkan saat itu. Referensi angka sebelum dan sesudah di bawah berasal dari catatan revisi historis. [Catatan Phase 08](../evidence/historical/penjelasan_revisi.md)

| ID | Area | Gejala awal | Perubahan yang ada | Bukti historis |
|---|---|---|---|---|
| BUG-001 | Riset mobile, prioritas tinggi | Pada 360×800 dan 390×844, kolom numerik menyempit hingga sekitar 31,7 px. Angka terpecah per karakter dan tabel mencapai 1.514 px. | `frontend/src/pages/research.css` menghapus override yang membungkus kolom kedua dan terakhir, menjaga `th`/`td` sebaris, serta mempertahankan perlakuan tersendiri untuk matriks. | Tinggi baris yang dilaporkan 37,51 px. Tabel bergulir di `.research-table-scroll` tanpa overflow horizontal pada dokumen. |
| BUG-002 | Riset desktop, prioritas sedang | Pada 1440×900, teks terpecah di tengah kata. | Tabel memakai `overflow-wrap: normal`, `word-break: normal` dan header `white-space: nowrap`. | `Seed`, `Presisi`, `Medium`, `ms/resep`, dan `Resep` dilaporkan terbaca utuh. |
| BUG-003 | Navigasi mobile, prioritas sedang | `Escape` tidak menutup menu ketika fokus masih berada pada tombol pembuka. | `frontend/src/App.tsx` memasang listener `keydown` selama menu terbuka, membersihkannya ketika ditutup, dan mengembalikan fokus lewat `menuToggleRef`. | `aria-expanded` berubah dari `true` ke `false` dan fokus kembali ke tombol menu. |
| BUG-004 | Analisis, prioritas rendah | Kontrol `Model penelitian` setinggi 70,5 px saat chevron turun ke baris berikutnya. | `frontend/src/styles.css` menetapkan `inline-block`, tinggi 44 px dan chevron di kanan. Aksi contoh pada mobile mendapat tinggi minimum 44 px. | Kontrol model terukur 44 px pada 1440×900 dan 390×844. |
| UX-001 | Analisis, penyempurnaan | Pesan pemrosesan belum membedakan cold start dari inferensi setelah model dimuat. | `frontend/src/pages/Analyzer.tsx` memeriksa status model terpilih. Saat model belum `ready`, antarmuka memberi tahu bahwa persiapan model dan analisis pertama dapat lebih lama. Saat seluruh model terpilih `ready`, antarmuka memberi tahu bahwa analisis berjalan. | Catatan revisi melaporkan pemeriksaan Vitest dan browser. |

## Jejak perubahan antarmuka

Phase 08 memperbarui Beranda dengan kanvas putih, palet burgundy, hero editorial dan foto rempah yang menyatu ke latar. Ikhtisar penelitian mengambil angka dataset, split held-out dan inventaris model dari API. Revisi mengganti keluarga font menjadi Sora Variable yang disajikan lokal. Navigasi antarhalaman menggunakan Motion, sedangkan GSAP digunakan di halaman untuk efek masuk dan efek gulir. `usePageMotion.ts` dan `MotionConfig` mengikuti pengaturan reduced motion sesuai cakupan masing-masing. Jejak visual terbaru tersedia di [indeks tangkapan layar](../screenshots/SCREENSHOTS.md).

## Pemeriksaan ulang pada serah terima

| ID | Yang diperiksa di Chrome | Hasil |
|---|---|---|
| BUG-001 | Lebar dokumen dan dua tabel efisiensi pada 360×800 serta 390×844 | Overflow dokumen 0 px. Sel tabel efisiensi memakai `nowrap` dan tinggi baris maksimum 40,66 px. Kedua tabel memiliki area gulir internal. Ukuran historis 37,51 px berasal dari pemeriksaan sebelumnya. |
| BUG-002 | Dua tabel efisiensi pada 1440×900 dan tangkapan bagian performa | Tabel efisiensi memakai `nowrap`, tinggi maksimum 40,66 px dan gulir internal. Nama header individual dari pemeriksaan historis tidak diuji ulang satu per satu. |
| BUG-003 | Tombol menu pada 390×844 saat `Escape` ditekan | Menu menutup dan fokus kembali ke tombol pembuka. |
| BUG-004 | Tinggi kontrol pilih model pada 390×844 dan 1440×900 | Tinggi 44 px pada kedua viewport. |

[Hasil pemeriksaan Chrome](../evidence/verification/browser-publication.json) · [Indeks tangkapan layar](../screenshots/SCREENSHOTS.md)

Vitest serah terima menjalankan empat tes Analyzer. Pengecekannya mencakup validasi input kosong, alur model tunggal dan reset, status pemrosesan serta submit ganda, dan kegagalan parsial. Assertion status menerima salah satu dari kedua pesan pemrosesan. Bukti ini belum menguji setiap transisi metadata secara terpisah. [Log Vitest](../evidence/verification/frontend-unit.txt) · [Laporan pengujian](TESTING_REPORT.md)
