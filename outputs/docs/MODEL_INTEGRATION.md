# CookTime AI Model Integration

## Artefak terverifikasi

Inspeksi ulang bundle menemukan 14 entri, termasuk manifest, dengan **13/13 SHA-256 cocok**. Arsip model berisi satu cache bytecode yang tidak diperlukan untuk runtime. Gunakan salinan source yang terverifikasi, dan jangan ekstrak cache tersebut sebagai bagian dari allowlist runtime.

| Model ID | Artefak di bundle | Kebijakan |
|---|---|---|
| `tfidf_lr` | `tfidf/tfidf_lr.joblib` | Pipeline TF-IDF + Logistic Regression terlatih. Ambil model tepercaya setelah verifikasi. Konfigurasi parameter neural dan deployment seed bernilai null untuk metadata ini. |
| `bilstm` | `bilstm/model.pt`, `bilstm/architecture.py`, `bilstm/config.json`, `bilstm/vocabulary.json` | E3 seed 42. 417.411 parameter, embedding 128, hidden 64 per arah, satu lapis bidirectional, dropout 0,3, mean-max pooling, serta maksimum 351 token. |
| `indobert` | `indobert/model.safetensors`, `indobert/config.json`, `indobert/tokenizer.json`, `indobert/tokenizer_config.json` | E3 seed 42. `indobenchmark/indobert-base-p1` revisi `c2cd0b51ddce6580eb35263b39b0a1e5fb0a39e2`. BERT sequence classification, 124.443.651 parameter, maksimum 384 token. |

`software_config.json`, `checksums.json`, `environment_requirements.txt`, dan `export_validation.csv` menetapkan kontrak, integritas, versi, dan bukti ekspor. Pemilihan seed 42 adalah aturan deployment yang tetap.

## Lifecycle dan pemuatan

