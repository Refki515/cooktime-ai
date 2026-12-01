# CookTime AI API Contract

**Versi v1.** HTTP REST JSON, UTF-8, dengan field snake_case. Base path `/api/v1`. API lokal menggunakan loopback. FastAPI menyajikan OpenAPI dari schema backend saat diimplementasikan.

## Inventaris endpoint

| Method | Path relatif ke `/api/v1` | Konsumen |
|---|---|---|
| GET | `/health` | Smoke test lokal dan status backend |
| GET | `/models` | Analyzer, pilihan model, dan readiness |
| POST | `/predict` | Analyzer, satu hingga tiga model |
| GET | `/research/overview` | Dashboard A, dataset dan split |
| GET | `/research/performance` | Dashboard B, held-out E3 |
| GET | `/research/per-class` | Dashboard C, metrik per kelas held-out |
| GET | `/research/confusion-matrices` | Dashboard D, matriks E3 |
| GET | `/research/ablation` | Dashboard E, ablation dengan split berlabel |
| GET | `/research/temporal` | Dashboard F, E3–E6 dengan scope dan split berlabel |
| GET | `/research/prediction-flips` | Dashboard G, E4/E6 held-out |
| GET | `/research/bootstrap` | Dashboard H, 19 perbandingan held-out |
| GET | `/research/ordinal-errors` | Dashboard I, distribusi kesalahan held-out |
| GET | `/research/efficiency` | Dashboard J, benchmark perangkat riset |
| GET | `/research/methodology` | Halaman metodologi dan keterbatasan |

## Health dan metadata model

`GET /health` mengembalikan 200 dengan struktur `{"status":"ok","service":"CookTime AI","api_version":"v1","device":"cpu"}` ketika layanan HTTP siap. Pemanggilan ringan ini tidak memulai loading model atau data riset. `GET /models` juga bersifat read-only terhadap registry dan mengembalikan `{"models":[...]}` dengan urutan `tfidf_lr`, `bilstm`, `indobert`.

| Field `ModelMetadata` | Tipe dan batasan |
|---|---|
| `model_id`, `display_name`, `architecture` | ModelId enum, string, string |
| `status`, `enabled` | Enum `not_loaded / loading / ready / failed`, boolean. Lazy model `not_loaded` bisa digunakan. `enabled=false` memberi penanda model dinonaktifkan. |
| `deployment_seed`, `parameters`, `max_sequence_length` | Integer atau null. BiLSTM `42 / 417411 / 351`. IndoBERT `42 / 124443651 / 384`. TF-IDF null untuk ketiganya. |
| `device` | String `cpu` untuk target v1 |
| `error_code` | Safe error code atau null. Berisi kegagalan inisialisasi ketika status failed. |

## PredictionRequest

```json
{
  "recipe_name": "Nasi goreng telur",
  "ingredients": "Nasi, telur, bawang putih, garam, minyak",
  "instructions": "Tumis bawang putih, masukkan telur dan nasi, lalu aduk hingga matang.",
  "models": ["tfidf_lr", "bilstm", "indobert"]
}
```

| Field | Tipe | Validasi |
|---|---|---|
| `recipe_name` | String opsional atau null | Maksimum awal 120 Unicode code points. Hanya metadata tampilan dan dikembalikan pada respons sukses/parsial. Omitted menjadi null. |
| `ingredients` | String wajib | Maksimum awal 12.000 code points mentah. Wajib masih berisi teks setelah pembersihan E3. |
| `instructions` | String wajib | Maksimum awal 24.000 code points mentah. Wajib masih berisi teks setelah pembersihan E3. |
| `models` | Array ModelId wajib | 1–3 ID unik persis `tfidf_lr / bilstm / indobert`, peka kapitalisasi. Urutan request menjadi urutan hasil. |

Gunakan tipe string ketat, JSON object yang dikenal, dan tolak field tak dikenal. Gunakan `Content-Type: application/json`. Batas awal transport **512 KiB** pada body, ditegakkan saat streaming meskipun header panjang tidak tersedia. Batas transport serta batas field adalah parameter operasional awal untuk diuji, terpisah dari batas token penelitian. Tolak request yang melebihi batas field. Model tetap menerapkan truncation token penelitian. Nama dan teks resep tidak disimpan secara persisten.

## PredictionResponse dan hasil per model

HTTP 200 mengembalikan field wajib berikut.

