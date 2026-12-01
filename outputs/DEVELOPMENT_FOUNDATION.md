# CookTime AI Development Foundation

Fase 1 menyiapkan aturan kerja, perlindungan berkas Git, strategi dependensi, dan kriteria verifikasi. Aturan untuk coding agent ada di `AGENTS.md` pada root workspace. Status lingkungan dicatat pada 28 November 2026. Fase 2 menunggu UI/UX Design Direction dari pemilik proyek.

## Available Skills

| Area | Skill dan alat yang tersedia |
|---|---|
| UI dan aksesibilitas | Anti-Slop 3.2.33 dengan modul code, copywriting, human, layoutmobile, dan UI. Modern Web Guidance 1.0.2, Web Design Guidelines, Vercel React Best Practices, serta integrasi Figma bila brief memakai Figma. |
| Rekayasa | Ponytail 5.3.3 dan Ponytail Review. Keluarga yang dimaksud dengan “Martopocok” tersedia sebagai Matt Pocock 1.3.2, termasuk `codebase-design`, `diagnosing-bugs`, `code-review`, `tdd`, `research`, dan `writing-for-agents`. |
| Workflow dan QA | Superpowers 7.0.1 menyediakan brainstorming, writing-plans, systematic-debugging, test-driven-development, dan verification-before-completion. Computer Use dan browser automation tersedia sebagai alat Codex. |
| Teks dan riset | Clean User-Facing Text, Remove AI Marks, Writing Guidelines, Scientific Writing, ARS-Codex, APA7, Literature Review, dan Zotero. Remove AI Marks hanya relevan untuk pembersihan karakter atau format yang memang diminta, dengan pengungkapan AI dan provenance tetap dipertahankan. |
| Digunakan pada fase ini | Writing-for-agents untuk struktur aturan agent, brainstorming untuk batas tugas, verification-before-completion untuk pemeriksaan, dan panduan penulisan write-page untuk laporan Markdown lokal. Skill UI, coding, dan E2E di atas dicatat untuk fase yang relevan. |

### MCP dan alat sesi

- Namespace MCP yang diekspos mencakup Figma, Google Drive, Search Service, Sites, ChatGPT Space, Codex Document Control, Artifact Session, dan Node REPL. Namespace lain yang terdeteksi ialah Gmail, Google Calendar, Google Contacts, Plugin Management, Safety Settings, Work Pets, dan Hotline. Ketersediaan schema alat tidak membuktikan akses ke setiap akun atau berkas.
- Alat bawaan yang relevan mencakup PowerShell melalui shell, `apply_patch`, browser automation lewat Unified Computer Use, serta web search. Aset OneDrive lokal menjadi sumber audit ini. Konektor Drive pada audit sebelumnya memiliki batas unduh 256 MiB, di bawah ukuran bundle model 442,82 MiB.
- CLI yang berhasil dijalankan mencakup PowerShell **7.6.9**, Node.js **24.21.0 x64**, npm **11.19.0**, Git **2.46.0.windows.1**, ripgrep **15.2.0**, dan VS Code **1.147.0**. Chrome dan Edge terdeteksi. Workspace belum menjadi repositori Git.
- Inventaris lokal menemukan **157 berkas SKILL.md** di tiga root skill/cache. Angka itu mencakup salinan dan entri cache yang tidak terdaftar sebagai skill aktif. Aktivasi mengikuti katalog sesi dan instruksi asli skill.

<details>
<summary>Indeks keluarga skill yang tersedia di katalog sesi</summary>

