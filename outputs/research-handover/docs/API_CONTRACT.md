# Kontrak API CookTime AI

API v1 menggunakan HTTP dan JSON UTF-8 dengan nama bidang `snake_case`. Path dasar adalah `/api/v1`. Implementasi berjalan pada loopback. FastAPI menyajikan OpenAPI pada `/docs` dan `/openapi.json` di origin backend. Schema tersedia untuk request dan respons prediksi, sedangkan struktur payload riset dirinci dalam pemetaan data. [Arsitektur](ARCHITECTURE.md) · [Pemetaan data](DATA_MAPPING.md)

## Endpoint

| Metode | Path relatif ke `/api/v1` | Isi |
|---|---|---|
| GET | `/health` | Status HTTP dan perangkat backend |
| GET | `/models` | Metadata dan status pemuatan model |
| POST | `/predict` | Inferensi untuk satu sampai tiga model |
| GET | `/research/overview` | A · Dataset, kategori, grup, dan split |
| GET | `/research/performance` | B · Performa held-out E3 |
| GET | `/research/per-class` | C · Metrik per kelas held-out |
| GET | `/research/confusion-matrices` | D · Confusion matrix E3 |
| GET | `/research/ablation` | E · Ablation E1–E3 |
| GET | `/research/temporal` | F · Robustness temporal E3–E6 |
| GET | `/research/prediction-flips` | G · Perubahan prediksi held-out E4/E6 |
| GET | `/research/bootstrap` | H · 19 perbandingan paired group bootstrap |
| GET | `/research/ordinal-errors` | I · Kesalahan ordinal held-out |
| GET | `/research/efficiency` | J · Benchmark pada perangkat penelitian |
| GET | `/research/methodology` | Protokol, metode, dan keterbatasan |

## Health dan metadata model

Health mengembalikan HTTP 200 dengan `{"status":"ok","service":"CookTime AI","api_version":"v1","device":"cpu"}` saat layanan HTTP siap. Readiness model dibaca melalui `/models`. Kedua rute tersedia tanpa memulai pemuatan model atau data riset. `/models` memakai bentuk `{"models":[...]}` dengan urutan `tfidf_lr`, `bilstm`, `indobert`.

| Field metadata | Tipe dan nilai |
|---|---|
| `model_id`, `display_name`, `architecture` | ID model, string, string |
| `status`, `enabled` | `not_loaded`, `loading`, `ready`, atau `failed` dan boolean. Model `not_loaded` yang `enabled` dapat diinisialisasi oleh permintaan prediksi. |
| `deployment_seed`, `parameters`, `max_sequence_length` | Integer atau `null`. BiLSTM `42 / 417411 / 351`, IndoBERT `42 / 124443651 / 384`, TF-IDF ketiganya `null`. |
| `device` | String `cpu` |
| `error_code` | Kode kegagalan pemuatan yang aman atau `null` |

## Request prediksi

```json
{
  "recipe_name": "Nasi goreng telur",
  "ingredients": "Nasi, telur, bawang putih, garam, minyak",
  "instructions": "Tumis bawang putih, masukkan telur dan nasi, lalu aduk hingga matang.",
  "models": ["tfidf_lr", "bilstm", "indobert"]
}
```

| Field | Validasi |
|---|---|
| `recipe_name` | String opsional atau `null`. Maksimum 120 Unicode code points. Server menggunakan nama sebagai metadata respons sukses atau parsial. |
| `ingredients` | String wajib. Maksimum 12.000 code points mentah dan tetap berisi teks setelah preprocessing E3. |
| `instructions` | String wajib. Maksimum 24.000 code points mentah dan tetap berisi teks setelah preprocessing E3. |
| `models` | Array wajib berisi 1–3 ID unik. ID peka kapitalisasi. Backend mengikuti urutan ID yang diminta. |

Kirim `Content-Type: application/json`. API memerlukan objek JSON dengan tipe ketat, menolak bidang tambahan, dan membatasi body menjadi 512 KiB saat membaca stream. Batas body dan panjang string berlaku sebelum inferensi. Adapter neural menerapkan batas token E3 secara terpisah. Nama, bahan, dan instruksi tidak disimpan secara persisten oleh aplikasi.

## Respons prediksi

HTTP 200 mengembalikan `request_id` (string yang dibuat server), `recipe_name` (string atau `null`), `status` (`success` atau `partial_success`), `results` (satu hasil untuk setiap ID yang diminta), `warnings` (array `{code,message}`), dan `processing_time_ms` (angka nonnegatif).

Setiap item `results` memiliki `model_id`, `display_name`, dan discriminator `status`.

| Status | Field tambahan |
|---|---|
| `success` | `predicted_class_id`, `predicted_class`, `duration_range`, `probabilities`, `inference_time_ms`, `initialization_time_ms`, `input_truncated`, `deployment_seed` |
| `failed` | `error_code`, `message` |

