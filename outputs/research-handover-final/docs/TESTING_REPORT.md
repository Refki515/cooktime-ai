# Laporan pengujian CookTime AI

Verifikasi final 29 November 2026 WIB berlaku untuk kode sumber setelah perbaikan terarah. Catatan serah terima sebelumnya dan matriks TC-001 sampai TC-050 mempertahankan hasil konfigurasi historis. Satu skenario framework dapat mencakup beberapa kasus pada matriks.

## Eksekusi final setelah perbaikan terarah

| Pemeriksaan | Hasil yang tercatat | Bukti |
|---|---|---|
| Suite Playwright lengkap | 12 lulus, 0 gagal, 0 dilewati, 0 flaky pada Google Chrome. Suite menjalankan inferensi nyata dan memeriksa data riset dari API. | [JSON](../evidence/final-verification/playwright-final.json) · [Konsol](../evidence/final-verification/playwright-final.txt) |
| Regresi sebelum perbaikan | Dua skenario yang memuat pemeriksaan terarah gagal pada teks judul, favicon, atau keadaan transisi. Run ini mengonfirmasi bahwa pemeriksaan baru menangkap gejala pada kode awal. | [JSON pra-perbaikan](../evidence/final-verification/playwright-red.json) · [Konsol](../evidence/final-verification/playwright-red.txt) |
| Regresi judul dan favicon | H1 memiliki teks DOM dan nama aksesibel yang tepat. Berkas ICO 16, 32, dan 48 px merespons HTTP 200 dan cocok dengan build. | [Pemeriksaan Chrome terarah](../evidence/final-verification/targeted-browser.json) |
| Regresi kontras dan reduced motion | Pengukuran frame panel masuk dan kartu dari prediksi asli menunjukkan opacity efektif 1 pada kedua preferensi. Translasi 0 px untuk `reduce`. Axe `color-contrast` mencatat nol pelanggaran pada pemeriksaan ini. | [Pemeriksaan Chrome terarah](../evidence/final-verification/targeted-browser.json) · [Laporan aksesibilitas](ACCESSIBILITY_REVIEW.md) |
| Pytest dan Ruff | 37 tes dan 16 subtes lulus. Ruff exit `0`. Direktori riset dan dataset dari `artifacts/runtime` digunakan. | [Pytest](../evidence/final-verification/backend-pytest.txt) · [Ruff](../evidence/final-verification/backend-ruff.txt) |
| Vitest, ESLint, dan TypeScript | Empat tes frontend lulus. ESLint dan `tsc --noEmit` masing-masing exit `0`. | [Vitest](../evidence/final-verification/frontend-vitest.txt) · [ESLint](../evidence/final-verification/frontend-eslint.txt) · [TypeScript](../evidence/final-verification/frontend-typescript.txt) |
| Build Vite | Exit `0`. Chunk JS utama 539,91 kB setelah minifikasi. Peringatan ukuran chunk dan direktori output terisolasi tercatat. | [Log](../evidence/final-verification/frontend-build.txt) |

Run final Playwright memakai konfigurasi proyek, satu worker, Chrome 158.0.8127.38, dan frontend `http://127.0.0.1:5173`. Lima skenario responsivitas memeriksa masing-masing empat rute pada lebar 360, 390, 768, 1024, dan 1440 px. Run keyboard menjalankan Axe bertag WCAG pada empat rute dan memeriksa transisi masuk Analyzer pada dua preferensi gerak. [Perintah dan lingkungan final](../evidence/final-verification/test-execution.json) · [Versi lingkungan](../evidence/final-verification/environment.json)

## Eksekusi serah terima sebelum perbaikan terarah