- Pada inisialisasi registry, ketiga ID dapat dikenali dan statusnya `not_loaded`. Lazy loading dipilih sebagai default awal untuk ketiganya, terutama IndoBERT. Permintaan pertama yang memperoleh lock per model menetapkan `loading`, memverifikasi berkas model yang dipakai, memuat, memeriksa konfigurasi, lalu memublikasikan instance sebagai `ready`. Kegagalan menyimpan safe code dan status `failed`; perubahan artefak atau pemulihan dilakukan lewat restart. `not_loaded` dengan `enabled:false` menyatakan model dinonaktifkan secara operasional.
- **TF-IDF.** Gunakan Joblib loading pada bundle tepercaya dan cocokkan `classes_` dengan 0/1/2. Jalankan `predict` untuk kelas dan `predict_proba` untuk distribusi, lalu petakan kolom melalui `classes_`. Pertahankan transformasi dan lowercasing di pipeline. [Persistensi scikit-learn](https://scikit-learn.org/stable/model_persistence.html)
- **BiLSTM.** Gunakan `TunableBiLSTM` dari `architecture.py` asli. Buka `model.pt` dengan `map_location="cpu", weights_only=True` sesuai sel 71–72, buat instance dengan `checkpoint["model_config"]`, dan panggil `load_state_dict(checkpoint["model_state_dict"])` secara ketat. Cocokkan E3 dari konfigurasi dan provenance ekspor, seed dari checkpoint, serta vocabulary, jumlah output, dan padding saat pemuatan. Gunakan `eval()`. [Dokumentasi torch.load](https://docs.pytorch.org/docs/stable/generated/torch.load.html)
- **IndoBERT.** Muat `AutoTokenizer` dan `AutoModelForSequenceClassification` dari direktori yang sama dengan `local_files_only=True` dan gunakan CPU serta `eval()`. Header safetensors menunjukkan classifier `[3, 768]` dan bias `[3]`. Config mentah mempunyai `_num_labels: 5` dan mapping tiga kelas. Verifikasi metadata efektif, bobot classifier termuat, dan logits tiga kolom. Jika validasi gagal, catat kegagalan loader dengan aman dan pertahankan artefak asli. [Pemuatan offline Transformers](https://huggingface.co/docs/transformers/installation#offline-mode)

## Preprocessing dan hasil

1. Terima string UTF-8 `ingredients` dan `instructions`. Nama resep hanya metadata respons. Terapkan NFKC, hapus U+200B, U+200C, U+200D, U+FEFF, ubah rangkaian whitespace ke satu spasi, lalu trim pada masing-masing bidang, sebagaimana sel 31 notebook dataset. Tolak jika hasilnya kosong. Sel 38 menetapkan format persis `Bahan: {ingredient} Instruksi: {instruction}`. Audit sebelumnya mencocokkan format ke 1.400 baris split.
2. E3 mempertahankan ekspresi durasi. Normalisasi judul untuk grouping, langkah near-duplicate, dan masking penelitian hanya berlaku pada pipeline dataset atau skenario terkait. Biarkan casing dan tanda baca setelah pembersihan bersama, lalu jalankan transformasi khusus model.
3. **BiLSTM.** Sel 12–13 menetapkan regex `\[DURASI\]|\w+|[^\w\s]` dengan `re.IGNORECASE`, kemudian `casefold()` untuk setiap token. Pertahankan vocabulary 2.479 entri dengan `<pad>=0`, `<unk>=1`, dan `[durasi]=2`. Potong pada 351, lakukan lookup, gunakan fallback satu token unknown jika sekuens kosong, pad dinamis dan teruskan panjang token sebelum padding ke arsitektur. Jalankan dalam `torch.inference_mode()`.
4. **IndoBERT.** Gunakan tokenizer WordPiece ekspor, special tokens, `truncation=True`, `max_length=384`, dan dynamic padding. Replikasi jalur validasi ekspor sel 72 dengan `padding=True` serta `pad_to_multiple_of=8` untuk pemeriksaan awal, termasuk kasus batch tunggal. `input_truncated` diisi ketika panjang sebelum pemotongan diketahui dengan semantik tokenizer yang sama. Gunakan null bila pemotongan belum diverifikasi secara akurat.
5. **Keluaran.** Untuk model neural kelas berasal dari `argmax(logits)` sesuai notebook. Softmax pada sumbu kelas menghasilkan distribusi di luar pengukuran forward. Susun semua hasil probabilitas dalam urutan 0/1/2, nilai finite pada [0,1], dengan toleransi awal `abs(sum - 1) ≤ 1e-5` yang akan diverifikasi pada fixture dan runtime. Pertahankan presisi hingga UI. Fast ≤30, Medium >30 sampai 60, Slow >60 menit, sebagai kategori durasi yang tercatat.

## Kompatibilitas Windows dan pembuktian

Acuan Colab Python 3.13.16, `torch==2.14.1+cu130`, `transformers==5.22.1`, `tokenizers==0.23.3`, `safetensors==0.8.0`, `scikit-learn==1.6.1`, `numpy==2.4.6`, `pandas==2.2.3`, `joblib==1.6.0`. Indeks PyTorch mencantumkan `2.14.1+cpu` untuk CPython 3.13 Windows x64. Mulai dari minor Python yang sama dan varian CPU pada versi torch yang sama. Verifikasi resolusi wheel untuk seluruh set dan dependensi transitif, termasuk versi SciPy yang tidak tercatat di bundle. Pertahankan kompatibilitas serialisasi scikit-learn. Gunakan pandas untuk runtime hanya bila parsing sederhana memang memerlukannya. Python belum terdeteksi oleh launcher pada pemeriksaan Windows sebelumnya. [Indeks wheel PyTorch](https://download.pytorch.org/whl/torch/)

Colab melaporkan **206/206 label cocok** untuk tiap model pada `export_validation.csv`. Pada Windows/CPU, buat baseline independen dari 206 baris validasi:

- Cocokkan key `id` dan label E3 seed 42 pada `robustness_validation/validation_predictions.csv` untuk BiLSTM dan IndoBERT. Periksa input E3 dan arsitektur ketika terjadi selisih.
- Untuk TF-IDF, bandingkan runner aplikasi dengan pemanggilan langsung pipeline terverifikasi pada validation set. Catat sebagai persamaan pipeline di runtime yang sama. Klaim persamaan CPU dengan Colab per resep memerlukan referensi-prediksi Colab tepercaya yang masih belum tersedia.
- Bukti ekspor membandingkan label. Uji struktur dan validitas probabilitas secara independen. Bandingkan probabilitas lintas lingkungan hanya bila tersedia referensi per kelas dan toleransi yang dicatat.
- Ukur startup, waktu inisialisasi model, peak memory, dan latency warm melalui runner Windows. Pisahkan angka live dari benchmark penelitian. Checkpoint, tokenizer, arsitektur, dan bobot tidak diubah untuk memperbaiki agreement.

[API Contract](API_CONTRACT.md) mendefinisikan wire format dan timing. [Testing Plan](TESTING_PLAN.md) mendefinisikan kriteria penerimaan integrasi.

## Hasil implementasi

Ketiga adapter tersedia di `backend/app/services/model_adapters.py` dan diperiksa pada Windows/CPU. Transformer memuat classifier asli dengan tiga kelas dan memakai direktori lokal yang berisi empat artefak IndoBERT yang diperbolehkan. Loader memverifikasi hash manifest bundle asli sebelum membaca entri serta memverifikasi entri yang digunakan. Ringkasan agreement dan batas bukti tersedia di [Laporan Validasi Model](MODEL_VALIDATION_REPORT.md).
