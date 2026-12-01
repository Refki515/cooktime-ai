# Pemeriksaan aksesibilitas dan responsivitas

Pemeriksaan Chrome 158.0.8127.38 pada 29 November 2026 WIB mencakup empat rute di enam viewport (360 × 800, 390 × 844, 768 × 1024, 1024 × 768, 1440 × 900, 1920 × 1080 piksel CSS). Seluruh 24 kombinasi memiliki overflow horizontal halaman 0 piksel. Tabel efisiensi dapat digeser di dalam wadah pada layar sempit. Uji keyboard menutup menu mobile dengan Escape dan mengembalikan fokus ke tombol. Tautan lewati ke konten memindahkan fokus ke `main` dan indikator fokus berukuran 3px.

Pemindaian Axe dijalankan dengan tag WCAG 2 A/AA, WCAG 2.1 A/AA, dan WCAG 2.2 AA pada empat halaman desktop, dengan preferensi pengurangan gerakan. Hasil berikut diambil setelah opacity halaman dan panel Analyzer mencapai 1.

| Rute | Jumlah temuan | Aturan |
|---|---:|---|
| `/` | 0 | Tidak ada pada pemeriksaan ini |
| `/analyze` | 0 | Tidak ada pada pemeriksaan ini |
| `/research` | 0 | Tidak ada pada pemeriksaan ini |
| `/methodology` | 0 | Tidak ada pada pemeriksaan ini |

Pemindaian sebelumnya memulai audit segera setelah elemen terlihat dan menandai 11 target Analyzer pada aturan `color-contrast`. Hasil pemindaian awal dan keadaan stabil disimpan terpisah. Pengujian dengan pembaca layar dan audit konformitas manual menyeluruh belum tersedia. [Pindai awal](../evidence/verification/browser-initial-contrast.json) · [Pindai keadaan stabil](../evidence/verification/browser-publication.json) · [Cuplikan mobile](../screenshots/13-mobile-responsive.png)
