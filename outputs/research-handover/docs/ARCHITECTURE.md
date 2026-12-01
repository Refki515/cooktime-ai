# Arsitektur CookTime AI

CookTime AI 1.0 berjalan dari kode sumber sebagai aplikasi web lokal. React dan Vite menyajikan antarmuka. Satu proses FastAPI/Uvicorn menangani REST JSON, inferensi CPU, dan pembacaan data penelitian. Model dan data riset disimpan sebagai berkas lokal. [Diagram arsitektur dan alur](../diagrams/README.md)

## Komponen yang dijalankan

| Komponen | Implementasi | Tanggung jawab |
|---|---|---|
| Antarmuka | `frontend/src/App.tsx`, `main.tsx`, `pages/` | React, TypeScript, React Router, Tailwind CSS, Recharts, Lucide React, Sora Variable, GSAP, dan Motion. App menyediakan navigasi dan layout bersama. Vite memisahkan chunk halaman Riset dan Metodologi. |
| Klien API | `frontend/src/api.ts` | Mengirim `fetch` dengan base path `/api/v1`, mengurai JSON, menormalkan pesan kegagalan, dan menerima `AbortSignal`. Komponen menyimpan state resep dan hasil di memori browser. |
| API dan konfigurasi | `backend/app/main.py`, `config.py`, `schemas.py` | Membatasi dan memvalidasi request, memberi request ID serta error envelope, menyediakan OpenAPI, dan menghubungkan rute ke registry serta layanan data. |
| Inferensi | `backend/app/services/preprocessing.py`, `registry.py`, `model_adapters.py` | Membangun teks E3, memuat tiga artefak asli sesuai permintaan, menjalankan adapter CPU, dan memetakan hasil ke schema API. |
| Data riset | `backend/app/services/research.py`, `integrity.py` | Memilih entri dataset dan hasil dari daftar berkas yang ditetapkan server, memeriksa SHA-256 dan struktur data, lalu menyusun agregat dan provenance. |
| Persiapan dan verifikasi | `scripts/prepare_assets.py`, `validate_inference.py`, `audit_research.py`, `benchmark_api.py` | Memverifikasi arsip sumber, menyiapkan salinan runtime, membandingkan hasil dengan referensi, serta mencatat pengukuran lokal. |

## Alur inferensi

1. Browser mengirim nama opsional, bahan, instruksi, dan ID model ke `POST /api/v1/predict` melalui proxy Vite.
2. FastAPI membatasi body, mengurai JSON UTF-8, lalu memvalidasi struktur, ID model, dan isi. Ia menyusun teks E3 di backend sebelum memanggil registry melalui thread pool.
3. Satu slot admission tersedia per proses. Registry segera mengembalikan kondisi sibuk untuk request inferensi tambahan, yang diterjemahkan menjadi HTTP 429. Dalam satu request, urutan model mengikuti urutan ID yang diminta.
4. Registry memakai lock per model, memverifikasi artefak sebelum pemuatan pertama, dan menyimpan instance siap di memori. Model yang gagal dimuat tetap berstatus `failed` sampai proses dimulai kembali. Pembatalan di browser dapat menghentikan konsumsi respons saat komputasi yang sudah dimulai tetap berjalan. Slot backend dilepas setelah pekerjaan di registry selesai.
5. API mengembalikan label, tiga probabilitas, waktu inferensi, dan metadata model untuk setiap hasil sukses. Gagal sebagian mempertahankan hasil yang berhasil. `GET /health` dan `GET /models` dapat dipanggil sebelum pemuatan model. [Kontrak API](API_CONTRACT.md) · [Integrasi model](MODEL_INTEGRATION.md)

## Alur data penelitian

Beranda meminta ikhtisar dan daftar model melalui API. Dashboard meminta agregat per bagian A–J. Metodologi mengambil protokol, deskripsi metode, dan keterbatasan melalui endpoint khusus. Layanan sumber mempertahankan instance `ResearchData` selama proses berjalan. Pada setiap permintaan bagian, layanan itu memeriksa dan membaca ulang entri CSV/JSON yang diperlukan. Jika entri bagian tidak tersedia atau gagal validasi, API memberi HTTP 503 pada bagian terkait.

`prepare_assets.py` memeriksa keberadaan kedua notebook serta memverifikasi struktur dan SHA-256 dari tiga arsip ZIP. Skrip menyalin entri terpilih ke staging lokal, memeriksa salinan, lalu mengaktifkan direktori yang selesai. Aset asli tetap berada di folder sumber. API riset mengeluarkan data ringkasan dan locator arsip. Teks resep, identitas grup individual, dan artefak model tidak menjadi respons dashboard. [Pemetaan data](DATA_MAPPING.md)

## Topologi dan konfigurasi lokal

- Vite mendengarkan pada `127.0.0.1:5173`. Proxy `/api` menuju `http://127.0.0.1:8000` secara default, atau ke nilai `COOKTIME_BACKEND_URL`. Klien memakai `VITE_API_BASE_URL` bila dikonfigurasi.
- Perintah Uvicorn memakai loopback, satu worker, dan `--no-access-log`. Opsi keamanan serta privasi aplikasi meliputi allowlist CORS, batas payload, pesan aman, dan log tanpa isi bahan atau instruksi. Aplikasi lokal tidak memakai database atau autentikasi.
- `MODEL_DIR`, `DATASET_DIR`, dan `RESEARCH_DIR` memilih direktori artefak. Path relatif diresolusikan dari root proyek. Default adalah `artifacts/{models,dataset,research}`. Konfigurasi verifikasi menggunakan tiga direktori di bawah `artifacts/runtime/` karena salinan lama memiliki masalah izin baca pada mesin Windows pengujian.
- `MODEL_DEVICE` menerima `cpu`. `CORS_ORIGINS` menetapkan origin eksplisit. `COOKTIME_DISABLED_MODELS` dapat menonaktifkan ID yang diizinkan. Operator mengatur host dan port melalui opsi Uvicorn. [Perintah menjalankan](../README.md#menjalankan-kode-sumber-di-windows)

## Paket Windows terdahulu

`CookTime-AI-Windows-x64.zip` memakai `Jalankan-CookTime.cmd` untuk memulai Uvicorn pada port loopback `8765` jika tersedia. Proses yang sama menyajikan web statis dan API dari origin yang sama. Untuk data riset, launcher menyiapkan `ResearchSnapshot` dari `research.json` yang sudah dibangun. Daftar entri ZIP mengonfirmasi aset font Fraunces dan Manrope. Arsitektur kode sumber handover memakai server Vite terpisah, Sora Variable, serta pembacaan CSV/JSON lokal oleh `ResearchData`.
