# Tangkapan layar untuk artikel

Tangkapan berasal dari aplikasi lokal yang berjalan pada 29 November 2026 WIB. Google Chrome 158.0.8127.38 merender antarmuka pada skala dua piksel perangkat per piksel CSS dengan preferensi pengurangan gerakan. Gambar desktop menggunakan viewport 1440 × 1000 piksel CSS. Beberapa gambar menampilkan panel aplikasi untuk mempertahankan keterbacaan. Tangkapan mobile menggunakan viewport 390 × 844 piksel CSS. Dimensi akhir PNG tercantum di tabel.

| File | Rute atau bagian | Dimensi PNG | Isi |
|---|---|---:|---|
| [01-landing-page.png](01-landing-page.png) | `/` | 2880 × 2000 | Beranda aktual dengan foto editorial dan ringkasan dari API. |
| [02-recipe-analyzer.png](02-recipe-analyzer.png) | `/analyze` | 2880 × 2084 | Panel Analyzer utuh sebelum resep dimasukkan. |
| [03-tiga-prediksi-model.png](03-tiga-prediksi-model.png) | `/analyze` | 1136 × 1824 | Resep demo bawaan, prediksi dari tiga model lokal. |
| [04-model-disagreement.png](04-model-disagreement.png) | `/analyze` | 1136 × 1990 | Hasil aktual dari resep demonstrasi yang memicu perbedaan kelas. |
| [05-dashboard-penelitian.png](05-dashboard-penelitian.png) | `/research` | 2880 × 2000 | Tampilan atas dan bagian dataset. |
| [06-perbandingan-performa.png](06-perbandingan-performa.png) | `/research#performa` | 1966 × 1158 | Hasil E3 held-out dengan agregasi sesuai tabel. |
| [07-confusion-matrix.png](07-confusion-matrix.png) | `/research#matriks` | 964 × 1338 | Matriks model yang dipilih secara default. |
| [08-ablation-study.png](08-ablation-study.png) | `/research#ablation` | 964 × 1546 | Ablation E1–E3 pada held-out test. |
| [09-temporal-robustness.png](09-temporal-robustness.png) | `/research#temporal` | 964 × 1830 | Held-out, cakupan awal seluruh split. |
| [10-bootstrap-intervals.png](10-bootstrap-intervals.png) | `/research#bootstrap` | 1966 × 2824 | Grafik 19 interval kepercayaan bootstrap 95%. |
| [11-computational-efficiency.png](11-computational-efficiency.png) | `/research#efisiensi` | 1966 × 1452 | Benchmark riset dengan perangkat dan ukuran batch yang tertera. |
| [12-methodology.png](12-methodology.png) | `/methodology` | 2880 × 2000 | Tampilan atas metodologi dan isi protokol yang sudah dimuat. |
| [13-mobile-responsive.png](13-mobile-responsive.png) | `/research#performa` | 708 × 1350 | Tampilan mobile 390 × 844 CSS px dengan panel performa dan tabel yang dapat digeser. |

Gambar 03 dan 04 berasal dari dua permintaan inferensi yang berhasil dengan ketiga model lokal. Gambar 03 memperoleh **Fast / Fast / Fast**. Gambar 04 memperoleh **Medium / Medium / Fast** dan API mengembalikan `MODEL_DISAGREEMENT`. Urutan model adalah TF-IDF + LR, BiLSTM, dan IndoBERT. Contoh ini mengilustrasikan keluaran perangkat lunak dan probabilitas kelas. Angka waktu pada panel adalah pengukuran untuk masing-masing permintaan. [Bukti browser dan provenance dashboard](../evidence/verification/browser-publication.json)

Foto beranda *Ragam Rempah dan Bumbu Dapur* oleh M Joko Apriyo Putro ditampilkan dengan crop dan fade antarmuka. Pertahankan atribusi saat menggunakan gambar. [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ragam_Rempah_dan_Bumbu_Dapur.jpg) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
