# CookTime AI Design System

Versi **1.1**. [DESIGN_TOKENS.json](DESIGN_TOKENS.json) memuat nilai yang dapat dibaca alat. Dokumen ini memuat peran, pasangan warna, dan state. Permukaan besar memakai Warm Cream atau putih. Burgundy dipakai pada titik yang mengarahkan perhatian. 

## Token merek

| Token | Hex | Penggunaan |
|---|---|---|
| `primary-950` | `#4A101D` | Judul besar dan judul editorial. |
| `primary-700` | `#722F37` | CTA, wordmark, navigasi aktif, dan fokus. |
| `primary-500` | `#923D4C` | Hover CTA dan aksen sekunder terbatas. |
| `primary-100` | `#EAD5D8` | Sorotan ringan dengan tinta yang memenuhi kontras. |
| `background` | `#FAF7F2` | Warm Cream untuk bidang halaman. |
| `surface` | `#FFFFFF` | Putih untuk konten, form, dan bidang grafik. |
| `text-primary` | `#262124` | Teks utama dan label data. |
| `text-secondary` | `#74686B` | Teks pendukung pada putih dan krem. |
| `border` | `#E4DBD8` | Pemisah dekoratif dan garis tata letak. |
| `accent` | `#B9975B` | Aksen editorial terbatas dan warna isi seri Text Length + LR. |
| `danger` | `#B42318` | Pesan dan penanda kesalahan. |

## Token kategori dan visualisasi

| Kelas | ID | Label dan rentang | Warna tinta atau batang | Permukaan label |
|---|---|---|---|---|
| Fast | 0 | Fast · ≤30 menit | Slate blue `#4B647D` | `#E7EEF4` |
| Medium | 1 | Medium · >30 hingga 60 menit | Muted amber `#76551F` | `#F4E6C9` |
| Slow | 2 | Slow · >60 menit | Burgundy `#722F37` | `#EAD5D8` |

| Model | Warna seri | Perlakuan pada plot putih |
|---|---|---|
| TF-IDF + LR | Graphite `#52525B` | Isi solid |
| BiLSTM | Muted blue `#52749C` | Isi solid |
| IndoBERT | Burgundy `#722F37` | Isi solid |
| Text Length + LR | Muted gold `#B9975B` | Isi seri dan outline gelap `#59401D` |
| Majority Classifier | Warm gray `#A39A9C` | Isi seri dan outline gelap `#50484B` |

- Selalu tampilkan nama kategori, rentang, dan nilai yang relevan. Strip probabilitas memakai track `#F3EBE8`, warna kelas, serta angka dalam tinta utama di luar batang. Untuk seri model, gunakan nama pada legenda, tabel, dan label langsung bila ruang cukup. Gunakan bentuk, penanda, atau pola ketika seri berdekatan. Hindari menempatkan dua isi rendah kontras sebagai satu-satunya pembeda. [W3C Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)
- Untuk garis, whisker, atau mark tipis pada seri gold dan gray, gunakan warna outline gelap sebagai goresan utama dan pertahankan isi seri pada swatch atau marker. Gunakan tinta utama untuk teks sumbu, legenda, dan nilai.
- Confusion matrix memakai skala burgundy berjenjang `#F7EDF0`, `#D5A3AB`, `#722F37`, dengan nilai dan label eksplisit. Gunakan tinta utama pada dua tingkat pertama dan putih pada tingkat tertinggi. Skala dan ambang berlaku konsisten antar model. Sumbu vertikal menunjukkan kelas aktual, sumbu horizontal prediksi. Bedakan jumlah dan mean count lintas seed.
- Pertahankan satuan yang konsisten, skala yang tidak menyesatkan, dataset/skenario yang jelas, dan tabel alternatif untuk grafik utama. Forest plot menampilkan garis nol dan CI 95%. Tampilkan perangkat, batch size, dan precision pada benchmark.

## Kontras WCAG 2.2 AA

