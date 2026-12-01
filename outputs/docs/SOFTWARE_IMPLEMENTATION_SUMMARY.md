# CookTime AI — Software Implementation Summary

**Judul Penelitian:** *Multi-Class Cooking Time Classification of Indonesian Food Recipes Using BiLSTM and IndoBERT*  
**Versi Aplikasi:** 1.0 (Phase 08 Final Handover)  
**Arsitektur:** Modular Monolith, REST API, Local CPU-First Inference, Tanpa Database & Autentikasi

---

## 1. Software Objectives
CookTime AI dibangun untuk mempublikasikan hasil penelitian klasifikasi durasi memasak resep makanan Indonesia dalam bentuk aplikasi web interaktif yang transparan secara ilmiah, memungkinkan pengguna menguji prediksi tiga model secara langsung (*live inference*) sekaligus mengeksplorasi seluruh metrik evaluasi riset.

## 2. Technology Stack Aktual
- **Frontend:** React `19.3.1`, Vite `8.4.0`, TypeScript `5.9.3`, Tailwind CSS `4.3.5`, React Router DOM `7.18.7`, Recharts `3.11.2`, Lucide React `1.83.0`, **Sora Variable** (`@fontsource-variable/sora`), **GSAP** (`gsap` + `ScrollTrigger`), dan **Motion** (`motion/react`).
- **Backend:** Python `3.13.16`, FastAPI, Uvicorn (1 worker, CPU), Pydantic, PyTorch `2.14.1+cpu`, Transformers `5.22.1`, Tokenizers `0.23.3`, Safetensors `0.8.0`, scikit-learn `1.6.1`, Joblib `1.6.0`, NumPy `2.4.6`, SciPy `1.18.1`.

## 3. Architecture & Model Deployment
- **Frontend (`127.0.0.1:5173`)** berkomunikasi melalui proxy `/api` ke **FastAPI (`127.0.0.1:8000`)**.
- **Model Registry** menerapkan *lazy initialization* per proses dengan thread-safe lock sehingga setiap model hanya dimuat satu kali ke memori RAM CPU (`~907.2 MB` peak RSS setelah ketiga model aktif).
- **Model yang Dideploy:**
  1. `tfidf_lr` (Pipeline `scikit-learn` + `joblib`)
  2. `bilstm` (Checkpoint `E3_combined` seed 42, `417.411` parameter, batas `351` token)
  3. `indobert` (Checkpoint `E3_combined` seed 42, `124.443.651` parameter, batas `384` token, `HF_HUB_OFFLINE=1`)

## 4. Preprocessing
Kedua input (`ingredients` dan `instructions`) dibersihkan dengan normalisasi Unicode `NFKC`, penghapusan 4 karakter zero-width (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`), perapian spasi, dan dibentuk menjadi string E3 persis: `Bahan: {ingredient} Instruksi: {instruction}`. Field `recipe_name` bersifat opsional dan tidak masuk ke teks inferensi model.

## 5. Main Features
- **Landing Page (`/`):** Kanvas putih bersih (`#FFFFFF`) dengan identitas warna Maroon/Burgundy (`#4A101D`, `#722F37`), foto rempah Indonesia ter-blend, animasi GSAP + Motion, serta ringkasan dataset langsung dari API.
- **Recipe Analyzer (`/analyze`):** Input resep, pemilihan 1 model atau perbandingan 3 model, label kelas (`0: Fast ≤30 menit`, `1: Medium >30–60 menit`, `2: Slow >60 menit`), distribusi probabilitas, waktu inferensi CPU, notifikasi *cold start*, pemotongan token, dan ketidaksepakatan model.
- **Research Dashboard (`/research`):** 10 bagian evaluasi lengkap (A–J) termasuk Confusion Matrix, Ablation Study, Temporal Robustness, Prediction Flips, Bootstrap CI, Ordinal Error, dan Efisiensi Komputasi, dilengkapi tabel data aksesibel dan scroll horizontal responsif.
- **Methodology (`/methodology`):** Dokumentasi protokol penelitian, pembagian grup, dan keterbatasan ilmiah.

## 6. Functional Testing & Model Equivalence
- **Functional & E2E:** Seluruh halaman, validasi form, XSS escaping, CORS, dan inferensi 4 resep uji lulus dengan `0` console error dan `0` horizontal overflow (`vitest` 4/4, `eslint` 0, `vite build` 0).
- **Model Equivalence (`VAL-001`):** Pada 206 resep validasi (`validation.csv`), `bilstm` dan `indobert` mencapai **206/206 (100%)** kesamaan label terhadap referensi Colab (`validation_predictions.csv`, `E3_combined`, seed 42). `tfidf_lr` mencapai **206/206 (100%)** kesamaan label dan `0.0` selisih probabilitas maksimum terhadap pipeline Joblib ekspor pada runtime CPU yang sama.

## 7. Computational Performance (Lingkungan Lokal Windows x64)
- **Cold Start (3 model sekaligus):** `~50,99 detik` (`50.993 ms`) pada request pertama untuk memuat bobot ke CPU RAM.
- **Warm Inference (3 model sekaligus):** `~110–165 ms` (pengukuran UI `111–153 ms`, benchmark langsung `109–164 ms` API processing).
- **Single-Model Warm Inference:** `tfidf_lr` `~2.96 ms`, `bilstm` `~2.66 ms`, `indobert` `~99.35 ms`.

## 8. Scientific Limitations, Reference Gaps & Remaining Limitations
- **Scientific Limitations:** Target berasal dari metadata durasi resep (bukan pengukuran waktu memasak aktual), anotasi temporal berbantuan AI belum diverifikasi manusia secara independen, dan kalibrasi probabilitas serta generalisasi eksternal belum ditetapkan.
- **Reference Gaps:** Prediksi per-resep Colab untuk `TF-IDF + LR` serta probabilitas per-kelas Colab untuk `BiLSTM` dan `IndoBERT` tidak tersedia pada arsip hasil penelitian.
- **Remaining Limitations:** Pada environment pengujian Windows saat ini, 17 unit test di `backend/tests/test_research.py` mengalami `PermissionError` ketika membaca `artifacts/research/report_checksums.json` akibat izin NTFS pada direktori lama; layanan produksi/lokal menggunakan `artifacts/runtime/research` yang berjalan normal.
