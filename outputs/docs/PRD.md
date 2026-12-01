# CookTime AI Product Requirements Document

**Versi 1.1 · revisi identitas visual**  
Platform web responsif untuk prototipe penelitian dengan target publikasi jurnal SINTA 3.

# PART A — PRODUCT REQUIREMENTS DOCUMENT

## 1. Product Overview

CookTime AI merupakan aplikasi berbasis web untuk mengklasifikasikan kategori durasi memasak resep makanan Indonesia menggunakan Natural Language Processing dan machine learning.

Pengguna memasukkan bahan makanan dan instruksi memasak. Sistem memproses teks tersebut menggunakan model hasil penelitian, kemudian menampilkan prediksi kategori durasi dari:

- TF-IDF + Logistic Regression.
- BiLSTM.
- IndoBERT.

CookTime AI juga menyediakan halaman penelitian yang menampilkan hasil eksperimen aktual, metodologi, evaluasi statistik, pola kesalahan, dan efisiensi komputasi.

Produk ini bukan chatbot, recipe generator, aplikasi pemesanan makanan, atau sistem rekomendasi menu.

Produk merupakan prototipe implementasi penelitian ilmiah yang dapat digunakan dan diuji secara langsung.

## 2. Product Vision

Menyediakan antarmuka yang mudah digunakan untuk memahami estimasi kategori durasi resep makanan Indonesia sekaligus menyediakan akses transparan terhadap hasil penelitian yang mendasari prediksi tersebut.

## 3. Problem Statement

Informasi durasi memasak pada resep tidak selalu tersedia secara jelas atau konsisten.

Bahan makanan dan instruksi memasak berpotensi memberikan informasi yang relevan untuk mengklasifikasikan kategori durasi.

Pengguna membutuhkan cara sederhana untuk mencoba model klasifikasi, sedangkan peneliti membutuhkan sarana untuk mendemonstrasikan kemampuan, perbedaan, serta keterbatasan masing-masing model.

## 4. Product Goals

- Mengimplementasikan ketiga model penelitian yang telah dilatih.
- Menyediakan analisis kategori durasi berdasarkan teks resep.
- Menampilkan perbandingan prediksi secara transparan.
- Mendemonstrasikan hasil penelitian melalui visualisasi yang interaktif.
- Menghasilkan prototipe yang dapat didokumentasikan dalam artikel ilmiah.
- Memastikan aplikasi dapat dijalankan secara lokal pada laptop Windows menggunakan CPU.
- Mempertahankan integritas data, preprocessing, dan model penelitian.

## 5. Target Users

### Primary User — Pengguna umum

Orang yang ingin mencoba estimasi kategori durasi resep berdasarkan bahan makanan dan instruksi memasak.

Kebutuhan:

- Input resep yang sederhana.
- Hasil klasifikasi yang mudah dipahami.
- Penjelasan ketika model menghasilkan prediksi berbeda.
- Informasi batas kemampuan sistem.

### Secondary User — Peneliti dan mahasiswa

Pengguna yang ingin mempelajari implementasi NLP, BiLSTM, IndoBERT, dan TF-IDF dalam klasifikasi teks resep.

Kebutuhan:

- Perbandingan model.
- Distribusi probabilitas kelas.
- Hasil pengujian aktual.
- Visualisasi eksperimen.
- Informasi metodologi dan reproducibility.

### Tertiary User — Dosen dan reviewer

Pengguna yang ingin meninjau kualitas implementasi penelitian.

Kebutuhan:

- Hasil eksperimen yang dapat ditelusuri.
- Pemisahan hasil validation dan held-out testing.
- Penjelasan metode dan keterbatasan.
- Implementasi model yang tidak menggunakan dummy data.
- Dokumentasi pengujian software.

## 6. Product Scope

### In Scope — MVP

- Landing Page.
- Recipe Analyzer.
- Individual model prediction.
- Three-model comparison.
- Class probability distribution.
- Inference latency.
- Research Dashboard.
- Research Methodology.
- Research Limitations.
- Responsive desktop, tablet, dan mobile.
- Local CPU inference.

### Out of Scope

Jangan menambahkan fitur berikut pada MVP:

- Login dan registrasi.
- User management.
- Database.
- Payment gateway.
- Recipe generation.
- AI chatbot.
- Meal planner.
- Nutrition calculator.
- Food recommendation engine.
- Social sharing platform.
- Image recognition.
- External generative AI integration.
- Training ulang model.
- Gamification.
- Dark mode apabila tidak memiliki kebutuhan yang jelas.

Prioritaskan kualitas fitur inti daripada jumlah fitur.

## 7. Classification Categories

Gunakan label mapping asli:

| Class ID | Category | Duration |
|---|---|---|
| 0 | Fast | ≤30 menit |
| 1 | Medium | >30 hingga 60 menit |
| 2 | Slow | >60 menit |

Pertahankan istilah Fast, Medium, dan Slow agar konsisten dengan penelitian.

Tambahkan penjelasan bahasa Indonesia untuk pengguna umum.

Sistem memprediksi kategori durasi berdasarkan metadata resep yang dipelajari model, bukan mengukur waktu memasak secara langsung.

