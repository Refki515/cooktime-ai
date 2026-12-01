# Performa dan efisiensi CookTime AI

## Pengukuran API lokal historis

Benchmark memakai Windows 11 x64 build 10.0.26200, Intel Core i5-1135G7, sekitar 15,8 GiB RAM, satu worker Uvicorn, satu slot inferensi, dua thread OpenMP/MKL dan model neural FP32. Waktu HTTP diukur melalui loopback. Health dapat merespons sebelum pemuatan lazy model.

| Pengukuran | Hasil historis |
|---|---:|
| Mulai proses backend sampai health merespons | 1,92 detik |
| Permintaan HTTP pertama untuk tiga model, satu percobaan | 117,25 detik |
| Permintaan HTTP tiga model setelah pemuatan, median lima pengulangan | 76,07 ms |
| Peak working set proses API setelah skenario benchmark | 918 MiB |
| Ukuran satu contoh respons tiga model setelah pemuatan | 1.614 byte |
| Tiga permintaan serentak ketika hanya ada satu slot | 1 × HTTP 200, 2 × HTTP 429 |

| Model | Verifikasi dan inisialisasi pada permintaan pertama | Median inferensi setelah pemuatan |
|---|---:|---:|
| TF-IDF + LR | 6,12 detik | 2,20 ms |
| BiLSTM | 8,19 detik | 1,13 ms |
| IndoBERT | 101,69 detik | 65,07 ms |

Enam contoh orisinal menghasilkan 18 prediksi sukses. Contoh dengan ekspresi durasi menghasilkan Medium, Medium, dan Fast, sedangkan contoh panjang menghasilkan Fast, Slow, dan Fast, dalam urutan TF-IDF, BiLSTM, IndoBERT. Benchmark menguji jalur inferensi dan tidak menilai kebenaran label contoh. Angka cold hanya berasal dari satu percobaan dan sensitif terhadap I/O, tekanan memori, dan kondisi proses lokal. Utilisasi CPU dalam persen belum diukur. [Bukti benchmark API historis](../evidence/historical/api-benchmark.json) · [Bukti startup historis](../evidence/historical/startup.json) · [Bukti memori historis](../evidence/historical/backend-memory.json)

Catatan Phase 08 melaporkan cold start sekitar 51 detik dan satu inferensi hangat di browser selama 236,02 ms. Catatan tersebut memberi konteks untuk perubahan pesan saat pemuatan model. Pengaturan dan jumlah pengulangan untuk observasi browser itu tidak dirinci. [Catatan Phase 08](../evidence/historical/penjelasan_revisi.md)

## Dua observasi API saat serah terima

Dengan ketiga model sudah dimuat, dua permintaan tiga model pada aplikasi aktual mencapai HTTP 200, termasuk contoh yang memicu perbedaan hasil. Bukti 29 November 2026 WIB memuat waktu pemrosesan server dan inferensi per model untuk setiap contoh. Benchmark API dengan pengulangan, peak memory API, dan cold start tidak diukur ulang dalam pemeriksaan browser ini. [Bukti inferensi saat tangkapan layar](../evidence/verification/browser-publication.json)

Runner validasi offline yang terpisah mencatat peak working set proses sebesar 983,63 MiB dan persiapan awal 8,62 detik, sebelum memuat model satu per satu. Distribusi warm berasal dari 205 masukan per model setelah masukan pertama pada split validasi. Angka ditampilkan untuk reproduksibilitas kondisi runner. [Bukti runner Windows/CPU](../evidence/verification/model-validation.json)

| Model | Pemuatan di runner (detik) | Median inferensi warm (ms) | P95 inferensi warm (ms) |
|---|---:|---:|---:|
| TF-IDF + LR | 4,45 | 3,02 | 5,95 |
| BiLSTM | 0,14 | 4,78 | 11,35 |
| IndoBERT | 196,66 | 271,83 | 579,05 |

## Ukuran build frontend serah terima

Build produksi menghasilkan chunk JavaScript utama 540,25 kB setelah minifikasi dan 183,25 kB setelah gzip. Chunk rute Riset berukuran 400,13 kB dan 115,43 kB setelah gzip. Vite melaporkan bahwa chunk utama melampaui ambang peringatan 500 kB. Angka ini menunjukkan ukuran artefak build. [Log build](../evidence/verification/frontend-build.txt)

## Benchmark eksperimen dari arsip penelitian

Angka berasal dari resep validasi. Model neural memakai FP32 dan seed 42. Tabel membulatkan waktu dan throughput ke tiga desimal. Entri `final_testing/statistical_analysis/computational_efficiency.csv` menyediakan angka neural, sedangkan `final_testing/statistical_analysis/tfidf_efficiency.csv` menyediakan angka TF-IDF. Keduanya berasal dari `CookTime_Final_Research_Results.zip`.

| Model | Perangkat | Batch | Parameter | Ukuran parameter (MiB) | Latensi (ms/resep) | Throughput (resep/detik) |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF + LR | CPU x86_64 | 1 | — | — | 1,685 | 593,335 |
| TF-IDF + LR | CPU x86_64 | 8 | — | — | 0,506 | 1.976,703 |
| BiLSTM | CUDA Tesla T4 | 1 | 417.411 | 1,592 | 13,545 | 73,828 |
| BiLSTM | CUDA Tesla T4 | 8 | 417.411 | 1,592 | 4,775 | 209,445 |
| IndoBERT | CUDA Tesla T4 | 1 | 124.443.651 | 474,715 | 35,927 | 27,834 |
| IndoBERT | CUDA Tesla T4 | 8 | 124.443.651 | 474,715 | 26,304 | 38,017 |

Perbandingan kecepatan lintas model perlu mempertimbangkan perangkat, batch, presisi, dan cakupan pengukuran. Waktu API memasukkan biaya layanan dan pemindahan respons HTTP, sedangkan angka eksperimen berupa waktu inferensi per resep. [Audit integritas ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md)
