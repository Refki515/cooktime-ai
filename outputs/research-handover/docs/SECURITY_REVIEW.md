# Tinjauan keamanan lokal CookTime AI

Tinjauan berlaku untuk prototipe yang berjalan pada loopback Windows. Cakupannya meliputi integritas artefak, validasi pada batas API, respons error, isolasi berkas privat, dan bukti audit dependensi yang tersedia.

| Kontrol | Implementasi yang diperiksa | Cakupan bukti |
|---|---|---|
| Integritas artefak | Loader memeriksa manifest bundle model asli dan hash entri yang dipakai sebelum deserialisasi. BiLSTM memakai `weights_only=True`. IndoBERT memakai safetensors dan tokenizer lokal. Joblib hanya layak digunakan dari bundle asli tepercaya. | Verifikasi ulang mencakup 13 entri model, 8 entri dataset, dan 53 entri arsip hasil. [Log checksum](../evidence/verification/asset-checksums.txt) |
| Ekstraksi ZIP | Pipeline persiapan menolak entri yang dapat keluar dari direktori tujuan, nama perangkat Windows, alternate data stream dan ketidakcocokan hash. | Suite `backend/tests/test_assets.py`. |
| Input dan kapasitas | API mewajibkan JSON dan tipe field yang tepat. Batas body 512 KiB diterapkan saat streaming. ID model harus terdaftar dan unik. Satu slot inferensi per proses membatasi pekerjaan aktif. | Tes API mencakup 400/413/422/429. Benchmark historis mengamati satu 200 dan dua 429 untuk tiga permintaan serentak. |
| Akses browser dan berkas privat | API mengizinkan origin CORS yang eksplisit. Pengujian menggunakan koneksi loopback. Jalur riset menyajikan agregat, sedangkan rute privat yang diperiksa mengembalikan 404. | Tes CORS dan rute privat pada `backend/tests/test_api.py`. CORS mengatur akses browser berdasarkan origin. |
| Paparan pesan error | Respons memuat kode dan detail bidang yang aman. Implementasi mencatat ID dan tipe exception untuk kegagalan tak terduga. | Uji kegagalan load dan inferensi terkontrol memeriksa 503 dan 500 tanpa traceback atau teks resep di respons. |
| Tampilan input | Laporan Phase 08 mencatat pemeriksaan escaping teks pada skenario input browser. | Bukti historis hanya berlaku untuk skenario yang dilaporkan. |

Pada 29 November 2026 WIB, Pytest serah terima menyelesaikan 37 tes dan 16 subtest dengan exit `0`, termasuk kontrol aset, API dan rute privat di atas. Jalur model gagal dan skenario kapasitas diuji secara terkontrol. Uji preflight langsung ke API loopback port 8000 mencatat HTTP 200 dengan header izin untuk origin `http://127.0.0.1:5173`. Origin yang berada di luar daftar izin menerima HTTP 400 tanpa `Access-Control-Allow-Origin`. [Log Pytest](../evidence/verification/backend-tests.txt) · [Log preflight](../evidence/verification/browser-navigation.txt)

## Audit dependensi historis

Audit awal mencatat advisory untuk Pytest 9.0.2. Dependensi pengujian dipindahkan ke 9.0.3. Pemindaian ulang historis pada 54 paket Python dan hasil audit npm yang disimpan melaporkan nol advisory pada saat masing-masing pemindaian. Angka tersebut menggambarkan paket dan waktu audit yang tercatat. [Bukti audit Python historis](../evidence/historical/python-dependency-audit.json) · [Bukti audit npm historis](../evidence/historical/npm-audit.json)

Dataset, teks resep mentah, checkpoint, dan referensi per resep merupakan bahan penelitian dengan akses lokal. Bukti yang diserahkan untuk keperluan riset memakai agregat dan resep demonstrasi orisinal. Publikasi ulang bahan yang aksesnya terbatas memerlukan verifikasi lisensi serta izin pemilik aset. [Audit integritas ilmiah](SCIENTIFIC_INTEGRITY_AUDIT.md)
