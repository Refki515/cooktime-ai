# Ringkasan implementasi perangkat lunak CookTime AI

CookTime AI 1.0 mendemonstrasikan penelitian *Multi-Class Cooking Time Classification of Indonesian Food Recipes Using BiLSTM and IndoBERT*. Analyzer menjalankan langsung model penelitian lokal pada bahan dan instruksi resep berbahasa Indonesia. Dashboard menampilkan hasil evaluasi yang bersumber dari arsip final, dengan provenance untuk setiap endpoint. [Arsitektur](ARCHITECTURE.md) · [Pemetaan sumber data](DATA_MAPPING.md)

## Perangkat lunak lokal

| Lapisan | Komponen versi aktual |
|---|---|
| Antarmuka | React 19.3.1, TypeScript 5.9.3, Vite 8.4.0, Tailwind CSS 4.3.5, React Router DOM 7.18.7, Recharts 3.11.2, Lucide React 1.83.0 |
| Tipografi dan gerak | Sora Variable 5.3.0 dari Fontsource, GSAP 3.15.1 dengan `ScrollTrigger`, Motion 14.14.0 melalui `motion/react` |
| API | Python 3.13.16 pada sesi Windows, FastAPI 0.135.1, Uvicorn 0.41.0, Pydantic 2.12.5 |
| Inferensi | PyTorch 2.14.1+cpu, Transformers 5.22.1, Tokenizers 0.23.3, Safetensors 0.8.0, scikit-learn 1.6.1, Joblib 1.6.0, NumPy 2.4.6, SciPy 1.18.1 sebagai dependensi transitif |

Klien React mengirim REST JSON melalui Vite `127.0.0.1:5173` yang meneruskan `/api` ke FastAPI `127.0.0.1:8000`. Prototipe memakai satu worker Uvicorn, satu slot inferensi aktif, dan penyimpanan berkas lokal. Registry memuat setiap model saat pertama diminta, memverifikasi berkas yang dipakai, kemudian mempertahankan instance di memori. Pemrosesan permintaan berjalan pada CPU, dan IndoBERT menggunakan tokenizer serta checkpoint lokal secara offline. [Arsitektur](ARCHITECTURE.md) · [Kontrak API](API_CONTRACT.md)

## Fitur yang tersedia

| Halaman | Fitur |
|---|---|
| Beranda `/` | Foto rempah beratribusi, pengantar ruang lingkup, dan ringkasan yang dibaca dari API. Data menunjukkan 1.400 resep, tiga kategori, tiga model yang dapat dijalankan, dan 203 resep held-out. |
| Analisis Resep `/analyze` | Nama opsional, bahan dan instruksi wajib, contoh, reset, pilihan satu model atau ketiganya, probabilitas tiga kelas, waktu inferensi, dan indikator truncation. UI memberi pesan persiapan pada kondisi model belum siap, mencegah pengiriman ganda, mempertahankan hasil sukses jika sebagian model gagal, dan menandai ketidaksepakatan kelas. |
| Hasil Penelitian `/research` | A–J mencakup ikhtisar, performa held-out, metrik per kelas, confusion matrix, ablation, robustness temporal, prediction flips, bootstrap, error ordinal, dan efisiensi. Filter split/cakupan tersedia sesuai data. Grafik menyediakan label, konteks, provenance, dan alternatif tabel. |
| Metodologi `/methodology` | Protokol penelitian, pembagian grup, preprocessing, eksperimen, metrik, masking, paired bootstrap, keterbatasan, dan referensi. |

Kanvas putih dan palet Burgundy Maroon menyertai Sora yang dibundel sebagai font lokal. GSAP menangani kemunculan bagian Beranda, Riset, dan Metodologi. Motion menangani transisi rute dan interaksi. Panel dan kartu Analyzer tetap pada opacity 1 selama transisi dan tampil tanpa translasi awal saat reduced motion aktif. [Sistem desain](DESIGN_SYSTEM.md) · [Tangkapan layar serah terima](../screenshots/SCREENSHOTS.md)

## Inferensi dan pemeriksaan reproduksi

Nama resep hanya menjadi metadata respons. Backend membersihkan bahan dan instruksi dengan NFKC, penghapusan `U+200B`, `U+200C`, `U+200D`, `U+FEFF`, serta normalisasi whitespace dan trim. Format E3 persis `Bahan: {ingredient} Instruksi: {instruction}` mempertahankan ekspresi durasi. Pipeline TF-IDF mempertahankan transformasi ekspor. BiLSTM mempertahankan regex, casefold, dan vocabulary asli dengan batas 351 token. IndoBERT mempertahankan tokenizer lokal dengan batas 384 token. Keluaran mengikuti urutan `0=Fast` (≤30 menit), `1=Medium` (>30 hingga 60 menit), dan `2=Slow` (>60 menit). [Integrasi model](MODEL_INTEGRATION.md)

