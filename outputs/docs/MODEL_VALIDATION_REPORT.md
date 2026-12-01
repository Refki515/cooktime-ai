# Validasi model CookTime AI di Windows

Validasi menjalankan Python 3.13.16 x64 pada Windows build 10.0.26200 dan Intel Core i5-1135G7. Model neural memakai artefak E3 seed 42, FP32 di CPU, PyTorch 2.14.1+cpu, dan empat thread Torch pada runner. Tidak ada pelatihan, fitting ulang, atau penggantian bobot.

| Model | Pembanding | Dievaluasi | Sama | Berbeda | Agreement |
|---|---|---:|---:|---:|---:|
| TF-IDF + LR | Pemanggilan langsung pipeline Joblib terverifikasi pada Windows/CPU | 206 | 206 | 0 | 100% |
| BiLSTM | Label Colab E3 seed 42 per ID resep | 206 | 206 | 0 | 100% |
| IndoBERT | Label Colab E3 seed 42 per ID resep | 206 | 206 | 0 | 100% |

Agreement ialah jumlah label yang sama dibagi jumlah resep yang diperiksa. Rekaman TF-IDF dari Colab hanya menyediakan agreement agregat ekspor. Perbandingan di atas mengukur kesetaraan implementasi dengan pipeline CPU asli. Selisih maksimum probabilitas TF-IDF terhadap pipeline CPU tersebut adalah 0. Probabilitas per kelas dari Colab untuk model neural belum tersedia.

- Teks gabungan E3 cocok pada 206 dari 206 resep validasi.
- Ketiga model menghasilkan 618 distribusi yang valid, dengan tiga kelas dalam urutan Fast, Medium, Slow. BiLSTM memotong 8 input dan IndoBERT memotong 9 input sesuai batas token masing-masing pada validasi ini.
- Referensi label neural berasal dari `robustness_validation/validation_predictions.csv`. Pengujian memakai `validation.csv`. Pengujian held-out tetap mengikuti protokol penelitian.
- Label keluaran merujuk pada kategori durasi metadata. Probabilitas keluaran tidak diuji kalibrasinya.

Versi ML aktual mencakup Transformers 5.22.1, Tokenizers 0.23.3, Safetensors 0.8.0, scikit-learn 1.6.1, NumPy 2.4.6, SciPy 1.18.1, Joblib 1.6.0, dan threadpoolctl 3.8.0. Bukti agregat, tanpa teks resep, tersedia di [model-validation.json](../evidence/model-validation.json).
