# Pengukuran performa CookTime AI

Uji lokal memakai Windows build 10.0.26200 x64, Intel Core i5-1135G7, dan sekitar 15,8 GiB RAM fisik. Backend Uvicorn berjalan dengan satu worker, satu slot inferensi, dan dua thread OpenMP/MKL pada CPU. Model neural memakai FP32. Permintaan dilakukan melalui loopback pada lingkungan yang juga menjalankan aplikasi desktop dan perangkat pengujian.

| Pengukuran | Hasil |
|---|---:|
| Proses backend baru sampai health berhasil | 1,92 detik |
| Permintaan tiga model pertama | 117,25 detik |
| Permintaan tiga model setelah muat, median 5 pengulangan | 76,07 ms |
| Peak working set proses API setelah skenario benchmark | 918 MiB |
| Ukuran satu respons tiga model setelah muat | 1.614 byte |
| Permintaan tiga model serentak | 1 × HTTP 200, 2 × HTTP 429 |

| Model | Verifikasi dan inisialisasi pada request pertama | Median inferensi warm |
|---|---:|---:|
| TF-IDF + LR | 6,12 detik | 2,20 ms |
| BiLSTM | 8,19 detik | 1,13 ms |
| IndoBERT | 101,69 detik | 65,07 ms |

Enam resep contoh orisinal menghasilkan 18 prediksi sukses. Contoh dengan durasi eksplisit menghasilkan Medium, Medium, Fast. Contoh panjang menghasilkan Fast, Slow, Fast. Benchmark mencatat ID contoh, hasil, tiga probabilitas, dan waktu pengukuran. Hasil ini menguji jalur inferensi tanpa menilai kebenaran kelas contoh.

Waktu cold diukur sekali dan sensitif terhadap I/O serta tekanan memori. API health tetap tersedia sebelum model dimuat. Persentase utilisasi CPU tidak diukur. Benchmark lokal ini memiliki perangkat dan cakupan yang berbeda dari benchmark penelitian Tesla T4. [Bukti benchmark API](../evidence/api-benchmark.json) · [Bukti startup](../evidence/startup.json)
