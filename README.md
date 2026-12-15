# ParkirTULT — Sistem Informasi Parkir Motor TULT

Kelompok **BeKawan** · Kelas **IF-48-12** · Universitas Telkom

Aplikasi web pengelolaan parkir motor mahasiswa TULT dengan backend Flask dan antarmuka dashboard responsif.

## Teknologi
- Backend: Python Flask
- Frontend: HTML, CSS, JavaScript (vanilla, tanpa library eksternal)
- Manifest dependency JavaScript: `package.json` (tidak ada package npm tambahan yang diperlukan)
- Autentikasi: Flask session dan password hash
- Data prototipe: file JSON

## Fitur
- Dashboard kapasitas parkir dan aktivitas terbaru
- Profil anggota kelompok
- Login dan registrasi
- CRUD mahasiswa, kendaraan, area parkir, dan transaksi
- Parkir masuk menggunakan NIM
- Parkir keluar menggunakan NIM
- Riwayat parkir dan REST API

## Menjalankan secara lokal (Windows / VS Code)

1. Clone repository:
   ```powershell
   git clone https://github.com/gumilangrabbani64/BeKawan.git
   cd BeKawan
   ```
2. Buat dan aktifkan virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   Jika PowerShell memblokir aktivasi, jalankan:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```
3. Siapkan konfigurasi lokal dengan menyalin file contoh:
   ```powershell
   Copy-Item .env.example .env
   ```
   Buka `.env`, lalu ganti nilai `SECRET_KEY` dengan string acak. Kamu bisa membuatnya melalui:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
4. Install dependency dan jalankan:
   ```powershell
   pip install -r requirements.txt
   python app.py
   ```
5. Buka http://127.0.0.1:5000 lalu buat akun di halaman Register.

### Pemeriksaan dan pengujian

Install dependency pengembangan dengan `pip install -r requirements-dev.txt`, periksa JavaScript dengan `npm run check`, lalu jalankan pengujian backend menggunakan `python -m pytest -q`. GitHub Actions juga menjalankan pemeriksaan ini pada setiap push dan pull request.

## Deploy ke Vercel

Repository ini terhubung ke project Vercel **be-kawan**. Setiap push ke branch `main` memicu deployment production otomatis.

Konfigurasi deployment berada di `vercel.json` dan menggunakan Python runtime untuk menjalankan `app.py`.

Atur environment variable berikut di Vercel → Project Settings → Environment Variables:
- `SECRET_KEY`: wajib diisi dengan string acak panjang dan rahasia untuk menandatangani session Flask. Buat dengan `python -c "import secrets; print(secrets.token_hex(32))"`. Tambahkan untuk Production dan Preview jika keduanya digunakan. Aplikasi menghentikan startup di Vercel jika variabel ini belum diatur.

Untuk lokal, simpan nilai tersebut di file `.env` (file ini tidak diunggah ke GitHub).

Jangan menyimpan nilai rahasia di repository atau membagikannya di chat.

## Batasan penyimpanan pada Vercel

Di Vercel, filesystem aplikasi bersifat sementara dan hanya direktori `/tmp` yang dapat ditulis. Aplikasi menyalin file JSON awal ke `/tmp/bekawan_data` saat instance mulai agar operasi tidak gagal karena direktori aplikasi read-only.

**Penting:** data yang ditulis ke file JSON di `/tmp` tidak dijamin permanen atau konsisten antar-instance/serverless invocation. Penggunaan `/tmp` hanya mencegah error penulisan pada filesystem read-only; ini bukan penyimpanan permanen. Untuk penggunaan multi-pengguna dan data penting, aplikasi harus dihubungkan ke database terkelola (misalnya PostgreSQL). Integrasi database belum diaktifkan karena kredensial harus dibuat dan disediakan oleh pemilik project. Jangan gunakan data demo untuk data penting.

## API utama
- `GET /api/dashboard`
- `GET, POST /api/mahasiswa`
- `PUT, DELETE /api/mahasiswa/<id>`
- `GET, POST /api/kendaraan`
- `PUT, DELETE /api/kendaraan/<id>`
- `GET, POST /api/area_parkir`
- `PUT, DELETE /api/area_parkir/<id>`
- `GET, POST /api/data_parkir`
- `PUT, DELETE /api/data_parkir/<id>`
- `POST /api/parkir/masuk`
- `POST /api/parkir/keluar`
- `GET /api/lookup/mahasiswa?nim=...`
- `GET /api/riwayat`
- `GET /api/health`

## Pengembangan lokal
Gunakan `FLASK_DEBUG=1` hanya di komputer lokal. Jangan aktifkan Flask debug di deployment publik.
