# User Manual - Aplikasi Simulasi UTBK

## Daftar Isi
1. [Pengenalan](#pengenalan)
2. [Akses Aplikasi](#akses-aplikasi)
3. [Panduan untuk Siswa](#panduan-untuk-siswa)
4. [Panduan untuk Admin](#panduan-untuk-admin)
5. [FAQ & Troubleshooting](#faq--troubleshooting)

---

## Pengenalan

Aplikasi Simulasi UTBK adalah platform ujian online berbasis web yang dirancang untuk membantu siswa SMA mempersiapkan diri menghadapi UTBK (Ujian Tulis Berbasis Komputer). Aplikasi ini dilengkapi dengan sistem penilaian menggunakan metode IRT (Item Response Theory) untuk menghasilkan skor yang akurat dan objektif.

### Fitur Utama
- ✅ Bank soal dengan manajemen subtest
- ✅ Import soal dari file Excel
- ✅ Sistem ujian dengan timer otomatis
- ✅ Penilaian menggunakan metode IRT
- ✅ Dashboard hasil dan peringkat
- ✅ **Unduh laporan hasil ujian dalam format PDF**
- ✅ Analisis per mata pelajaran

### Teknologi yang Digunakan
- **Backend**: Django 4.2 + Django REST Framework
- **Frontend**: Vue.js 3 (Composition API)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Autentikasi**: JWT (JSON Web Token)

---

## Akses Aplikasi

### URL Aplikasi
- **Development**: 
  - Frontend: `http://localhost:3000`
  - Backend API: `http://localhost:8000`
  - Admin Panel: `http://localhost:8000/admin`

### Kredensial Default
**Admin:**
- Username: `admin`
- Password: `admin123`

> ⚠️ **Catatan**: Ganti password default setelah login pertama kali untuk keamanan.

### Persyaratan Sistem
- Browser modern (Chrome, Firefox, Safari, Edge versi terbaru)
- Koneksi internet stabil
- Layar minimal 1024x768 pixel (disarankan 1366x768 atau lebih)

---

## Panduan untuk Siswa

### 1. Login

1. Buka aplikasi di browser: `http://localhost:3000`
2. Masukkan username dan password yang diberikan oleh admin
3. Klik tombol **"Login"**
4. Anda akan diarahkan ke Dashboard Siswa

### 2. Melihat Ujian yang Tersedia

1. Dari Dashboard, klik menu **"Ujian Tersedia"** atau **"Ikut Ujian"**
2. Anda akan melihat daftar ujian yang sedang aktif
3. Setiap kartu ujian menampilkan:
   - Nama ujian
   - Durasi
   - Jumlah soal
   - Jadwal pelaksanaan
   - Status ketersediaan

### 3. Memulai Ujian

1. Klik tombol **"Mulai Ujian"** pada ujian yang ingin diikuti
2. Baca instruksi dengan seksama
3. Klik **"Setuju & Mulai"** untuk memulai
4. Timer akan otomatis berjalan
5. Jawab soal satu per satu
6. Gunakan tombol **"Selanjutnya"** untuk pindah ke soal berikutnya

#### Tips Mengerjakan Ujian:
- ⏰ Perhatikan sisa waktu di pojok kanan atas
- 💾 Jawaban akan otomatis tersimpan setiap kali Anda memilih
- 🔄 Anda bisa kembali ke soal sebelumnya (jika diperbolehkan)
- ⚠️ Pastikan koneksi internet stabil
- 📱 Hindari menutup browser atau refresh halaman saat ujian

### 4. Menyelesaikan Ujian

1. Setelah menjawab semua soal, klik tombol **"Selesai"** atau **"Submit"**
2. Konfirmasi pengumpulan jawaban
3. Atau tunggu hingga waktu habis (otomatis submit)
4. Anda akan diarahkan ke halaman konfirmasi

### 5. Melihat Hasil Ujian

#### Mengakses Halaman Hasil:
1. Dari Dashboard, klik menu **"Hasil Ujian Saya"**
2. Anda akan melihat daftar hasil ujian yang telah selesai

#### Informasi yang Ditampilkan:
- **Skor IRT (Theta)**: Kemampuan berdasarkan Item Response Theory
- **Skor Terkonversi**: Skala 0-1000
- **Persentil**: Posisi Anda dibanding peserta lain
- **Akurasi**: Persentase jawaban benar
- **Ringkasan Jawaban**: Jumlah benar, salah, dan tidak dijawab
- **Peringkat**: Posisi Anda di antara semua peserta

#### Melihat Detail per Mata Pelajaran:
1. Scroll ke bawah pada kartu hasil ujian
2. Lihat bagian **"Analisis per Mata Pelajaran"**
3. Setiap mata pelajaran menampilkan:
   - Nama mata pelajaran
   - Skor theta
   - Skor terkonversi
   - Jumlah soal benar
   - Persentase kebenaran

### 6. 📄 Mengunduh Laporan PDF (FITUR BARU!)

#### Cara Mengunduh Laporan:
1. Buka halaman **"Hasil Ujian Saya"**
2. Pilih ujian yang ingin diunduh laporannya
3. Klik tombol **"📄 Unduh PDF"** di bagian bawah kartu hasil
4. Tunggu beberapa saat hingga PDF dihasilkan
5. File PDF akan otomatis terunduh ke komputer Anda

#### Isi Laporan PDF:
Laporan PDF yang dihasilkan mencakup:
- **Header**: Judul laporan dan informasi umum
- **Informasi Siswa**: 
  - Nama lengkap
  - Nama ujian
  - Tanggal pelaksanaan
  - Status hasil (Final/Draft)
- **Skor Keseluruhan**:
  - Skor IRT (Theta)
  - Skor Terkonversi (skala 1000)
  - Persentil
  - Akurasi
- **Ringkasan Jawaban**: 
  - Total soal, benar, salah, tidak dijawab
- **Hasil Per Subtest**: 
  - Breakdown detail untuk setiap mata pelajaran
- **Footer**: Timestamp pencetakan

#### Tips Mengunduh PDF:
- ✅ Pastikan browser mengizinkan download file
- 📁 File akan tersimpan di folder Download default
- 🔒 Laporan PDF hanya bisa diunduh oleh siswa yang bersangkutan atau admin
- 🖨️ PDF dapat langsung dicetak untuk dokumentasi fisik

### 7. Melihat Peringkat

1. Pada halaman Hasil Ujian, klik tombol **"Lihat Ranking"**
2. Modal akan muncul menampilkan daftar peringkat
3. Nama Anda akan di-highlight
4. Anda dapat melihat:
   - Posisi peringkat
   - Nama siswa
   - Skor yang dicapai

---

## Panduan untuk Admin

### 1. Login Admin

1. Buka aplikasi di browser
2. Login menggunakan kredensial admin
3. Anda akan diarahkan ke Dashboard Admin

### 2. Manajemen Subtest

#### Menambah Subtest Baru:
1. Buka menu **"Subtest"**
2. Klik tombol **"Tambah Subtest"**
3. Isi informasi:
   - Nama subtest (contoh: Matematika IPA, Bahasa Indonesia)
   - Mata pelajaran
   - Durasi (dalam menit)
   - Deskripsi (opsional)
4. Klik **"Simpan"**

#### Mengedit Subtest:
1. Klik ikon **✏️ Edit** pada subtest yang ingin diedit
2. Ubah informasi yang diperlukan
3. Klik **"Simpan Perubahan"**

#### Menghapus Subtest:
1. Klik ikon **🗑️ Hapus**
2. Konfirmasi penghapusan
3. ⚠️ **Perhatian**: Menghapus subtest akan menghapus semua soal terkait

### 3. Manajemen Soal

#### Melihat Bank Soal:
1. Buka menu **"Manajemen Soal"**
2. Gunakan filter untuk menyaring soal:
   - Filter berdasarkan subtest
   - Filter berdasarkan tipe soal (Pilihan Ganda/Essay)
   - Filter berdasarkan tingkat kesulitan (Mudah/Sedang/Sulit)
   - Filter berdasarkan status (Aktif/Nonaktif)
3. Gunakan search box untuk mencari soal berdasarkan teks

#### Menambah Soal Manual:
1. Klik tombol **"➕ Tambah Soal"**
2. Isi form soal:
   - **Subtest**: Pilih subtest
   - **Tipe Soal**: Pilihan Ganda atau Essay
   - **Pertanyaan**: Ketik teks soal
   - **Gambar Soal** (opsional): Upload gambar pendukung
   - Untuk Pilihan Ganda:
     - Isi pilihan A, B, C, D, E
     - Upload gambar untuk setiap pilihan (opsional)
     - Pilih jawaban yang benar
   - **Tingkat Kesulitan**: Pilih Mudah/Sedang/Sulit
   - **Status**: Aktif atau Nonaktif
   - **Parameter IRT** (opsional):
     - Discrimination (a): 0-2
     - Difficulty IRT (b): -3 to 3
     - Guessing (c): 0-0.5
3. Klik **"Simpan"**

#### Import Soal dari Excel:
1. Klik tombol **"📤 Import Excel"**
2. Pilih subtest tujuan
3. **Download Template** (BARU!):
   - Klik tombol **"Unduh Template Excel"**
   - Template resmi akan terunduh
   - Gunakan template ini untuk memastikan struktur kolom sesuai
4. Pilih file Excel yang sudah diisi:
   - Format: `.xlsx` atau `.xls`
   - Gunakan template yang telah disediakan
5. Klik **"Import Soal"**
6. Tunggu proses import selesai
7. Lihat ringkasan hasil import:
   - Total baris
   - Jumlah berhasil
   - Jumlah error
   - Detail error (jika ada)

#### Format Excel Template:
**Kolom Wajib:**
- `question_text`: Teks pertanyaan
- `question_type`: `multiple_choice` atau `essay`
- `difficulty`: `easy`, `medium`, atau `hard`
- `correct_answer`: A, B, C, D, atau E (untuk pilihan ganda)

**Kolom Opsional:**
- `choice_a`, `choice_b`, `choice_c`, `choice_d`, `choice_e`: Pilihan jawaban
- `discrimination`: Parameter IRT a (0-2)
- `difficulty_irt`: Parameter IRT b (-3 to 3)
- `guessing`: Parameter IRT c (0-0.5)
- `is_active`: `true` atau `false`

**Contoh:**
```
question_text | question_type | difficulty | choice_a | choice_b | choice_c | choice_d | choice_e | correct_answer | discrimination | difficulty_irt | guessing
Berapa hasil 2+2? | multiple_choice | easy | 3 | 4 | 5 | 6 | 7 | B | 1.5 | 0.0 | 0.2
```

#### Mengedit Soal:
1. Klik ikon **✏️ Edit** pada kartu soal
2. Ubah informasi yang diperlukan
3. Klik **"Simpan"**

#### Mengaktifkan/Menonaktifkan Soal:
1. Klik ikon **👁️** untuk toggle status
2. Soal nonaktif tidak akan muncul dalam ujian

#### Menghapus Soal:
1. Klik ikon **🗑️ Hapus**
2. Konfirmasi penghapusan

### 4. Manajemen Ujian

#### Membuat Ujian Baru:
1. Buka menu **"Ujian"**
2. Klik **"Buat Ujian Baru"**
3. Isi informasi ujian:
   - Nama ujian
   - Deskripsi
   - Subtest yang digunakan (pilih beberapa)
   - Tanggal mulai
   - Tanggal selesai
   - Durasi total
   - Jumlah maksimal peserta
   - Status aktif
4. Klik **"Simpan"**

#### Mengelola Peserta:
1. Buka detail ujian
2. Klik tab **"Peserta"**
3. Lihat daftar siswa yang terdaftar
4. Anda dapat:
   - Menambah peserta manual
   - Menghapus peserta
   - Melihat status pengerjaan

### 5. Melihat dan Mengunduh Hasil Ujian Siswa (Admin)

#### Mengakses Hasil Semua Siswa:
1. Buka menu **"Hasil Ujian"** atau **"Rekap Hasil"**
2. Pilih ujian yang ingin dilihat
3. Anda akan melihat daftar semua hasil siswa

#### Mengunduh Laporan PDF Siswa:
1. Buka halaman hasil ujian
2. Pilih siswa yang ingin diunduh laporannya
3. Klik tombol **"📄 Unduh PDF"**
4. Laporan PDF akan terunduh

> 💡 **Tips**: Admin dapat mengunduh laporan PDF untuk semua siswa untuk keperluan dokumentasi atau distribusi kepada orang tua/wali.

#### Menghitung Ulang IRT:
1. Jika ada perubahan jawaban atau parameter soal
2. Klik tombol **"Hitung Ulang IRT"** pada hasil ujian
3. Sistem akan memproses ulang skor menggunakan algoritma IRT

### 6. Kalibrasi Parameter IRT

#### Kapan Perlu Kalibrasi:
- Setelah import soal baru dalam jumlah banyak
- Jika ada soal dengan parameter IRT tidak valid
- Secara berkala untuk update parameter berdasarkan data jawaban siswa

#### Cara Kalibrasi:
1. Buka menu **"Parameter IRT"**
2. Klik **"Kalibrasi IRT"**
3. Sistem akan:
   - Menganalisis data jawaban siswa
   - Menghitung parameter optimal untuk setiap soal
   - Update parameter discrimination, difficulty, dan guessing
4. Lihat hasil kalibrasi:
   - Total soal yang dikalibrasi
   - Jumlah berhasil
   - Jumlah error

#### Melihat Parameter IRT Tidak Valid:
1. Buka menu **"Parameter IRT"**
2. Klik **"Lihat Parameter Tidak Valid"**
3. Sistem akan menampilkan soal dengan parameter bermasalah:
   - Discrimination ≤ 0
   - Guessing tidak dalam range [0, 1]
4. Perbaiki parameter secara manual atau jalankan kalibrasi ulang

### 7. Monitoring dan Laporan

#### Dashboard Admin:
- Total siswa terdaftar
- Total ujian aktif
- Total soal dalam bank soal
- Statistik partisipasi
- Grafik perkembangan

#### Export Data:
- Export hasil ujian ke Excel/CSV
- Export laporan PDF per siswa atau per ujian
- Backup database

---

## FAQ & Troubleshooting

### Pertanyaan Umum (Siswa)

**Q: Bagaimana jika koneksi internet terputus saat ujian?**
A: Jawaban yang sudah disubmit akan tersimpan. Login kembali dan lanjutkan ujian. Pastikan submit sebelum waktu habis.

**Q: Apakah bisa mengulang ujian?**
A: Tergantung pengaturan admin. Beberapa ujian memperbolehkan retry, beberapa tidak.

**Q: Skor IRT itu apa?**
A: Skor IRT (Item Response Theory) adalah metode penilaian yang mempertimbangkan tingkat kesulitan soal dan kemampuan peserta untuk menghasilkan skor yang lebih akurat.

**Q: Mengapa peringkat saya berubah setelah semua selesai ujian?**
A: Peringkat dihitung berdasarkan skor relatif terhadap peserta lain. Semakin banyak yang selesai, peringkat dapat berubah.

**Q: File PDF tidak terunduh, apa yang harus dilakukan?**
A: 
- Pastikan browser mengizinkan download
- Cek apakah ada popup blocker yang aktif
- Coba gunakan browser lain
- Hubungi admin jika masalah berlanjut

**Q: Apakah laporan PDF bisa diedit?**
A: Tidak, laporan PDF bersifat final dan tidak dapat diedit. Ini untuk menjaga integritas data.

### Pertanyaan Umum (Admin)

**Q: Import Excel gagal terus, kenapa?**
A: 
- Pastikan format file .xlsx atau .xls
- Cek apakah kolom wajib sudah terisi semua
- Gunakan template resmi yang disediakan
- Pastikan nilai `difficulty`, `question_type`, dan `correct_answer` sesuai format
- Lihat detail error pada hasil import

**Q: Bagaimana cara reset password siswa?**
A: Login ke Django Admin Panel (`/admin`), cari user siswa, dan ubah password.

**Q: Parameter IRT tidak valid terus meskipun sudah kalibrasi?**
A: 
- Pastikan soal memiliki cukup data jawaban siswa (minimal 30-50 responden)
- Cek apakah soal terlalu mudah/sulit (semua benar atau semua salah)
- Pertimbangkan untuk set parameter manual atau nonaktifkan soal

**Q: Siswa tidak bisa melihat hasil ujian?**
A: 
- Pastikan ujian sudah disubmit
- Pastikan hasil sudah dihitung (cek status is_final=True)
- Jalankan kalkulasi hasil manual jika perlu

**Q: Bagaimana cara backup data?**
A: 
- Gunakan `python manage.py dumpdata` untuk backup database
- Export hasil ujian ke Excel secara berkala
- Download semua laporan PDF untuk arsip

**Q: Berapa lama waktu generate PDF?**
A: Tergantung kompleksitas data, biasanya 2-5 detik per laporan. Untuk generate massal, gunakan fitur batch export.

### Error Messages & Solutions

#### Error 401 Unauthorized
- **Penyebab**: Token kadaluarsa
- **Solusi**: Logout dan login kembali

#### Error 403 Forbidden
- **Penyebab**: Akses ditolak, role tidak sesuai
- **Solusi**: Pastikan login dengan akun yang tepat (siswa/admin)

#### Error 404 Not Found
- **Penyebab**: Data tidak ditemukan
- **Solusi**: Pastikan ID atau parameter sudah benar

#### Error 500 Internal Server Error
- **Penyebab**: Error di backend
- **Solusi**: 
  - Cek log backend (`python manage.py runserver`)
  - Hubungi administrator sistem
  - Coba refresh halaman

#### Import Excel Error: "Kolom tidak ditemukan"
- **Solusi**: 
  - Download dan gunakan template resmi
  - Pastikan header kolom persis sama dengan template
  - Jangan ubah nama kolom

#### PDF Generate Error: "Template tidak ditemukan"
- **Solusi**:
  - Pastikan ReportLab terinstall: `pip install reportlab`
  - Restart backend server
  - Cek log error untuk detail

### Tips Performa

**Untuk Siswa:**
- Gunakan browser Chrome atau Firefox versi terbaru
- Tutup tab/aplikasi lain yang tidak perlu
- Pastikan koneksi internet minimal 2 Mbps
- Hindari menggunakan VPN saat ujian

**Untuk Admin:**
- Import soal dalam batch kecil (50-100 soal per file)
- Jalankan kalibrasi IRT saat traffic rendah (malam hari)
- Generate laporan PDF per batch, tidak sekaligus semua siswa
- Lakukan backup database secara rutin

---

## Kontak & Support

### Bantuan Teknis
- Email: admin@sekolah.ac.id
- Telepon: 021-xxxx-xxxx
- Support Hours: Senin-Jumat, 08:00-17:00 WIB

### Pelaporan Bug
Jika menemukan bug atau error:
1. Screenshot layar error
2. Catat langkah-langkah yang menyebabkan error
3. Kirim ke email support dengan detail:
   - Browser yang digunakan
   - Waktu kejadian
   - Pesan error
   - Screenshot

### Request Fitur Baru
Punya ide untuk fitur baru? Sampaikan melalui email atau form feedback di aplikasi.

---

## Update Log

### Version 1.2 (Current)
- ✨ **FITUR BARU**: Unduh laporan hasil ujian dalam format PDF
- ✨ **FITUR BARU**: Download template Excel untuk import soal
- 🐛 Perbaikan bug pada perhitungan IRT
- 🔧 Optimasi performa loading hasil ujian
- 📱 Perbaikan tampilan responsive pada mobile

### Version 1.1
- ✨ Sistem ranking real-time
- 🔧 Perbaikan timer countdown
- 📊 Dashboard statistik yang lebih informatif

### Version 1.0
- 🎉 Rilis pertama
- 📝 Manajemen soal dan ujian
- 🎯 Penilaian IRT
- 📈 Dashboard hasil

---

## Lisensi & Hak Cipta

© 2024 Simulasi UTBK. All rights reserved.
Aplikasi ini dikembangkan untuk keperluan pendidikan.

---

**Terakhir diperbarui**: 16 Desember 2024

*Panduan ini akan terus diperbarui seiring dengan pengembangan fitur baru.*
