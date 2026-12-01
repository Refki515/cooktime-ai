# CookTime AI Wireframes

Wireframe low-fidelity untuk empat rute. Kurung siku menandai aksi, tautan, atau slot aset. Desktop menggambarkan prioritas ruang, sedangkan mobile menggambarkan urutan baca. Deskripsi hasil dan grafik di dalam wireframe menandai area konten. Angka penelitian pada Landing berasal dari brief yang diaudit.

Gunakan Warm Cream untuk latar, putih untuk bidang kerja, dan Burgundy untuk CTA, wordmark, judul utama, serta rute aktif. Muted Gold hanya muncul sebagai detail editorial kecil atau warna seri riset yang ditetapkan. Lihat [Design System](DESIGN_SYSTEM.md) dan [Design Tokens](DESIGN_TOKENS.json) untuk pasangan warna. Semua rute mewarisi tautan lompat ke konten, navigasi aktif berlabel, serta fokus yang tampak.

## Landing Page

### Desktop

```text
+---------------------------------------------------------------------------------------------+
| CookTime AI | Beranda · Analisis Resep · Hasil Penelitian · Metodologi | [Analisis resep]   |
+---------------------------------------------------------------------------------------------+
| Judul Fraunces · Burgundy 950                  | [Foto persiapan kuliner Indonesia]         |
| Deskripsi singkat · bidang Warm Cream          | Cahaya alami · crop landscape              |
| [Analisis resep] [Lihat hasil penelitian]      | Tekstur asli · detail burgundy             |
+---------------------------------------------------------------------------------------------+
| Cara kerja  ·  Isi resep  →  Analisis  →  Bandingkan prediksi                               |
| Kategori  ·  Fast ≤30  |  Medium >30–60  |  Slow >60 menit                                  |
| Tentang penelitian  ·  1.400 resep  |  3 kategori  |  3 model  |  203 resep held-out        |
| TF-IDF + LR  ·  BiLSTM  ·  IndoBERT                                                         |
| [Analisis resep]   [Metodologi]                                                             |
+---------------------------------------------------------------------------------------------+
| Footer  ·  Navigasi riset  ·  Identitas prototipe  ·  Atribusi                              |
+---------------------------------------------------------------------------------------------+
```

### Mobile

```text
+-----------------------------------------+
| CookTime AI             [Menu]          |
+-----------------------------------------+
| Judul Fraunces · Burgundy 950           |
| Deskripsi singkat                       |
| [Analisis resep]                        |
| [Lihat hasil penelitian]                |
| [Foto editorial · crop mobile]          |
+-----------------------------------------+
| Cara kerja · 3 langkah                  |
| Fast ≤30 menit                          |
| Medium >30 hingga 60 menit              |
| Slow >60 menit                          |
| Fakta riset dan 3 model                 |
| [Analisis resep]                        |
| Footer · riset dan atribusi             |
+-----------------------------------------+
```

CTA utama menuju `/analyze`. CTA sekunder menuju `/research`. Tampilkan judul dan CTA lebih dahulu pada mobile. Foto hero berposisi terpisah dari teks. Bila foto belum tersedia atau gagal dimuat, konten inti dan CTA tetap dapat dibaca pada bidang krem.

## Recipe Analyzer

### Desktop

```text
+---------------------------------------------------------------------------------------------+
| CookTime AI | Beranda · Analisis Resep · Hasil Penelitian · Metodologi | [Analisis resep]   |
+---------------------------------------------------------------------------------------------+
| Analisis Resep · judul maroon                                                               |
| Pengantar singkat                                                                           |
+---------------------------------------------------------------------------------------------+
| FORM · 55–60%                                  | HASIL · 40–45%                             |
| Nama resep (opsional) [input]                  | Status analisis                            |
| Bahan makanan [textarea]                       | Kategori dan rentang per model             |
| Instruksi memasak [textarea]                   | Bar Fast / Medium / Slow + nilai           |
| Model [Bandingkan semua model]                 | Latensi dan status masing-masing model     |
| [Analisis Resep] [Reset] [Pakai contoh]        | Keterbatasan · kategori metadata           |
+---------------------------------------------------------------------------------------------+
| Footer  ·  Hasil Penelitian  ·  Metodologi                                                  |
+---------------------------------------------------------------------------------------------+
```

### Mobile

```text
+-----------------------------------------+
| CookTime AI             [Menu]          |
+-----------------------------------------+
| Analisis Resep                          |
| Pengantar singkat                       |
| Nama resep (opsional)                   |
| Bahan makanan [textarea]                |
| Instruksi memasak [textarea]            |
| Model [Bandingkan semua model]          |
| [Analisis Resep]                        |
| [Reset] [Pakai contoh]                  |
+-----------------------------------------+
| Status / pesan parsial dan error        |
| Hasil per model · kategori + rentang    |
| Fast / Medium / Slow · bar + angka      |
| Latensi dan status                      |
| Keterbatasan · kategori metadata        |
+-----------------------------------------+
```