Ambang yang digunakan adalah 4,5:1 untuk teks biasa, 3:1 untuk teks besar yang memenuhi definisi WCAG, serta 3:1 untuk batas kontrol dan informasi nonteks yang esensial terhadap warna yang bersebelahan. Tabel menampilkan rasio yang sudah dibulatkan untuk dibaca, dengan keputusan lulus dihitung sebelum pembulatan. [W3C Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [W3C Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

| Warna depan | Warna belakang | Rasio | Ambang |
|---|---|---:|---:|
| `#262124` | `#FAF7F2` | 14.83:1 | 4.5:1 |
| `#74686B` | `#FAF7F2` | 4.99:1 | 4.5:1 |
| `#74686B` | `#FFFFFF` | 5.34:1 | 4.5:1 |
| `#262124` | `#EAD5D8` | 11.32:1 | 4.5:1 |
| `#4A101D` | `#FAF7F2` | 14.21:1 | 4.5:1 |
| `#722F37` | `#FAF7F2` | 9.03:1 | 4.5:1 |
| `#FFFFFF` | `#722F37` | 9.65:1 | 4.5:1 |
| `#FFFFFF` | `#923D4C` | 7.01:1 | 4.5:1 |
| `#FFFFFF` | `#4A101D` | 15.18:1 | 4.5:1 |
| `#B42318` | `#FCEBE8` | 5.69:1 | 4.5:1 |
| `#8B7C80` | `#FFFFFF` | 3.97:1 | 3.0:1 |
| `#8B7C80` | `#FAF7F2` | 3.71:1 | 3.0:1 |
| `#765A2B` | `#FFFFFF` | 6.43:1 | 4.5:1 |
| `#765A2B` | `#FAF7F2` | 6.01:1 | 4.5:1 |
| `#4B647D` | `#E7EEF4` | 5.25:1 | 4.5:1 |
| `#76551F` | `#F4E6C9` | 5.51:1 | 4.5:1 |
| `#722F37` | `#EAD5D8` | 6.89:1 | 4.5:1 |
| `#4B647D` | `#F3EBE8` | 5.22:1 | 3.0:1 |
| `#76551F` | `#F3EBE8` | 5.78:1 | 3.0:1 |
| `#722F37` | `#F3EBE8` | 8.20:1 | 3.0:1 |
| `#52525B` | `#FFFFFF` | 7.73:1 | 3.0:1 |
| `#52749C` | `#FFFFFF` | 4.84:1 | 3.0:1 |
| `#722F37` | `#FFFFFF` | 9.65:1 | 3.0:1 |
| `#59401D` | `#B9975B` | 3.51:1 | 3.0:1 |
| `#59401D` | `#FFFFFF` | 9.65:1 | 3.0:1 |
| `#50484B` | `#A39A9C` | 3.23:1 | 3.0:1 |
| `#50484B` | `#FFFFFF` | 8.86:1 | 3.0:1 |
| `#262124` | `#F7EDF0` | 13.83:1 | 4.5:1 |
| `#262124` | `#D5A3AB` | 7.29:1 | 4.5:1 |
| `#FFFFFF` | `#722F37` | 9.65:1 | 4.5:1 |

Pasangan berikut harus diganti pada komponen yang memerlukan kontras.

| Pasangan | Rasio | Perlakuan |
|---|---:|---|
| `text-secondary` pada `primary-100` | 3.81:1 | Pakai `text-primary` untuk teks biasa. |
| `border` pada `surface` | 1.36:1 | Gunakan `border-control #8B7C80` bila batas diperlukan untuk mengenali input atau kontrol. |
| `accent` pada `surface` atau `background` | 2.75:1 / 2.57:1 | Gunakan `accent-ink #765A2B` untuk teks kecil. Untuk seri grafik, pakai outline gold sesuai tabel seri. |
| Isi Majority Classifier pada `surface` | 2.74:1 | Pertahankan warna isi resmi dan gunakan outline gray sesuai tabel seri. |
| Latar alert error `#FCEBE8` terhadap putih | 1.15:1 | Gunakan `danger` untuk judul, ikon informatif, atau garis yang menjadi penanda. Sertakan pesan eksplisit. |

Pemeriksaan ini mencakup pasangan warna solid. Saat komponen dan foto terpasang, ulangi pemeriksaan kontras pada state aktual, termasuk fokus, disabled, dan batas yang bersinggungan. Tempatkan teks hero di bidang krem solid.

## Tipografi, grid, dan gerak

| Tipe | Desktop | Mobile |
|---|---:|---:|
| Hero Fraunces | 56–64 px | 36–42 px |
| Judul halaman Fraunces | 36–40 px | 28–32 px |
| Judul seksi Fraunces atau Manrope | 24–28 px | 22–24 px |
| Body Manrope | 16 px | 16 px |
| Label form Manrope | 14 px | 14 px |
| Teks pendukung dan tabel Manrope | 13–14 px | 13–14 px |

Gunakan tabular numerals untuk metrik, probabilitas, QWK, interval, dan latensi. Fallback display Georgia/serif, fallback antarmuka system-ui/sans-serif. Self-host font setelah lisensinya diperiksa. Spacing dalam piksel adalah 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96. Radius input/tombol 6–8 px, panel 8–12 px. Container desktop maksimal sekitar 1280 px. Gutter desktop 32–48 px dan mobile 16–20 px. Gunakan Lucide React untuk ikon yang berfungsi. Hover sekitar 150–200 ms, dan hormati reduced motion saat diimplementasikan.

## Komponen dan state

| Komponen | Varian dan state | Spesifikasi |
|---|---|---|
| Header, navigasi, footer | Desktop, menu mobile, aktif, fokus | Logo maroon dan wordmark sederhana. Rute aktif punya garis bawah dan label. Footer memuat navigasi riset dan atribusi. |
| Button dan link | Primary, secondary, text, hover, pressed, fokus, disabled, loading | Primary putih pada maroon 700, hover 500, pressed 950. Secondary memakai teks maroon dan batas yang terbaca. Gunakan fokus maroon dengan jeda warna permukaan. |
| Input, textarea, field, model selector | Default, terisi, fokus, invalid, disabled | Label tampak dan bantuan seperlunya. Batas normal `border-control`, fokus `primary-700`, dan error `danger` dengan teks yang terkait. |
| Inline alert dan hasil | Empty, loading, sukses, parsial, disagreement, error | Gunakan warna bersama teks dan simbol fungsional. Hasil menampilkan status, kategori, rentang, probabilitas, dan latensi. |
| Label kategori dan probability bar | Fast, Medium, Slow | Label dan rentang tampak, nilai di luar batang. Gunakan token kategori secara konsisten. |
| Research metric, table, chart container, legend, matrix | Data, loading, kosong, error | Cantumkan judul, cakupan, metrik/unit, label, dan tabel alternatif. Tempatkan scroll tabel pada container. |

**Penerimaan desain visual:** pasangan yang dipakai memenuhi WCAG AA sesuai perannya, warna seri konsisten lintas grafik, kategori tetap terbaca tanpa warna, rute dan CTA jelas di desktop serta mobile, dan struktur, konten riset, serta acceptance criteria produk tetap sesuai PRD.
