# CookTime AI System Architecture

**Arsitektur prototipe lokal versi 1.0.** Basis produk ialah [PRD versi 1.1](PRD.md), [UI/UX direction](UI_UX_DIRECTION.md), dan hasil audit aset. Alur prediksi serta layanan riset pada diagram di bawah telah dijalankan dan diuji di Windows/CPU. Lihat [status pengembangan](DEVELOPMENT_STATUS.md) untuk runtime dan [laporan pengujian](TESTING_REPORT.md) untuk cakupan bukti.

## Lapisan dan komponen

```mermaid
flowchart LR
    U["Browser pengguna"] --> F["React + Vite"]
    F -->|"JSON /api/v1"| A["FastAPI · Uvicorn"]
    A --> I["Orkestrasi prediksi"]
    I --> P["Preprocessing E3"]
    I --> M["Registry dan inferensi CPU"]
    A --> D["Research Data Service"]
    M --> W["Artefak model lokal read-only"]
    D --> R["CSV dan JSON riset terverifikasi"]
    Z["Arsip penelitian asli"] --> V["Persiapan dan verifikasi aset"]
    V --> W
    V --> R
```

| Lapisan | Tanggung jawab |
|---|---|
| Presentasi | React, TypeScript, React Router, Tailwind CSS, Recharts, Lucide React. Halaman, form, komparasi hasil, grafik, dan state interaksi. |
| API | FastAPI dan Pydantic untuk kontrak JSON, validasi, status HTTP, dan sanitasi error. OpenAPI dari schema backend. |
| Aplikasi | Preprocessing E3, registry, pemuatan/inferensi, orkestrasi, waktu proses, serta parsing dan validasi data riset. |
| Aset | Pipeline Joblib, checkpoint PyTorch, safetensors/tokenizer, konfigurasi, manifest, dan agregat CSV/JSON. Mount atau direktori privat read-only saat runtime. |

### Alur data

1. **Prediksi.** Analyzer mengirim dua bidang teks dan model ID. FastAPI memvalidasi request, membentuk satu teks E3, dan memproses model terpilih secara berurutan. Registry menyediakan model yang sudah siap atau menginisialisasi model sekali. API mengembalikan hasil per model dan error yang aman. State input dan hasil berada di memori UI.
2. **Riset.** React meminta bagian dashboard saat diperlukan. Research Data Service memilih sumber melalui allowlist, memvalidasi schema dan metadata, lalu memakai snapshot agregat yang sama selama proses berjalan. Bagian yang sumbernya gagal memberi 503 secara independen. Jalur riset dan health tidak memuat model.
3. **Persiapan aset.** Sebelum runtime, operator menyiapkan salinan lokal terverifikasi di direktori tujuan. [Data mapping](DATA_MAPPING.md) menentukan agregat publik dan referensi validasi privat. Kelima sumber OneDrive tetap di lokasi semula.

## Struktur yang akan dibuat sesuai kebutuhan

```text
CookTime-AI/
  AGENTS.md
  README.md                  # saat aplikasi dapat dijalankan
  .gitignore
  frontend/
    src/
      pages/                 # Home, Analyzer, Research, Methodology, Not Found
      components/            # layout, UI, analyzer, dan research jika dibutuhkan
      lib/api.ts
      types/
      styles/
      App.tsx
      main.tsx
    tests/
    package.json
  backend/
    app/
      main.py
      config.py
      api/                   # health, models/predict, research
      schemas/
      services/              # preprocessing, registry, inferensi, data riset
      models/                # wrapper model jika dibutuhkan, sumber arsitektur tetap asli
    tests/
    requirements.txt
  artifacts/                 # privat, diabaikan Git
    models/
    research/
  scripts/                   # prepare_assets, verify_assets, validate_inference
  docs/                      # paket perencanaan
```

Gunakan satu antarmuka pemuatan/inferensi dengan tiga adapter model yang memang berbeda. Biarkan detail tokenisasi dan format checkpoint di adapter terkait. Registry memegang lifecycle, sedangkan routing memakai layanan prediksi dan layanan riset tanpa membuka detail model. Simpan logika parsing data di satu tempat. Versi awal berjalan sebagai modular monolith dengan satu backend. Penyimpanan berbasis file mencukupi kebutuhan MVP.

