# Laporan QA akhir CookTime AI

Paket ini mendokumentasikan prototipe riset yang berjalan lokal pada Windows/CPU. Verifikasi serah terima bertanggal 29 November 2026 WIB. Inferensi asli, build, dan audit angka riset lulus. Status suite Playwright proyek masih **parsial** karena 7 dari 12 skenario berhenti pada assertion judul Beranda. Kesimpulan berlaku untuk workspace, aset terverifikasi, konfigurasi loopback, dan skenario yang tercantum pada bukti. Keputusan mengenai publikasi artikel dan distribusi eksternal bahan penelitian tetap memerlukan penilaian pemilik proyek.

## Verifikasi serah terima

| Area | Hasil | Bukti |
|---|---|---|
| Backend | Pytest lulus, 37 tes dan 16 subtest, dengan direktori `artifacts/runtime` eksplisit. Ruff lulus. | [Log Pytest](../evidence/verification/backend-tests.txt) · [Log Ruff](../evidence/verification/backend-lint.txt) |
| Aset | Verifikasi ulang mencocokkan SHA-256 untuk 13 entri bundle model, delapan entri dataset, dan 53 entri hasil penelitian. | [Log checksum](../evidence/verification/asset-checksums.txt) |
| Frontend | Empat tes Vitest lulus. ESLint dan produksi TypeScript/Vite selesai dengan exit `0`. Build memperingatkan satu chunk JavaScript di atas 500 kB dan direktori build terisolasi tidak dibersihkan otomatis. | [Log Vitest](../evidence/verification/frontend-unit.txt) · [Log ESLint](../evidence/verification/frontend-lint.txt) · [Log build](../evidence/verification/frontend-build.txt) |
| Playwright proyek | Lima skenario lulus dan tujuh gagal dengan exit `1`. Semua kegagalan menyentuh assertion yang sama pada teks judul Beranda. | [Log Playwright](../evidence/verification/playwright-console.txt) · [Matriks hasil Playwright](../evidence/verification/playwright-results.json) |
| Browser dan tampilan | Chrome memeriksa empat rute pada enam viewport. Seluruh 24 pemeriksaan mencatat overflow dokumen 0 px. Uji `Escape` memulihkan fokus dan kontrol model terukur 44 px pada dua viewport. Dua permintaan tiga model asli berhasil, termasuk satu contoh dengan perbedaan prediksi. | [Hasil Chrome](../evidence/verification/browser-publication.json) · [Indeks tangkapan layar](../screenshots/SCREENSHOTS.md) |
| Navigasi dan CORS | Pemeriksaan Chrome terpisah melewati tautan navigasi aktual dan halaman untuk rute yang tidak tersedia. Uji preflight lokal mendapat HTTP 200, sedangkan origin luar mendapat HTTP 400 tanpa header izin origin. | [Log navigasi dan CORS](../evidence/verification/browser-navigation.txt) |
| Aksesibilitas otomatis | Pindai Axe awal mencatat `color-contrast` berlabel `serious` pada 11 target `/analyze`. Setelah heading, form, dan panel hasil mencapai opacity 1, pindai ulang mencatat nol pelanggaran dari aturan bertag pada keempat rute. | [Pindai awal](../evidence/verification/browser-initial-contrast.json) · [Pindai ulang](../evidence/verification/browser-publication.json) · [Tinjauan aksesibilitas](ACCESSIBILITY_REVIEW.md) |
| Validasi model | Ketiga model cocok 206/206 pada split validasi E3 dengan pembanding masing-masing, dan 618 distribusi probabilitas lulus validasi struktur. | [Hasil runner](../evidence/verification/model-validation.json) · [Laporan validasi model](MODEL_VALIDATION_REPORT.md) |
| Sumber riset | Angka API yang diuji cocok dengan ZIP hasil final, termasuk 35 nilai performa dan 19 interval bootstrap 95% dengan 2.000 iterasi. | [Bukti audit](../evidence/verification/research-audit.json) · [Audit integritas ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md) |

Pemeriksaan Chrome mencatat HTTP 404 untuk ikon tab `/favicon.ico`. Kriteria awal tanpa error console gagal karena respons tersebut. Kriteria pengambilan bukti yang diulang menerima pengecualian khusus untuk ikon tab. Bukti browser juga mencatat nol exception halaman yang tidak tertangani. [Hasil Chrome](../evidence/verification/browser-publication.json)

## Riwayat Independent QA dan Phase 08

Laporan awal mencatat kegagalan backend `31 passed, 17 failed` akibat `PermissionError` pada `artifacts/research/report_checksums.json` saat memakai direktori lama. Lingkungan uji serah terima mengarahkan tes ke `artifacts/runtime/dataset` dan `artifacts/runtime/research` yang dapat dibaca. Catatan lama tetap berlaku untuk jalur dan konfigurasi saat itu.

Catatan Phase 08 mencakup empat perbaikan tampilan dan navigasi, pesan status pemuatan model, perubahan Beranda, font Sora, dan animasi GSAP/Motion. Laporan pengujian terdahulu merinci 50 kasus fungsional dengan bukti lulus pada konfigurasi awal. Jumlah itu menghitung kasus pemeriksaan, sehingga berbeda dari jumlah tes framework. [Catatan Phase 08](../evidence/historical/penjelasan_revisi.md) · [Laporan perbaikan](BUG_FIX_REPORT.md) · [Matriks pengujian](TESTING_REPORT.md)

## Batas persetujuan hasil

- Kesetaraan label dinilai menurut pembanding masing-masing model. Referensi label Colab TF-IDF per resep dan probabilitas Colab model neural belum tersedia. Kalibrasi probabilitas dan generalisasi eksternal masih terbuka. [Validasi model](MODEL_VALIDATION_REPORT.md)
- Pemeriksaan jaringan terputus dan kegagalan model menggunakan skenario terkontrol. Pengujian tidak mencakup mematikan paksa backend hidup, deadline HTTP 504, atau teknologi bantu lintas browser. [Laporan pengujian](TESTING_REPORT.md)
- Audit dependensi historis berlaku untuk snapshot pemindaian yang tersimpan. Benchmark lokal memakai Windows dan CPU. Angka dari benchmark penelitian memiliki cakupan serta perangkat berbeda. [Tinjauan keamanan](SECURITY_REVIEW.md) · [Laporan performa](PERFORMANCE_REPORT.md)