| Pemeriksaan | Perintah atau pengaturan | Hasil | Bukti |
|---|---|---|---|
| Backend unit dan integrasi API | Python venv dengan `-B -m pytest -q -o cache_dir=work/research-handover/pytest-cache backend/tests`, `PYTHONPATH=backend`, `COOKTIME_TEST_DATASET_DIR=artifacts/runtime/dataset` dan `COOKTIME_TEST_RESEARCH_DIR=artifacts/runtime/research` | Exit `0`, 37 tes dan 16 subtest lulus | [Log Pytest](../evidence/verification/backend-tests.txt) |
| Lint backend | Python venv dengan `-B -m ruff check --no-cache backend/app backend/tests scripts` | Exit `0` | [Log Ruff](../evidence/verification/backend-lint.txt) |
| Unit frontend | `npm.cmd --prefix frontend test` | Exit `0`, empat tes dari satu file lulus | [Log Vitest](../evidence/verification/frontend-unit.txt) |
| Lint frontend | `npm.cmd --prefix frontend run lint` | Exit `0` | [Log ESLint](../evidence/verification/frontend-lint.txt) |
| Build frontend | `npm.cmd --prefix frontend run build -- --outDir ../work/research-handover/build` | Exit `0`, TypeScript dan Vite. Peringatan ukuran satu chunk dan direktori build terisolasi tercatat. | [Log build](../evidence/verification/frontend-build.txt) |
| Suite Playwright dari proyek | Playwright dengan konfigurasi proyek, satu worker, channel Chrome, dan output terisolasi | Exit `1`, lima lulus dan tujuh gagal di assertion judul Beranda. | [Log Playwright](../evidence/verification/playwright-console.txt) · [Hasil Playwright](../evidence/verification/playwright-results.json) |
| Pemeriksaan Chrome terarah | Aplikasi aktual pada `127.0.0.1:5173` dengan Chrome 158.0.8127.38 | Dua permintaan tiga model asli mendapat HTTP 200 dan satu memicu perbedaan prediksi. Seluruh 24 pemeriksaan rute dan viewport mencatat overflow dokumen 0 px. | [Hasil Chrome](../evidence/verification/browser-publication.json) |
| Navigasi dan CORS terarah | Tautan Chrome aktual dan uji preflight ke API loopback port 8000 | Empat rute dan halaman rute tak tersedia berhasil diperiksa. Origin lokal mendapat 200 dan origin di luar izin mendapat 400. | [Log navigasi dan CORS](../evidence/verification/browser-navigation.txt) |
| Konsistensi API riset | `scripts/audit_research.py` dengan direktori arsip asli, URL API lokal, dan tujuan JSON | Exit `0`. Nilai yang diperiksa cocok dengan arsip. | [Hasil audit](../evidence/verification/research-audit.json) |
| Integritas aset | `scripts/prepare_assets.py --verify-only` pada arsip asli | Exit `0`, 13 + 8 + 53 entri manifest lulus verifikasi SHA-256. | [Log checksum](../evidence/verification/asset-checksums.txt) |
| Validasi inferensi offline | `scripts/validate_inference.py --artifacts artifacts/runtime --threads 4` dengan tujuan JSON terpisah | Exit `0`, 206 label per model cocok dengan pembanding masing-masing. | [Log runner](../evidence/verification/validation-console.txt) · [Hasil VAL-001](../evidence/verification/model-validation.json) |

Node yang dipakai ialah v24.21.0 dan npm 11.19.0. Daftar versi runtime, perintah lengkap, dan status tersedia pada [bukti lingkungan](../evidence/verification/environment.json) dan [catatan eksekusi](../evidence/verification/test-execution.json).

Lima skenario Playwright yang lulus mencakup prediksi asli dan probabilitas, sanitasi serta reset input, ketidakbergantungan prediksi pada nama resep, perbedaan prediksi, kegagalan jaringan terkontrol dan submit ganda, serta data riset dan pemuatan Metodologi. Pada tujuh skenario lain, assertion `toHaveText(/Kenali durasi/)` menerima `KenaliDurasiMemasak.` dari tiga span judul. Snapshot aksesibilitas menunjukkan heading `Kenali Durasi Memasak.`. Kegagalan menghentikan skenario navigasi, lima skenario viewport, dan skenario keyboard sebelum audit Axe asli. [Log Playwright](../evidence/verification/playwright-console.txt)

Chrome memeriksa `/`, `/analyze`, `/research`, dan `/methodology` pada 360×800, 390×844, 768×1024, 1024×768, 1440×900, dan 1920×1080 CSS px. Pemeriksaan terarah mencatat penutupan menu dengan `Escape`, pemulihan fokus, tinggi kontrol model, dan gulir internal tabel efisiensi. Tangkapan layar menggunakan preferensi reduced motion. Console mencatat HTTP 404 untuk ikon tab `/favicon.ico` dan nol exception halaman yang tidak tertangani. Pengambilan bukti diulang dengan pengecualian spesifik untuk respons ikon tab tadi setelah syarat awal nol error console gagal. [Hasil Chrome](../evidence/verification/browser-publication.json) · [Indeks tangkapan layar](../screenshots/SCREENSHOTS.md) · [Laporan perbaikan](BUG_FIX_REPORT.md)

Pemeriksaan tambahan menunjukkan bahwa tautan loncat dapat difokuskan dengan outline 3 px, lalu memindahkan fokus ke `main`. Pindai Axe pada empat rute memakai tag WCAG `wcag2a`, `wcag2aa`, `wcag21aa`, dan `wcag22aa`. Pada pemindaian awal `/analyze`, aturan `color-contrast` menandai 11 target dengan dampak `serious`. Runner pengulangan menunggu opacity heading, form, dan panel hasil mencapai 1 sebelum pemindaian. Empat rute mencatat nol pelanggaran pada pengulangan tersebut. Hasil terbatas pada keadaan halaman dan cakupan aturan yang diperiksa. [Pindai awal](../evidence/verification/browser-initial-contrast.json) · [Pindai ulang](../evidence/verification/browser-publication.json) · [Tinjauan aksesibilitas](ACCESSIBILITY_REVIEW.md)

