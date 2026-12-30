# SISTEM INFORMASI KOPERASI UB MANDIRI SEJAHTERA

---

## 1. Judul dan Deskripsi Project

**Sistem Informasi Koperasi UB Mandiri Sejahtera** adalah platform berbasis web yang dirancang untuk mendigitalisasi proses tata kelola keanggotaan dan administrasi pada Koperasi Konsumen Syariah UB Mandiri Sejahtera. Sistem ini dibangun dengan pendekatan *monolithic web application* berbasis **FastAPI (Python)** dengan perenderan sisi server (Server-Side Rendering / SSR) menggunakan **Jinja2 Templates**, basis data relasional **PostgreSQL**, serta penyimpanan berkas berbasis objek menggunakan **Supabase Cloud Storage**.

Sistem menyediakan fungsi pendaftaran calon anggota secara mandiri (*online self-registration*), verifikasi berkas hukum (KTP, Kartu Keluarga, Foto Profil), persetujuan administratif (*approval workflow*) otomatis yang mencakup penomoran kartu anggota (Member ID) dan pembuatan kredensial sementara (*temporary credentials*), cetak otomatis formulir permohonan keanggotaan berbasis PDF (*PDF letterhead generator*), portal mandiri anggota (*member self-service portal*), serta utilitas impor massal data anggota berbasis Microsoft Excel dengan sistem validasi deterministik bertahap.

---

## 2. Latar Belakang dan Tujuan

### 2.1 Latar Belakang
Pengelolaan data anggota pada lembaga koperasi sering menghadapi tantangan operasional:
1. **Pencatatan Manual dan Parsial**: Penggunaan berkas fisik formulir pendaftaran rentan terhadap kehilangan dokumen, kerusakan arsip, dan duplikasi data identitas kependudukan.
2. **Penyebaran Data Spreadsheet**: Migrasi data lama dari berkas Excel ke basis data sering kali menimbulkan kesalahan struktur data, anomali tipe data (*data type mismatch*), dan inkonsistensi referensi wilayah/kelompok DKM.
3. **Kompleksitas Verifikasi Identitas**: Verifikasi fisik kartu identitas (KTP) dan Kartu Keluarga (KK) membutuhkan mekanisme pengunggahan dokumen yang aman dan terintegrasi langsung ke profil anggota.
4. **Kebutuhan Akses Mandiri Anggota**: Anggota membutuhkan transparansi terhadap status keanggotaan, kelompok binaan DKM, dan besaran simpanan wajib yang telah disepakati.

### 2.2 Tujuan Pengembangan
1. **Digitalisasi Administrasi Keanggotaan**: Menyediakan saluran pendaftaran anggota yang terintegrasi dari pra-registrasi, validasi berkas, hingga penerbitan nomor anggota resmi.
2. **Sentralisasi Basis Data Anggota**: Mengonsolidasikan seluruh data anggota ke dalam basis data relasional PostgreSQL dengan integritas data yang terjamin (*data integrity and unique constraints*).
3. **Mekanisme Otomatisasi Kredensial**: Menghasilkan ID anggota berformat standar, kata sandi sementara acak berstandar keamanan tinggi, serta hashing satu arah menggunakan bcrypt.
4. **Penerbitan Berkas Legalitas Otomatis**: Memfasilitasi pembuatan dokumen cetak fisik "Surat Permohonan Menjadi Anggota" lengkap dengan kop resmi koperasi, rincian data pemohon, klausul akad syariah, dan tanda tangan digital/fisik.
5. **Mitigasi Anomali Impor Data Massal**: Menyediakan antarmuka impor Excel yang mampu membaca, memvalidasi, mengidentifikasi duplikasi internal/eksternal, dan menampilkan pratinjau sebelum eksekusi penyimpanan ke basis data.

---

## 3. Ruang Lingkup dan Gambaran Umum Sistem

### 3.1 Ruang Lingkup Sistem
- **Manajemen Autentikasi dan Otorisasi**: Autentikasi ganda (Administrator dan Anggota) dengan mekanisme JSON Web Token (JWT) yang disimpan pada HTTP-Only Cookie.
- **Portal Pendaftaran Mandiri**: Alur kepatuhan pra-registrasi (persetujuan AD/ART, 6 Thobiat Luhur, Akad Mudharabah) dan pengisian formulir pendaftaran 12 atribut data beserta 3 berkas unggahan (Foto, KTP, KK).
- **Portal Administrator**: Dasbor statistik, penelaahan calon anggota, persetujuan/penolakan, pembaruan data anggota, pengunggahan/penggantian foto, reset kata sandi, cetak PDF permohonan keanggotaan, dan ekspor data ke Excel.
- **Utilitas Impor Excel**: Validasi multi-lapisan terhadap 17 kolom identitas, pendeteksian duplikasi NIK dan ID Anggota, pemilahan status (BARU, INVALID, DUPLIKAT), dan *atomic batch commit*.
- **Portal Anggota (Self-Service)**: Dasbor personal, ringkasan profil, pembaruan profil mandiri, pembaruan foto profil, dan penggantian kata sandi berkala.
- **Modul Katalog Produk**: REST API sederhana untuk inventaris produk barang koperasi.

---

## 4. Teknologi yang Digunakan

Berdasarkan analisis aktual terhadap konfigurasi lingkungan dan pustaka Python (`requirements.txt`), sistem ini menggunakan teknologi berikut:

| Kategori | Teknologi / Pustaka | Versi Terpasang | Fungsi dan Peran dalam Sistem |
| :--- | :--- | :--- | :--- |
| **Bahasa Pemrograman** | Python | 3.12+ (CPython) | Bahasa pemrograman utama logika backend. |
| **Framework Backend** | FastAPI | >=0.100.0 | Kerangka kerja web berkinerja tinggi berbasis ASGI untuk perutean dan dependency injection. |
| **Server ASGI** | Uvicorn | Standar | HTTP web server asynchronous untuk mengeksekusi aplikasi FastAPI. |
| **Object-Relational Mapping (ORM)** | SQLAlchemy | >=2.0.0 | Abstraksi interaksi basis data relasional, pemetaan kelas model ke tabel SQL. |
| **Database Driver** | psycopg2-binary | Standar | Driver penghubung (connector) Python ke basis data PostgreSQL. |
| **Database Migrations** | Alembic | Standar | Pengelola siklus hidup skema basis data dan pelacak revisi skema. |
| **Template Engine** | Jinja2 | Standar | Pemrosesan perenderan template HTML di sisi server (SSR). |
| **Form & Request Handling** | python-multipart | Standar | Pengurai *multipart/form-data* untuk pengunggahan file dan form pendaftaran. |
| **Validasi & Serialisasi Data** | Pydantic | >=2.0.0 | Validasi skema data, sanitasi masukan form, dan serialisasi respon API. |
| **Hashing & Kriptografi** | Passlib (bcrypt) | 1.7.4 (bcrypt 4.0.1) | Pembuatan dan verifikasi hash kata sandi satu arah berstandar industri. |
| **Autentikasi Token** | python-jose | Standar | Pustaka pembuatan, penandatanganan, dan verifikasi JSON Web Token (JWT) HS256. |
| **Penyimpanan Berkas Cloud** | Supabase Python SDK | Standar | Klien integrasi API ke Supabase Cloud Storage bucket (`member-photo`, `photo_ktp`, `photo_kk`). |
| **Pemrosesan Spreadsheet** | Pandas & OpenPyXL | Standar | Pembacaan, manipulasi tabular, validasi, dan penulisan berkas Microsoft Excel (.xlsx/.xls). |
| **Penerbitan Dokumen PDF** | FPDF2 | Standar | Pembuat dokumen cetak PDF "Surat Permohonan Menjadi Anggota" berformat presisi. |
| **Lokalisasi Format Tanggal** | Babel | Standar | Pemformatan nama bulan dan tanggal resmi dalam Bahasa Indonesia (locale `id`). |
| **Frontend Styling** | Vanilla CSS3 | Modular ITCSS | Penataan tampilan responsif berbasis layout flexbox dan CSS grid tanpa framework CSS eksternal. |
| **Frontend Scripting** | Vanilla JavaScript | ES6+ | Manipulasi DOM, navigasi menu responsif, dan interaksi AJAX via `fetch API`. |

