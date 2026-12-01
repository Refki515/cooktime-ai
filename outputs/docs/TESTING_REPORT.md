# Laporan pengujian CookTime AI

Basis pengujian ialah Windows x64, backend asli pada 127.0.0.1:8012, frontend pada 127.0.0.1:5174, dan Microsoft Edge. Jalur browser menerima hasil dari ketiga model asli pada skenario sukses. Jalur kegagalan yang membutuhkan kondisi deterministik diuji secara terkontrol dan ditandai pada tabel.

**50 kasus fungsional memiliki bukti lulus.** Ringkasan PASS 50, FAIL 0, BLOCKED 0, NOT RUN 0. Suite otomatis mengelompokkan beberapa kasus dalam satu tes sehingga jumlah eksekusi framework berbeda dari jumlah baris kasus.

| Perintah | Exit code | Hasil |
|---|---:|---|
| `python -m pytest -p no:cacheprovider -q backend/tests` | 0 | 37 tes dan 16 subtest lulus |
| `python -m ruff check backend/app backend/tests scripts` | 0 | Lulus |
| `npm.cmd --prefix frontend test` | 0 | 4 tes Vitest lulus |
| `npm.cmd --prefix frontend run lint` | 0 | Lulus |
| `npm.cmd --prefix frontend run build` | 0 | TypeScript dan build produksi Vite lulus |
| `npm.cmd --prefix frontend run test:e2e` | 0 | 12 skenario Playwright lulus |
| `python scripts/audit_research.py` dengan arsip sumber dan API lokal | 0 | Angka penelitian yang diperiksa cocok dengan arsip |
| `python scripts/validate_inference.py` | 0 | 206 resep per model, seluruh keluaran valid |

## Kasus pengujian

