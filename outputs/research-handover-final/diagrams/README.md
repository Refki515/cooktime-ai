# Diagram publikasi CookTime AI

Setiap gambar tersedia sebagai SVG vektor dengan teks yang dapat dipilih dan sebagai sumber Mermaid yang dapat disunting. Istilah yang dipakai mengikuti antarmuka dan kode aplikasi.

| Gambar | Keterangan | Berkas |
|---|---|---|
| 1. Arsitektur sistem | Browser berkomunikasi dengan FastAPI. Prediksi memakai model CPU yang dimuat saat pertama diminta. Dashboard memakai jalur baca agregat riset. | [SVG](01-system-architecture.svg) · [Mermaid](01-system-architecture.mmd) |
| 2. Alur penggunaan | Empat halaman utama dan alur Analyzer, dari pemilihan model dan validasi isian hingga hasil atau pesan kegagalan. | [SVG](02-application-workflow.svg) · [Mermaid](02-application-workflow.mmd) |
| 3. Pipeline inferensi | Pembersihan input E3, pemuatan model terpilih setelah pemeriksaan SHA-256, tiga jalur inferensi CPU, dan pemetaan probabilitas kelas. | [SVG](03-model-inference-pipeline.svg) · [Mermaid](03-model-inference-pipeline.mmd) |
| 4. Komunikasi frontend dan backend | Pembacaan status model dan pengiriman prediksi melalui klien JSON, termasuk status sukses parsial dan galat HTTP. | [SVG](04-frontend-backend-communication.svg) · [Mermaid](04-frontend-backend-communication.mmd) |
| 5. Integrasi data riset | Jalur sumber arsip, pemeriksaan data, dan penyajian agregat beserta provenance. Data ablation held-out dan validasi berasal dari entri yang berbeda. | [SVG](05-research-data-integration.svg) · [Mermaid](05-research-data-integration.mmd) |

## Rujukan implementasi

- **Gambar 1.** Topologi mengikuti `frontend/vite.config.ts`, `frontend/src/main.tsx`, `backend/app/main.py`, dan `work/windows-release/start.py`. [Arsitektur](../docs/ARCHITECTURE.md)
- **Gambar 2.** Rute dan alur input mengikuti `frontend/src/App.tsx` serta `frontend/src/pages/Analyzer.tsx`. Analyzer memungkinkan satu atau tiga model, memfokuskan bidang pertama yang gagal divalidasi, dan menyajikan hasil parsial saat setidaknya satu model berhasil. [Ringkasan implementasi](../docs/SOFTWARE_IMPLEMENTATION_SUMMARY.md)
- **Gambar 3.** Pipeline mengikuti `backend/app/services/preprocessing.py`, `model_adapters.py`, dan `registry.py`. Ekspresi durasi tetap ada. Model neural memakai E3 seed 42. [Integrasi model](../docs/MODEL_INTEGRATION.md)
- **Gambar 4.** Kontrak mengikuti `frontend/src/api.ts` dan `backend/app/main.py`. Klien meminta metadata lagi setelah prediksi sukses atau parsial. [Kontrak API](../docs/API_CONTRACT.md)
- **Gambar 5.** Alur menggunakan `scripts/prepare_assets.py`, `backend/app/services/research.py`, dan `work/windows-release/build.py`. Proyek sumber memverifikasi dan membaca ulang entri saat permintaan. Paket Windows terdahulu memuat snapshot agregat dari build-nya. [Pemetaan data](../docs/DATA_MAPPING.md)

Kelima SVG diperiksa struktur XML, tata letak label, dan tampilannya di Edge secara luring. Sumber `.mmd` diperiksa strukturnya. Render langsung dengan mesin Mermaid belum dijalankan di lingkungan ini.