Setiap item `probabilities` memuat `class_id`, `class_name`, dan `probability`. Urutan kelas ialah `0=Fast` (≤30 menit), `1=Medium` (>30 hingga 60 menit), dan `2=Slow` (>60 menit). Nilai berada pada [0,1] dengan toleransi jumlah terhadap 1 sebesar `1e-5`. `input_truncated` bernilai boolean untuk kedua model neural dan `null` untuk TF-IDF. `initialization_time_ms` bernilai `null` untuk model yang sudah berada di memori. `deployment_seed` bernilai `42` untuk kedua model neural dan `null` untuk TF-IDF.

Jika sebagian model gagal, status `partial_success` mempertahankan semua hasil yang berhasil. Jika minimal dua hasil sukses memberi kategori berbeda, `warnings` berisi `MODEL_DISAGREEMENT`. Jika semua model gagal, handler mengirim 500 ketika ada `INFERENCE_FAILED`. Untuk kegagalan pemuatan atau ketersediaan saja, handler mengirim 503 dan mengutamakan `MODEL_LOADING_FAILED` ketika kode itu muncul.

## Error envelope

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "Bahan dan instruksi memasak wajib diisi.",
    "details": [{"field": "ingredients", "reason": "blank"}]
  }
}
```

`details` selalu berupa array. Setiap item berisi `field` (string atau `null`), `reason`, serta `model_id` opsional. Seluruh kegagalan model dapat menyertakan safe code sebagai `reason`. Header `X-Request-ID` membantu menghubungkan respons ke log. Envelope mengecualikan input pengguna, traceback, dan path host.

| HTTP | Code | Kondisi |
|---:|---|---|
| 400 | `INVALID_INPUT` | JSON gagal diparse atau tipe konten tidak didukung |
| 404 | `NOT_FOUND` | Path tidak tersedia |
| 405 | `METHOD_NOT_ALLOWED` | Metode tidak tersedia untuk rute |
| 413 | `INPUT_TOO_LONG` | Body melebihi batas transport |
| 422 | `INVALID_INPUT` | Struktur, tipe, isi, atau filter riset tidak valid |
| 422 | `INVALID_MODEL` | ID tak dikenal atau duplikat |
| 422 | `INPUT_TOO_LONG` | Batas panjang field terlampaui |
| 429 | `RESOURCE_LIMIT` | Slot inferensi sibuk |
| 500 | `INFERENCE_FAILED`, `INTERNAL_ERROR` | Inferensi seluruh model gagal atau terjadi kegagalan internal |
| 503 | `MODEL_NOT_AVAILABLE`, `MODEL_LOADING_FAILED` | Seluruh model yang diminta tidak tersedia atau gagal dimuat |
| 503 | `RESEARCH_DATA_UNAVAILABLE` | Sumber riset yang diperlukan hilang atau gagal validasi |

Deadline server 504 tercatat sebagai opsi pada rancangan awal. Build lokal saat ini belum mengaktifkannya. Abort browser dapat menghentikan pembacaan respons. Registry tetap memegang slot sampai pekerjaan yang sudah berjalan selesai.

## Cakupan pengukuran waktu

- `initialization_time_ms` mengukur verifikasi aset dan pemuatan model sampai siap di dalam lock model. Backend mengirim nilai itu hanya pada hasil sukses dalam request yang pertama memuat model.
- `inference_time_ms` mengukur dua pemanggilan pipeline TF-IDF (`predict` dan `predict_proba`) termasuk transformasi internal. Untuk model neural, timer hanya mencakup forward. Tokenisasi, softmax, dan pemetaan kelas berada di luar timer neural.
- `processing_time_ms` dimulai setelah parsing dan validasi schema. Nilainya mencakup validasi isi, preprocessing E3, admission, pemuatan, inferensi, dan perakitan hasil. Waktu jaringan dan serialisasi akhir berada di luar timer. [Pengukuran performa](PERFORMANCE_REPORT.md)

## Filter dan provenance riset

Rute riset mengembalikan `{meta,data}`. `meta` memuat `source` (nama arsip dan entri), `split`, `scope`, `sample_count`, `aggregation_method`, dan `metric_units`. Nilai split mencakup `held_out_test`, `validation`, `dataset`, dan `benchmark`, sesuai endpoint. Scope mencakup `all`, `affected`, dan `unaffected`. Field yang tidak relevan atau berbeda antarbaris dapat bernilai `null`. Agregasi dapat berupa `three_seed_mean`, `single_run`, `mixed`, `descriptive`, atau `paired_group_bootstrap`.

`/ablation` dan `/temporal` mendukung `split=held_out_test|validation` dengan default held-out. `/temporal` menerima `scope=all|affected|unaffected` pada held-out dan `scope=all|affected` pada validasi. `/prediction-flips` menerima `scope=affected|unaffected`. Tanpa parameter `scope`, respons memakai cakupan yang tersedia. Parameter selain `split` dan `scope`, kombinasi filter yang tidak didukung, serta penggunaan filter pada endpoint yang tidak mendukungnya menghasilkan 422. [Pemetaan data](DATA_MAPPING.md) · [Laporan pengujian](TESTING_REPORT.md)