| ID | Fitur | Skenario | Hasil yang diharapkan | Hasil aktual | Status | Bukti | Catatan |
|---|---|---|---|---|---|---|---|
| TC-001 | Navigasi | Beranda | Judul dan navigasi tampil | Judul Beranda terlihat di Edge. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-002 | Navigasi | Membuka Analyzer | Rute dan form tampil | Navigasi mencapai /analyze. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-003 | Navigasi | Membuka Dashboard | Rute riset tampil | Navigasi mencapai /research dengan data API. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-004 | Navigasi | Membuka Metodologi | Rute dan konten ilmiah tampil | Rute metode dan endpoint merespons. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-005 | Navigasi | Navigasi mobile | Menu dapat dibuka dan ditutup | Menu 390 px membuka rute dan kembali tertutup. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-006 | Navigasi | Rute tidak valid | Halaman Not Found muncul | Judul Halaman tidak ditemukan terlihat. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-007 | Input resep | Bahan valid | Input bisa dikirim | Playwright mengisi bahan dan menerima HTTP 200. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-008 | Input resep | Instruksi valid | Input bisa dikirim | Playwright mengisi instruksi dan menerima hasil. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-009 | Input resep | Input kosong | Submit ditolak dengan error field | Field bahan bertanda invalid dan menerima fokus. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-010 | Input resep | Whitespace-only | Teks kosong setelah cleaning ditolak | Whitespace dan karakter zero-width memicu error. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-011 | Input resep | Input melebihi batas | Batas panjang dijelaskan | 12.001 karakter ditolak melalui UI dan validasi API. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-012 | Input resep | Unicode | Input dinormalisasi dan diproses | API menghasilkan prediksi dari teks fullwidth dan karakter zero-width. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-013 | Input resep | Nama opsional | Nama tidak mengubah kelas/probabilitas | Dua nama dengan bahan dan instruksi sama menghasilkan kelas serta probabilitas identik. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-014 | Input resep | Contoh orisinal | Aksi mengisi kedua input | Bahan dan instruksi terisi dari Gunakan contoh. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-015 | Input resep | Reset | Input dan hasil dihapus | Input kosong dan panel awal kembali terlihat. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-016 | Inferensi | TF-IDF | Prediksi asli tersedia | Hasil TF-IDF muncul di browser, satu model dan mode tiga model. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-017 | Inferensi | BiLSTM | Prediksi asli tersedia | Mode tiga model menghasilkan hasil BiLSTM di browser. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-018 | Inferensi | IndoBERT | Prediksi asli tersedia | Mode tiga model menghasilkan hasil IndoBERT di browser. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-019 | Inferensi | Mode tiga model | Tiga hasil dikembalikan | HTTP 200 dan tiga kartu cocok dengan payload. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-020 | Inferensi | Model tak dikenal | HTTP 422 | API menolak ID uji yang tidak terdaftar. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-021 | Inferensi | Label kelas | Urutan kelas dan label konsisten | UI memakai label dan rentang dari respons API. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-022 | Inferensi | Pemetaan probabilitas | Nilai API sama dengan angka UI | Playwright mencocokkan persentase tiga kelas untuk setiap model. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-023 | Inferensi | Normalisasi probabilitas | Jumlah tiga kelas mendekati satu | Jumlah tiap distribusi pada skenario browser cocok dalam toleransi. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-024 | Inferensi | Perbedaan model | Penjelasan tampil bila kelas berbeda | Resep berdurasi eksplisit memicu perbedaan pada API dan penjelasan terlihat di browser. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-025 | Inferensi | Latensi aktual | Nilai pengukuran positif | Waktu inferensi per model pada respons diukur dan positif. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-026 | Error handling | Koneksi backend putus | Pesan layanan tampil | Browser menunjukkan kegagalan koneksi ketika request sengaja diputus. | PASS | [Playwright](../evidence/playwright-results.json) | Interupsi jaringan terkontrol. |
| TC-027 | Error handling | Model gagal dimuat | Kode aman dan tidak ada traceback | TestClient menguji loader yang sengaja gagal dan menerima 503 MODEL_LOADING_FAILED. | PASS | `backend/tests/test_api.py` | Jalur gagal terkontrol. |
| TC-028 | Error handling | Kegagalan parsial | Hasil asli yang berhasil dipertahankan | TestClient dengan TF-IDF asli dan IndoBERT dinonaktifkan mendapat HTTP 200 partial_success. Vitest memeriksa tampilan. | PASS | `backend/tests/test_api.py` | Model TF-IDF asli. |
| TC-029 | Error handling | Seluruh inferensi gagal | HTTP 500 aman | Adapter uji sengaja gagal saat predict. Respons INFERENCE_FAILED menyembunyikan detail internal. | PASS | `backend/tests/test_api.py` | Jalur gagal terkontrol. |
| TC-030 | Error handling | Submit ganda | Hanya satu request dikirim | Request kedua tidak dikirim saat tombol loading. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-031 | Riset | Ikhtisar dataset | Total, split, kelas dan scope cocok | 1.400 resep dan kategori/split cocok dengan manifest sumber. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-032 | Riset | Final performance | Seluruh metrik tabel cocok | 35 nilai metrik cocok langsung dengan CSV sumber. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-033 | Riset | Per kelas | Nilai kelas cocok | 75 nilai per kelas, termasuk support dan simpangan baku, cocok. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-034 | Riset | Confusion matrix | Sumbu dan sel sesuai sumber | 54 nilai sel dan proporsi cocok. UI menyediakan alternatif tabel. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-035 | Riset | Ablation | Split dan angka sumber cocok | 18 nilai held-out dan 18 nilai validasi cocok. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-036 | Riset | Temporal robustness | Data dan denominator cakupan cocok | 96 nilai held-out dan 64 nilai validasi cocok. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-037 | Riset | Prediction flips | Nilai perubahan prediksi cocok | 24 nilai perubahan dan denominator cocok. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-038 | Riset | Bootstrap | Interval dan iterasi cocok | 19 interval cocok, mencakup nol, dan memakai 2.000 iterasi. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-039 | Riset | Kesalahan ordinal | Komposisi dan MAE cocok | 20 nilai statistik ordinal cocok. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-040 | Riset | Efisiensi | Nilai dan perangkat sesuai sumber | 12 nilai waktu/throughput cocok. Konteks perangkat diperiksa. | PASS | [Audit arsip](../evidence/research-audit.json) |  |
| TC-041 | Aksesibilitas | Viewport 360 px | Empat rute tanpa overflow | Empat rute diperiksa pada 360 px. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-042 | Aksesibilitas | Viewport 390 px | Empat rute tanpa overflow | Empat rute diperiksa pada 390 px dan direkam. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-043 | Aksesibilitas | Viewport 768 px | Empat rute tanpa overflow | Empat rute diperiksa pada 768 px. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-044 | Aksesibilitas | Viewport 1024 px | Empat rute tanpa overflow | Empat rute diperiksa pada 1024 px. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-045 | Aksesibilitas | Viewport 1440 px | Empat rute tanpa overflow | Empat rute diperiksa pada 1440 px dan direkam. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-046 | Aksesibilitas | Keyboard | Tab dan tautan loncat berfungsi | Edge memfokuskan tautan loncat lalu elemen main. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-047 | Aksesibilitas | Label form | Field punya nama yang dapat diakses | Playwright menemukan field melalui label, termasuk nama opsional. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-048 | Aksesibilitas | Indikator fokus | Outline terlihat | Computed style mengonfirmasi outline solid 3 px pada tautan loncat. | PASS | [Playwright](../evidence/playwright-results.json) |  |
| TC-049 | Aksesibilitas | Kontras warna | Pemeriksaan otomatis tanpa pelanggaran kontras | Axe tidak menemukan pelanggaran dalam aturan yang dijalankan pada rute teruji. | PASS | [Playwright](../evidence/playwright-results.json) | Audit otomatis dengan cakupan terbatas. |
| TC-050 | Aksesibilitas | Overflow halaman | Tidak ada lebar dokumen di luar viewport | Lebar dokumen diperiksa pada empat rute di lima viewport. | PASS | [Playwright](../evidence/playwright-results.json) |  |

## Hasil ilmiah dan bukti visual

Seluruh 19 interval bootstrap pada sumber mencakup nol. Penilaian UI memeriksa label pembagian data, konteks perangkat, agregasi tiga seed, dan batas prediksi kategori metadata. Data metodologi memuat keterbatasan anotasi temporal serta generalisasi. Lihat [laporan validasi model](MODEL_VALIDATION_REPORT.md), [audit riset](../evidence/research-audit.json), dan [laporan performa](PERFORMANCE_REPORT.md).

- [Beranda desktop](../evidence/screenshots/landing-1440.png) dan [Beranda mobile](../evidence/screenshots/landing-390.png)
- [Input resep](../evidence/screenshots/recipe-input.png), [hasil satu model](../evidence/screenshots/prediction-result.png), dan [perbandingan tiga model](../evidence/screenshots/three-model-comparison.png)
- [Dashboard riset](../evidence/screenshots/research-dashboard.png), [confusion matrix](../evidence/screenshots/confusion-matrix.png), dan [ablation](../evidence/screenshots/ablation-study.png)
- [Metodologi](../evidence/screenshots/methodology.png) dan [Analyzer mobile](../evidence/screenshots/analyzer-390.png)

Prototipe lokal siap untuk final quality review. Hasil ini mencakup kondisi laptop dan browser yang dicatat. Deadline server 504 belum diaktifkan.