---

## 5. Arsitektur Aplikasi

Aplikasi menerapkan pola arsitektur **Layered Monolith** yang memisahkan tanggung jawab sistem menjadi lapisan-lapisan logis:

```
                  [ Web Browser / Client ]
                             │
                  (HTTP Requests / Cookies)
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                 FastAPI Application (app/main.py)           │
│   ├── Exception Handlers & CORS                             │
│   ├── Static File Mount (/static)                           │
│   └── APIRouter Registration                                │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌──────────────────────────────┐ ┌────────────────────────────┐
│      Presentation Layer      │ │       Routing Layer        │
│   (Jinja2 Server Templates)  │ │     (app/routers/*.py)     │
│   - Landing & Auth Pages     │ │  - auth.py (Login/Logout)  │
│   - Admin Dashboard & Views  │ │  - admin.py (CRUD, Import) │
│   - Member Portal Pages      │ │  - members.py (Member Area)│
└──────────────────────────────┘ │  - users.py (Registrasi)   │
                                 │  - products.py (REST API)  │
                                 └─────────────┬──────────────┘
                                               │
                                               ▼
┌─────────────────────────────────────────────────────────────┐
│                       Service Layer                         │
│   - app/services/pdf_generator.py (Generasi Berkas PDF)     │
│   - app/core/security.py (Bcrypt Hashing & Verification)    │
│   - app/core/password.py (CSPRNG Password Generation)       │
│   - app/utils/storage.py (Supabase Cloud Storage Client)    │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
               ▼                               ▼
┌──────────────────────────────┐ ┌────────────────────────────┐
│         Domain Layer         │ │      Validation Layer      │
│      (app/models/*.py)       │ │     (app/schemas/*.py)     │
│   - Admin, Member, Product   │ │  - MemberCreate, Form Bind │
│   - KelompokDKM, SetoranWajib│ │  - PasswordChange Validator│
│   - MemberStatus Enums       │ │  - ProductCreate/ProductOut│
└──────────────┬───────────────┘ └────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│             Persistence & Infrastructure Layer              │
│   - app/database.py (Engine, SessionLocal, Base, get_db)    │
│   - Alembic Migrations (alembic/)                           │
│   - PostgreSQL Database Engine (Tables: admins, members)   │
│   - Supabase Object Storage API                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Struktur Direktori dan Penjelasan File Penting

```
D:\UB
│   .gitignore                     # Daftar file dan direktori yang diabaikan oleh Git
│   .python-version                # Penanda versi lingkungan Python lokal (3.12)
│   alembic.ini                    # Konfigurasi runtime migrasi skema basis data Alembic
│   requirements.txt               # Daftar dependensi modul Python pihak ketiga
│   seed_admin.py                  # Skrip CLI untuk inisialisasi akun Administrator utama
│
├── alembic/                       # Konfigurasi dan berkas revisi skema basis data Alembic
│   │   env.py                     # Skrip lingkungan eksekusi migrasi offline/online
│   │   script.py.mako             # Template pembuatan berkas revisi migrasi baru
│   └── versions/                  # Direktori berkas revisi skema SQL
│           957d659c00eb_initial.py # Revisi awal skema basis data
│
├── app/                           # Paket kode sumber utama aplikasi
│   │   database.py                # Konfigurasi SQLAlchemy engine, session factory, dan Base
│   │   main.py                    # Entry point aplikasi FastAPI, mounting rute dan static
│   │
│   ├── core/                      # Modul konfigurasi sistem dan utilitas kriptografi inti
│   │       config.py              # Pemuatan environment variable (.env) ke variabel runtime
│   │       password.py            # Generator kata sandi sementara berbasis CSPRNG
│   │       security.py            # Wrapper hashing kata sandi berbasis Passlib (bcrypt)
│   │
│   ├── models/                    # Model entitas basis data (SQLAlchemy ORM)
│   │       admin.py               # Model tabel `admins`
│   │       member.py              # Model tabel `members` dan definisi Enum keanggotaan
│   │       product.py             # Model tabel `products`
│   │       __init__.py            # Facade re-ekspor seluruh model entitas
│   │
│   ├── routers/                   # Pengendali rute HTTP (Controller / Router endpoints)
│   │       admin.py               # Rute dasbor admin, approval, detail, PDF, dan import Excel
│   │       auth.py                # Rute autentikasi ganda (login, logout, JWT handler)
│   │       members.py             # Rute portal personal anggota koperasi (/dashboard)
│   │       products.py            # Rute REST API katalog produk (/products)
│   │       users.py               # Rute pra-registrasi, registrasi, dan ganti password
│   │
│   ├── schemas/                   # Skema validasi data masukan/keluaran (Pydantic v2)
│   │       member.py              # Skema MemberCreate, form parser, dan PasswordChange
│   │       product.py             # Skema ProductCreate dan ProductOut
│   │       __init__.py            # Facade re-ekspor seluruh skema Pydantic
│   │
│   ├── services/                  # Layanan komputasi bisnis eksternal
│   │       pdf_generator.py       # Pembangun dokumen PDF resmi formulir permohonan anggota
│   │
│   └── utils/                     # Utilitas pendukung infrastruktur
│           storage.py             # Integrasi manajemen file ke Supabase Cloud Storage API
│           test_supabase.py       # Skrip diagnostik konektivitas ke Supabase API
│
├── static/                        # Aset statis yang dilayani langsung ke web browser
│   ├── css/                       # Berkas stylesheet CSS modular (ITCSS)
│   │   │   pdf.css                # Penataan cetak styling PDF
│   │   ├── abstracts/             # Variabel warna, tipografi, dan konstanta global
│   │   ├── base/                  # Reset CSS dan kontainer tata letak dasar
│   │   ├── components/            # Komponen tombol, formulir, tabel, navbar, dan hero
│   │   ├── layouts/               # Kerangka spesifik halaman (index, login, profile)
│   │   └── pages/                 # Stylesheet khusus tampilan halaman tertentu
│   │       ├── admin/             # CSS dasbor admin, member list, dan member details
│   │       └── member/            # CSS dasbor anggota, profil, dan ubah password
│   ├── font/                      # Berkas font kustom (Rockwell.ttf, Rockwell.otf)
│   ├── img/                       # Gambar logo koperasi, banner usaha, dan avatar default
│   └── js/                        # Berkas skrip JavaScript client-side
│           script.js              # Berkas JavaScript statis global
│
└── templates/                     # Berkas template perenderan antarmuka (Jinja2 HTML)
    │   index.html                 # Halaman utama landing page publik Koperasi UB
    │   login.html                 # Halaman formulir login terpadu (Admin & Anggota)
    │   praregister.html           # Halaman persetujuan syarat ketentuan & kebijakan privasi
    │   privacy_policy.html        # Halaman dokumen hukum kebijakan privasi dan perlindungan data
    │   register.html              # Halaman formulir pendaftaran anggota baru (12 data + berkas)
    │
    ├── admin/                     # Template antarmuka khusus Administrator
    │       change_profile.html    # Formulir pembaruan profil & status anggota oleh Admin
    │       dashboard.html         # Dasbor utama statistik & tabel ringkas pendaftar baru
    │       member_details.html    # Halaman dossier lengkap anggota (detail, foto, berkas, aksi)
    │       member_import.html     # Aplikasi impor massal Excel (unggah, pratinjau, konfirmasi)
    │       member_list.html       # Daftar seluruh anggota dengan filter DKM, nama, dan tahun
    │
    └── member/                    # Template antarmuka khusus Anggota Koperasi
            change_password.html   # Formulir pembaruan kata sandi akun anggota
            change_profile.html    # Formulir pembaruan data mandiri profil anggota
            dashboard.html         # Dasbor ringkas informasi keanggotaan personal
            profile.html           # Tampilan detail data diri anggota dan berkas foto
