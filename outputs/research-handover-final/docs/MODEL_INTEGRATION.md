# Integrasi model CookTime AI

Backend memakai pipeline TF-IDF + Logistic Regression yang sudah diekspor dan checkpoint BiLSTM serta IndoBERT dari skenario `E3_combined` seed 42. Ketiganya dijalankan di CPU. Bundle model asli memiliki manifest dengan 13 entri ber-SHA-256 yang diperiksa saat persiapan aset. Loader mencocokkan SHA-256 manifest dengan manifest bundle asli dan memverifikasi entri model serta `software_config.json` sebelum deserialisasi. Cache bytecode arsip berada di luar allowlist runtime. [Bukti pemeriksaan aset](../evidence/verification/asset-checksums.txt)

| ID | Entri yang digunakan | Konfigurasi |
|---|---|---|
| `tfidf_lr` | `tfidf/tfidf_lr.joblib` | Pipeline TF-IDF dan Logistic Regression terlatih. Metadata seed deployment, jumlah parameter neural, dan batas sequence bernilai `null`. |
| `bilstm` | `bilstm/model.pt`, `bilstm/architecture.py`, `bilstm/config.json`, `bilstm/vocabulary.json` | E3 seed 42, 417.411 parameter, embedding 128, hidden 64 per arah, satu lapis bidirectional, dropout 0,3, mean-max pooling, batas 351 token. |
| `indobert` | `indobert/model.safetensors`, `indobert/config.json`, `indobert/tokenizer.json`, `indobert/tokenizer_config.json` | E3 seed 42, 124.443.651 parameter, batas 384 token. Backbone `indobenchmark/indobert-base-p1`, revisi ekspor `c2cd0b51ddce6580eb35263b39b0a1e5fb0a39e2`. |

## Lifecycle dan pemeriksaan model

- Registry awalnya menandai model `not_loaded`. Permintaan pertama yang memilihnya memulai status `loading` di dalam lock, kemudian menyimpan instance `ready` atau kode kegagalan dengan status `failed`. Setelah gagal, registry membutuhkan restart untuk mencoba pemuatan lagi. Model yang dinonaktifkan memiliki `enabled=false` di metadata. [Kontrak API](API_CONTRACT.md)
- **TF-IDF + LR.** Joblib memuat pipeline asli dari aset yang telah lolos verifikasi. Adapter memeriksa bahwa `classes_` berisi tepat ID `0`, `1`, dan `2`. Ia memakai `predict` untuk label, `predict_proba` untuk distribusi, dan mengurutkan kembali kolom berdasarkan `classes_`. Transformasi dan lowercasing tetap di dalam pipeline.
- **BiLSTM.** Loader memakai `torch.load(..., map_location="cpu", weights_only=True)`, membandingkan konfigurasi dan seed checkpoint, mengompilasi `architecture.py` yang telah diverifikasi, memuat `state_dict` secara ketat, lalu memeriksa jumlah parameter. Adapter memakai `TunableBiLSTM` asli dalam `eval()` dan `torch.inference_mode()`.
- **IndoBERT.** Loader memakai tokenizer dan classifier lokal melalui `local_files_only=True` dan `use_safetensors=True`. `_num_labels: 5` pada JSON mentah hadir bersamaan dengan mapping tiga kelas. Runtime memeriksa `num_labels` efektif, arah `id2label` dan `label2id`, bobot classifier `3 × 768`, bias `3`, jumlah parameter, dan tiga logits melalui uji singkat. Adapter berjalan di CPU dengan `eval()` serta `torch.inference_mode()`.

## Preprocessing dan keluaran

1. Backend membersihkan `ingredients` dan `instructions` masing-masing dengan NFKC, penghapusan `U+200B`, `U+200C`, `U+200D`, dan `U+FEFF`, penggabungan whitespace ke satu spasi, lalu trim. Hasil kosong ditolak. Sel 31 dan 38 notebook dataset menetapkan pembersihan dan format persis `Bahan: {ingredient} Instruksi: {instruction}`. Nama resep dipakai sebagai metadata respons.
2. E3 mempertahankan ekspresi durasi dalam teks. Pengelompokan judul, deteksi near-duplicate, dan variasi masking merupakan bagian protokol dataset atau skenario eksperimen terkait. Inferensi menerima teks hasil pembersihan E3 dan menerapkan transformasi khusus model.
3. BiLSTM memakai regex `\[DURASI\]|\w+|[^\w\s]` dengan `re.IGNORECASE` dan `re.UNICODE`, kemudian `casefold()`. Lookup menggunakan vocabulary asli 2.479 entri dengan `<pad>=0`, `<unk>=1`, dan `[durasi]=2`. Token dipotong pada 351 dan sekuens kosong memakai satu indeks unknown. Inferensi satu resep memberi tensor satu baris dengan panjang sekuens efektif sebelum padding tambahan.
4. IndoBERT memakai tokenizer WordPiece lokal dan special tokens, dengan `truncation=True`, `max_length=384`, `padding=True`, dan `pad_to_multiple_of=8`. Adapter melakukan tokenisasi tanpa truncation secara terpisah untuk menentukan flag `input_truncated`.
5. Model neural mengambil kelas dari argmax logits dan probabilitas dari softmax. Adapter dan registry memeriksa tiga probabilitas finite pada [0,1] dengan toleransi jumlah terhadap 1 sebesar `1e-5`. Urutan keluaran ialah `0=Fast` (≤30 menit), `1=Medium` (>30 hingga 60 menit), dan `2=Slow` (>60 menit), sesuai kategori metadata. Timer inferensi tidak mencakup softmax neural. [Definisi timer pada kontrak API](API_CONTRACT.md#cakupan-pengukuran-waktu)

## Reproduksi Windows/CPU

Acuan ekspor menggunakan Python 3.13.16 dan `torch==2.14.1+cu130` di Colab. Penyiapan lokal memakai varian `torch==2.14.1+cpu` dengan Python 3.13.16. Dependensi ML yang tercatat meliputi Transformers 5.22.1, Tokenizers 0.23.3, Safetensors 0.8.0, scikit-learn 1.6.1, Joblib 1.6.0, NumPy 2.4.6, dan SciPy 1.18.1. SciPy tercatat sebagai dependensi transitif. [Runtime validasi](../evidence/verification/model-validation.json)

```powershell
& backend/.venv/Scripts/python.exe scripts/validate_inference.py --artifacts artifacts/runtime --threads 4 --output work/model-validation.json
```

Runner menetapkan mode offline untuk pemuatan IndoBERT dan memeriksa 206 baris `validation.csv`. Ia membandingkan teks E3 yang dibentuk ulang dan mencatat hasil agregat, output probabilitas, serta pemotongan token. Pembanding label per ID BiLSTM dan IndoBERT ialah `robustness_validation/validation_predictions.csv` dari hasil final, dengan E3 seed 42. Pembanding TF-IDF ialah panggilan langsung pipeline Joblib ekspor pada runtime CPU yang sama. Arsip ekspor memuat agreement agregat TF-IDF, sedangkan referensi per resep Colab TF-IDF serta probabilitas per kelas Colab untuk model neural belum tersedia. [Laporan validasi model](MODEL_VALIDATION_REPORT.md)

Agreement label pada data validasi menguji reproduksi keluaran dalam cakupan pembanding tersebut. Kalibrasi probabilitas, generalisasi eksternal, dan performa pada held-out memiliki pertanyaan evaluasi masing-masing. Ringkasan tiga seed pada dashboard tetap merujuk pada eksperimen terkunci. [Audit ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md)
