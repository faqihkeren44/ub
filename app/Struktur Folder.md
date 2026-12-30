# Struktur Folder `app/`

> **Scope**: Hanya folder `app/` dan seluruh subfolder di dalamnya.
> Dibuat berdasarkan source code aktual (bukan asumsi).

---

## Pohon Folder

```
app/
├── __init__.py
├── main.py
├── database.py
│
├── core/
│   ├── config.py
│   ├── password.py
│   └── security.py
│
├── models/
│   ├── __init__.py
│   ├── admin.py
│   ├── member.py
│   └── product.py
│
├── schemas/
│   ├── __init__.py
│   ├── member.py
│   └── product.py
│
├── routers/
│   ├── admin.py
│   ├── auth.py
│   ├── members.py
│   ├── products.py
│   └── users.py
│
├── services/
│   └── pdf_generator.py
│
└── utils/
    ├── storage.py
    └── test_supabase.py
```

---

## `main.py` — Entry Point

File utama FastAPI. Mendaftarkan semua router dan mengkonfigurasi aplikasi.

### Endpoint

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/` | `root` | Menampilkan halaman landing page utama koperasi (`index.html`) |
| GET | `/privacy_policy` | `privacy_policy` | Menampilkan halaman kebijakan privasi (`privacy_policy.html`) |
| GET | `/health` | `health_check` | Cek konektivitas database dengan query `SELECT 1`, mengembalikan status JSON `{"status": "ok"}` |

---

## `database.py` — Konfigurasi Database

Mengkonfigurasi koneksi SQLAlchemy ke PostgreSQL.

- `engine` — SQLAlchemy engine dibuat dari `DATABASE_URL`
- `SessionLocal` — factory session database (`autocommit=False`, `autoflush=False`)
- `Base` — `declarative_base()` sebagai base class semua model
- `get_db()` — Dependency FastAPI; membuka sesi DB, yield ke endpoint, lalu menutupnya di blok `finally`

---

## `core/`

### `core/config.py` — Konfigurasi Aplikasi

Memuat environment variable dari file `.env` menggunakan `python-dotenv`.

Variabel yang dimuat:
- `DATABASE_URL` — URL koneksi PostgreSQL
- `SECRET_KEY` — Kunci rahasia untuk JWT
- `SUPABASE_URL` — URL project Supabase
- `SUPABASE_KEY` — API key Supabase
- `SUPABASE_BUCKET` — Nama bucket Supabase Storage default

### `core/security.py` — Hashing Password

Wrapper di atas `passlib` dengan scheme `bcrypt`.

| Fungsi | Penjelasan |
|--------|------------|
| `hash_password(password)` | Meng-hash password plaintext menjadi bcrypt hash |
| `verify_password(plain, hashed)` | Memverifikasi password plaintext terhadap bcrypt hash |

### `core/password.py` — Generator Password

Menghasilkan password acak yang aman secara kriptografis.

| Fungsi | Penjelasan |
|--------|------------|
| `generate_password(length=8)` | Membuat password acak minimal 8 karakter yang mengandung minimal 1 huruf kecil, 1 huruf besar, dan 1 angka. Menggunakan `secrets` untuk keacakan kriptografis |

---

## `models/`

### `models/admin.py` — Model Admin

Tabel: `admins`

Kolom: `id`, `admin_id`, `full_name`, `hashed_password`, `role`

### `models/member.py` — Model Member + Enum

Tabel: `members`

**Enum Classes:**
- `KelompokDKM` — 7 pilihan kelompok DKM (Baitul Maal Wal Murabahah, At-Taqwa, Al-Barokah, Al-Hidayah, Al-Falah, Al-Hikmah, Al-Ikhlas)
- `SetoranWajib` — IntEnum dengan nilai: 25000, 50000, 100000, 250000, 500000
- `GenderType` — Pria / Wanita
- `UserStatus` — IntFlag (legacy, tidak digunakan aktif)
- `MemberStatus` — PENDING / REJECTED / ACTIVE / INACTIVE / RESIGNED

**Kolom:** `id`, `member_id`, `hashed_password`, `temporary_password`, `must_change_password`, `full_name`, `birth_place`, `birth_date`, `gender`, `address`, `family_card_number`, `identity_number`, `phone_number`, `spouse_name`, `job`, `dkm_group`, `mandatory_savings`, `submitted_at`, `approved_at`, `approved_by`, `member_status`, `left_at`, `status_note`, `photo`, `photo_ktp`, `photo_kk`

### `models/product.py` — Model Produk

Tabel: `products`

Kolom: `id`, `name`, `description`, `price`, `stock`

---

## `schemas/`

### `schemas/member.py` — Schema Pydantic Anggota

| Class / Fungsi | Penjelasan |
|----------------|------------|
| `MemberCreate` | Schema validasi data pendaftaran anggota baru. Mendukung `as_form()` classmethod untuk penerimaan data dari HTML form. Field: `full_name`, `birth_date`, `birth_place`, `gender`, `address`, `family_card_number`, `identity_number`, `phone_number`, `spouse_name` (opsional), `job`, `dkm_group`, `mandatory_savings` |
| `PasswordChange` | Schema validasi perubahan password. Memvalidasi: panjang ≥ 8 karakter, ada huruf besar, huruf kecil, angka, `new_password == confirm_password`, dan `new_password != current_password` |
| `get_password_form(...)` | Fungsi dependency FastAPI; mengambil field password dari HTML form dan mengembalikan instance `PasswordChange` |

### `schemas/product.py` — Schema Pydantic Produk

| Class | Penjelasan |
|-------|------------|
| `ProductBase` | Base schema produk dengan validasi: `name` (min 3 karakter), `price` (> 0), `stock` (≥ 0) |
| `ProductCreate` | Mewarisi `ProductBase`, digunakan untuk membuat produk baru |
| `ProductOut` | Mewarisi `ProductBase`, menambahkan `id`, digunakan sebagai response schema (`from_attributes = True`) |

---

## `routers/`

### `routers/auth.py` — Autentikasi (`/auth`)

Prefix: `/auth` | Tags: `Authentication`

**Dependency / Helper:**

| Fungsi | Penjelasan |
|--------|------------|
| `verify_admin(...)` | Dependency; membaca cookie `access_token`, decode JWT, query tabel `admins`. Raise `RedirectException` jika tidak terautentikasi sebagai admin |
| `verify_user(...)` | Dependency; membaca cookie `access_token`, decode JWT, query tabel `members`. Raise `RedirectException` jika tidak terautentikasi sebagai anggota aktif |
| `RedirectException` | Custom exception class; menyimpan URL redirect target saat autentikasi gagal |

**Endpoint:**

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/auth/login` | `login_page` | Menampilkan halaman form login. Mendukung query param `msg` untuk pesan flash: `success_logout`, `not_login`, `invalid`, `expired` |
| POST | `/auth/login` | `login_user` | Memproses login: pertama cek admin via `admin_id`, lalu cek anggota via `identity_number` atau `member_id`. Jika berhasil, terbitkan JWT (HS256, exp 30 menit) sebagai HttpOnly cookie dan redirect ke dashboard. Jika gagal, redirect ke login dengan `msg=invalid` |
| GET | `/auth/logout` | `logout` | Menghapus cookie `access_token` dan redirect ke halaman login dengan `msg=success_logout` |