| Field | Tipe |
|---|---|
| `request_id` | String opaque, dibuat server |
| `recipe_name` | String atau null |
| `status` | Enum `success / partial_success` |
| `results` | Array berurutan dari `SuccessfulModelResult atau FailedModelResult`, tepat satu item per model yang diminta |
| `warnings` | Array objek `{code:string,message:string}`, kosong bila tidak ada peringatan |
| `processing_time_ms` | Number finite ≥0 |

Field umum hasil ialah `model_id: ModelId`, `display_name: string`, dan discriminator `status`. Varian berikut memakai discriminator tersebut.

| Status | Field varian |
|---|---|
| `success` | `predicted_class_id: 0/1/2`, `predicted_class: Fast/Medium/Slow`, `duration_range: string`, `probabilities: ClassProbability[3]`, `inference_time_ms: number`, `initialization_time_ms: number atau null`, `input_truncated: boolean atau null`, `deployment_seed: integer atau null` |
| `failed` | `error_code: ModelErrorCode`, `message: string` |

`ClassProbability` memuat `class_id: 0/1/2`, `class_name: Fast/Medium/Slow`, serta `probability: number`. Urutan 0, 1, 2. Nilai finite pada [0,1] dan jumlahnya mendekati 1. Rentang ditampilkan konsisten sebagai `≤30 menit`, `>30 hingga 60 menit`, dan `>60 menit`. Kelas dan nilai berasal dari inferensi aktual. `input_truncated` menunjukkan pemotongan token yang diketahui. Gunakan null bila belum dapat dipastikan atau tidak berlaku. `warnings` dapat berisi `MODEL_DISAGREEMENT` ketika minimal dua model yang berhasil memberi kategori berbeda.

Jika semua berhasil gunakan `success`. Jika sebagian berhasil gunakan `partial_success`, pertahankan hasil lain, dan sajikan kegagalan terikat model. Jika seluruh model gagal, gunakan HTTP error envelope. Code total dipilih deterministik. Jika ada kegagalan internal/inferensi, utamakan 500. Jika sisanya mencakup timeout terkontrol, gunakan 504. Jika hanya masalah pemuatan/ketersediaan, gunakan 503 dan satu code penyebab yang sesuai. Pada kondisi campuran unavailable/loading failed gunakan `MODEL_LOADING_FAILED` jika ada, selain itu `MODEL_NOT_AVAILABLE`.

