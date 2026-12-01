# Audit integritas ilmiah CookTime AI

## Populasi, skenario, dan sumber

Dataset versi 1.0 berisi 1.400 resep Indonesia dalam 1.213 grup. Kelas metadata terdiri dari Fast 499 resep, Medium 741, dan Slow 160. Grup resep dipisahkan menjadi 991 resep pelatihan (849 grup), 206 resep validasi (182 grup), serta 203 resep held-out (182 grup). Angka ini berasal dari `CookTime_Dataset_v1.0.zip::research_config.json` dan `split_manifest.csv`. Protokol terkunci menetapkan Macro F1 sebagai metrik utama dan menyediakan `final_testing/locked_protocol.json` di `CookTime_Final_Research_Results.zip`.

| Hasil yang ditampilkan | Entri sumber di ZIP hasil final | Split dan agregasi |
|---|---|---|
| Performa E3 baseline | `final_testing/baseline_test_results.csv` | Held-out, satu run |
| Performa E3 dan ablation model neural | `final_testing/final_test_summary.csv` | Held-out, rerata seed 42, 7, 123. Ablation membandingkan E1, E2, dan E3. |
| Metrik model neural per seed | `final_testing/final_metrics_per_seed.csv` | Held-out, satu baris per model, skenario, dan seed |
| Ablation validasi | `advanced_experiments/ablation_comparison.csv` | Validasi, terpisah dari ablation held-out |
| Metrik per kelas dan confusion matrix | `final_testing/statistical_analysis/per_class_summary.csv` dan `confusion_matrix_analysis.csv` | Held-out E3. Neural memakai ringkasan tiga seed dan baseline memakai satu run. Proporsi matriks memakai penyebut kelas aktual. |
| Ketahanan temporal dan perubahan prediksi | `final_testing/statistical_analysis/temporal_subset_summary.csv`, `temporal_differences.csv`, `prediction_flip_summary.csv`, serta `robustness_validation/robustness_summary.csv` | Held-out pada tiga entri pertama dan validasi pada entri terakhir. Perbandingan E3–E6 berdasarkan cakupan yang tercantum. |
| Interval bootstrap dan kesalahan ordinal | `final_testing/statistical_analysis/paired_group_bootstrap_results.csv` dan `ordinal_error_summary.csv` | Held-out, bootstrap berpasangan per grup resep dan distribusi kesalahan ordinal. |
| Benchmark efisiensi | `final_testing/statistical_analysis/computational_efficiency.csv` dan `tfidf_efficiency.csv` | Validasi, neural seed 42 pada Tesla T4 FP32 dan TF-IDF pada CPU x86_64. Batch, satuan dan angka dicatat dalam [laporan performa](PERFORMANCE_REPORT.md). |

Hasil utama pada 203 resep held-out E3 bersifat deskriptif. TF-IDF + LR mencatat akurasi 61,08% dan Macro F1 53,66% pada satu run. BiLSTM mencatat rerata akurasi 53,86% dan Macro F1 50,72%. IndoBERT mencatat rerata akurasi 55,67% dan Macro F1 49,69%. Kedua rerata neural merangkum seed 42, 7 dan 123. Untuk seed 42 saja, akurasi dan Macro F1 held-out masing-masing 55,67% dan 51,75% pada BiLSTM serta 53,20% dan 50,29% pada IndoBERT. Validasi implementasi lokal menggunakan checkpoint E3 seed 42 dan 206 resep validasi, dengan pembanding yang dicatat dalam [laporan validasi model](MODEL_VALIDATION_REPORT.md).

## Selisih Macro F1 dan interval bootstrap pada held-out

Protokol memakai 2.000 pengambilan ulang berpasangan pada tingkat grup resep, interval 95% dan seed bootstrap 42. Seluruh 19 interval mencakup nol dan sumber mencatat nol resampel dengan kelas absen. Hasil ini belum menetapkan keunggulan statistik ataupun kesetaraan. Selisih dihitung sebagai A dikurangi B dan dikonversi menjadi poin persentase. Cakupan 182 grup memuat 203 resep held-out dan cakupan 52 grup memuat 56 resep dalam subset terdampak.

