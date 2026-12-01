# Tinjauan keamanan lokal CookTime AI

| Kontrol yang diperiksa | Hasil |
|---|---|
| Integritas artefak | 74 hash arsip diverifikasi. Loader model memeriksa manifest bundle asli dan hash entri model yang dipakai sebelum deserialisasi. |
| Ekstraksi ZIP | Pengujian menolak entri parent path, drive absolut, alternate data stream, nama perangkat Windows, dan hash yang berbeda. Direktori hasil mewarisi izin workspace. |
| Input dan beban | JSON dan tipe field divalidasi, body dibatasi 512 KiB, ID model unik, dan pengujian serentak membuktikan batas slot lewat HTTP 429. |
| Jaringan | API dan frontend diuji via loopback. Tes preflight memverifikasi origin yang diizinkan dan penolakan origin luar. Vite meneruskan request API secara same-origin. |
| Paparan dan error | Tes rute menolak akses checkpoint dan raw CSV. Respons kegagalan model menyertakan kode aman, tanpa traceback atau data input. Server dijalankan dengan access log dinonaktifkan pada pengujian. |
| Dependensi | Audit awal menemukan advisory pada pytest 9.0.2. Versi dev dipindahkan ke 9.0.3. Pemindaian ulang OSV atas 54 paket Python dan audit npm tidak mengembalikan advisory dalam hasil yang disimpan. |

Joblib membutuhkan deserialisasi artefak tepercaya. Pemilihan direktori dan sumber model hanya dapat diatur operator. Data riset API memakai agregat dengan provenance. Hasil pemeriksaan ini berlaku pada konfigurasi lokal yang diuji. [Advisory pytest](https://github.com/advisories/GHSA-6w46-j5rx-g56g) · [Bukti audit Python](../evidence/python-dependency-audit.json) · [Bukti audit npm](../evidence/npm-audit.json)
