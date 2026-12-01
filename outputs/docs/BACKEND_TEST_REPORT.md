# Laporan pengujian backend CookTime AI

| Pemeriksaan | Hasil |
|---|---|
| Health dan metadata | API lokal HTTP 200. Health tersedia sebelum pemuatan model. |
| Tes backend | 37 tes dan 16 subtest lulus dengan exit code 0. Ruff lulus. |
| Inferensi asli melalui HTTP | Enam resep contoh dan lima pengulangan sukses. Ketiga model memuat artefak asli. |
| Jalur error | Tes mencakup empty/whitespace, Unicode, ID duplikat/tidak dikenal, panjang, body, partial success, total load/inference failure, dan kapasitas serentak. |
| Endpoint riset | Kesebelas endpoint ditampilkan oleh dashboard dan halaman metode. Audit membandingkan angka API dengan CSV dan manifest asli. |
| Integritas aset | 13 hash bundle, 8 hash dataset, dan 53 hash hasil penelitian cocok. |
| Runtime | Windows 10.0.26200 x64 dan CPython 3.13.16 dalam venv proyek. |

Versi runtime utama ialah FastAPI 0.135.1, Uvicorn 0.41.0, Pydantic 2.12.5, PyTorch 2.14.1+cpu, Transformers 5.22.1, scikit-learn 1.6.1, NumPy 2.4.6, dan Joblib 1.6.0. Pytest 9.0.3 serta HTTPX 0.28.1 dipakai untuk pengujian. Lingkungan CPU mengikuti versi library ekspor yang bisa dipertahankan, dengan wheel PyTorch CPU untuk Windows, serta SciPy 1.18.1 dan threadpoolctl 3.8.0 hasil resolusi.

Untuk mereproduksi, pakai [README](../../README.md) dan perintah backend pada [laporan pengujian](TESTING_REPORT.md). Bukti CPU dibandingkan di [validasi model](MODEL_VALIDATION_REPORT.md). [Pengukuran startup dan latensi](PERFORMANCE_REPORT.md) mencatat cold start yang terukur. [Tinjauan keamanan](SECURITY_REVIEW.md) mencatat kontrol dan hasil audit dependensi.