```

---

## 7. Penjelasan Seluruh Fitur dan Modul

### 7.1 Modul Publik & Landing Page
- **Halaman Utama (`/`)**: Menampilkan profil identitas Koperasi UB Mandiri Sejahtera, status legalitas badan hukum, nomor induk koperasi (NIK), nomor pokok wajib pajak (NPWP), visi & misi bernuansa syariah, struktur dewan penasehat/pengawas/pengurus, serta 6 unit usaha aktif (Toko Sembako, Hewan Ternak & Qurban, PPOB, Travel & Umroh, Simpan Pinjam Syariah, Penanaman Modal).
- **Halaman Kebijakan Privasi (`/privacy_policy`)**: Memaparkan 10 pasal perlindungan data pribadi pemohon, dasar hukum pengumpulan KTP/KK, prosedur penyimpanan data, dan hak akses anggota.
- **Pemeriksaan Kesehatan Sistem (`/health`)**: Endpoint diagnostik pengujian konektivitas relasional ke PostgreSQL melalui query `SELECT 1`.

### 7.2 Modul Pra-Registrasi & Kepatuhan
- **Pintu Persetujuan Anggota (`/users/praregister`)**: Memberikan 8 poin persyaratan wajib (AD/ART, 6 Thobiat Luhur, Akad Mudharabah, komitmen simpanan pokok Rp 100.000, serta kelengkapan dokumen identitas).
- **Gerbang Akses Bersyarat**: Menggunakan JavaScript dan `sessionStorage` untuk memastikan calon pendaftar wajib membuka dan membaca dokumen Kebijakan Privasi terlebih dahulu sebelum kotak persetujuan (*checkbox*) terbuka.

### 7.3 Modul Registrasi Anggota Baru
- **Formulir Pendaftaran Lengkap (`/users/register`)**: Menerima 12 atribut data personal:
  1. Nama Lengkap
  2. NIK KTP (16 digit angka)
  3. Nomor Kartu Keluarga (KK)
  4. Tempat Lahir
  5. Tanggal Lahir (kalender HTML5)
  6. Jenis Kelamin (Pria / Wanita)
  7. Alamat Domisili Lengkap
  8. Nomor Telepon / WhatsApp
  9. Nama Suami / Istri (opsional)
  10. Pekerjaan
  11. Kelompok DKM (Pilihan 7 DKM di area Bogor)
  12. Pilihan Besaran Simpanan Wajib per Bulan (Rp 25.000 s/d Rp 500.000)
- **Pengunggahan Dokumen Identitas**: Menerima 3 berkas gambar (`photo`, `photo_ktp`, `photo_kk`) berformat JPG/PNG dengan pembatasan ukuran maksimal 2 MB per berkas yang langsung disimpan ke bucket Supabase Cloud Storage.
- **Pemberian Status Awal**: Seluruh pendaftaran publik otomatis diberi status `PENDING` (DITUNDA) dan belum memiliki nomor anggota maupun kata sandi login.

### 7.4 Modul Autentikasi dan Pengelolaan Sesi
- **Satu Pintu Autentikasi (`/auth/login`)**:
  - Menerima `username` dan `password` via form OAuth2PasswordRequestForm standard.
  - Memeriksa kredensial Administrator pada tabel `admins`.
  - Jika tidak ditemukan sebagai admin, memeriksa kredensial Anggota pada tabel `members` menggunakan Nomor KTP (NIK) atau Nomor Anggota (Member ID).
- **Pengelolaan Sesi Berbasis JWT**:
  - Token JWT dibuat menggunakan algoritma HS256 dengan masa berlaku 30 menit.
  - Token disematkan ke browser pengguna melalui cookie `access_token` beratribut `HttpOnly=True` dan `SameSite="lax"` untuk memitigasi serangan Cross-Site Scripting (XSS).
- **Proses Logout Aman (`/auth/logout`)**: Menghapus cookie otorisasi dari peramban dan mengalihkan pengguna ke halaman login dengan pesan konfirmasi.

### 7.5 Modul Dasbor dan Administrasi Anggota
- **Dasbor Admin (`/admin/dashboard`)**:
  - Menampilkan 4 kartu statistik: Total Anggota Aktif, Anggota Non-Aktif, Pendaftar Baru (Pending), dan Total Keseluruhan Anggota di basis data.
  - Tabel ringkas 5 pendaftar baru teratas yang memerlukan verifikasi.
  - Tabel ringkas 5 anggota aktif terbaru yang telah disetujui.
- **Daftar Seluruh Anggota (`/admin/members/list`)**:
  - Menyajikan direktori seluruh anggota terdaftar.
  - Fitur pencarian nama (*case-insensitive SQL ILIKE*).
  - Fitur penyaringan (*filter*) berdasarkan Kelompok DKM dan Tahun Persetujuan Keanggotaan.
- **Ekspor Data Excel (`/admin/members/export-excel`)**:
  - Mengekstraksi seluruh baris data tabel `members` ke format Microsoft Excel (.xlsx) dengan 20 kolom terstruktur secara *real-time*.
- **Dossier Detail Anggota (`/admin/members/{id}`)**:
  - Menampilkan kartu identitas visual: Foto Anggota, Pratinjau KTP, dan Pratinjau KK dengan tautan tampilan resolusi penuh (*full size modal/tab*).
  - Menampilkan kata sandi sementara akun (*temporary password*) dengan tombol sekali-klik salin ke clipboard (*one-click clipboard copy*).
- **Alur Persetujuan Registrasi (`/admin/members/{id}/approve`)**:
  1. Memvalidasi bahwa anggota berstatus `PENDING`.
  2. Menerbitkan Nomor Anggota unik resmi berformat `UB{Tahun}-{id:03d}` (contoh: `UB2026-001`).
  3. Membangkitkan kata sandi sementara 8 karakter menggunakan kombinasi huruf besar, huruf kecil, dan angka berbasis CSPRNG.
  4. Melakukan *hashing* kata sandi menggunakan bcrypt dan menyimpan string kata sandi sementara untuk kebutuhan pencetakan formulir pendaftaran.
  5. Mengubah status keanggotaan menjadi `ACTIVE`, mencatat nama admin penyetuju, dan waktu persetujuan.
- **Reset Kata Sandi Anggota (`/admin/members/{id}/reset-password`)**:
  - Membangkitkan kata sandi sementara baru, memperbarui hash di basis data, dan mengaktifkan bendera `must_change_password = True`.
- **Penghapusan Data Anggota (`/admin/members/{id}/delete`)**:
  - Menghapus berkas foto dari penyimpanan cloud dan menghapus baris entitas anggota secara permanen dari basis data.
- **Pembaruan Profil Anggota oleh Admin (`/admin/members/{id}/edit-profile`)**:
  - Mengizinkan Administrator mengubah seluruh 12 data personal, mengubah status keanggotaan (`PENDING`, `REJECTED`, `ACTIVE`, `INACTIVE`, `RESIGNED`), serta menambahkan catatan administratif (`status_note`).

### 7.6 Modul Pembangkit Berkas PDF ("Surat Permohonan Anggota")
- **Pratinjau PDF Cetak (`/admin/member/{id}/preview`)**:
  - Membangun dokumen resmi PDF ukuran A4 secara dinamis via pustaka FPDF2.
  - Memuat kop resmi koperasi dengan font *Rockwell*, logo resmi Koperasi Indonesia, logo Koperasi UB, dan garis pemisah ganda.
  - Memetakan 11 data profil pemohon ke dalam tabel terformat rapi.
  - Mencantumkan 8 butir pernyataan kesediaan anggota (Akad Syariah Mudharabah, Simpanan Pokok Rp 100.000, dan Simpanan Wajib sesuai nominal pilihan).
  - Mencantumkan kotak tanda tangan pemohon, tanda tangan persetujuan Ketua Koperasi (atas nama Ismail Jayaperkasa), serta kotak informasi kredensial login (Nomor Anggota dan Kata Sandi Sementara).

### 7.7 Modul Impor Data Massal Excel
- **Halaman Impor Interaktif (`/admin/import`)**:
  - Antarmuka berbasis Single Page Application (SPA) di dalam admin yang mengelola alur unggah file tanpa *page refresh*.
- **Tahap 1: Validasi dan Pratinjau (`POST /admin/import`)**:
  1. Menerima berkas `.xlsx` atau `.xls`.
  2. Membaca baris data (melewati baris judul pada indeks 0) ke dalam Pandas DataFrame.
  3. Memverifikasi kelengkapan 17 kolom wajib bahasa Indonesia.
  4. Menormalkan dan memvalidasi tipe data (Nama wajib diisi, jenis kelamin, parsing tanggal lahir/masuk/keluar format hari-pertama, pemetaan kelompok DKM, pemetaan status, normalisasi simpanan wajib).
  5. Mendeteksi duplikasi internal dalam file Excel (berdasarkan NIK KTP dan Nomor Anggota).
  6. Mendeteksi duplikasi terhadap basis data PostgreSQL yang sedang berjalan.
  7. Menghitung ringkasan statistik (Total Data, Data Valid, Data Invalid, Data Baru, Data Duplikat) dan menyajikan pratinjau 20 baris pertama untuk masing-masing kategori tabel (Tabel Valid, Tabel Tidak Valid, Tabel Duplikat).
- **Tahap 2: Konfirmasi dan Komit Basis Data (`POST /admin/import/confirm`)**:
  - Mengeksekusi ulang validasi pada berkas yang dikirimkan untuk menjamin integritas data (*idempotent pipeline*).
  - Menyaring baris yang berstatus `is_valid == True` dan `import_status == "BARU"`.
  - Mengonversi data ke instans model `Member` dengan sanitasi nilai `NaN`/`NaT` menjadi SQL `NULL`.
  - Menyimpan seluruh data baru dalam satu transaksi tunggal (*atomic transaction*) dengan jaminan *rollback* jika terjadi kesalahan integritas basis data.

### 7.8 Modul Anggota (Self-Service Member Portal)
- **Dasbor Anggota (`/dashboard/me`)**:
  - Menampilkan salam personal Islami, avatar profil foto anggota, Nomor Anggota resmi, dan lencana status keanggotaan aktif.
- **Tampilan Profil Personal (`/dashboard/profile`)**:
  - Menampilkan data lengkap keanggotaan (NIK, KK, Tempat/Tanggal Lahir, Alamat, Kelompok DKM, Simpanan Wajib).
- **Ubah Profil Mandiri (`/dashboard/edit-profile`)**:
  - Memfasilitasi anggota memperbarui alamat, nomor kontak WhatsApp, pekerjaan, kelompok DKM, dan besaran simpanan wajib tanpa mengubah status keanggotaan.
- **Pembaruan Kata Sandi Mandiri (`/users/change-password`)**:
  - Memverifikasi kata sandi lama pemohon.
  - Memvalidasi kepatuhan kata sandi baru (minimal 8 karakter, kombinasi huruf besar, huruf kecil, dan angka).
  - Memastikan kata sandi baru tidak sama dengan kata sandi lama dan cocok dengan konfirmasi kata sandi.
  - Menghapus string kata sandi sementara (`temporary_password = None`) dan menonaktifkan status wajib ubah sandi (`must_change_password = False`).

### 7.9 Modul Katalog Produk (REST API)
- **Daftar Produk (`GET /products/`)**: Mengembalikan data katalog barang dagangan koperasi dalam bentuk serialisasi JSON (`ProductOut`).
- **Input Produk Baru (`POST /products/`)**: Menambahkan item barang dagangan koperasi dengan nama, deskripsi, harga desimal, dan jumlah stok.

---

## 8. Aktor dan Hak Akses

Sistem membedakan pengguna ke dalam 3 entitas aktor dengan wewenang yang berbeda:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        MATRIKS HAK AKSES SISTEM                        │
├─────────────────────────────────────┬───────────┬──────────┬───────────┤
│ Fitur / Endpoint                    │ Publik /  │ Anggota  │ Super     │
│                                     │ Pendaftar │ (Member) │ Admin     │
├─────────────────────────────────────┼───────────┼──────────┼───────────┤
│ Landing Page & Kebijakan Privasi    │     ✔     │    ✔     │     ✔     │
│ Pra-Registrasi & Pendaftaran Akun   │     ✔     │    ✘     │     ✘     │
│ Login Sistem (/auth/login)          │     ✔     │    ✔     │     ✔     │
│ Logout Sistem (/auth/logout)        │     ✘     │    ✔     │     ✔     │
│ Lihat Dasbor Personal (/dashboard)  │     ✘     │    ✔     │     ✘     │
│ Lihat Profil Personal Anggota       │     ✘     │    ✔     │     ✘     │
│ Ubah Profil Personal Anggota        │     ✘     │    ✔     │     ✘     │
│ Unggah Foto Profil Anggota          │     ✘     │    ✔     │     ✔     │
│ Ganti Kata Sandi (/users/change-pwd)│     ✘     │    ✔     │     ✘     │
│ Dasbor Utama Admin (/admin)         │     ✘     │    ✘     │     ✔     │
│ Daftar & Pencarian Anggota          │     ✘     │    ✘     │     ✔     │
│ Detail Dossier Anggota (KTP, KK)    │     ✘     │    ✘     │     ✔     │
│ Persetujuan Registrasi (Approve)    │     ✘     │    ✘     │     ✔     │
│ Reset Kata Sandi Anggota            │     ✘     │    ✘     │     ✔     │
│ Cetak Dokumen PDF Pendaftaran       │     ✘     │    ✘     │     ✔     │
│ Pembaruan Profil & Status Anggota   │     ✘     │    ✘     │     ✔     │
│ Ekspor Seluruh Anggota ke Excel     │     ✘     │    ✘     │     ✔     │
│ Impor Data Massal Excel & Pratinjau │     ✘     │    ✘     │     ✔     │
│ Hapus Data Anggota                  │     ✘     │    ✘     │     ✔     │
│ Akses REST API Produk (/products)   │     ✔     │    ✔     │     ✔     │
└─────────────────────────────────────┴───────────┴──────────┴───────────┘
```