## Matriks historis 50 kasus fungsional

Sumber matriks ialah laporan pengujian awal (`outputs/docs/TESTING_REPORT.md`). Pada Windows x64 dan Microsoft Edge, frontend menggunakan loopback port 5174 dan backend menggunakan port 8012. Suite historis mencatat 50 PASS dan 12 skenario Playwright lulus. Jalur sukses menggunakan model asli. Interupsi jaringan dan beberapa kegagalan model dipicu secara terkontrol. Audit aksesibilitas otomatis memakai aturan bertag WCAG 2.x dan mencakup rute yang tercatat. Pengujian teknologi bantu lintas browser dan deadline HTTP 504 belum dilakukan.

| ID | Fitur | Skenario | Hasil yang diharapkan | Hasil aktual | Status | Bukti | Catatan |
|---|---|---|---|---|---|---|---|
| TC-001 | Navigasi | Beranda | Judul dan navigasi tampil | Judul Beranda terlihat di Edge. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-002 | Navigasi | Membuka Analyzer | Rute dan form tampil | Navigasi mencapai /analyze. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-003 | Navigasi | Membuka Dashboard | Rute riset tampil | Navigasi mencapai /research dengan data API. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-004 | Navigasi | Membuka Metodologi | Rute dan konten ilmiah tampil | Rute metode dan endpoint merespons. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-005 | Navigasi | Navigasi mobile | Menu dapat dibuka dan ditutup | Menu 390 px membuka rute dan kembali tertutup. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-006 | Navigasi | Rute tidak valid | Halaman Not Found muncul | Judul Halaman tidak ditemukan terlihat. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-007 | Input resep | Bahan valid | Input bisa dikirim | Playwright mengisi bahan dan menerima HTTP 200. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-008 | Input resep | Instruksi valid | Input bisa dikirim | Playwright mengisi instruksi dan menerima hasil. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-009 | Input resep | Input kosong | Submit ditolak dengan error field | Field bahan bertanda invalid dan menerima fokus. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-010 | Input resep | Whitespace-only | Teks kosong setelah cleaning ditolak | Whitespace dan karakter zero-width memicu error. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-011 | Input resep | Input melebihi batas | Batas panjang dijelaskan | 12.001 karakter ditolak melalui UI dan validasi API. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-012 | Input resep | Unicode | Input dinormalisasi dan diproses | API menghasilkan prediksi dari teks fullwidth dan karakter zero-width. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-013 | Input resep | Nama opsional | Nama tidak mengubah kelas/probabilitas | Dua nama dengan bahan dan instruksi sama menghasilkan kelas serta probabilitas identik. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-014 | Input resep | Contoh orisinal | Aksi mengisi kedua input | Bahan dan instruksi terisi dari Gunakan contoh. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-015 | Input resep | Reset | Input dan hasil dihapus | Input kosong dan panel awal kembali terlihat. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-016 | Inferensi | TF-IDF | Prediksi asli tersedia | Hasil TF-IDF muncul di browser, satu model dan mode tiga model. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-017 | Inferensi | BiLSTM | Prediksi asli tersedia | Mode tiga model menghasilkan hasil BiLSTM di browser. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-018 | Inferensi | IndoBERT | Prediksi asli tersedia | Mode tiga model menghasilkan hasil IndoBERT di browser. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-019 | Inferensi | Mode tiga model | Tiga hasil dikembalikan | HTTP 200 dan tiga kartu cocok dengan payload. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-020 | Inferensi | Model tak dikenal | HTTP 422 | API menolak ID uji yang tidak terdaftar. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-021 | Inferensi | Label kelas | Urutan kelas dan label konsisten | UI memakai label dan rentang dari respons API. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-022 | Inferensi | Pemetaan probabilitas | Nilai API sama dengan angka UI | Playwright mencocokkan persentase tiga kelas untuk setiap model. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-023 | Inferensi | Normalisasi probabilitas | Jumlah tiga kelas mendekati satu | Jumlah tiap distribusi pada skenario browser cocok dalam toleransi. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-024 | Inferensi | Perbedaan model | Penjelasan tampil bila kelas berbeda | Resep berdurasi eksplisit memicu perbedaan pada API dan penjelasan terlihat di browser. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-025 | Inferensi | Latensi aktual | Nilai pengukuran positif | Waktu inferensi per model pada respons diukur dan positif. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-026 | Error handling | Koneksi backend putus | Pesan layanan tampil | Browser menunjukkan kegagalan koneksi ketika request sengaja diputus. | PASS | [Playwright](../evidence/historical/playwright-results.json) | Interupsi jaringan terkontrol. |
| TC-027 | Error handling | Model gagal dimuat | Kode aman dan tidak ada traceback | TestClient menguji loader yang sengaja gagal dan menerima 503 MODEL_LOADING_FAILED. | PASS | `backend/tests/test_api.py` | Jalur gagal terkontrol. |
| TC-028 | Error handling | Kegagalan parsial | Hasil asli yang berhasil dipertahankan | TestClient dengan TF-IDF asli dan IndoBERT dinonaktifkan mendapat HTTP 200 partial_success. Vitest memeriksa tampilan. | PASS | `backend/tests/test_api.py` | Model TF-IDF asli. |
| TC-029 | Error handling | Seluruh inferensi gagal | HTTP 500 aman | Adapter uji sengaja gagal saat predict. Respons INFERENCE_FAILED menyembunyikan detail internal. | PASS | `backend/tests/test_api.py` | Jalur gagal terkontrol. |
| TC-030 | Error handling | Submit ganda | Hanya satu request dikirim | Request kedua tidak dikirim saat tombol loading. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-031 | Riset | Ikhtisar dataset | Total, split, kelas dan scope cocok | 1.400 resep dan kategori/split cocok dengan manifest sumber. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-032 | Riset | Final performance | Seluruh metrik tabel cocok | 35 nilai metrik cocok langsung dengan CSV sumber. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-033 | Riset | Per kelas | Nilai kelas cocok | 75 nilai per kelas, termasuk support dan simpangan baku, cocok. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-034 | Riset | Confusion matrix | Sumbu dan sel sesuai sumber | 54 nilai sel dan proporsi cocok. UI menyediakan alternatif tabel. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-035 | Riset | Ablation | Split dan angka sumber cocok | 18 nilai held-out dan 18 nilai validasi cocok. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-036 | Riset | Temporal robustness | Data dan denominator cakupan cocok | 96 nilai held-out dan 64 nilai validasi cocok. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-037 | Riset | Prediction flips | Nilai perubahan prediksi cocok | 24 nilai perubahan dan denominator cocok. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-038 | Riset | Bootstrap | Interval dan iterasi cocok | 19 interval cocok, mencakup nol, dan memakai 2.000 iterasi. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-039 | Riset | Kesalahan ordinal | Komposisi dan MAE cocok | 20 nilai statistik ordinal cocok. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-040 | Riset | Efisiensi | Nilai dan perangkat sesuai sumber | 12 nilai waktu/throughput cocok. Konteks perangkat diperiksa. | PASS | [Audit arsip](../evidence/historical/research-audit.json) |  |
| TC-041 | Aksesibilitas | Viewport 360 px | Empat rute tanpa overflow | Empat rute diperiksa pada 360 px. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-042 | Aksesibilitas | Viewport 390 px | Empat rute tanpa overflow | Empat rute diperiksa pada 390 px dan direkam. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-043 | Aksesibilitas | Viewport 768 px | Empat rute tanpa overflow | Empat rute diperiksa pada 768 px. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-044 | Aksesibilitas | Viewport 1024 px | Empat rute tanpa overflow | Empat rute diperiksa pada 1024 px. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-045 | Aksesibilitas | Viewport 1440 px | Empat rute tanpa overflow | Empat rute diperiksa pada 1440 px dan direkam. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-046 | Aksesibilitas | Keyboard | Tab dan tautan loncat berfungsi | Edge memfokuskan tautan loncat lalu elemen main. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-047 | Aksesibilitas | Label form | Field punya nama yang dapat diakses | Playwright menemukan field melalui label, termasuk nama opsional. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-048 | Aksesibilitas | Indikator fokus | Outline terlihat | Computed style mengonfirmasi outline solid 3 px pada tautan loncat. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
| TC-049 | Aksesibilitas | Kontras warna | Pemeriksaan otomatis tanpa pelanggaran kontras | Axe tidak menemukan pelanggaran dalam aturan yang dijalankan pada rute teruji. | PASS | [Playwright](../evidence/historical/playwright-results.json) | Audit otomatis dengan cakupan terbatas. |
| TC-050 | Aksesibilitas | Overflow halaman | Tidak ada lebar dokumen di luar viewport | Lebar dokumen diperiksa pada empat rute di lima viewport. | PASS | [Playwright](../evidence/historical/playwright-results.json) |  |