- **Sistem dan penulisan:** imagegen, openai-docs, skill-creator, skill-installer, find-skills, Clean User-Facing Text, Remove AI Marks, Writing Guidelines, dan Computer Use.
- **UI dan web:** enam skill Anti-Slop, Modern Web Guidance, Chrome Extensions, Web Design Guidelines, Vercel React Best Practices, Vercel Composition Patterns, React View Transitions, React Native, Vercel Optimize, Vercel CLI with Tokens, Deploy to Vercel, Sites, Sites Remix, dan Visualize.
- **Figma:** 3D Transforms, Code Connect, Code Workflows, Design to Code, Create New File, Generate Design, Generate Diagram, Generate Library, Generative Plugins, Implement Motion, Shaders, Spec, SwiftUI, Use, Use FigJam, Use Motion, Use Slides, dan Weave Workflows.
- **Matt Pocock:** code-review, codebase-design, diagnosing-bugs, domain-modeling, grilling, pr, prototype, research, tdd, wizard, dan writing-for-agents.
- **Ponytail:** ponytail, audit, debt, gain, help, dan review.
- **Superpowers:** brainstorming, diagnosing-superpowers, dispatching-parallel-agents, executing-plans, finishing-a-development-branch, receiving-code-review, requesting-code-review, subagent-driven-development, systematic-debugging, test-driven-development, using-git-worktrees, using-superpowers, verification-before-completion, writing-plans, dan writing-skills.
- **Riset dan artefak:** APA7, ARS-Codex, Literature Review, Scientific Writing, Zotero, Documents, PDF, Presentations, Spreadsheets, Excel Live Control, dan Template Creator.
- **Aplikasi:** Google Drive, Google Drive Comments, Google Docs, Google Sheets, Google Slides, Pages Write Page, Maintain Space, Manage Schedules, Organize Space, Plugin Management, serta Work Pets Create Pet, Pets, dan Update Pet.

</details>

## Missing Skills

| Yang dicari | Status dan jalur kerja |
|---|---|
| Frontend Design dan UI/UX Pro Max | Skill dengan nama tersebut tidak ditemukan. Gunakan brief UI/UX pengguna, Anti-Slop, Modern Web Guidance, serta Figma jika dibutuhkan. |
| Context7 | Skill dan MCP tidak terdeteksi. Gunakan dokumentasi resmi yang sesuai dengan versi yang dipasang. |
| Clean Code dan Security Review | Skill mandiri dengan kedua nama tersebut tidak ditemukan. Codex Security ditawarkan sebagai plugin tambahan dan belum terpasang. Gunakan Ponytail dan review kode, lalu lakukan review defensif atas validasi input, penanganan error, artefak, dan dependensi. |
| Playwright, Vitest, React Testing Library, dan axe | Modul proyek tidak terdeteksi. Playwright MCP dan cache browser Playwright juga tidak ditemukan. Chrome, Edge, dan alat browser Codex tersedia. Pemasangan tool tes menunggu fase implementasi yang relevan. |
| RTK dan uv | Keduanya terdeteksi sebagai tautan WinGet. Target executable menolak eksekusi dari sesi ini. Gunakan perintah PowerShell biasa dan `rg` untuk pekerjaan saat ini. |

## Recommended Skill Usage dan Development Roadmap

| Fase | Skill dan alat terpilih | Kriteria selesai |
|---|---|---|
| 0 · Research Asset Audit | PowerShell, inspeksi ZIP/notebook, SHA-256 | Artefak, sumber preprocessing dan dashboard, serta perbedaan split terdokumentasi. Selesai. |
| 1 · Development Foundation | Writing-for-agents, verifikasi lingkungan, verification-before-completion | Aturan agent, pola ignore, kriteria fase, dan risiko tercatat. |
| 2 · UI/UX Design | Brainstorming, Anti-Slop UI/human/layoutmobile, Modern Web Guidance bila menggunakan teknologi web, dan Figma bila brief memerlukannya | Arah visual, hierarki halaman, tata letak responsif, fokus, dan state interaksi menanggapi brief pengguna. |
| 3 · System Architecture | Writing-plans, Ponytail, Matt Pocock codebase-design bila perlu menilai batas modul | Kontrak API, strategi pemuatan model, data dashboard, dan batas tanggung jawab siap dipakai. |
| 4 · Backend Implementation | TDD, Ponytail, systematic-debugging jika ada kegagalan, Pytest | Bundle asli termuat di CPU, preprocessing cocok, dan hasil validasi serta failure paths tercatat. |
| 5 · Frontend Implementation | Modern Web Guidance, Anti-Slop, Vercel React Best Practices, Clean User-Facing Text bila memoles copy, dan Vitest/React Testing Library | Landing Page, Recipe Analyzer, Model Comparison, Research Dashboard, dan About Research dapat diakses. |
| 6 · Integration & Testing | Pytest, Vitest, React Testing Library, Playwright, dan browser automation | Alur E2E menghasilkan prediksi aktual. Bukti viewport, keyboard, dan konsistensi data tersedia. |
| 7 · Final Quality Review | Ponytail Review, Web Design Guidelines, Anti-Slop review, verification-before-completion, dan Scientific Writing untuk klaim penelitian | Build, tes, aksesibilitas, keamanan defensif, kinerja, integritas data, dan dokumentasi ditinjau dengan hasil aktual. |