---

## 9. Alur Proses Bisnis

### 9.1 Alur Pendaftaran, Verifikasi, dan Persetujuan Anggota Baru
```
[ Calon Anggota ]
       │
       ▼ (1) Buka Halaman Pra-Registrasi (/users/praregister)
       │    - Membaca 8 syarat keanggotaan koperasi
       │    - Membaca Kebijakan Privasi (/privacy_policy) via tab baru
       │    - Menyetujui checkbox kepatuhan
       ▼
       │ (2) Mengisi Formulir Registrasi (/users/register)
       │    - Mengisi 12 field data kependudukan & keanggotaan
       │    - Mengunggah berkas: Foto Diri, Scan KTP, Scan KK
       ▼
[ Basis Data PostgreSQL ]
       │    - Data tersimpan dengan status 'PENDING' (DITUNDA)
       │    - Berkas gambar terunggah ke Supabase Cloud Storage
       ▼
[ Administrator Koperasi ]
       │ (3) Membuka Dasbor Admin (/admin/dashboard)
       │    - Melihat notifikasi pendaftar baru pada tabel registrasi
       │
       ▼ (4) Menelaah Dossier Calon Anggota (/admin/members/{id})
       │    - Memeriksa keabsahan KTP dan KK
       │    - Memvalidasi alamat, DKM, dan simpanan wajib
       ▼
       ├── [Jika Ditolak/Data Palsu] ──► Klik "Hapus Anggota" (Data dibersihkan)
       │
       ▼ (5) [Jika Disetujui] ──► Klik "Terima Pendaftaran"
[ Sistem Otomatis ]
       │    - Menggenerate Member ID: UB{Tahun}-{id:03d}
       │    - Menggenerate password acak 8 karakter via CSPRNG
       │    - Menghash password dengan bcrypt
       │    - Memperbarui status ke 'ACTIVE' (AKTIF)
       ▼
[ Administrasi Berkas Fisik ]
       │ (6) Mengunduh Formulir Cetak PDF (/admin/member/{id}/preview)
       │    - Surat permohonan tercetak dengan kop resmi koperasi
       │    - Mencantumkan nomor ID anggota dan password sementara
       │    - Penandatanganan fisik oleh Pemohon dan Ketua Koperasi
       ▼
[ Anggota Aktif ]
       │ (7) Login Pertama Kali (/auth/login)
       │    - Masuk menggunakan NIK atau Member ID + Password Sementara
       │    - Sistem mewajibkan pergantian kata sandi (/users/change-password)
       │    - Anggota mengakses Dasbor Personal (/dashboard/me)
```

