# Tinjauan aksesibilitas dan responsivitas CookTime AI

Playwright pada Microsoft Edge memeriksa Beranda, Analisis Resep, Hasil Penelitian, dan Metodologi pada lebar 360, 390, 768, 1024, dan 1440 px. Pemeriksaan meliputi lebar dokumen, navigasi, dan respons halaman. Dashboard dan Metodologi dengan data termuat juga diperiksa pada 320 px. Tabel lebar bergulir di dalam kontainernya.

- Keyboard mencapai tautan loncat, lalu fokus berpindah ke konten utama. Navigasi mobile dan status menu diperiksa melalui browser. Fokus menggunakan outline tiga piksel.
- Label form tersedia untuk setiap bidang. Error validasi terhubung ke input, fokus menuju field bermasalah, dan hasil maupun kegagalan diumumkan dengan status semantik.
- Probabilitas memiliki label dan angka, serta grafik riset menawarkan alternatif tabel. Label model, split, perangkat, dan unit tetap tersedia tanpa bergantung pada warna.
- Axe memeriksa aturan WCAG 2.x bertag pada empat rute. Pemeriksaan dashboard dan metodologi diulang dengan data termuat. Navigasi keyboard dan pemeriksaan visual melengkapi hasil otomatis.
- Pemeriksaan manual mencakup hero desktop, susunan mobile, hasil tiga model, heatmap, ablation, sumber gambar yang berlisensi, serta palet Burgundy. Implementasi menyediakan preferensi reduced motion.

Pemeriksaan ini mencakup browser, viewport, dan skenario yang dicatat. Pengujian teknologi bantu lintas browser belum dilakukan. [Hasil Playwright](../evidence/playwright-results.json) · [Beranda desktop](../evidence/screenshots/landing-1440.png) · [Analisis mobile](../evidence/screenshots/analyzer-390.png)