## 8. Functional Requirements

### FR-01 — Landing Page

Landing page harus:

- Menjelaskan fungsi CookTime AI.
- Menyediakan akses menuju Recipe Analyzer.
- Menampilkan pengantar singkat penelitian.
- Menjelaskan tiga kategori klasifikasi.
- Menampilkan tiga model yang digunakan.
- Menyediakan navigasi menuju Research Dashboard dan Methodology.

Landing page tidak boleh menampilkan testimonial, jumlah pengguna, rating, logo partner, atau klaim keberhasilan yang tidak memiliki sumber.

### FR-02 — Recipe Input

Pengguna dapat memasukkan:

- Nama resep, opsional dan hanya untuk tampilan.
- Daftar bahan makanan.
- Instruksi memasak.

Nama resep tidak boleh digunakan sebagai input model apabila memang tidak digunakan dalam penelitian.

Bahan dan instruksi menggunakan textarea yang nyaman untuk teks panjang.

Sediakan:

- Label input.
- Placeholder yang natural.
- Character counter jika berguna.
- Reset form.
- Contoh resep orisinal yang tidak diambil dari testing set.

Validasi input kosong, whitespace-only, Unicode, dan batas panjang yang telah ditetapkan.

### FR-03 — Model Selection

Pengguna dapat memilih:

- TF-IDF + Logistic Regression.
- BiLSTM.
- IndoBERT.
- Bandingkan semua model.

Mode perbandingan menjadi pilihan awal yang direkomendasikan.

Jika keterbatasan CPU menyebabkan mode semua model terlalu lambat, pertahankan pilihan inferensi individual tanpa menghilangkan fungsi perbandingan.

### FR-04 — Prediction

Ketika pengguna menekan tombol Analisis Resep:

1. Frontend melakukan validasi dasar.
2. Backend menerima input.
3. Backend menjalankan preprocessing asli.
4. Model yang dipilih menjalankan inference.
5. Sistem mengembalikan prediksi aktual.
6. Frontend menampilkan hasil.

Jangan melakukan training, fitting, atau perubahan bobot selama inferensi.

### FR-05 — Prediction Result

Setiap model harus menampilkan:

- Nama model.
- Predicted class.
- Rentang kategori durasi.
- Probabilitas Fast.
- Probabilitas Medium.
- Probabilitas Slow.
- Waktu inferensi.
- Status keberhasilan model.

Probabilitas berasal dari pipeline model yang sebenarnya.

Jangan menyebut probabilitas sebagai tingkat akurasi atau calibrated confidence.

Probabilitas yang tinggi bukan jaminan bahwa prediksi benar.

### FR-06 — Model Comparison

Mode comparison menampilkan hasil ketiga model dalam satu tampilan.

Jika ketiga model menghasilkan prediksi berbeda, tampilkan informasi bahwa masing-masing pendekatan dapat menghasilkan klasifikasi berbeda.

Jangan menciptakan consensus prediction, majority voting, weighted ensemble, atau rekomendasi kelas akhir karena metode tersebut tidak termasuk eksperimen penelitian.

Jangan mengklaim salah satu model benar pada resep baru yang tidak memiliki ground truth.

### FR-07 — Research Dashboard

Dashboard harus menggunakan data aktual dari CookTime_Final_Research_Results.zip.

Tampilkan:

1. Dataset overview.
2. Final model performance.
3. Per-class evaluation.
4. Confusion matrices.
5. Input ablation study.
6. Temporal robustness.
7. Prediction flip analysis.
8. Bootstrap confidence intervals.
9. Ordinal error analysis.
10. Computational efficiency.

Gunakan held-out testing sebagai tampilan utama.

Apabila validation results tersedia, berikan pemisahan atau filter yang jelas.

Jangan mencampurkan validation dan testing tanpa label.

### FR-08 — Research Methodology

Halaman metodologi memuat:

- Latar belakang penelitian.
- Research questions.
- Dataset dan class distribution.
- Group-aware splitting.
- Preprocessing.
- BiLSTM architecture.
- IndoBERT architecture.
- TF-IDF baseline.
- Experimental scenarios.
- Evaluation metrics.
- Paired recipe-group bootstrap.
- Research limitations.

Seluruh penjelasan harus berasal dari notebook dan hasil penelitian aktual.

### FR-09 — Error Handling

Sistem harus menyediakan tampilan yang jelas untuk:

- Backend unavailable.
- Model not available.
- Model loading failure.
- Invalid input.
- Inference timeout.
- Partial model failure.
- Unexpected server error.

Jika satu model gagal, hasil model lain yang berhasil tetap dapat ditampilkan dengan status yang benar.

Jangan menampilkan dummy prediction ketika terjadi error.

### FR-10 — Privacy

- Jangan menyimpan resep yang dimasukkan pengguna secara permanen.
- Jangan mengirim resep pengguna ke external AI API.
- Hindari logging teks resep lengkap.
- Jangan menyediakan public endpoint untuk mengakses raw dataset atau checkpoint.

## 9. User Stories & Acceptance Criteria