### 9.2 Alur Impor Massal Data Anggota Excel
```
[ File Excel (.xlsx / .xls) ]
       │
       ▼ (1) Unggah via Formulir Impor (/admin/import)
[ Backend FastAPI / Pandas Pipeline ]
       │ (2) Ekstraksi & Pra-Pemrosesan
       │    - Melewati baris judul (header=1)
       │    - Verifikasi keberadaan 17 kolom wajib bahasa Indonesia
       │    - Sanitasi string dan penanganan nilai kosong/NaN
       │
       ▼ (3) Pemetaan & Validasi Tipe Data
       │    - Konversi jenis kelamin (Pria/Wanita)
       │    - Pemetaan 7 Kelompok DKM resmi
       │    - Pemetaan 5 Tingkat Simpanan Wajib (25K s/d 500K)
       │    - Parsing tanggal (Lahir, Masuk, Keluar) format hari-pertama
       │
       ▼ (4) Pendeteksian Duplikasi
       │    - Pengecekan duplikasi NIK & Nomor Anggota internal file Excel
       │    - Pengecekan duplikasi NIK & Nomor Anggota terhadap tabel PostgreSQL
       │
       ▼ (5) Pengelompokan Status Baris
       │    - INVALID  : Baris memiliki kesalahan data (nama kosong, enum salah)
       │    - DUPLIKAT : Baris memiliki NIK / ID Anggota yang sudah terdaftar
       │    - BARU     : Baris valid dan belum pernah terdaftar sebelumnya
       │
       ▼ (6) Tampilan Pratinjau Interaktif (Client-side DOM)
       │    - Ringkasan metrik (Total, Valid, Invalid, Baru, Duplikat)
       │    - Tabel pratinjau 20 data valid, invalid (merah), duplikat (kuning)
       │
       ▼ (7) Konfirmasi Impor oleh Admin
[ Eksekusi Transaksi Database ]
       │    - Pemrosesan ulang berkas untuk mencegah manipulasi data
       │    - Penyaringan data berstatus 'BARU' saja
       │    - Sanitasi nilai None/NULL untuk SQLAlchemy
       │    - Bulk Insert instans model Member
       │    - Eksekusi db.commit() transaksi tunggal
       ▼
[ Laporan Akhir ]
       - Menampilkan jumlah baris berhasil diimpor dan dilewati
```

---

## 10. Dokumentasi Backend dan API

Berikut adalah daftar lengkap seluruh endpoint yang tersedia pada aplikasi:

| Method | Endpoint Path | Nama Fungsi Handler | Otorisasi | Tipe Respon | Deskripsi Fungsi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GET** | `/` | `root` | Publik | HTML (`index.html`) | Halaman utama publik informasi profil Koperasi UB. |
| **GET** | `/privacy_policy` | `privacy_policy` | Publik | HTML (`privacy_policy.html`) | Dokumen hukum kebijakan privasi dan perlindungan data. |
| **GET** | `/health` | `health_check` | Publik | JSON | Diagnostik konektivitas basis data (`SELECT 1`). |
| **GET** | `/auth/login` | `login_page` | Publik | HTML (`login.html`) | Halaman formulir login autentikasi Admin dan Anggota. |
| **POST**| `/auth/login` | `login_user` | Publik | Redirect (303) | Memproses verifikasi kredensial dan menerbitkan JWT cookie. |
| **GET** | `/auth/logout` | `logout` | Autentikasi | Redirect (303) | Menghapus cookie `access_token` dan keluar sistem. |
| **GET** | `/users/praregister` | `praregister_page`| Publik | HTML (`praregister.html`) | Halaman syarat ketentuan dan persetujuan pra-registrasi. |
| **GET** | `/users/register` | `register_page` | Publik | HTML (`register.html`) | Halaman formulir pendaftaran anggota koperasi baru. |
| **POST**| `/users/register` | `register_member` | Publik | Redirect (303) | Memproses pendaftaran, upload berkas, simpan status PENDING. |
| **GET** | `/users/change-password` | `change_password_page` | Anggota | HTML (`change_password.html`) | Halaman formulir penggantian kata sandi anggota. |
| **POST**| `/users/change-password` | `change_password` | Anggota (`verify_user`) | Redirect (303) | Validasi sandi lama, hash sandi baru, simpan ke basis data. |
| **GET** | `/dashboard/me` | `get_me` | Anggota (`Cookie`) | HTML (`member/dashboard.html`)| Dasbor utama personal informasi anggota. |
| **GET** | `/dashboard/profile` | `profile` | Anggota (`Cookie`) | HTML (`member/profile.html`) | Tampilan profil dossier keanggotaan personal. |
| **GET** | `/dashboard/edit-profile` | `change_profile_page` | Anggota (`Cookie`) | HTML (`member/change_profile.html`)| Formulir pengubahan mandiri data profil anggota. |
| **POST**| `/dashboard/edit-profile` | `edit_profile` | Anggota (`Cookie`) | Redirect (303) | Memproses pembaruan data personal profil anggota. |
| **POST**| `/dashboard/profile/photo`| `update_photo` | Anggota (`get_current_member`)| Redirect (303) | Memperbarui berkas foto profil anggota ke cloud storage. |
| **GET** | `/admin/dashboard` | `admin_dashboard` | Admin (`verify_admin`)| HTML (`admin/dashboard.html`) | Dasbor manajemen data, ringkasan pendaftar & anggota. |
| **GET** | `/admin/members/list` | `members_list` | Admin (`verify_admin`)| HTML (`admin/member_list.html`) | Direktori anggota lengkap dengan filter DKM, nama, tahun. |
| **GET** | `/admin/members/export-excel`| `export_members_excel`| Admin (`verify_admin`)| Stream (Excel `.xlsx`) | Mengunduh seluruh data anggota ke format berkas Excel. |
| **GET** | `/admin/members/{id}` | `member_detail` | Admin (`verify_admin`)| HTML (`admin/member_details.html`)| Melihat dossier lengkap profil, KTP, dan KK anggota. |
| **POST**| `/admin/members/{id}/photo` | `update_photo` | Admin (`verify_admin`)| Redirect (303) | Mengunggah/mengganti foto profil anggota oleh admin. |
| **POST**| `/admin/members/{id}/approve` | `approve_registration`| Admin (`verify_admin`)| Redirect (303) | Menyetujui pendaftaran, terbitkan ID & sandi sementara. |
| **POST**| `/admin/members/{id}/delete` | `delete_member` | Admin (`verify_admin`)| Redirect (303) | Menghapus berkas foto dan menghapus data anggota permanen. |
| **POST**| `/admin/members/{id}/reset-password`| `reset_password` | Admin (`verify_admin`)| Redirect (303) | Mereset sandi anggota ke sandi sementara acak 8 karakter. |
| **GET** | `/admin/member/{id}/preview` | `preview_member_pdf`| Admin (`verify_admin`)| Stream (PDF `inline`) | Menghasilkan berkas cetak PDF surat permohonan keanggotaan. |
| **GET** | `/admin/members/{id}/edit-profile` | `change_profile_page`| Admin (`verify_admin`)| HTML (`admin/change_profile.html`)| Formulir admin untuk mengedit seluruh profil & status anggota.|
| **POST**| `/admin/members/{id}/edit-profile` | `edit_profile` | Admin (`verify_admin`)| Redirect (303) | Menyimpan perubahan data, status, dan catatan anggota. |
| **GET** | `/admin/import` | `import_members_page`| Admin (`verify_admin`)| HTML (`admin/member_import.html`)| Halaman aplikasi unggah dan impor massal data Excel. |
| **POST**| `/admin/import` | `import_members` | Admin (`verify_admin`)| JSON | Memvalidasi file Excel, mendeteksi duplikat, buat pratinjau. |
| **POST**| `/admin/import/confirm` | `confirm_import` | Admin (`verify_admin`)| JSON | Menyimpan data valid baru ke database secara atomik. |
| **GET** | `/products/` | `get_products` | Publik | JSON (`list[ProductOut]`) | Mengambil seluruh koleksi data produk koperasi. |
| **POST**| `/products/` | `input_product` | Publik | JSON (`ProductOut`) | Menyimpan data entitas produk baru ke basis data. |