---

### `routers/users.py` — Registrasi & Profil Anggota (`/users`)

Prefix: `/users` | Tags: `Users`

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/users/praregister` | `praregister_page` | Menampilkan halaman pra-registrasi berisi syarat dan ketentuan keanggotaan koperasi sebelum lanjut ke form pendaftaran |
| GET | `/users/register` | `register_page` | Menampilkan form pendaftaran anggota baru. Mendukung query param `msg` untuk menampilkan pesan error |
| POST | `/users/register` | `register_member` | Memproses pendaftaran: validasi duplikasi NIK, upload 3 foto (profil, KTP, KK) ke Supabase Storage, simpan data anggota baru dengan status `PENDING`, redirect ke halaman login dengan pesan sambutan |
| GET | `/users/change-password` | `change_password_page` | Menampilkan form ubah password untuk anggota yang login (dilindungi `verify_user`) |
| POST | `/users/change-password` | `change_password` | Memproses penggantian password: verifikasi password lama menggunakan `verify_password`, hash password baru, hapus `temporary_password`, set `must_change_password=False`, lalu redirect ke dashboard anggota |

---

### `routers/members.py` — Dashboard Anggota (`/dashboard`)

Prefix: `/dashboard` | Tags: `Member Area`

**Helper:**

| Fungsi | Penjelasan |
|--------|------------|
| `get_current_member(access_token, db)` | Membaca cookie `access_token`, decode JWT, dan mengembalikan objek `Member` dari database. Mengembalikan `None` jika token tidak valid |

**Endpoint:**

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/dashboard/me` | `get_me` | Menampilkan dasbor personal anggota: foto profil dari Supabase, nama lengkap, ID anggota, dan status keanggotaan |
| GET | `/dashboard/profile` | `profile` | Menampilkan halaman profil lengkap anggota beserta foto profil yang diambil dari Supabase CDN |
| GET | `/dashboard/edit-profile` | `change_profile_page` | Menampilkan form edit profil mandiri anggota dengan data yang sudah terisi sebelumnya (pre-filled) |
| POST | `/dashboard/edit-profile` | `edit_profile` | Memproses pembaruan data profil anggota (nama, alamat, telpon, DKM, simpanan wajib, dll.). Tidak mengizinkan perubahan status keanggotaan secara langsung |
| POST | `/dashboard/profile/photo` | `update_photo` | Mengganti foto profil anggota: hapus foto lama dari Supabase Storage, upload foto baru, perbarui path di database |

