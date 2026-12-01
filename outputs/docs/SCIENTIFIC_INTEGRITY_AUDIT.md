# CookTime AI — Scientific Integrity Audit

Audit ini memverifikasi bahwa seluruh klaim, angka, label, dan batasan penelitian yang ditampilkan pada website **CookTime AI** (`/`, `/analyze`, `/research`, `/methodology`) konsisten dengan arsip hasil penelitian dan mematuhi etika pelaporan ilmiah.

---

## 1. Verifikasi Klaim Terlarang (Semua Terpenuhi: Tidak Ada Klaim Menyesatkan)

| Klaim yang Dilarang | Status di Website | Bukti |
|---|---|---|
| Model memiliki akurasi 100% | **TIDAK DIKLAIM** | Metrik held-out E3 menampilkan akurasi aktual: TF-IDF+LR `61,08%`, IndoBERT `55,67%`, BiLSTM `53,86%`. |
| BiLSTM atau IndoBERT terbukti unggul secara statistik | **TIDAK DIKLAIM** | Bagian Bootstrap menegaskan `19 dari 19` interval kepercayaan 95% mencakup nol. |
| TF-IDF + LR terbukti unggul secara signifikan | **TIDAK DIKLAIM** | Selisih Macro F1 `53,66%` dijelaskan sebagai hasil deskriptif, dengan konteks interval bootstrap. |
| Seluruh model terbukti setara | **TIDAK DIKLAIM** | Secara eksplisit dinyatakan bahwa cakupan nol pada CI membatasi kesimpulan kesetaraan maupun keunggulan statistik. |
| Model sepenuhnya bebas ketergantungan temporal | **TIDAK DIKLAIM** | Bagian F & G menampilkan dampak masking (`E4`–`E6`) serta prediction flips pada subset terdampak (`56` resep). |
| Probabilitas model adalah *calibrated confidence* | **TIDAK DIKLAIM** | Metodologi mencatat kalibrasi probabilitas tidak ditetapkan. |
| Prediksi menjamin waktu memasak aktual di dapur | **TIDAK DIKLAIM** | Disclaimer di `/analyze` dan `/methodology` menegaskan prediksi memperkirakan kategori metadata resep. |

---

## 2. Verifikasi Informasi Wajib

- **Dataset & Partisi:** `1.400` resep dalam `1.213` grup; `Fast = 499`, `Medium = 741`, `Slow = 160`; `Pelatihan = 991` (`849` grup), `Validasi = 206` (`182` grup), `Held-out test = 203` (`182` grup).
- **Pemisahan Seed & Split:** Deployment menggunakan checkpoint `E3_combined` **seed 42**, sedangkan ringkasan riset BiLSTM & IndoBERT menggabungkan rata-rata 3 seed (`42, 7, 123`). Split validasi (`206`) dan held-out test (`203`) dipisahkan dengan label eksplisit.
- **Bootstrap:** `2.000` iterasi, `95%` confidence interval, `19` perbandingan berpasangan per grup resep, seluruhnya mencakup nol.
- **Anotasi Temporal:** Halaman Metodologi secara transparan menyatakan bahwa masking temporal (`601` dari `620` kandidat pada `406` resep) menggunakan peninjauan konteks berbantuan AI dan **belum diverifikasi secara independen oleh manusia**.
- **Perbedaan Perangkat Benchmark:** Efisiensi neural (`BiLSTM`: `417.411` params / `1,592 MiB` / `13,545 ms/resep`; `IndoBERT`: `124.443.651` params / `474,715 MiB` / `35,927 ms/resep`) dicatat pada `cuda · Tesla T4` FP32, sedangkan `TF-IDF + LR` (`1,685 ms/resep`) pada `CPU · x86_64`, dan dibedakan dari latensi live website lokal.