---

## 11. Dokumentasi Frontend

Arsitektur frontend berorientasi pada antarmuka ringan dan cepat menggunakan **HTML5 semantik**, sistem penataan gaya **CSS Modular (ITCSS)** tanpa dependensi framework besar (seperti Bootstrap atau Tailwind), serta **JavaScript Asynchronous**.

### 11.1 Struktur Template Antarmuka (Jinja2)
- **Halaman Publik**:
  - `index.html`: Hero header, profil koperasi, kartu unit usaha, dan navigasi responsif.
  - `praregister.html`: Kontainer tata letak daftar syarat keanggotaan, kotak persetujuan (*checkbox*) dinamis, dan validasi sisi klien.
  - `privacy_policy.html`: Tata letak tipografi bersih untuk pasal-pasal dokumen hukum privasi data.
  - `register.html`: Formulir masukan bertingkat 15 kolom, penanganan pesan peringatan (*alert flash messages*), dan komponen pemilih berkas (*file input*).
  - `login.html`: Kartu login terpusat (*centered card layout*) dengan validasi masukan wajib HTML5.
- **Halaman Administrator (`templates/admin/`)**:
  - `dashboard.html`: Ringkasan metrik statistik (*counter badges*), tabel calon anggota tertunda, dan tabel anggota aktif.
  - `member_list.html`: Toolbar filter multi-parameter (kotak pencarian teks, dropdown pilihan DKM dinamis, dan dropdown pilihan tahun) serta tabel data responsif.
  - `member_details.html`: Dossier anggota komprehensif, kartu penampil KTP dan KK, kotak penampil sandi sementara dengan fungsi salin interaktif, serta bilah aksi dinamis sesuai status keanggotaan.
  - `member_import.html`: Antarmuka SPA terisolasi dengan penataan gaya internal, indikator status progres pemrosesan (*loading spinners*), kartu metrik validasi, serta tabel pratinjau data bersyarat (*color-coded table rows*).
  - `change_profile.html`: Formulir pengeditan penuh seluruh parameter keanggotaan dengan *pre-filled data binding* dari basis data.
- **Halaman Anggota (`templates/member/`)**:
  - `dashboard.html`: Kartu ringkasan status keanggotaan, foto profil, dan tombol navigasi aksi cepat.
  - `profile.html`: Penampil daftar 13 atribut data personal anggota dan formulir unggah foto profil.
  - `change_profile.html`: Formulir pembaruan data mandiri anggota dengan proteksi field status.
  - `change_password.html`: Formulir pengamanan akun dengan tiga field kata sandi berpelindung masker karakter.

### 11.2 Arsitektur Gaya (CSS)
Berkas stylesheet diatur dalam arsitektur bertingkat di folder `static/css`:
- `abstracts/_variables.css`: Menyimpan variabel desain global (palet warna hijau syariah `#1b5e20`, `#2e7d32`, warna abu-abu netral, bayangan elemen, dan radius sudut).
- `base/`: Standarisasi aturan dasar peramban (`reset.css`), kontainer global (`container.css`), dan variabel akar (`variables.css`).
- `components/`: Komponen modular independen meliputi tombol (`buttons.css`), kontrol formulir (`form.css`), spanduk utama (`hero.css`), bilah navigasi (`navigation.css`), bingkai foto profil (`photo_profile.css`), dan tabel responsif (`table.css`).
- `layouts/` & `pages/`: Penataan spesifik tata letak halaman tunggal untuk desktop dan perangkat seluler (media queries responsif).

---

## 12. Struktur dan Relasi Database

Aplikasi beroperasi di atas basis data relasional **PostgreSQL** yang diakses melalui SQLAlchemy ORM. Skema terdiri atas 3 tabel utama:

### 12.1 Tabel `admins`
Menyimpan identitas kredensial pengguna tingkat pengelola/administrator koperasi.
- **Nama Tabel**: `admins`
- **Spesifikasi Kolom**:
  - `id`: `INTEGER` | Primary Key | Auto Increment | Index
  - `admin_id`: `VARCHAR` | Unique | Not Null | Index (Username admin, cth: `admin_ub_001`)
  - `full_name`: `VARCHAR` | Not Null (Nama lengkap administrator)
  - `hashed_password`: `VARCHAR` | Not Null (Hash kata sandi bcrypt)
  - `role`: `VARCHAR` | Default: `'admin'` (Peran otorisasi, cth: `superadmin`)

