# CookTime AI

CookTime AI adalah prototipe penelitian untuk *Multi-Class Cooking Time Classification of Indonesian Food Recipes Using BiLSTM and IndoBERT*. Pengguna dapat menjalankan satu dari tiga model CPU atau membandingkan ketiganya melalui teks bahan dan instruksi resep. Model mengeluarkan probabilitas untuk Fast (≤30 menit), Medium (>30 hingga 60 menit), dan Slow (>60 menit). Targetnya ialah kategori durasi pada metadata resep. Waktu memasak aktual dapat berbeda, dan kalibrasi probabilitas belum dievaluasi.

Paket handover ini mendokumentasikan aplikasi dari kode sumber lokal, dengan **Sora Variable**, **GSAP** termasuk `ScrollTrigger`, dan **Motion** melalui `motion/react`. Dashboard menyajikan agregat dari arsip penelitian, dengan hasil held-out dan validasi berlabel. BiLSTM dan IndoBERT yang tersedia di Analyzer memakai checkpoint E3 seed 42. Ringkasan penelitian untuk model neural memakai tiga seed.

Edisi final mencatat perbaikan judul Beranda, favicon, dan keterbacaan Analyzer saat transisi. Bukti `evidence/final-verification/` berasal dari eksekusi setelah perbaikan. Bukti serah terima sebelumnya tersedia di `evidence/verification/`, dan catatan lebih awal ada di `evidence/historical/`. Tangkapan layar dan diagram publikasi dipertahankan dari paket serah terima. [Hasil QA final](docs/FINAL_QA_REPORT.md) · [Daftar isi ZIP](DAFTAR_ISI.md)

## Dokumen dan bukti

| Kebutuhan penulisan | Dokumen |
|---|---|
| Uraian perangkat lunak dan fitur | [Ringkasan implementasi](docs/SOFTWARE_IMPLEMENTATION_SUMMARY.md) |
| Topologi lokal, komponen, dan jalur data | [Arsitektur](docs/ARCHITECTURE.md) · [Diagram](diagrams/README.md) |
| Endpoint, skema prediksi, dan penanganan kegagalan | [Kontrak API](docs/API_CONTRACT.md) |
| Transformasi E3, artefak, dan reproduksi validasi | [Integrasi model](docs/MODEL_INTEGRATION.md) · [Laporan validasi model](docs/MODEL_VALIDATION_REPORT.md) |
| Sumber angka dan batas inferensi penelitian | [Pemetaan data](docs/DATA_MAPPING.md) · [Audit integritas ilmiah](docs/SCIENTIFIC_INTEGRITY_AUDIT.md) |
| Pengujian, aksesibilitas, dan latensi | [Laporan pengujian](docs/TESTING_REPORT.md) · [Aksesibilitas](docs/ACCESSIBILITY_REVIEW.md) · [Performa](docs/PERFORMANCE_REPORT.md) |
| Status QA, riwayat perbaikan, dan keamanan lokal | [QA akhir](docs/FINAL_QA_REPORT.md) · [Catatan perbaikan](docs/BUG_FIX_REPORT.md) · [Tinjauan keamanan](docs/SECURITY_REVIEW.md) |
| Tampilan versi sumber lokal | [Sistem desain](docs/DESIGN_SYSTEM.md) · [Indeks tangkapan layar](screenshots/SCREENSHOTS.md) |

[Daftar seluruh berkas handover](DAFTAR_ISI.md)

## Menjalankan kode sumber di Windows

Jalankan dari root proyek sumber menggunakan PowerShell, Python 3.13 x64, dan Node.js 24. Gunakan folder Publikasi yang memuat kelima aset asli apabila ekstraksi lokal belum tersedia. `prepare_assets.py` memeriksa struktur dan hash arsip sebelum menyiapkan salinan yang diperlukan. Jalankan layanan dari terminal terpisah.

```powershell
py -3.13 -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
$source = 'C:/path/ke/folder/Publikasi'
& backend/.venv/Scripts/python.exe scripts/prepare_assets.py --source $source --target artifacts/runtime
$env:MODEL_DIR = 'artifacts/runtime/models'
$env:DATASET_DIR = 'artifacts/runtime/dataset'
$env:RESEARCH_DIR = 'artifacts/runtime/research'
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '2'
$env:MKL_NUM_THREADS = '2'
& backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Frontend tersedia di [127.0.0.1:5173](http://127.0.0.1:5173/). Vite meneruskan `/api` ke backend. Gunakan `COOKTIME_BACKEND_URL` pada terminal Vite jika alamat backend berbeda. Backend menyediakan [health](http://127.0.0.1:8000/api/v1/health) dan [OpenAPI interaktif](http://127.0.0.1:8000/docs). Analisis pertama dapat membutuhkan waktu tambahan karena backend memuat model sesuai permintaan.

## Pemeriksaan dari root proyek sumber

```powershell
$env:PYTHONPATH = 'backend'
$env:COOKTIME_TEST_DATASET_DIR = 'artifacts/runtime/dataset'
$env:COOKTIME_TEST_RESEARCH_DIR = 'artifacts/runtime/research'
& backend/.venv/Scripts/python.exe -m pytest -q backend/tests
& backend/.venv/Scripts/python.exe -m ruff check backend/app backend/tests scripts
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:e2e
```

Playwright memerlukan kedua layanan, model asli, dan browser yang dipilih. Konfigurasi proyek memakai Microsoft Edge secara bawaan, sedangkan `COOKTIME_BROWSER_CHANNEL=chrome` memilih Chrome untuk eksekusi final yang tercatat. `COOKTIME_FRONTEND_URL` menentukan URL yang dituju Playwright jika port berbeda. [Eksekusi final](evidence/final-verification/test-execution.json) · [Eksekusi serah terima sebelumnya](evidence/verification/test-execution.json)

## Paket Windows yang sudah tersedia

`CookTime-AI-Windows-x64.zip` adalah paket demo privat yang dibuat dari build terdahulu dan memuat Fraunces serta Manrope. Paket itu berisi launcher `Jalankan-CookTime.cmd`, aset web statis, runtime Python, model, dan snapshot agregat. Kode sumber lokal yang dijelaskan di handover ini menggunakan Sora Variable dan dijalankan melalui Vite. Lisensi dan izin penyebaran dataset, teks resep, dan checkpoint memerlukan konfirmasi sebelum distribusi publik. [Perbandingan runtime](docs/ARCHITECTURE.md#paket-windows-terdahulu)