### US-01 — Analyze a Recipe

Sebagai pengguna umum, saya ingin memasukkan bahan dan instruksi agar dapat mengetahui prediksi kategori durasi resep.

Acceptance criteria:

- Pengguna dapat mengisi bahan dan instruksi.
- Form kosong tidak dapat dikirim.
- Loading state muncul ketika request berjalan.
- Hasil berasal dari model yang sebenarnya.
- Prediksi menampilkan kategori dan rentang durasi.

### US-02 — Compare Models

Sebagai mahasiswa, saya ingin membandingkan hasil model agar dapat memahami perbedaan pendekatan klasifikasi.

Acceptance criteria:

- Ketiga model dapat dipilih.
- Probabilitas berasal dari inferensi aktual.
- Perbedaan prediksi terlihat jelas.
- Tidak terdapat hasil voting atau ensemble yang tidak diuji.

### US-03 — Explore Research Results

Sebagai peneliti, saya ingin melihat hasil pengujian model agar dapat memahami performa dan keterbatasannya.

Acceptance criteria:

- Data berasal dari arsip penelitian.
- Angka sesuai CSV sumber.
- Grafik memiliki label dan satuan.
- Validation dan testing dibedakan.
- Hasil rata-rata tiga seed dibedakan dari model deployment seed 42.

### US-04 — Review Scientific Methodology

Sebagai dosen atau reviewer, saya ingin melihat metodologi agar dapat meninjau dasar ilmiah aplikasi.

Acceptance criteria:

- Research questions tersedia.
- Dataset partition dijelaskan.
- Experimental scenarios terdokumentasi.
- Keterbatasan penelitian tersedia.
- Tidak terdapat klaim superioritas statistik yang tidak didukung.

## 10. Feature Prioritization

### P0 — Must Have

- Model loading.
- Preprocessing equivalence.
- Actual inference.
- Recipe input.
- Prediction result.
- Error handling.
- Research data integration.
- Responsive layout.

### P1 — Should Have

- Model comparison.
- Probability visualization.
- Research charts.
- Methodology page.
- Example recipes.
- Model latency information.
- Accessible navigation.

### P2 — Nice to Have

- Export prediction result.
- Shareable research summary.
- Interactive chart filters.
- Additional educational explanations.

Jangan mengerjakan P2 sebelum seluruh P0 dan P1 yang relevan berfungsi.

## 11. Non-Functional Requirements

### Performance

- Load model satu kali dan gunakan kembali.
- Hindari pemuatan ulang IndoBERT pada setiap request.
- Gunakan lazy loading apabila diperlukan.
- Ukur latency aktual pada environment deployment.
- Jangan menjanjikan latency tertentu sebelum pengujian CPU.
- Hindari JavaScript bundle yang terlalu besar.

### Reliability

- Jangan mengubah model penelitian.
- Sediakan health check backend.
- Tangani partial inference failure.
- Pastikan hasil prediksi tidak tertukar akibat concurrent requests.

### Accessibility

Targetkan WCAG 2.2 Level AA pada komponen yang relevan.

- Keyboard navigation.
- Visible focus indicator.
- Accessible form labels.
- Text contrast yang memadai.
- Alternative text.
- Accessible error messages.
- Jangan menyampaikan makna hanya melalui warna.

### Compatibility

- Windows.
- CPU inference.
- Modern desktop browsers.
- Mobile browsers.
- Responsive viewport minimal 360px.

### Maintainability

- Modular code.
- Shared design tokens.
- Typed API contracts.
- Dependency version documentation.
- Reusable components yang memiliki fungsi nyata.

## 12. Success Metrics

Gunakan metrik keberhasilan software yang dapat diverifikasi, bukan metrik bisnis fiktif.

- Ketiga model berhasil dimuat.
- Seluruh checkpoint dan manifest lolos checksum.
- Preprocessing konsisten dengan notebook.
- Prediction agreement diuji menggunakan validation set.
- Perbedaan CPU terhadap hasil referensi dicatat secara transparan.
- Seluruh angka dashboard konsisten dengan data penelitian.
- Seluruh fitur P0 lolos pengujian.
- Tidak terdapat error kritis pada alur utama.
- Tidak terdapat horizontal overflow pada viewport yang diuji.
- Pengguna dapat menyelesaikan analisis resep tanpa bantuan teknis.

Jangan mengklaim tingkat kepuasan pengguna apabila belum dilakukan usability testing.

## Lampiran identitas visual

Identitas visual CookTime AI menggunakan **Burgundy Maroon** dengan latar **Warm Cream** dan aksen **Muted Gold**. Konsepnya tetap **Modern Culinary Editorial × Scientific Research Platform** dengan Fraunces untuk heading editorial dan Manrope untuk antarmuka. Gunakan [UI/UX Design Direction](UI_UX_DIRECTION.md) untuk arahan per halaman dan [Design System](DESIGN_SYSTEM.md) untuk aturan penerapan [token desain](DESIGN_TOKENS.json). [Wireframe](WIREFRAMES.md) dan [referensi visual](VISUAL_REFERENCES.md) melengkapi spesifikasi.
