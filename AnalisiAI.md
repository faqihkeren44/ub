# TUGAS: ANALISIS SELURUH SOURCE CODE DAN PEMBUATAN README.md

Bertindaklah sebagai Senior Software Engineer, System Analyst, Software Architect, dan Technical Writer.

Saya ingin kamu menganalisis seluruh source code aplikasi koperasi ini dan membuat satu dokumentasi lengkap bernama `README.md` di root directory project.

Dokumentasi akan digunakan sebagai bahan laporan dan referensi teknis untuk pihak koperasi, dosen/kampus, dan perusahaan. Gunakan bahasa Indonesia formal, profesional, sistematis, dan mudah dipahami.

## 1. ATURAN PEMERIKSAAN

- Periksa seluruh folder dan subfolder project.
- Pahami fungsi setiap modul dan hubungan antarbagian sistem.
- Fokus pada implementasi aktual, bukan asumsi.
- Jangan melewatkan fungsi, proses bisnis, maupun modul penting.
- Jangan hanya membaca file utama. Telusuri implementasi kode yang saling berkaitan.
- Jika informasi tidak ditemukan atau tidak dapat dipastikan, nyatakan secara jujur.
- Jangan mengarang fitur, teknologi, ataupun mekanisme sistem.

**File dan folder yang TIDAK BOLEH diperiksa:**
- Seluruh file `.env`.
- Seluruh file `.md`.
- Seluruh file `.txt`.
- Seluruh file `.pdf`.
- Seluruh file `.xlsx`.
- Seluruh file `.csv`.
- Seluruh file `.gitignore`.
- Folder dependency, cache, dan hasil build yang tidak relevan.

## 2. RUANG LINGKUP ANALISIS

Analisis secara mendalam:

1. **Gambaran umum aplikasi:** tujuan, fungsi, ruang lingkup, dan permasalahan yang diselesaikan.
2. **Teknologi:** bahasa pemrograman, framework, library, dependency, dan teknologi pendukung yang benar-benar digunakan.
3. **Struktur project:** fungsi folder, file, modul, dan keterkaitan antarfile.
4. **Arsitektur sistem:** struktur frontend, backend, service, controller, model, routing, middleware, dan komponen lainnya jika tersedia.
5. **Fitur dan modul:** seluruh fitur aplikasi, fungsi, tujuan, proses kerja, input, output, dan keterkaitannya.
6. **Proses bisnis koperasi:** alur pengelolaan anggota, simpanan, pinjaman, angsuran, transaksi, laporan, dan proses lainnya sesuai implementasi aktual.
7. **Database:** jenis database, tabel, kolom, tipe data, primary key, foreign key, relasi, migration, dan fungsi setiap tabel.
8. **Backend dan API:** endpoint, method, controller, service, validasi, autentikasi, otorisasi, dan mekanisme pemrosesan data.
9. **Frontend:** teknologi, struktur halaman, fungsi komponen, pengelolaan data, dan komunikasi dengan backend. Fokus pada aspek fungsional, bukan desain visual.
10. **Keamanan:** mekanisme autentikasi, pengelolaan hak akses, password, validasi input, dan perlindungan data yang benar-benar diimplementasikan.
11. **Konfigurasi dan penggunaan:** kebutuhan software, dependency, konfigurasi, serta cara menjalankan aplikasi berdasarkan file konfigurasi aktual.
12. **Evaluasi sistem:** kelebihan, keterbatasan, kondisi implementasi fitur, dan rekomendasi pengembangan.

Semua fitur harus ditemukan melalui pemeriksaan source code. Jangan menganggap fitur tersedia hanya berdasarkan nama file atau nama menu.

## 3. STRUKTUR README.md

Susun dokumentasi dengan struktur:

1. Judul dan deskripsi project.
2. Latar belakang dan tujuan.
3. Ruang lingkup dan gambaran umum sistem.
4. Teknologi yang digunakan.
5. Arsitektur aplikasi.
6. Struktur direktori dan penjelasan file penting.
7. Penjelasan seluruh fitur dan modul.
8. Aktor dan hak akses.
9. Alur proses bisnis.
10. Dokumentasi backend dan API.
11. Dokumentasi frontend.
12. Struktur dan relasi database.
13. Mekanisme keamanan.
14. Konfigurasi dan cara menjalankan aplikasi.
15. Evaluasi kelebihan dan keterbatasan sistem.
16. Rekomendasi pengembangan.
17. Kesimpulan.

Sesuaikan dan perluas bagian yang diperlukan berdasarkan kondisi project.

## 4. STANDAR PENULISAN

- Jelaskan sistem secara menyeluruh dan detail.
- Gunakan bahasa Indonesia formal dan profesional.
- Jelaskan fungsi dan hubungan antarfile, bukan sekadar menyebutkan nama file.
- Gunakan tabel jika membantu menjelaskan informasi teknis.
- Sertakan referensi path file source code yang mendukung penjelasan.
- Jelaskan proses bisnis dan mekanisme sistem secara berurutan.
- Hindari pengulangan dan penjelasan yang tidak relevan.
- Jangan menampilkan password, token, API key, atau informasi sensitif.
- Bedakan fitur yang sudah diimplementasikan, parsial, dan belum tersedia.
- Pastikan seluruh penjelasan sesuai dengan source code aktual.

## 5. BATASAN PEKERJAAN

- Jangan mengubah source code.
- Jangan menghapus atau memindahkan file.
- Jangan melakukan refactoring.
- Jangan menjalankan pengujian aplikasi.
- Jangan melakukan deployment.
- Jangan membuat gambar, diagram, visualisasi, atau file dokumentasi tambahan.
- Jangan menggunakan Mermaid.js atau tools visualisasi lainnya.
- Jangan membaca file yang sudah dikecualikan.
- Jangan membuat file selain `README.md` di root project.

## 6. HASIL AKHIR

Buat satu file `README.md` yang menjadi dokumentasi utama dan terlengkap mengenai aplikasi koperasi ini.

Pastikan dokumentasi mencakup keseluruhan sistem, mulai dari struktur kode, teknologi, arsitektur, fitur, proses bisnis, backend, frontend, database, hingga mekanisme keamanan.

Dokumentasi harus dapat dipahami oleh developer lain maupun pihak nonteknis yang ingin memahami sistem secara menyeluruh.

Sebelum menyelesaikan pekerjaan, lakukan pemeriksaan ulang terhadap isi README dan pastikan tidak ada informasi yang dibuat-buat.

Setelah selesai, berikan ringkasan singkat mengenai cakupan source code yang berhasil dianalisis dan lokasi README.md.

**Prioritaskan akurasi, kelengkapan, dan pemahaman mendalam terhadap seluruh source code daripada panjangnya penjelasan.**