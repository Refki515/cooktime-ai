# Status pengembangan CookTime AI

CookTime AI berjalan sebagai aplikasi penelitian lokal dengan React/Vite, FastAPI/Uvicorn, dan inferensi Windows/CPU. Beranda, Analisis Resep, Hasil Penelitian, dan Metodologi tersedia melalui frontend. Proses yang diverifikasi memakai [frontend 5174](http://127.0.0.1:5174/) dan [OpenAPI backend 8012](http://127.0.0.1:8012/docs). Port alternatif menjaga pengujian terpisah dari proses awal.

## Implementasi

- **Backend.** Sebanyak 14 endpoint menghubungkan validasi input, registry model lazy, inferensi aktual, dan agregat riset. Satu worker melayani CPU dengan satu request inferensi aktif. Kasus di luar kapasitas mendapat 429.
- **Frontend.** Empat halaman utama dan Not Found memakai TypeScript, React Router, Tailwind, Recharts, dan palet Burgundy. Analyzer menampilkan kelas, tiga probabilitas, latensi, perbedaan model, dan kegagalan parsial. Dashboard memakai API asli dan menyediakan tabel alternatif.
- **Aset.** Arsip sumber diperiksa melalui manifest 74 entri. Pada Windows, penyimpanan hasil ekstraksi dipindah ke `artifacts/runtime` setelah direktori staging awal membatasi akses proses API. Skrip sekarang membuat staging dengan izin turunan workspace.
- **Validasi ilmiah.** Preprocessing cocok pada 206 resep. BiLSTM dan IndoBERT cocok 206/206 dengan label Colab E3 seed 42. TF-IDF cocok 206/206 dengan pipeline CPU asli. Referensi Colab TF-IDF per resep belum tersedia.

## Dokumen dan reproduksi

[README](../../README.md) memuat perintah mulai dan lokasi konfigurasi. [Laporan backend](BACKEND_TEST_REPORT.md), [Laporan pengujian](TESTING_REPORT.md), [Validasi model](MODEL_VALIDATION_REPORT.md), [Performa](PERFORMANCE_REPORT.md), [Keamanan](SECURITY_REVIEW.md), dan [Aksesibilitas](ACCESSIBILITY_REVIEW.md) memuat bukti verifikasi.

Penggunaan lokal memiliki waktu inisialisasi cold yang dapat berubah. Konfigurasi deployment publik, pengujian beban di luar laptop, dan audit aksesibilitas dengan teknologi bantu tetap berada di luar bukti yang dikumpulkan dalam sesi ini.