### 12.2 Tabel `members`
Tabel entitas utama penyimpan data calon anggota dan anggota tetap koperasi.
- **Nama Tabel**: `members`
- **Spesifikasi Kolom**:
  - `id`: `INTEGER` | Primary Key | Auto Increment | Index
  - `member_id`: `VARCHAR` | Unique | Nullable | Index (Nomor resmi anggota, cth: `UB2026-001`)
  - `hashed_password`: `VARCHAR` | Nullable (Hash kata sandi akun anggota)
  - `temporary_password`: `VARCHAR` | Nullable (Kata sandi sementara teks biasa sebelum diubah)
  - `must_change_password`: `BOOLEAN` | Default: `True` (Bendera wajib ganti password)
  - `full_name`: `VARCHAR` | Nullable (Nama lengkap anggota sesuai KTP)
  - `birth_place`: `VARCHAR` | Nullable (Kota/kabupaten tempat kelahiran)
  - `birth_date`: `DATE` | Nullable (Tanggal lahir anggota)
  - `gender`: `VARCHAR` | Not Null (Jenis kelamin: `'Pria'` atau `'Wanita'`)
  - `address`: `VARCHAR` | Nullable (Alamat domisili lengkap)
  - `family_card_number`: `VARCHAR` | Nullable (Nomor Kartu Keluarga / KK)
  - `identity_number`: `VARCHAR` | Unique | Nullable (Nomor Induk Kependudukan / NIK KTP)
  - `phone_number`: `VARCHAR` | Nullable (Nomor telepon seluler / WhatsApp)
  - `spouse_name`: `VARCHAR` | Nullable (Nama suami atau istri)
  - `job`: `VARCHAR` | Nullable (Profesi / pekerjaan anggota)
  - `dkm_group`: `VARCHAR(12)` / `Enum(KelompokDKM)` | Not Null (Nama kelompok DKM domisili)
  - `mandatory_savings`: `VARCHAR(10)` / `Enum(SetoranWajib)` | Nullable (Tingkat simpanan wajib)
  - `submitted_at`: `TIMESTAMP` | Nullable (Waktu pengajuan pendaftaran)
  - `approved_at`: `TIMESTAMP` | Nullable (Waktu persetujuan pendaftaran menjadi anggota aktif)
  - `approved_by`: `VARCHAR` | Nullable (Admin ID yang menyetujui pendaftaran)
  - `member_status`: `VARCHAR(8)` / `Enum(MemberStatus)` | Index | Default: `'PENDING'`
  - `left_at`: `TIMESTAMP` | Nullable (Waktu anggota mengundurkan diri/keluar)
  - `status_note`: `TEXT` | Nullable (Catatan keterangan status keanggotaan)
  - `photo`: `VARCHAR` | Nullable (Jalur penyimpanan file foto profil di cloud storage)
  - `photo_ktp`: `VARCHAR` | Nullable (Jalur penyimpanan file scan KTP di cloud storage)
  - `photo_kk`: `VARCHAR` | Nullable (Jalur penyimpanan file scan KK di cloud storage)

### 12.3 Tabel `products`
Menyimpan katalog item produk barang yang dikelola koperasi.
- **Nama Tabel**: `products`
- **Spesifikasi Kolom**:
  - `id`: `INTEGER` | Primary Key | Auto Increment | Index
  - `name`: `VARCHAR(255)` | Not Null | Index (Nama komoditas / produk)
  - `description`: `TEXT` | Nullable (Deskripsi detail barang)
  - `price`: `NUMERIC` | Not Null (Harga jual produk)
  - `stock`: `INTEGER` | Default: `0` (Kuantitas sisa stok barang)

### 12.4 Tipe Enumerasi Data (Python & Database Enums)
1. **`KelompokDKM`**:
   - `DARUSSALAM` : `"DKM DARUSSALAM - Gunung Gede"`
   - `AL_BAROKAH` : `"DKM AL BAROKAH - Pondok Rumput"`
   - `DARUL_HIKMAH` : `"DKM DARUL HIKMAH - Green Arofah"`
   - `AR_RAUDHOH` : `"DKM AR-RAUDHOH - Pakuan"`
   - `BAITUL_IZZA` : `"DKM BAITUL IZZA - Tajur"`
   - `AN_NASHR` : `"DKM AN-NASHR - Cikaret"`
   - `AR_ROHMAN` : `"DKM AR-ROHMAN - Ciapus"`
2. **`SetoranWajib`**:
   - `LEVEL_25K` : `25000` (Rp 25.000)
   - `LEVEL_50K` : `50000` (Rp 50.000)
   - `LEVEL_100K` : `100000` (Rp 100.000)
   - `LEVEL_250K` : `250000` (Rp 250.000)
   - `LEVEL_500K` : `500000` (Rp 500.000)
3. **`MemberStatus`**:
   - `PENDING` : `"DITUNDA"`
   - `REJECTED` : `"DITOLAK"`
   - `ACTIVE` : `"AKTIF"`
   - `INACTIVE` : `"TIDAK AKTIF"`
   - `RESIGNED` : `"KELUAR"`

---

## 13. Mekanisme Keamanan

1. **Hashing Kata Sandi Satu Arah**:
   - Kata sandi tidak pernah disimpan dalam format teks polos (*plaintext*) untuk autentikasi login.
   - Pustaka Passlib dengan algoritma `bcrypt` digunakan untuk melakukan *salting* dan *hashing* kata sandi anggota maupun administrator.
2. **Penyimpanan Sesi via HTTP-Only Cookie**:
   - Token otorisasi JWT tidak disimpan pada `localStorage` browser melainkan pada cookie berlabel `HttpOnly=True`. Hal ini mencegah pencurian token oleh skrip jahat melalui serangan Cross-Site Scripting (XSS).
   - Pengaturan `SameSite="lax"` membatasi transmisi cookie lintas domain, mengurangi risiko Cross-Site Request Forgery (CSRF).
3. **Masa Berlaku Token Ketat**:
   - JSON Web Token (JWT) dikonfigurasi dengan waktu kadaluarsa singkat (*expiration time* 30 menit), meminimalkan risiko pembajakan sesi (*session hijacking*).
4. **Validasi File Unggahan Berlapis**:
   - Validasi ekstensi file secara eksplisit hanya memperbolehkan ekstensi `.jpg`, `.jpeg`, dan `.png`.
   - Pembatasan ukuran muatan berkas fisik secara asinkron hingga batas maksimal 2 MB per berkas guna mencegah serangan Denial of Service (DoS) melalui pengunggahan berkas berukuran raksasa.
   - Nama berkas asli diubah secara otomatis menggunakan UUIDv4 acak sebelum disimpan ke cloud storage guna mencegah serangan penimpaan file (*file overwrite attack*) dan eksekusi skrip jahat (*remote code execution*).
5. **Pembangkit Kata Sandi Berbasis Kriptografi (CSPRNG)**:
   - Pembuatan kata sandi sementara menggunakan modul `secrets` dan `random.SystemRandom()` milik kernel sistem operasi untuk menghasilkan entropi tinggi yang tahan terhadap serangan tebakan (*brute-force*).
6. **Integritas Transaksi Basis Data**:
   - Penggunaan *explicit transaction management* (`db.commit()` dan `db.rollback()`) menjamin tidak ada data parsial atau rusak yang tersimpan ketika terjadi kegagalan pemrosesan.

---

## 14. Konfigurasi dan Cara Menjalankan Aplikasi

### 14.1 Kebutuhan Sistem & Perangkat Lunak
- **Python**: Versi 3.12 atau yang lebih baru.
- **PostgreSQL**: Server basis data relasional (lokal atau penyedia cloud seperti Supabase / AWS RDS).
- **Git**: Pengelola versi kode sumber.

### 14.2 Berkas Konfigurasi Lingkungan (`.env`)
Aplikasi membutuhkan berkas `.env` di direktori akar project dengan variabel konfigurasi berikut:
```env
# Koneksi Basis Data PostgreSQL
DATABASE_URL=postgresql://user:password@host:port/dbname

# Kunci Rahasia Enkripsi JWT HS256
SECRET_KEY=kunci_rahasia_panjang_dan_aman_minimal_32_karakter

# Kredensial Supabase Cloud Storage
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-supabase-service-role-or-anon-key
SUPABASE_BUCKET=member-photo
```