---

### `routers/admin.py` — Panel Admin (`/admin`)

Prefix: `/admin` | Tags: `Admin Dashboard`
Seluruh endpoint dilindungi `Depends(verify_admin)`.

**Helper (non-endpoint):**

| Fungsi | Penjelasan |
|--------|------------|
| `get_current_member(access_token, db)` | Versi lokal; decode JWT dan kembalikan objek `Member`. Digunakan dalam konteks admin untuk identifikasi anggota |
| `_clean_text(value)` | Mengubah nilai kosong/NaN dari pandas menjadi string kosong |
| `_add_import_error(df, mask, message)` | Menambahkan pesan error validasi ke kolom `errors` DataFrame tanpa menghapus error sebelumnya |
| `_parse_optional_date(df, column, label)` | Memparse kolom tanggal yang boleh kosong; jika diisi tapi tidak valid, baris ditandai invalid |
| `_normalize_savings(value)` | Menormalisasi nilai simpanan wajib dari Excel (bisa berupa angka integer atau string seperti "25K") ke enum `SetoranWajib` |
| `_prepare_import_dataframe(content, db)` | Fungsi utama pipeline import: baca Excel → bersihkan kolom → validasi → normalisasi → cek duplikat (Excel & DB) → hitung statistik → siapkan preview. Digunakan bersama oleh endpoint preview dan confirm |
| `_optional_value(value)` | Mengubah `NaN`/`NaT` pandas menjadi `None` untuk SQLAlchemy |
| `_clean_import_value(value)` | Membersihkan nilai individual untuk insert ke database: `None` → `None`, string kosong → `None`, `NaN` → `None` |

**Mapping / Konstanta:**

