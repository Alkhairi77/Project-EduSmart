# Setup Website Simulasi UTBK

## Struktur Proyek
```
utbk-simulation/
├── backend/          # Django backend
│   ├── accounts/     # User management
│   ├── exams/        # Exam management
│   ├── questions/    # Question management
│   ├── results/      # Results & IRT
│   └── utbk_simulation/
├── frontend/         # Vue.js frontend
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── stores/
│   │   └── router/
│   └── package.json
├── docs/            # Dokumentasi
└── docker/          # Docker configuration
```

## Setup Development

### 1. Backend (Django)

```bash
# Masuk ke folder backend
cd backend

# Aktifkan virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Jalankan migrations
python manage.py migrate

# Buat superuser
python manage.py createsuperuser

# Jalankan server
python manage.py runserver 8000
```

### 2. Frontend (Vue.js)

```bash
# Masuk ke folder frontend
cd frontend

# Install dependencies
npm install

# Jalankan development server
npm run dev
```

## Akses Aplikasi

- **Backend API**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin
- **Frontend**: http://localhost:3000

## Fitur yang Sudah Diimplementasi

### Backend (Django)
- ✅ Custom User model dengan role (admin/student)
- ✅ Models untuk sistem UTBK lengkap
- ✅ Django Admin interface
- ✅ REST API dengan JWT authentication
- ✅ CORS configuration
- ✅ Database migrations

### Frontend (Vue.js)
- ✅ Vue 3 dengan Composition API
- ✅ Vue Router untuk navigation
- ✅ Pinia untuk state management
- ✅ Axios untuk HTTP requests
- ✅ Responsive design
- ✅ Login system
- ✅ Dashboard untuk admin dan siswa

## Models yang Tersedia

### Accounts
- **User**: Extended user model dengan role dan data siswa

### Questions
- **Subject**: Mata pelajaran
- **Question**: Soal dengan parameter IRT
- **Choice**: Pilihan jawaban
- **QuestionImage**: Gambar untuk soal
- **QuestionImportLog**: Log import Excel

### Exams
- **Subtest**: Subtes dengan durasi dan mata pelajaran
- **Exam**: Ujian utama dengan jadwal
- **ExamSession**: Sesi ujian
- **ExamParticipation**: Partisipasi siswa

### Results
- **StudentAnswer**: Jawaban siswa
- **ExamResult**: Hasil ujian dengan skor IRT
- **SubjectResult**: Hasil per mata pelajaran
- **Ranking**: Ranking siswa
- **IRTParameter**: Parameter IRT untuk kalibrasi

## Langkah Selanjutnya

1. **Setup API Endpoints**: Buat views dan serializers untuk REST API
2. **Implementasi IRT**: Buat algoritma penilaian IRT
3. **Import Excel**: Fitur import soal dari Excel
4. **Real-time Features**: WebSocket untuk timer dan notifikasi
5. **Testing**: Unit tests dan integration tests
6. **Deployment**: Setup untuk production

## Credentials Default

- **Admin**: username: `admin`, password: `admin123`
- **Database**: SQLite (development), PostgreSQL (production)

## Troubleshooting

### Backend Issues
- Pastikan virtual environment aktif
- Jalankan `python manage.py migrate` jika ada error database
- Cek `python manage.py check` untuk validasi

### Frontend Issues
- Pastikan Node.js terinstall
- Jalankan `npm install` untuk install dependencies
- Cek `npm run dev` untuk development server

## Support

Untuk pertanyaan atau bantuan, silakan buat issue di repository atau hubungi developer.
