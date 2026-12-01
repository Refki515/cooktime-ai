# Validasi implementasi model CookTime AI

## Protokol VAL-001

Runner `scripts/validate_inference.py` memakai `CookTime_Dataset_v1.0.zip::validation.csv` dengan 206 ID resep unik dan skenario `E3_combined`. Runner memverifikasi hash entri split dan referensi neural sebelum membaca keduanya. Loader memeriksa SHA-256 manifest bundle model asli dan entri yang dipakai sebelum deserialisasi. BiLSTM dan IndoBERT memakai checkpoint E3 seed 42 pada CPU dalam FP32. Runner menetapkan mode offline dan empat thread Torch. Pengujian menjalankan inferensi dengan artefak terlatih yang asli.

Teks gabungan dibentuk ulang dengan NFKC, penghapusan U+200B, U+200C, U+200D, dan U+FEFF, penyeragaman whitespace, serta trim di kedua bidang. Template `Bahan: {ingredient} Instruksi: {instruction}` mempertahankan ekspresi durasi dan dicocokkan persis dengan `text_combined` sesuai sel 31 dan 38 `Data Engineer Dataset.ipynb`. BiLSTM mempertahankan regex, `casefold()`, vocabulary dan penanda panjang sebelum padding dari ekspor dengan batas 351 token. IndoBERT memakai tokenizer lokal dengan batas 384 token. TF-IDF menjalankan transformasi dari pipeline Joblib ekspor.

| Model | Pembanding VAL-001 | Unit yang dibandingkan |
|---|---|---|
| TF-IDF + LR | Pemanggilan langsung `predict` dan `predict_proba` pada pipeline Joblib ekspor terverifikasi di runtime CPU yang sama | Label setiap resep dan probabilitas dalam urutan `classes_` dengan toleransi absolut `1e-5` |
| BiLSTM | `CookTime_Final_Research_Results.zip::robustness_validation/validation_predictions.csv`, `E3_combined`, seed 42 | Label Colab yang dicocokkan memakai ID resep |
| IndoBERT | `CookTime_Final_Research_Results.zip::robustness_validation/validation_predictions.csv`, `E3_combined`, seed 42 | Label Colab yang dicocokkan memakai ID resep |

## Hasil VAL-001

| Model | Label cocok | Label berbeda | Distribusi valid | Input dipotong | Selisih probabilitas maksimum |
|---|---:|---:|---:|---:|---|
| TF-IDF + LR | 206/206 | 0 | 206 | Tidak berlaku | 0,0 terhadap pipeline CPU yang sama |
| BiLSTM | 206/206 | 0 | 206 | 8 | Referensi probabilitas Colab belum tersedia |
| IndoBERT | 206/206 | 0 | 206 | 9 | Referensi probabilitas Colab belum tersedia |

Hasil di atas tercatat pada pengujian historis dan diperoleh kembali pada 29 November 2026 WIB dengan `scripts/validate_inference.py --artifacts artifacts/runtime --threads 4` dan output JSON terpisah. Runner serah terima selesai dengan exit `0`. Seluruh 206 teks gabungan cocok dan 618 distribusi memenuhi pemeriksaan tiga kelas dalam urutan `0=Fast`, `1=Medium`, `2=Slow`. Semua probabilitas finite dalam [0, 1] dan jumlah per distribusi mendekati 1 dengan toleransi `1e-5`. [Validasi historis](../evidence/historical/model-validation.json) · [Validasi serah terima](../evidence/verification/model-validation.json) · [Log runner](../evidence/verification/validation-console.txt)

Kedua bukti memakai Windows 11 x64 build 10.0.26200, Intel Core i5-1135G7, CPython 3.13.16 dan PyTorch 2.14.1+cpu. Varian CPU menggantikan `2.14.1+cu130` dari `environment_requirements.txt`. Versi yang direkam meliputi Transformers 5.22.1, Tokenizers 0.23.3, Safetensors 0.8.0, scikit-learn 1.6.1, NumPy 2.4.6, SciPy 1.18.1, Joblib 1.6.0, dan threadpoolctl 3.8.0. [Lingkungan serah terima](../evidence/verification/environment.json)

## Batas interpretasi

Entri `export_validation.csv` di bundle model melaporkan agreement agregat 206/206 untuk masing-masing model di lingkungan ekspor. Arsip belum menyediakan label Colab TF-IDF per resep, sehingga pembuktian TF-IDF lintas lingkungan masih terbuka. Probabilitas per kelas Colab untuk model neural belum tersedia. Pemeriksaan validitas distribusi dan kecocokan label tidak menetapkan kalibrasi probabilitas. Angka agreement mengukur kecocokan dengan pembanding masing-masing. Akurasi terhadap label metadata pada 203 resep held-out dilaporkan terpisah dalam [audit integritas ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md).