## Runtime, konfigurasi, dan keamanan

- **Satu Uvicorn worker, CPU, dan inferensi berurutan.** Gunakan startup/lifespan untuk konfigurasi dan lifecycle aplikasi. Health tersedia sebelum model dimuat. Inisialisasi lazy per model serta lock per model melindungi publikasi instance. Batas awal satu request inferensi aktif per proses, dengan penolakan 429 ketika penuh. Kerja CPU dan pembacaan berat berjalan di thread kerja terkontrol. [FastAPI Lifespan](https://fastapi.tiangolo.com/advanced/events/) · [FastAPI Concurrency](https://fastapi.tiangolo.com/async/)
- **Konfigurasi.** Gunakan satu objek settings tervalidasi dengan `APP_NAME`, `APP_ENV`, `API_HOST`, `API_PORT`, `MODEL_DEVICE`, `MODEL_DIR`, `RESEARCH_DIR`, `CORS_ORIGINS`, `LOG_LEVEL`, serta batas input, admission, dan timeout opsional dari [API contract](API_CONTRACT.md). Resolusi path relatif memakai root proyek yang ditentukan dari instalasi, bukan working directory. `.env.example` dibuat saat implementasi, berisi konfigurasi lokal tanpa secret.
- **Orientasi jaringan.** Backend bind ke `127.0.0.1:8000`. Vite di `http://localhost:5173` memakai proxy `/api` ke backend. Jika URL lintas origin dipakai, beri allowlist origin yang eksplisit. OpenAPI tersedia di `http://127.0.0.1:8000/docs`. Kontrak v1 memakai loopback dan tanpa autentikasi.
- **Persiapan arsip.** Script memeriksa keberadaan, struktur ZIP, path, dan checksum manifest. Validasi semua nama entri sebelum ekstraksi. Tolak nama absolut, drive/UNC, komponen parent, symlink, nama perangkat Windows, alternate data streams, titik/spasi di akhir segmen, dan benturan basename/path setelah normalisasi atau case-fold pada Windows. Hanya ekstrak daftar berkas yang diperlukan ke staging privat dan pastikan tujuan teresolusi berada di bawah root. Verifikasi konten yang diekstrak, validasi konfigurasi dan schema, lalu aktifkan direktori yang selesai. Batas ukuran hasil ekstraksi ditentukan sebelum implementasi dari ukuran bundle sah dan ruang disk yang diukur. Ulang proses dengan manifest sama menjadi no-op. Laporkan aset hilang atau tidak valid dan pertahankan versi terverifikasi yang telah tersedia jika persiapan gagal. [Dokumentasi keamanan ZIP Python](https://docs.python.org/3.13/library/zipfile.html)
- **Kepercayaan dan privasi.** SHA-256 membuktikan kesesuaian berkas terhadap manifest yang dipakai. Loader menerima sumber penelitian tepercaya, bukan unggahan request. Folder artifacts tidak diekspos oleh server statis. Batasi payload/tipe, kembalikan error terkontrol, dan log metadata operasional seperti request ID, model ID, kode error, serta waktu. Log umum mengecualikan bahan, instruksi, dan nama resep. Respons API mengecualikan bahan, instruksi, path host, dan traceback. Nama resep hanya dikembalikan sebagai metadata respons prediksi yang berhasil atau parsial.
- **Cancellation.** Abort browser membatalkan konsumsi respons di UI. Thread yang sedang menjalankan model dapat terus bekerja. Slot backend dilepas setelah komputasi benar-benar selesai, termasuk saat koneksi klien berhenti. Deadline server apa pun harus mempertahankan aturan ini.

## Frontend

| Route | Area utama | State |
|---|---|---|
| `/` | Landing dan navigasi menuju analyzer, riset, metodologi | Konten halaman |
| `/analyze` | Input, single/all models, hasil, probabilitas, latensi | Form, selected models, loading, success, disagreement, partial failure, total failure |
| `/research` | Bagian A–J dan tabel alternatif | Data per bagian, split/cakupan yang didukung, error per bagian |
| `/methodology` | Metode, keterbatasan, referensi | Konten terstruktur dan daftar isi |
| Fallback | Not Found | Tautan kembali |

Gunakan shared Header/Footer, React hooks dan state lokal. API client menangani base URL, JSON, validasi dasar kontrak, normalisasi error, dan AbortController saat relevan. Data wire tetap snake_case dengan tipe TypeScript dan discriminated unions. Mulai dengan satu kontrak tipe yang diperiksa terhadap OpenAPI. Pertimbangkan generasi tipe hanya jika setup sederhana dan mencegah drift yang nyata. Konsumsi [token desain](DESIGN_TOKENS.json) sebagai acuan tunggal untuk CSS variables atau tema Tailwind. Burgundy Maroon, Warm Cream, aksen Muted Gold, Fraunces, Manrope, dan tabular numerals tetap berlaku.

## Environment dan workflow lokal

- Acuan ML berasal dari bundle dan dibahas di [Model Integration](MODEL_INTEGRATION.md). Target awal CPython 3.13 x64 dengan virtual environment, PyTorch 2.14.1 CPU, dan pin paket yang dibuktikan berjalan. Konfigurasi CUDA Colab ditangani terpisah. Node.js 24.21.0 x64 tersedia. Pilih dan kunci versi Vite, React, Tailwind, dan perangkat tes saat fase implementasi. [Vite Getting Started](https://vite.dev/guide/)
- Urutan PowerShell setelah implementasi ialah verifikasi interpreter, buat atau aktifkan venv, jalankan persiapan/verifikasi aset, mulai backend, cek health, baru nyalakan frontend. Contoh perintah target dari root ialah `py -3.13 -m venv backend/.venv`, `backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --workers 1`, dan `npm.cmd --prefix frontend run dev`. File yang disebut dalam contoh akan tersedia pada fase terkait.
- Git mengikuti `.gitignore` yang sudah dibuat dan diuji pada fase fondasi. Commit hanya source, konfigurasi contoh, lockfile, test fixture yang aman, dan dokumentasi. Arsip, checkpoint, data mentah, cache, dan secret tetap privat.

## Keputusan, trade-off, dan blockers

| Topik | Pilihan dan dampak | Status |
|---|---|---|
| Loading lazy, termasuk IndoBERT | Startup lebih singkat, dengan biaya inisialisasi pada request pertama. Registry menyimpan kegagalan untuk umur proses. | Rancangan, ukur cold/warm CPU dan peak RAM. Bobot FP32 sekitar 474,71 MiB sudah diketahui. |
| Satu slot inferensi, tanpa antrean aplikasi | Menahan beban CPU/RAM. Request saat sibuk dapat ditolak secara eksplisit dan dicoba ulang. | Default awal untuk diuji, sesuai kebutuhan Windows CPU. |
| Endpoint riset per bagian | Sumber, schema, dan error dapat dilacak per panel. Lebih banyak request pada halaman dengan banyak bagian. Ambil data secara bertahap. | Kontrak siap, biaya parsing dan jaringan akan diukur. |
| Dependensi dan label IndoBERT | Gunakan build CPU dan verifikasi classifier tiga keluaran pada loader aktual. | Wheel teridentifikasi. Paket gabungan, label runtime, dan prediksi belum diuji. |
| Bukti persamaan TF-IDF | Pembanding pipeline langsung menguji wiring aplikasi. Snapshot Colab per resep diperlukan untuk klaim persamaan lintas lingkungan. | Referensi per resep TF-IDF belum ditemukan. |
| Runtime Windows | Python harus dapat diakses sebelum pemasangan dan tes backend. | `py -0p` pada pemeriksaan sebelumnya belum menemukan interpreter. |

Rujukan operasional tersedia di [API Contract](API_CONTRACT.md), [Model Integration](MODEL_INTEGRATION.md), [Data Mapping](DATA_MAPPING.md), dan [Testing Plan](TESTING_PLAN.md). Untuk durasi inisialisasi cold dan warm setelah implementasi, lihat [laporan performa](PERFORMANCE_REPORT.md).
