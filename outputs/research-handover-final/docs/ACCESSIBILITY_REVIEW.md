# Pemeriksaan aksesibilitas dan responsivitas

## Pemeriksaan final setelah perbaikan terarah

H1 Beranda menampilkan tiga baris dengan spasi tekstual antar-span. Chrome memverifikasi bahwa teks DOM dan nama aksesibel sama persis dengan `Kenali Durasi Memasak.`. Struktur H1 dan animasi GSAP Beranda dipertahankan. [Bukti Chrome](../evidence/final-verification/targeted-browser.json)

Analyzer memakai translasi Motion untuk masuknya rute dan kartu hasil saat pengguna mengizinkan gerak. Konten tetap pada opacity 1. Saat `prefers-reduced-motion: reduce`, perpindahan awal rute dan kartu dimatikan. Pembacaan frame dimulai ketika panel atau tiga kartu hasil hadir dan mencakup 700 ms awal. Kartu dihasilkan oleh inferensi ketiga model lokal. [Bukti Chrome](../evidence/final-verification/targeted-browser.json)

| Preferensi | Frame panel / hasil | Opacity efektif minimum | Translasi maksimum panel / hasil | Temuan Axe `color-contrast` panel / hasil |
|---|---:|---:|---:|---:|
| `no-preference` | 28 / 43 | 1 | 10 / 12 px | 0 / 0 |
| `reduce` | 34 / 43 | 1 | 0 / 0 px | 0 / 0 |

Suite final juga lulus untuk fokus keyboard serta aturan Axe bertag pada keempat rute. Hasil mengacu pada kondisi dan aturan yang dijalankan. Audit manual menyeluruh dan pengujian pembaca layar masih terbuka. [Hasil Playwright final](../evidence/final-verification/playwright-final.json)

## Pemeriksaan serah terima sebelum perbaikan terarah

Pemeriksaan Chrome 158.0.8127.38 pada 29 November 2026 WIB mencakup empat rute di enam viewport (360 × 800, 390 × 844, 768 × 1024, 1024 × 768, 1440 × 900, 1920 × 1080 piksel CSS). Seluruh 24 kombinasi memiliki overflow horizontal halaman 0 piksel. Tabel efisiensi dapat digeser di dalam wadah pada layar sempit. Uji keyboard menutup menu mobile dengan Escape dan mengembalikan fokus ke tombol. Tautan lewati ke konten memindahkan fokus ke `main` dan indikator fokus berukuran 3px.

Pemindaian Axe dijalankan dengan tag WCAG 2 A/AA, WCAG 2.1 A/AA, dan WCAG 2.2 AA pada empat halaman desktop, dengan preferensi pengurangan gerakan. Hasil berikut diambil setelah opacity halaman dan panel Analyzer mencapai 1.

| Rute | Jumlah temuan | Aturan |
|---|---:|---|
| `/` | 0 | Tidak ada pada pemeriksaan ini |
| `/analyze` | 0 | Tidak ada pada pemeriksaan ini |
| `/research` | 0 | Tidak ada pada pemeriksaan ini |
| `/methodology` | 0 | Tidak ada pada pemeriksaan ini |

Pemindaian sebelumnya memulai audit segera setelah elemen terlihat dan menandai 11 target Analyzer pada aturan `color-contrast`. Hasil pemindaian awal dan keadaan stabil disimpan terpisah. Pengujian dengan pembaca layar dan audit konformitas manual menyeluruh belum tersedia. [Pindai awal](../evidence/verification/browser-initial-contrast.json) · [Pindai keadaan stabil](../evidence/verification/browser-publication.json) · [Cuplikan mobile](../screenshots/13-mobile-responsive.png)