Validasi ulang tanggal 29 November 2026 mencocokkan seluruh 206 teks E3. Label BiLSTM dan IndoBERT cocok 206/206 masing-masing dengan referensi Colab E3 seed 42 dari `robustness_validation/validation_predictions.csv`. TF-IDF cocok 206/206 dengan pemanggilan langsung pipeline Joblib ekspor dalam runtime CPU yang sama, dengan selisih probabilitas maksimum 0. Referensi Colab TF-IDF per resep dan probabilitas Colab per kelas untuk kedua model neural belum tersedia. [Laporan validasi model](MODEL_VALIDATION_REPORT.md) · [Bukti agregat](../evidence/verification/model-validation.json)

## Bukti pengujian dan kinerja

Eksekusi handover pada 29 November 2026 mencatat 37 tes Pytest dan 16 subtest lulus memakai direktori aset runtime, empat tes Vitest lulus, Ruff dan ESLint lulus, serta TypeScript dan build Vite selesai. Vite memberi peringatan untuk chunk JavaScript utama sebesar 540,25 kB setelah minifikasi atau 183,25 kB gzip. Audit data mengonfirmasi 35 nilai performa utama dan 19 interval bootstrap serta pemeriksaan tambahan A–J terhadap arsip sumber. [Laporan pengujian](TESTING_REPORT.md) · [Catatan eksekusi](../evidence/verification/test-execution.json) · [Audit keluaran API](../evidence/verification/research-audit.json)

Pemeriksaan browser untuk gambar serah terima menggunakan tiga model asli dan mencatat 24 kombinasi rute dan viewport tanpa overflow horizontal dokumen. Tangkapan layar serah terima memuat contoh hasil yang sepakat dan yang berbeda. Pemeriksaan sebelum perbaikan saat itu mencatat HTTP 404 untuk `favicon.ico`. Pemeriksaan akhir menerima HTTP 200 dan aset ikon yang cocok dengan build. [Bukti browser serah terima](../evidence/verification/browser-publication.json) · [Bukti browser final](../evidence/final-verification/targeted-browser.json)

Eksekusi final Playwright lulus 12/12 setelah memperbaiki spasi DOM judul dan menguji teks serta nama aksesibel secara tepat. Eksekusi serah terima lama mencatat 5 lulus dan 7 gagal pada pemeriksaan judul tersebut. Pengujian akhir juga mencatat Pytest 37 tes dan 16 subtes lulus, Vitest 4 tes lulus, dan Ruff, ESLint, TypeScript, serta Vite exit `0`. [Laporan pengujian](TESTING_REPORT.md) · [Hasil Playwright final](../evidence/final-verification/playwright-final.json) · [Hasil Playwright sebelumnya](../evidence/verification/playwright-results.json)

Benchmark API lokal terdahulu mencatat 1,92 detik sampai health, 117,25 detik untuk satu permintaan pertama tiga model, 76,07 ms median lima permintaan HTTP setelah pemuatan, dan 918 MiB peak working set. Observasi Phase 08 mencatat satu analisis browser setelah pemuatan sebesar 236,02 ms. Masing-masing angka berlaku pada cakupan dan sesi pengukurannya. Tabel efisiensi dashboard menggunakan benchmark arsip, dengan konteks perangkat dan batch tertera. [Laporan performa](PERFORMANCE_REPORT.md) · [Bukti benchmark API historis](../evidence/historical/api-benchmark.json)

## Lingkup kesimpulan ilmiah

Dataset berisi 1.400 resep dalam 1.213 grup, dengan 991 pelatihan, 206 validasi, dan 203 held-out. Dashboard membedakan checkpoint live neural seed 42 dari ringkasan held-out tiga seed (42, 7, 123). Ablation held-out memakai `final_testing/final_test_summary.csv`, dan ablation validasi memakai `advanced_experiments/ablation_comparison.csv`. Seluruh 19 interval paired group bootstrap 95% mencakup nol. Data ini belum menetapkan keunggulan statistik maupun kesetaraan antarmodel. [Audit integritas ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md)

Kategori target berasal dari durasi metadata resep. Waktu memasak aktual dapat berbeda. Kalibrasi probabilitas dan generalisasi eksternal belum ditetapkan. Anotasi ekspresi waktu berbantuan AI belum memiliki verifikasi manusia independen. Izin dan lisensi untuk penyebaran teks resep, dataset, atau checkpoint tetap memerlukan verifikasi. Paket Windows terdahulu masih memakai Fraunces dan Manrope, sedangkan reproduksi tampilan handover menggunakan versi sumber lokal dengan Sora Variable. [Integrasi model](MODEL_INTEGRATION.md) · [Perbedaan paket Windows](ARCHITECTURE.md#paket-windows-terdahulu)