| Nama | Penjelasan |
|------|------------|
| `IMPORT_COLUMN_MAPPING` | Dict mapping nama kolom Excel → nama field Python/DB (17 kolom) |
| `IMPORT_PREVIEW_COLUMNS` | List kolom yang ditampilkan di halaman preview (19 kolom termasuk `import_status` dan `errors`) |
| `GENDER_MAPPING` | Normalisasi berbagai penulisan gender dari Excel → `"Pria"` atau `"Wanita"` |
| `STATUS_MAPPING` | Mapping teks status dari Excel → enum `MemberStatus` |
| `DKM_MAPPING` | Mapping nama DKM uppercase → enum `KelompokDKM` |
| `SAVINGS_MAPPING` | Mapping string seperti `"25K"` → enum `SetoranWajib` |

**Endpoint:**

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/admin/dashboard` | `admin_dashboard` | Menampilkan dasbor utama admin: 5 pendaftar terbaru (PENDING), 5 anggota terbaru disetujui tahun ini, statistik total (aktif, tidak aktif, pending, semua). Mendukung query param `msg=success` |
| GET | `/admin/members/list` | `members_list` | Menampilkan daftar seluruh anggota dengan filter: `dkm_group` (enum), `name` (pencarian ILIKE), `year` (tahun disetujui; default tahun berjalan; `all` untuk tanpa filter tahun). Diurutkan berdasarkan nama asc |
| GET | `/admin/members/export-excel` | `export_members_excel` | Mengekspor seluruh data anggota ke file Excel (`.xlsx`) dengan 20 kolom. File diunduh langsung oleh browser via `StreamingResponse` dengan nama file berformat `data_member_YYYYMMDD_HHMMSS.xlsx` |
| GET | `/admin/members/{member_id}` | `member_detail` | Menampilkan halaman detail anggota berdasarkan `id` (integer PK). Memuat URL foto profil, KTP, dan KK dari Supabase CDN. Menandai apakah anggota berstatus PENDING (`is_registration`) |
| POST | `/admin/members/{member_id}/photo` | `update_photo` | Admin mengganti foto profil anggota: hapus foto lama dari Supabase, upload foto baru, simpan path baru ke DB. Redirect ke halaman detail anggota |
| POST | `/admin/members/{member_id}/approve` | `approve_registration` | Menyetujui pendaftaran anggota berstatus PENDING: generate `member_id` format `UB{year}-{id:03d}`, buat password sementara (8 karakter), hash password, set status `ACTIVE`, catat `approved_by` dan `approved_at`. Redirect ke dashboard dengan `msg=success` |
| POST | `/admin/members/{member_id}/delete` | `delete_member` | Menghapus data anggota dari database secara permanen. Juga menghapus foto profil dari Supabase jika ada. Redirect ke dashboard dengan `msg=deleted` |
| POST | `/admin/members/{member_id}/reset-password` | `reset_password` | Mereset password anggota: generate password baru 8 karakter, hash, simpan sebagai `temporary_password`, set `must_change_password=True`. Redirect ke halaman detail anggota |
| GET | `/admin/member/{member_id}/preview` | `preview_member_pdf` | Menghasilkan dan mengembalikan PDF "Surat Permohonan Menjadi Anggota" langsung di browser (`inline`). Menggunakan `generate_member_pdf()` dari `services/pdf_generator.py`. Nama file: `Form_Pendaftaran_{id}.pdf` |
| GET | `/admin/members/{member_id}/edit-profile` | `change_profile_page` | Menampilkan form edit profil anggota untuk admin dengan data yang sudah terisi |
| POST | `/admin/members/{member_id}/edit-profile` | `edit_profile` | Admin memperbarui data profil anggota termasuk status keanggotaan (`member_status`). Semua field wajib kecuali `spouse_name`. Redirect ke dashboard setelah berhasil |
| GET | `/admin/import` | `import_members_page` | Menampilkan halaman unggah file Excel untuk import data anggota |
| POST | `/admin/import` | `import_members` | Menerima file Excel (`.xlsx`/`.xls`), membaca dan memvalidasi seluruh data menggunakan `_prepare_import_dataframe()`, mengembalikan JSON berisi: statistik (total, valid, invalid, duplikat) dan data preview (maks 20 baris per kategori: BARU, INVALID, DUPLIKAT) |
| POST | `/admin/import/confirm` | `confirm_import` | Menerima ulang file Excel yang sama, memproses ulang validasi, lalu mengimpor **hanya baris dengan status BARU dan valid** ke database PostgreSQL. Jika ada error saat insert, seluruh transaksi di-rollback. Mengembalikan JSON statistik hasil import |

---

### `routers/products.py` — Produk (`/products`)

Prefix: `/products` | Tags: `Products`

| Method | Path | Fungsi | Penjelasan |
|--------|------|--------|------------|
| GET | `/products/` | `get_products` | Mengambil dan mengembalikan daftar seluruh produk koperasi dalam format JSON (list of `ProductOut`) |
| POST | `/products/` | `input_product` | Menyimpan data produk baru ke database berdasarkan `ProductCreate` schema, mengembalikan data produk yang baru dibuat dalam format `ProductOut` |

---

## `services/`

### `services/pdf_generator.py` — Generator PDF

| Fungsi / Class | Penjelasan |
|----------------|------------|
| `class KoperasiPDF(FPDF)` | Subclass FPDF dengan override metode `header()` yang merender kop surat resmi: logo koperasi Indonesia (kiri), logo UB (kanan), nama koperasi lengkap, alamat, dan garis pembatas ganda |
| `generate_member_pdf(user_data) -> bytes` | Membuat berkas PDF "Surat Permohonan Menjadi Anggota" dari data anggota. Merender: 11 data profil pemohon (nama, NIK, TTL, dll.), 8 butir syarat keanggotaan beserta nominal simpanan wajib, tanda tangan pemohon (kanan), tanda tangan ketua (kiri), serta kotak informasi No Anggota dan Password (kanan bawah). Mengembalikan `bytes` PDF siap di-stream sebagai response HTTP |

---

## `utils/`

### `utils/storage.py` — Integrasi Supabase Storage

| Fungsi | Penjelasan |
|--------|------------|
| `validate_extension(filename)` | Memvalidasi ekstensi file; hanya `.jpg`, `.jpeg`, `.png` yang diizinkan. Raise `HTTPException` 400 jika ekstensi tidak diizinkan |
| `validate_size(file: UploadFile)` | Memvalidasi ukuran file secara async; batas maksimal **2 MB**. Raise `HTTPException` 400 jika melampaui batas |
| `generate_filename(extension)` | Membuat nama file unik berbasis UUID4 untuk mencegah konflik nama file di storage |
| `upload_image(file, BUCKET_NAME) -> str` | Mengupload file gambar ke bucket Supabase yang ditentukan, menyimpan di path `member/{uuid}.ext`, mengembalikan path string relatif |
| `get_public_url(path, BUCKET_NAME) -> str` | Mendapatkan URL publik CDN Supabase untuk file yang sudah diupload |
| `delete_image(path)` | Menghapus file dari bucket default (`SUPABASE_BUCKET` dari config) |

### `utils/test_supabase.py`

Berisi script/fungsi pengujian koneksi dan operasi Supabase Storage (tidak digunakan di production).

---

## Ringkasan Endpoint Seluruh Project

| Prefix | Router | Jumlah Endpoint |
|--------|--------|-----------------|
| (none) | `main.py` | 3 |
| `/auth` | `routers/auth.py` | 3 |
| `/users` | `routers/users.py` | 5 |
| `/dashboard` | `routers/members.py` | 5 |
| `/admin` | `routers/admin.py` | 14 |
| `/products` | `routers/products.py` | 2 |
| **Total** | | **32** |

