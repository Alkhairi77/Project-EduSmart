# Website Simulasi UTBK

Website simulasi UTBK untuk SMA dengan kapasitas 200 siswa.

## Fitur Utama
- Pengelolaan subtes dengan pengaturan waktu
- Import soal dari Excel
- Pengelolaan ujian dan jadwal
- Sistem penilaian IRT
- Dashboard hasil dan ranking

## Teknologi
- **Backend**: Django + Django REST Framework
- **Frontend**: Vue.js 3
- **Database**: PostgreSQL
- **Real-time**: Django Channels

## Struktur Proyek
```
utbk-simulation/
├── backend/          # Django backend
├── frontend/         # Vue.js frontend
├── docs/            # Dokumentasi
└── docker/          # Docker configuration
```

## Setup Development
1. Clone repository
2. Setup backend: `cd backend && pip install -r requirements.txt`
3. Setup frontend: `cd frontend && npm install`
4. Run migrations: `python manage.py migrate`
5. Start development servers

## License
Private project for educational purposes.