| Pertanyaan | Grup | Perbandingan A − B | Selisih (pp) | Bawah 95% (pp) | Atas 95% (pp) |
|---|---:|---|---:|---:|---:|
| RQ1 | 182 | BiLSTM E3 − IndoBERT E3 | 1,03 | −4,96 | 7,07 |
| RQ1 Baseline | 182 | TF-IDF + LR E3 − BiLSTM E3 | 2,93 | −3,60 | 9,78 |
| RQ2 | 182 | BiLSTM E3 − BiLSTM E1 | 4,40 | −1,78 | 11,05 |
| RQ2 | 182 | BiLSTM E3 − BiLSTM E2 | 3,82 | −1,43 | 9,10 |
| RQ3 | 182 | BiLSTM E4 − BiLSTM E3 | −0,10 | −0,86 | 0,54 |
| RQ3 | 182 | BiLSTM E5 − BiLSTM E3 | −2,73 | −6,36 | 0,80 |
| RQ3 | 182 | BiLSTM E6 − BiLSTM E3 | −0,10 | −0,86 | 0,54 |
| RQ3 | 52 | BiLSTM E4 − BiLSTM E3 | 0,15 | −2,26 | 2,78 |
| RQ3 | 52 | BiLSTM E5 − BiLSTM E3 | −1,05 | −8,35 | 6,24 |
| RQ3 | 52 | BiLSTM E6 − BiLSTM E3 | 0,15 | −2,26 | 2,78 |
| RQ1 Baseline | 182 | TF-IDF + LR E3 − IndoBERT E3 | 3,96 | −2,49 | 11,03 |
| RQ2 | 182 | IndoBERT E3 − IndoBERT E1 | 0,70 | −5,15 | 6,43 |
| RQ2 | 182 | IndoBERT E3 − IndoBERT E2 | 1,65 | −3,74 | 6,98 |
| RQ3 | 182 | IndoBERT E4 − IndoBERT E3 | 0,17 | −1,07 | 1,64 |
| RQ3 | 182 | IndoBERT E5 − IndoBERT E3 | 2,21 | −2,38 | 6,40 |
| RQ3 | 182 | IndoBERT E6 − IndoBERT E3 | −0,32 | −1,54 | 1,06 |
| RQ3 | 52 | IndoBERT E4 − IndoBERT E3 | −0,54 | −4,08 | 3,05 |
| RQ3 | 52 | IndoBERT E5 − IndoBERT E3 | −3,29 | −13,73 | 7,03 |
| RQ3 | 52 | IndoBERT E6 − IndoBERT E3 | −1,95 | −6,48 | 2,21 |

## Batas klaim publikasi

- `Fast` (≤30 menit), `Medium` (>30 sampai 60 menit), dan `Slow` (>60 menit) merujuk pada kategori durasi dalam metadata resep. Waktu aktual dapat dipengaruhi peralatan, bahan, teknik, dan kondisi dapur. Probabilitas keluaran belum dikalibrasi dan generalisasi eksternal belum ditetapkan.
- E3 mempertahankan ekspresi durasi. E4 menguji model terlatih asli pada input yang dimasking, E5 memakai perlakuan input gabungan yang dimasking, dan E6 menguji model asli pada input yang ekspresi durasinya dihapus. Metrik dan perubahan kelas untuk perlakuan ini menggambarkan hasil pada data yang diuji. Dataset memuat 601 ekspresi terpilih dari 620 kandidat pada 406 resep. Peninjauan konteks berbantuan AI belum melalui verifikasi manusia independen. Ketidaksepakatan anotasi dan kesalahan deteksi masih mungkin terjadi.
- Protokol mencadangkan held-out bagi evaluasi yang dikunci. Validasi implementasi memakai split validasi. Paket bukti memakai agregat dan contoh orisinal. Publikasi dataset, resep individual, dan checkpoint memerlukan verifikasi lisensi serta izin publikasi.

## Bukti audit aplikasi

Audit historis dan pengulangan pada 29 November 2026 WIB membandingkan API lokal terhadap data asli. Pengulangan selesai dengan exit `0` dan mencocokkan 35 nilai performa, 75 nilai per kelas, 54 nilai matriks, 18 nilai ablation held-out dan 18 validasi, 96 nilai temporal held-out dan 64 validasi, 24 nilai perubahan prediksi, 19 interval bootstrap, 20 nilai kesalahan ordinal, serta 12 nilai efisiensi. Audit juga mengonfirmasi 1.400 resep, serta 203 resep held-out dalam 182 grup dengan 56 resep terdampak. [Audit angka historis](../evidence/historical/research-audit.json) · [Hasil audit serah terima](../evidence/verification/research-audit.json)

Uraian di Beranda, Analisis, Riset, dan Metodologi memberi konteks untuk makna label, seed, split, statistik, dan batas prediksi. Bukti browser merekam metadata sumber dari sebelas bagian API riset dan prediksi aktual tiga model. Pada contoh demonstrasi yang memicu perbedaan, TF-IDF + LR dan BiLSTM menghasilkan Medium, sedangkan IndoBERT menghasilkan Fast. Perbedaan ini menggambarkan keluaran contoh. [Bukti browser](../evidence/verification/browser-publication.json) · [Indeks tangkapan layar](../screenshots/SCREENSHOTS.md)