## Error envelope dan status

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "Bahan makanan wajib diisi.",
    "details": [
      {"field": "ingredients", "reason": "required"}
    ]
  }
}
```

`error.code` dan `message` ialah string. `details` wajib berupa array dengan item `{field:string atau null,reason:string,model_id?:ModelId}`. Gunakan detail kosong bila tidak ada informasi yang bisa dikirim. Untuk kegagalan semua model, detail boleh menunjuk model ID dan safe code sebagai reason. Request ID dapat dikorelasikan melalui header `X-Request-ID`. Sanitasi `RequestValidationError` dan error framework agar informasi field tetap tersedia tanpa echo input, exception, dan filesystem path. [FastAPI Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/)

| HTTP | Code | Kondisi |
|---:|---|---|
| 400 | `INVALID_INPUT` | JSON tidak dapat diparse atau body memakai tipe konten yang tidak didukung |
| 413 | `INPUT_TOO_LONG` | Body melebihi batas transport |
| 422 | `INVALID_INPUT` | Field hilang, tipe/isi salah, teks kosong setelah normalisasi, atau filter riset tak valid |
| 422 | `INVALID_MODEL` | ID model tak dikenal atau duplikat |
| 422 | `INPUT_TOO_LONG` | Bidang teks melebihi batas code point |
| 429 | `RESOURCE_LIMIT` | Slot inferensi sibuk |
| 503 | `MODEL_NOT_AVAILABLE`, `MODEL_LOADING_FAILED` | Seluruh model yang diminta tidak tersedia atau gagal dimuat |
| 503 | `RESEARCH_DATA_UNAVAILABLE` | Entri riset yang diperlukan hilang/gagal validasi |
| 504 | `INFERENCE_TIMEOUT` | Deadline server opsional yang dapat diterapkan dengan aman |
| 500 | `INFERENCE_FAILED`, `INTERNAL_ERROR` | Inferensi total gagal karena error atau terjadi kegagalan internal |

`ModelErrorCode` terbatas pada `MODEL_NOT_AVAILABLE`, `MODEL_LOADING_FAILED`, `INFERENCE_FAILED`, `INFERENCE_TIMEOUT`, dan `INTERNAL_ERROR`. Middleware atau routing fallback dapat menggunakan safe envelope untuk 404/405 ketika request menyasar path/metode di luar inventaris, dengan kode `NOT_FOUND` atau `METHOD_NOT_ALLOWED`.

## Latensi, admission, dan timeout

- **Inisialisasi model.** Monotonic wall time dari awal verifikasi artefak model dalam lock hingga instance siap. Nilai `initialization_time_ms` hanya pada request yang menjalankan inisialisasi sukses. Cache hit bernilai null. Waktu menunggu lock masuk processing, bukan inisialisasi.
- **Model-specific preprocessing.** Ukur terpisah secara internal untuk persiapan tensor/token sebelum forward. Untuk TF-IDF transformasi tersimpan di pemanggilan pipeline dan masuk waktu inferensi pipeline. Dokumentasikan perbedaan cakupan ini.
- **Inferensi.** Neural mengukur satu forward saja dalam mode inferensi, dari tensor siap sampai logits tersedia. Softmax dan mapping berjalan setelah timer. TF-IDF mengukur dua panggilan pipeline `predict` dan `predict_proba` bersama. Pakai `perf_counter()` atau `perf_counter_ns()`, konversi ke ms. Jika perangkat GPU kelak digunakan, dokumentasikan sinkronisasi sebelum dan sesudah segmen yang diukur.
- **Processing.** Dimulai saat handler menerima request yang telah lolos parse/schema. Mencakup admission, preprocessing, loading, inferensi, dan pembentukan payload respons. Transit jaringan, parse JSON awal, dan serialisasi akhir berada di luar timer. Gunakan device dari metadata model untuk label UI.
- **Beban.** Mulai dengan satu slot tanpa antrean pending. Respons 429 memungkinkan percobaan ulang. Hard timeout server dinonaktifkan sebagai default awal sampai diukur. Jika diaktifkan, berhenti menjadwalkan pekerjaan baru setelah deadline, beri code timeout pada hasil yang belum tersedia, dan pegang slot hingga thread yang aktif benar-benar berakhir. Abort browser dan timeout klien dapat terjadi lebih dahulu.

## Kontrak riset

Setiap endpoint riset mengembalikan `{meta, data}` dengan data dan tipe per endpoint pada [Data Mapping](DATA_MAPPING.md).

| Field `meta` | Tipe |
|---|---|
| `source` | Array string yang menyebut entri arsip, tanpa path host |
| `split` | `held_out_test / validation / dataset / benchmark / null` |
| `scope` | `all / affected / unaffected / null` dengan null untuk gabungan/tidak relevan |
| `sample_count` | Integer atau null. Gunakan null untuk kombinasi scope yang berbeda atau denominator tak dapat dipastikan. |
| `aggregation_method` | `three_seed_mean / single_run / mixed / descriptive / paired_group_bootstrap / null` |
| `metric_units` | Object `{[metric:string]: unit}` untuk nilai numerik yang dipakai |

`/ablation` dan `/temporal` menerima `split=held_out_test|validation` dengan default held-out. `/temporal` menerima `scope=all|affected|unaffected` opsional. Omit scope untuk semua scope yang sumbernya mendukung. Validation temporal mendukung `all` dan `affected`. `/prediction-flips` menerima `scope=affected|unaffected` opsional. Filter tak didukung dipetakan ke 422. Endpoint lain membaca data dan cakupan tetap dari mapping. Validasi schema, provenance, unit, dan nilai finite sebelum menyajikan data.

## Frontend type contracts

Gunakan `ModelId`, `ModelMetadata`, `RecipeInput`, `PredictionRequest`, `PredictionResponse`, `SuccessfulModelResult`, `FailedModelResult`, `ClassProbability`, `ApiError`, dan tipe riset seperti `ResearchMetric`, `ConfusionMatrix`, `BootstrapComparison`. Diskriminasi berdasarkan `status`. Skema Pydantic/OpenAPI menjadi kontrak wire. Pertahankan satu API client untuk base path, serialisasi, parser, error normalization, dan cancellation. Perubahan bentuk harus diuji pada konsumen TypeScript.

## Status implementasi lokal

Semua endpoint pada inventaris tersedia di prototipe. Deadline server 504 tetap merupakan bagian kontrak opsional yang belum diaktifkan. Uji lokal memakai satu worker dengan kapasitas satu request inferensi aktif, body maksimum 512 KiB, dan proxy same-origin. Lihat [laporan backend](BACKEND_TEST_REPORT.md) untuk hasil uji.
