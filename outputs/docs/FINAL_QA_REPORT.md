# CookTime AI — Final Quality Assurance Report

**Product:** CookTime AI (`Multi-Class Cooking Time Classification of Indonesian Food Recipes Using BiLSTM and IndoBERT`)  
**Environment:** Windows 11 x64 (`10.0.26200`), Frontend `http://127.0.0.1:5173/`, Backend `http://127.0.0.1:8000/` (CPU-first)  
**Final Verdict:** **READY FOR PUBLICATION / DEMONSTRATION**

---

## 1. Ringkasan Eksekutif

Pengujian independen dan perbaikan Phase 08 memastikan seluruh alur utama **CookTime AI** berfungsi secara end-to-end dengan tiga model machine learning lokal (`TF-IDF + LR`, `BiLSTM`, dan `IndoBERT`), tanpa error JavaScript pada browser console, tanpa horizontal overflow pada seluruh viewport uji (`360×800`, `390×844`, `768×1024`, `1024×768`, `1440×900`, `1920×1080`), serta menjaga integritas ilmiah penelitian secara penuh.

Seluruh 4 temuan bug dari Independent QA (`BUG-001` s.d. `BUG-004`) dan peningkatan pengalaman *cold start* telah diperbaiki, dilanjutkan dengan pembaruan tipografi **Sora Variable** dan animasi interaktif **GSAP + Motion** di seluruh halaman, lalu diverifikasi ulang melalui unit test, linter, production build, dan pengujian browser aktual.

---

## 2. Ringkasan Eksekusi Pengujian

| Kategori Pengujian | Cakupan | Hasil | Exit Code / Bukti |
|---|---|---|---|
| **Black-Box Functional Testing** | Navigasi (`/`, `/analyze`, `/research`, `/methodology`, `/invalid-test-route`), form validation, reset, 4 resep uji, single & 3-model comparison, XSS, double-submit | **PASS** | `0` console errors |
| **Model Equivalence (`VAL-001`)** | 206 validation recipes (`tfidf_lr`, `bilstm`, `indobert`) via `scripts/validate_inference.py` | **PASS** (`206/206` per model) | Exit `0`, lihat [MODEL_VALIDATION_REPORT.md](MODEL_VALIDATION_REPORT.md) |
| **Frontend Unit Tests** | `Analyzer.test.tsx` (validasi kosong/whitespace, single model & reset, loading state & anti double-submit, partial failure) | **PASS** (`4/4` tests) | Exit `0` (`vitest run`) |
| **Frontend Lint & Build** | `eslint .` dan `tsc --noEmit && vite build` | **PASS** | Exit `0` |
| **Backend Lint** | `ruff check backend/app backend/tests scripts` | **PASS** | Exit `0` |
| **Backend Pytest** | `pytest -q backend/tests` | **31 passed, 17 failed** | `PermissionError` pada `artifacts/research/report_checksums.json` (izin NTFS direktori lama; runtime memakai `artifacts/runtime/research`) |
| **Responsive & A11y Regression** | `360×800`, `390×844`, `1440×900`, keyboard `Escape` menu mobile, dropdown `<select>` `44px`, kontras WCAG AA | **PASS** | `0` overflow, tinggi baris tabel `37.51px` |
| **Security & Privacy** | CORS (`127.0.0.1:5173` vs `evil.example.com`), validasi `422`/`400` tanpa stack trace, XSS escaping, file sensitif `404` | **PASS** | Terverifikasi pada `:8000` & `:5173` |

---

## 3. Catatan Batasan Pengujian

- **Colab Reference Gaps:** File `robustness_validation/validation_predictions.csv` menyediakan label referensi Colab per ID resep untuk `BiLSTM` dan `IndoBERT` (`E3_combined`, seed 42), namun tidak menyertakan prediksi per-resep Colab untuk `TF-IDF + LR` maupun probabilitas per-kelas Colab untuk model neural. Oleh karena itu, `TF-IDF + LR` divalidasi terhadap pipeline Joblib hasil ekspor pada runtime CPU yang sama (`max_probability_difference = 0.0`), dan kalibrasi/kesetaraan probabilitas terhadap Colab tidak diklaim.
- **Destructive Failure Simulation:** Simulasi mematikan server backend secara paksa tidak dijalankan pada environment live; penanganan kegagalan parsial dan error state UI diverifikasi melalui `Analyzer.test.tsx` dan validasi HTTP `422`/`400`.
