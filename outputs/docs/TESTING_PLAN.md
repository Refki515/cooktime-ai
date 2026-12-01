# CookTime AI Testing Plan

Rencana ini menjadi kriteria untuk fase implementasi. Pada Fase 3, bukti yang tersedia adalah inspeksi sumber, checksum, dan konsistensi dokumentasi. Pengujian API, UI, model Windows/CPU, atau E2E menunggu implementasi dan runtime yang dapat dijalankan.

## Jenis tes dan jalur yang dibuktikan

| Lapisan | Alat | Cakupan minimum |
|---|---|---|
| Aset privat | Pytest dan runner verifikasi | ZIP dapat dibaca. Semua entri yang dimanifestasi cocok SHA-256. Skrip menolak path yang keluar dari direktori staging, benturan nama Windows, entri tak sah, dan hash mismatch. Idempotensi pada manifest sama. Kegagalan setup menyisakan versi valid yang sebelumnya tersedia. |
| Preprocessing unit | Pytest, TDD | Bahan/instruksi dibersihkan sesuai NFKC, invisible chars, whitespace, dan format E3. Uji Unicode, teks panjang, whitespace-only, tanda baca, ekspresi durasi, nama resep opsional, serta penolakan input yang kosong setelah cleaning. |
| Registry dan layanan | Pytest | `not_loaded → loading → ready/failed`, load sekali pada request bersamaan, status disabled, reuse instance, safe errors, dan tidak memuat aset pada health/models metadata. Uji partial dan total failure serta pelepasan slot setelah komputasi berakhir. |
| API integration | Pytest dan FastAPI TestClient | Health, model metadata, request individual dan 3 model, model tak dikenal/duplikat, tipe dan panjang field, payload berlebih, JSON rusak, Unicode, partial/all fail, 429, 503, dan 500. Uji 504 serta cancellation jika deadline server diaktifkan. Verifikasi schema, urutan hasil, dan respons error tanpa pesan internal. |
| Model integration aktual | Pytest atau runner validasi pada Windows/CPU | Ketiga adapter memuat artefak asli, classifier tepat tiga keluaran, tokenizer dan vocabulary sesuai, tiga probabilitas finite, hasil sesuai urutan class. Uji offline dengan aset telah disiapkan dan tanpa fallback ke model lain. |
| UI | Vitest dan React Testing Library | Routing, label form, reset, example, pemilihan model, loading, submit ganda, sukses, disagreement, partial error, total error, dan state bagian riset. Pastikan frontend menangani response contract dan membedakan data lama dari request terbaru. |
| E2E | Playwright | Browser → React → FastAPI → model asli → hasil UI. Gunakan resep contoh orisinal. Cakup satu model dan tiga model, tipe respons UI, serta tabel/legenda riset. Jalankan mobile, tablet, dan desktop. Periksa fokus, keyboard, label, dan overflow. |

Mock hanya untuk jalur error atau isolasi unit/komponen. Bukti integrasi model dan smoke E2E memakai artefak penelitian. Uji output pada API dan tampilan, termasuk konsistensi label dan prediksi aktual.

## Model equivalence

1. Verifikasi hash split dan model, lalu gunakan **206 validation recipes** dari `validation.csv`. Gunakan test fixture kecil untuk unit dan seluruh validation set untuk agreement. Data held-out tetap di luar tuning, pemilihan checkpoint, dan perbaikan preprocessing.
2. Bandingkan `text_combined` serta transformasi token dengan referensi yang tersedia. Periksa tokenisasi BiLSTM, casefold, unknown, padding dan panjang, limit 351. Periksa special tokens, limit 384, padding, dan output tokenizer IndoBERT. Gunakan fixture di batas truncation serta cek `input_truncated`.
3. Cocokkan label per `id` pada BiLSTM dan IndoBERT E3 seed 42 dengan `robustness_validation/validation_predictions.csv`. Target awal 206/206 untuk tiap model, lalu catat jumlah, ID privat, dan analisis jika ada selisih. Verifikasi tiga probability objects, kelas 0–2, batas [0,1], jumlah mendekati 1, dan keluaran yang sesuai metode prediksi asli.
4. Bandingkan TF-IDF dengan pemanggilan langsung pipeline Joblib asli pada CPU. Catat persamaan pipeline dan status referensi Colab secara terpisah. `export_validation.csv` memberi hasil agreement agregat 100% di lingkungan ekspor. Referensi prediksi per resep TF-IDF perlu tersedia untuk menguji persamaan lintas lingkungan.
5. Untuk perbedaan, urutkan pemeriksaan berdasarkan input, tokenization, versi package, arsitektur, dan presisi sebelum mengaitkan sebab. Bandingkan probabilitas dengan toleransi eksplisit hanya bila baseline tersedia. Jangan mengubah model untuk memaksakan agreement.

## Konsistensi Research Dashboard

- Uji mapping field, tipe finite, nama model dan kategori, null std baseline, scope, seed, sample count, dan unit dari [Data Mapping](DATA_MAPPING.md). Cek label held-out versus validasi dan cohort temporal.
- Untuk metrik, bandingkan angka API dengan CSV serta pembulatan UI. Untuk confusion matrix, uji sumbu, jumlah 203 per matriks, proporsi menurut kelas aktual, dan label mean count. Untuk ablation, pastikan error bar memakai std tiga seed dan nilai dari split yang aktif.
- Periksa forest plot terhadap 19 baris CSV, batas CI, garis nol, jumlah iterasi, serta kondisi semua interval mencakup nol. Pastikan dashboard tidak membuat klaim superioritas signifikan atau kesetaraan.
- Bandingkan benchmark berdasarkan device/hardware, batch, precision, latency, dan throughput. Jaga pemisahan live inference latency dari hasil riset.
- Uji endpoint sumber rusak atau hilang dan pastikan UI menampilkan bagian yang valid tanpa membuat nilai pengganti. Pastikan respons agregat tidak mengandung teks resep, ID per resep, path host, atau data privat.

## Bukti sebelum menerima implementasi

- Catat OS, arsitektur, Python, Node, wheel/paket aktual, hash artefak, device, perintah uji, dan exit code.
- Laporkan build, tes unit, API, model aktual, frontend, E2E, serta accessibility secara terpisah. Uji ukuran target pada UI aktual dan viewport 360, 390, 768, 1024, serta 1440 px. Konfirmasi reflow saat diperbesar dan akses tabel dengan keyboard.
- Ukur cold start, initialization, warm inference, request comparison, dan peak memory pada Windows/CPU. Uji hit slot sibuk, abort browser, serta pelepasan kapasitas. Hindari menetapkan angka kebutuhan laptop sebelum ada hasil.
- Ready untuk integrasi berarti verifikasi aset dan kesetaraan aktual tersedia, semua blocker kritis ditangani, dan gap seperti referensi Colab TF-IDF dicatat dengan cakupan klaim yang tepat. Hasil tes dicatat di `TESTING_REPORT.md` setelah dijalankan.

Lihat [arsitektur](ARCHITECTURE.md), [kontrak API](API_CONTRACT.md), dan [integrasi model](MODEL_INTEGRATION.md) untuk perilaku yang diuji.
