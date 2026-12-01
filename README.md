# CookTime AI

Prototipe penelitian klasifikasi kategori durasi resep Indonesia. Backend menggunakan tiga model asli. Model neural memakai checkpoint `E3_combined` seed 42. Dashboard menggunakan arsip hasil penelitian yang diverifikasi.

## Menjalankan di Windows

Gunakan PowerShell dari root proyek. Persiapkan Python 3.13 x64 dan Node.js 24. Virtual environment serta dependensi npm disimpan di proyek.

```powershell
py -3.13 -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
```

Sesi pengujian menggunakan Python 3.13.16 yang diinstal dengan uv di `work/runtime/python`. Jika venv sudah tersedia, Anda bisa memakai interpreter tersebut langsung pada perintah berikut.

```powershell
$source = 'C:/path/ke/folder/Publikasi'
& backend/.venv/Scripts/python.exe scripts/prepare_assets.py --source $source
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '2'
$env:MKL_NUM_THREADS = '2'
& backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

`$source` berisi lima aset penelitian asli. Skrip memverifikasi manifest SHA-256 dan menyalin entri yang diperlukan ke `artifacts/`. Rute layanan dan OpenAPI tersedia di [health](http://127.0.0.1:8000/api/v1/health) dan [Swagger](http://127.0.0.1:8000/docs). `.env.example` mencatat konfigurasi yang dapat diekspor ke PowerShell bila perlu.

Jika tujuan ekstraksi lama memiliki izin yang tidak dapat dibaca proses API, gunakan `--target artifacts/runtime` dan set `MODEL_DIR=artifacts/runtime/models`, `DATASET_DIR=artifacts/runtime/dataset`, dan `RESEARCH_DIR=artifacts/runtime/research` melalui environment PowerShell. Direktori baru mewarisi izin workspace.

## Frontend

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Vite meneruskan `/api` ke backend lokal. Set `COOKTIME_BACKEND_URL` sebelum menjalankan Vite jika port backend berbeda. Pada sesi verifikasi, frontend tersedia di [127.0.0.1:5174](http://127.0.0.1:5174/) dan backend di [127.0.0.1:8012](http://127.0.0.1:8012/docs).

## Tes backend

```powershell
$env:PYTHONPATH = 'backend'
& backend/.venv/Scripts/python.exe -m pytest -q backend/tests
& backend/.venv/Scripts/python.exe -m ruff check backend/app backend/tests scripts
```

## Tes frontend dan integrasi

```powershell
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
$env:COOKTIME_FRONTEND_URL = 'http://127.0.0.1:5174'
npm.cmd --prefix frontend run test:e2e
```

Playwright memakai Microsoft Edge yang sudah terpasang. Set `COOKTIME_BROWSER_CHANNEL=chrome` jika menggunakan Chrome. Skenario inferensi E2E memerlukan kedua layanan berjalan dan aset asli tersedia.

Panduan teknis tersedia pada [Model Integration](outputs/docs/MODEL_INTEGRATION.md), [API Contract](outputs/docs/API_CONTRACT.md), dan [Data Mapping](outputs/docs/DATA_MAPPING.md). Prediksi mengacu pada kategori durasi metadata dan keluaran ditampilkan sebagai probabilitas kelas.
