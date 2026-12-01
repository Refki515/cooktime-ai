# CookTime AI

**CookTime AI** adalah aplikasi web berbasis penelitian untuk mengklasifikasikan kategori durasi memasak resep makanan Indonesia berdasarkan teks bahan makanan dan instruksi memasak.

Aplikasi ini merupakan implementasi dari penelitian *"Multi-Class Cooking Time Classification of Indonesian Food Recipes Using BiLSTM and IndoBERT"* yang membandingkan pendekatan klasifikasi teks klasik, *deep learning* sekuensial, dan *transformer* berbahasa Indonesia.

---

## Kategori Durasi

| Class ID | Kategori | Rentang Durasi |
|---|---|---|
| `0` | **Fast** | ≤ 30 menit |
| `1` | **Medium** | > 30 hingga 60 menit |
| `2` | **Slow** | > 60 menit |

> **Catatan Ilmiah:** Prediksi memperkirakan kategori durasi berdasarkan metadata waktu pada dataset resep, bukan mengukur waktu memasak aktual di dapur secara langsung. Probabilitas keluaran tidak dikalibrasi sebagai tingkat keyakinan absolut.

---

## Model Penelitian

Seluruh inferensi berjalan secara lokal di **CPU** menggunakan model yang telah dilatih dan dievaluasi sebelumnya (tanpa *generative AI API* dan tanpa training ulang saat aplikasi digunakan):

1. **TF-IDF + Logistic Regression** — *baseline* leksikal klasik (`scikit-learn` + `joblib`).
2. **BiLSTM** — jaringan saraf tiruan sekuensial dua arah (*checkpoint* `E3_combined`, seed `42`, `417.411` parameter, batas `351` token).
3. **IndoBERT** — model *transformer* (`indobenchmark/indobert-base-p1`, *checkpoint* `E3_combined`, seed `42`, `124.443.651` parameter, batas `384` token, dijalankan dalam mode offline).

---

## Fitur Utama

- **Beranda (`/`):** Pengenalan CookTime AI, ringkasan dataset penelitian secara langsung dari API, alur kerja, dan kategori durasi.
- **Analisis Resep (`/analyze`):** Input bahan makanan dan instruksi memasak (dengan nama resep opsional yang tidak memengaruhi prediksi), pemilihan 1 model atau perbandingan 3 model sekaligus, distribusi probabilitas kelas, waktu inferensi CPU, notifikasi pemotongan token, serta peringatan ketidaksepakatan antarmodel.
- **Hasil Penelitian (`/research`):** Dashboard evaluasi lengkap mencakup ringkasan dataset, performa model held-out test, metrik per kelas, *confusion matrix*, *ablation study* (`E1`–`E3`), *temporal robustness* (`E4`–`E6`), *prediction flip analysis*, 19 interval kepercayaan bootstrap `95%` (`2.000` iterasi), kesalahan ordinal, dan efisiensi komputasi.
- **Metodologi (`/methodology`):** Dokumentasi protokol penelitian, pembagian grup (*group-aware splitting*), *preprocessing* `NFKC`, dan keterbatasan penelitian.

---

## Ringkasan Dataset

- **Total Data:** `1.400` resep makanan Indonesia dalam `1.213` grup resep.
- **Distribusi Kelas:** `Fast` (`499`), `Medium` (`741`), `Slow` (`160`).
- **Partisi (*Group-Aware Split*):** Pelatihan (`991` resep), Validasi (`206` resep), Held-out Test (`203` resep).
- **Temuan Statistik:** Seluruh `19` interval kepercayaan bootstrap berpasangan (`95%`) mencakup nol, sehingga tidak ada klaim keunggulan statistik mutlak maupun kesetaraan antarmodel.

---

## Teknologi yang Digunakan

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, React Router, Recharts, Lucide React, Sora Variable (`@fontsource-variable/sora`), GSAP, Motion (`motion/react`).
- **Backend:** Python 3.13, FastAPI, Uvicorn, Pydantic, PyTorch (CPU), Hugging Face Transformers, Scikit-learn, Joblib, NumPy, SciPy.
- **Arsitektur:** *Modular monolith*, REST API (`/api/v1/*`), inferensi CPU lokal, tanpa database dan tanpa autentikasi.

---

## Struktur Proyek

```text
.
├── frontend/       # Aplikasi web React + TypeScript + Vite
├── backend/        # REST API FastAPI & layanan inferensi model CPU
├── scripts/        # Skrip persiapan aset, audit riset, dan validasi model
└── outputs/        # Dokumentasi teknis, laporan QA, diagram, dan bukti riset
```

---

## Menjalankan Secara Lokal

1. **Backend (FastAPI di `http://127.0.0.1:8000`):**
   ```powershell
   $env:HF_HUB_OFFLINE = '1'
   & backend/.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
   ```
   *(Pastikan aset model dan riset terverifikasi sudah tersedia di direktori `artifacts/` atau `artifacts/runtime/`.)*

2. **Frontend (Vite di `http://127.0.0.1:5173`):**
   ```powershell
   npm.cmd --prefix frontend ci
   npm.cmd --prefix frontend run dev
   ```