**Awal:** area hasil menunggu bahan dan instruksi berlabel. **Validasi:** tampilkan error di field terkait. **Memuat:** status terlihat dan dapat diumumkan, dengan submit ganda dicegah. **Sukses:** tampilkan nama, kategori, rentang, probabilitas kelas, waktu inferensi, serta status tiap model. **Perbedaan:** tambahkan satu penjelasan saat kategori berbeda. **Parsial:** pertahankan hasil yang berhasil bersama status model yang gagal. **Error atau timeout:** pertahankan input dan sajikan tindakan pemulihan yang berlaku. Spesifikasi ini memakai tiga label kelas dan angka, termasuk pada layar kecil.

## Research Dashboard

### Desktop

```text
+---------------------------------------------------------------------------------------------+
| CookTime AI | Beranda · Analisis Resep · Hasil Penelitian · Metodologi | [Analisis resep]   |
+---------------------------------------------------------------------------------------------+
| Hasil Penelitian · held-out testing sebagai tampilan utama                                  |
| [Pilih bagian]   [Split, bila validasi tersedia]   [Metodologi]                             |
+---------------------------------------------------------------------------------------------+
| A. Dataset · kelas, split dan grup             | B. Performa · tabel dan satuan             |
| C. Per kelas · grouped bars                    | D. Confusion matrix · model, 3×3           |
| E. Ablation · bahan / instruksi / gabungan     | F. Robustness · E3–E6 dan cakupan          |
| G. Prediction flips · persentase               | H. Bootstrap · forest plot dan garis nol   |
| I. Kesalahan ordinal · stacked bars            | J. Efisiensi · perangkat dan batch         |
+---------------------------------------------------------------------------------------------+
| Setiap grafik  ·  Judul  ·  Satuan  ·  Legenda  ·  Nilai  ·  [Lihat tabel data]             |
| Footer  ·  Protokol dan keterbatasan                                                        |
+---------------------------------------------------------------------------------------------+
```

### Mobile

```text
+-----------------------------------------+
| CookTime AI             [Menu]          |
+-----------------------------------------+
| Hasil Penelitian                        |
| Held-out test · split berlabel          |
| [Pilih bagian] [Metodologi]             |
+-----------------------------------------+
| A. Dataset                              |
| B. Performa · tabel dengan scroll       |
| C. Per kelas                            |
| D. Confusion matrix                     |
| E. Ablation                             |
| F. Robustness · E3–E6                   |
| G. Prediction flips                     |
| H. Bootstrap CI 95%                     |
| I. Kesalahan ordinal                    |
| J. Efisiensi · perangkat dan batch      |
| Legenda, unit, [Lihat tabel data]       |
+-----------------------------------------+
```

Daftar bagian mengarah ke A–J dalam urutan yang sama pada setiap viewport. Gunakan grafik dan tabel alternatif yang jelas, dengan navigasi lokal, cakupan split, metrik, dan satuan. Tampilkan loading hanya pada saat data sedang dimuat, pesan kosong pada kombinasi tanpa data, dan retry yang relevan saat gagal. Tabel besar dapat digulir di dalam region berlabel. Beri label Full Test, Affected Subset, atau Unaffected Subset pada panel temporal. Pakai jumlah sampel yang sesuai.

## Methodology

### Desktop

```text
+---------------------------------------------------------------------------------------------+
| CookTime AI | Beranda · Analisis Resep · Hasil Penelitian · Metodologi | [Analisis resep]   |
+---------------------------------------------------------------------------------------------+
| Metodologi Penelitian · judul Fraunces                                                      |
| [Lihat hasil penelitian]                                                                    |
+---------------------------------------------------------------------------------------------+
| DAFTAR ISI                                     | ARTIKEL · latar belakang dan RQ            |
| Dataset dan preprocessing                      | Dataset dan group-aware split              |
| Eksperimen dan arsitektur                      | Preprocessing · skenario · model           |
| Metrik dan masking                             | Metrik · temporal masking                  |
| Statistik, batasan, referensi                  | Paired bootstrap · batasan · referensi     |
+---------------------------------------------------------------------------------------------+
| Footer  ·  Kembali ke Hasil Penelitian  ·  Atribusi                                         |
+---------------------------------------------------------------------------------------------+
```

### Mobile

```text
+-----------------------------------------+
| CookTime AI             [Menu]          |
+-----------------------------------------+
| Metodologi Penelitian                   |
| [Lihat hasil penelitian]                |
| [Daftar isi]                            |
+-----------------------------------------+
| Latar belakang dan RQ                   |
| Dataset · split · preprocessing         |
| Skenario dan arsitektur model           |
| Metrik · temporal masking               |
| Paired bootstrap                        |
| Keterbatasan dan referensi              |
| Footer · hasil penelitian               |
+-----------------------------------------+
```

Pada desktop, daftar isi dapat berada di sisi artikel. Pada mobile, daftar isi berada sebelum artikel dan setiap tautan mengarah ke heading yang sesuai. CTA utama membuka `/research`. Keterbatasan ilmiah dan referensi tetap bisa ditemukan melalui daftar isi. Konten inti berupa artikel statis. Jika suatu ilustrasi pendukung belum tersedia, gunakan penjelasan dan referensi tertulis.