### 14.3 Langkah-Langkah Instalasi dan Menjalankan Aplikasi

1. **Clone Repositori dan Buka Direktori**:
   ```bash
   cd D:\UB
   ```

2. **Membuat dan Mengaktifkan Lingkungan Virtual (Virtual Environment)**:
   - Di Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - Di Linux / macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Memasang Dependensi Pustaka**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Inisialisasi Skema Basis Data**:
   Aplikasi secara otomatis menjalankan `Base.metadata.create_all(bind=engine)` saat server dijalankan. Namun jika menggunakan migrasi Alembic:
   ```bash
   alembic upgrade head
   ```

5. **Inisialisasi Akun Administrator Awal**:
   Jalankan skrip seeder untuk membuat akun Administrator utama:
   ```bash
   python seed_admin.py
   ```
   *Kredensial Default*:
   - Username: `admin_ub_001`
   - Password: `admin123`

6. **Menjalankan Server Web (Uvicorn)**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Mengakses Antarmuka Aplikasi**:
   - Halaman Utama Publik: `http://localhost:8000/`
   - Portal Login: `http://localhost:8000/auth/login`
   - Halaman Dasbor Admin: `http://localhost:8000/admin/dashboard`
   - Pemeriksaan Koneksi Basis Data: `http://localhost:8000/health`
   - Dokumentasi Interaktif API Swagger: `http://localhost:8000/docs`

---

## 15. Evaluasi Kelebihan dan Keterbatasan Sistem

### 15.1 Kelebihan Sistem
1. **Alur Kerja Terpadu dan Komprehensif**: Mengakomodasi seluruh siklus hidup administrasi anggota mulai dari pra-registrasi, verifikasi dokumen, penerbitan kredensial, hingga cetak berkas legalitas.
2. **Kinerja Tinggi**: Penggunaan FastAPI dan arsitektur asynchronous menjamin kecepatan respon sistem dan efisiensi alokasi memori.
3. **Pipa Impor Data Excel yang Kuat**: Kemampuan validasi deterministik, pendeteksian duplikasi NIK/ID sebelum penyimpanan, serta pemisahan tabel pratinjau menjadi solusi mitigasi kesalahan impor data massal.
4. **Penyimpanan Berkas Terdistribusi**: Pemisahan berkas statis gambar dokumen ke Supabase Cloud Storage menjaga beban server aplikasi tetap ringan dan terukur (*scalable*).
5. **Cetak Formulir Legal Presisi**: Dukungan modul PDF yang menghasilkan dokumen cetak standar surat resmi dengan penataan letak presisi dan resolusi tinggi.

### 15.2 Keterbatasan Sistem dan Catatan Teknis Berdasarkan Kode Sumber
1. **Beban Parameter pada Fungsi Unggah Foto**:
   - Pada `app/utils/storage.py`, fungsi `upload_image(file: UploadFile, BUCKET_NAME: str)` mewajibkan parameter nama bucket. Di `app/routers/admin.py` (baris 268) dan `app/routers/members.py` (baris 203), fungsi dipanggil dengan satu parameter `await upload_image(photo)`, yang berpotensi memicu `TypeError` saat fitur pembaruan foto dieksekusi jika parameter *default* tidak disematkan.
2. **Kebutuhan Registrasi Global Exception Handler untuk Redirect**:
   - `app/routers/auth.py` mendefinisikan `RedirectException` untuk mengalihkan rute secara bersih dari dependency injection. Agar pengecualian ini bekerja mulus tanpa memicu error 500, `@app.exception_handler(RedirectException)` perlu terdaftar secara eksplisit pada instans `app` di `app/main.py`.
3. **Penanganan Alamat Pengalihan pada Duplikasi Registrasi**:
   - Pada `app/routers/users.py` (baris 63), saat NIK KTP terdeteksi duplikat, sistem mengalihkan ke `/members/register?msg=already_exists`. Karena router didaftarkan dengan prefix `/users`, alamat yang tepat adalah `/users/register?msg=already_exists`.
4. **Penyimpanan Teks Sementara Kata Sandi**:
   - Model `Member` menyimpan `temporary_password` dalam teks polos untuk mencetaknya ke dokumen fisik formulir PDF. Walaupun dibersihkan saat anggota mengganti kata sandi, praktik ini memerlukan perlindungan akses basis data yang sangat ketat.
5. **Ketiadaan Fitur Transaksi Finansial Riil**:
   - Sistem saat ini berfokus penuh pada tata kelola keanggotaan (*membership administration*). Transaksi mutasi setoran simpanan wajib bulanan, simpanan pokok, pembiayaan, angsuran pinjaman, dan bagi hasil syariah belum diimplementasikan dalam skema tabel transaksi relasional.

---

## 16. Rekomendasi Pengembangan

1. **Pengembangan Modul Pembukuan & Transaksi Finansial**:
   - Membangun tabel buku besar simpanan (`savings_ledger`), mutasi simpanan pokok, simpanan wajib bulanan, dan simpanan sukarela untuk mencatat riwayat pembayaran riil anggota secara berkala.
   - Mengintegrasikan modul gerbang pembayaran digital (*payment gateway* seperti Midtrans atau Xendit) atau transfer virtual account untuk mempermudah setoran simpanan wajib bulanan.
2. **Modul Pengajuan Pembiayaan Syariah (Pinjaman & Angsuran)**:
   - Merancang skema tabel pembiayaan syariah (Murabahah, Ijarah, Mudharabah) lengkap dengan simulasi angsuran, jadwal jatuh tempo, dan verifikasi persetujuan komite pengawas syariah.
3. **Penyempurnaan Mekanisme Kredensial**:
   - Mengganti pencetakan kata sandi sementara pada PDF dengan pengiriman tautan aktivasi akun instan ke nomor WhatsApp anggota menggunakan API Gateway WhatsApp resmi (seperti Fonnte atau Twilio).
4. **Penyempurnaan REST API Produk**:
   - Melengkapi modul katalog produk dengan autentikasi otorisasi admin untuk input/update produk, integrasi keranjang belanja anggota (*e-commerce cooperative store*), dan pencatatan sisa stok terpotong otomatis saat transaksi.
5. **Penerapan Sistem Laporan Keuangan Standar Koperasi**:
   - Menyediakan fitur pembuatan Laporan Sisa Hasil Usaha (SHU), Neraca Keuangan, dan Laporan Arus Kas tahunan yang dapat diunduh otomatis dalam format PDF dan Excel untuk kebutuhan Rapat Anggota Tahunan (RAT).

---

## 17. Kesimpulan

Source code sistem informasi **Koperasi UB Mandiri Sejahtera** merepresentasikan arsitektur aplikasi web modern yang solid, fungsional, dan terstruktur rapi untuk memodernisasi tata kelola administrasi keanggotaan koperasi syariah. 

Kombinasi antara kerangka kerja berkinerja tinggi **FastAPI**, integritas relasional **PostgreSQL**, penyimpanan awan **Supabase Storage**, modul pemrosesan data **Pandas**, dan pembangkit dokumen **FPDF2** memberikan landasan operasional yang sangat efektif dalam mengelola ratusan berkas pendaftar baru, menyaring anomali data impor dari berkas lama, serta menjamin keabsahan dokumen legal keanggotaan.

Dengan penyempurnaan kecil pada penanganan dependensi fungsi penyimpanan dan pendaftaran penanganan exception global, sistem ini siap menjadi fondasi digital utama Koperasi UB Mandiri Sejahtera, yang dapat terus dikembangkan lebih lanjut menuju sistem perbankan dan transaksi simpan pinjam syariah yang menyeluruh.