## Development Rules

`AGENTS.md` menjadi sumber aturan utama. `.gitignore` disiapkan untuk lingkungan virtual, dependensi Node, cache, hasil build dan tes, secret, model, aset penelitian, serta data resep privat. Struktur awal saat implementasi adalah `frontend/`, `backend/`, dan `research_data/`, dengan artefak privat di luar Git. Simpan panduan menjalankan aplikasi di README, keputusan arsitektur di `docs/ARCHITECTURE.md`, bukti integrasi model di `docs/MODEL_INTEGRATION.md`, dan hasil aktual di `docs/TESTING_REPORT.md` setelah masing-masing tersedia. Laporan ini memegang status dan konteks awal untuk menghindari dokumen yang mengulang informasi.

## Dependency Strategy

- **Backend.** Acuan Colab menggunakan Python **3.13.16**. Target awal ialah CPython **3.13 x64** di virtual environment Windows. Gunakan build **`torch==2.14.1+cpu`** sebagai kandidat pengganti build Colab **`2.14.1+cu130`**. Wheel CPython 3.13 Windows x64 tercantum di indeks resmi. Kesesuaian paket secara bersama dan hasil model tetap perlu verifikasi runtime. [Indeks wheel resmi PyTorch](https://download.pytorch.org/whl/torch/)
- **Pin dari bundle.** `environment_requirements.txt` memuat `transformers==5.22.1`, `tokenizers==0.23.3`, `safetensors==0.8.0`, `scikit-learn==1.6.1`, `numpy==2.4.6`, `pandas==2.2.3`, dan `joblib==1.6.0`. Pada fase backend, periksa resolver, wheel paket transitif seperti SciPy yang tidak tercantum, serta impor dan deserialisasi sebelum mengunci versi aktual. Pertahankan versi scikit-learn yang menghasilkan pipeline. [Dokumentasi persistensi scikit-learn](https://scikit-learn.org/stable/model_persistence.html)
- **Frontend.** Node.js 24 x64 sudah dapat dijalankan. Gunakan stack yang ditetapkan, periksa engine range dan peer dependencies dari versi paket yang dipilih, lalu simpan lockfile npm. Panduan saat ini mencantumkan syarat Node untuk Vite dan dukungan Node 24 serta Windows 11+ untuk Playwright. [Dokumentasi Vite](https://vite.dev/guide/) · [Persyaratan Playwright](https://playwright.dev/docs/intro#system-requirements)

## Token Efficiency Strategy

Gunakan `rg --files` untuk inventaris dan `rg -n` untuk simbol, referensi, serta tempat pemanggilan. Baca sel, entri ZIP, atau bagian file yang menjawab pertanyaan. Gabungkan pemeriksaan independen, ringkas keluaran rutin, dan pertahankan exit code serta pesan error. Ikuti `RTK.md` ketika RTK dapat berjalan. Simpan keputusan berumur panjang di dokumen yang relevan dan gunakan tautan dari `AGENTS.md`.

## Scientific Integrity Strategy

- Ulang verifikasi menghasilkan **8/8** hash dataset, **53/53** hash hasil eksperimen, dan **13/13** hash bundle model. Kedua notebook hadir. Audit sebelumnya menemukan **1.400** resep, **1.213** grup tanpa tumpang tindih antarsplit, serta **991/206/203** baris untuk train/validation/test. Hash ketiga split cocok dengan protokol terkunci.
- Dataset, notebook, dan bundle menentukan kontrak input dan artefak inferensi E3. Validasi harus menggunakan pipeline, arsitektur, vocabulary, tokenizer, bobot, dan seed deployment yang asli. Tetapkan definisi kelas sebagai `0 < durasi ≤ 30`, `30 < durasi ≤ 60`, dan `durasi > 60 menit`. Hasil merujuk pada kategori durasi metadata.
- Dashboard memakai hasil final. Contoh sumber utama ialah `final_testing/final_test_summary.csv` untuk ablation held-out, `baseline_test_results.csv` dalam folder yang sama untuk baseline, dan `paired_group_bootstrap_results.csv` di `final_testing/statistical_analysis/`. Tandai split dan cakupan seed pada tiap tampilan. TF-IDF memiliki Macro F1 E3 tertinggi secara deskriptif **0,5366**, dan seluruh **19 interval bootstrap 95%** mencakup nol. Ungkapkan batas anotasi berbantuan AI, generalisasi eksternal, serta perangkat benchmark. Distribusi publik aset privat menunggu verifikasi lisensi.

## Testing Strategy

1. **Artefak dan preprocessing.** Verifikasi checksum sebelum loading. Cocokkan format E3 dan pembersihan terhadap fixture, termasuk Unicode, whitespace, dan karakter tak terlihat. Uji tokenisasi, vocabulary, unknown token, padding, limit 351/384, urutan kelas, bentuk logits, dan distribusi probabilitas. Gunakan Pytest/TDD untuk jalur kritis.
2. **Kesetaraan CPU/Colab.** Gunakan 206 resep validasi dan cocokkan `id` dengan data E3 seed 42 di `robustness_validation/validation_predictions.csv`. Entri itu berisi **206 label BiLSTM dan 206 label IndoBERT** untuk perbandingan. TF-IDF memiliki angka agreement agregat **100%** di `export_validation.csv`, tanpa referensi label per resep pada arsip yang diperiksa. Untuk memverifikasi kesetaraan label per resep TF-IDF, perlukan snapshot prediksi Colab yang tepercaya atau pembanding Colab dengan artefak yang sama dan tanpa training. Bandingkan probabilitas lintas lingkungan jika referensinya tersedia, dengan toleransi terdokumentasi. Catat seluruh selisih.
3. **Backend.** Uji input valid, kosong, whitespace-only, panjang, Unicode, model tak dikenal, kegagalan loading/inferensi, schema respons, dan request bersamaan. Periksa satu kali inisialisasi serta pesan error yang aman.
4. **Frontend dan E2E.** Uji submit, pencegahan submit ganda, loading, error, tampilan prediksi/perbandingan, navigasi, serta kesesuaian angka dan label grafik. Jalankan Playwright pada viewport ponsel, tablet, dan desktop, periksa keyboard/fokus dan aksesibilitas, serta lakukan satu alur lengkap dengan backend dan model asli. Gunakan regresi visual bila baseline stabil tersedia.
5. **Bukti penyelesaian.** Rekam command, versi runtime, exit code, hasil terukur, dan kegagalan yang masih terbuka. Build dan tes produk menunggu implementasi.

## Current Blockers dan Risiko

| Temuan | Dampak dan mitigasi |
|---|---|
| UI/UX Design Direction belum diterima | Fase 2 menunggu brief. Arah visual dan design system belum diputuskan. |
| `py -0p` melaporkan “No installed Pythons found”. Target uv tidak dapat dijalankan dari sesi ini | ML runtime dan virtual environment Windows belum dapat diuji. Fase backend membutuhkan interpreter CPython yang dapat diakses dan pengecekan instalasi pada host tersebut. |
| `_num_labels: 5` di config IndoBERT, tetapi pemetaan dan bobot classifier menunjukkan tiga kelas | Saat memuat bundle, verifikasi tiga logits dalam urutan label yang benar, bobot classifier termuat, dan prediksi sesuai referensi. Pertahankan artefak asli jika ada perbedaan. |
| Referensi Colab TF-IDF per resep dan probabilitas referensi belum ditemukan | Kesetaraan label per resep TF-IDF dan kesetaraan probabilitas lintas lingkungan masih terbuka. |
| Bobot IndoBERT FP32 sekitar 474,7 MiB | Mulai pengukuran dengan satu worker. Ukur RAM, startup, dan inferensi CPU secara terpisah sebelum menambah worker. Benchmark T4 dan CPU perlu label perangkat serta batch size. |
| File dashboard memuat data validasi dan held-out serta teks resep per kasus | Batasi input dashboard ke agregat yang asal, split, skenario, dan seed-nya diketahui. Verifikasi lisensi sebelum memublikasikan dataset, resep, atau model. |
| Git tersedia dan root belum diinisialisasi. Perangkat tes proyek belum terpasang | Fase fondasi menyediakan aturan ignore. Inisialisasi repositori dan pemasangan toolchain tes mengikuti fase implementasi. |
