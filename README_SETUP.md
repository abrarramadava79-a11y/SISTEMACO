# Panduan Instalasi dan Menjalankan Project Skripsi

Repository ini terdiri dari tiga bagian utama:
1. **`recommender`**: Pipeline offline sistem rekomendasi (Collaborative Filtering, Content-Based Filtering, Hybrid, dan optimasi Ant Colony Optimization / ACO).
2. **`backend`**: REST API berbasis FastAPI (Python) untuk menyajikan hasil rekomendasi dari database ke frontend.
3. **`frontend`**: Aplikasi antarmuka pengguna berbasis Vue 3 + Vite.

Berikut adalah panduan lengkap untuk memasang dan menjalankan seluruh komponen project ini.

---

## 📋 Prasyarat Sistem
Sebelum memulai, pastikan perangkat Anda sudah terpasang:
- **Python** (versi 3.10 ke atas)
- **Node.js** (LTS / versi 18 ke atas)
- **MySQL Server** (atau XAMPP / Laragon) yang sudah memiliki database `skripsi_rekomendasi`.

---

## 🛠️ Langkah-Langkah Instalasi

### 1. Konfigurasi & Jalankan Database MySQL
- Pastikan server MySQL Anda aktif (pada port `3307` sesuai konfigurasi bawaan, atau ubah di file `.env`).
- Pastikan database `skripsi_rekomendasi` sudah terisi dengan tabel dan data dataset (*products*, *users*, *aisles*, *departments*, *orders*, dan *recommendation_results*).

---

### 2. Instalasi & Menjalankan Backend (FastAPI)
Buka terminal baru, lalu ikuti langkah-langkah berikut:

1. **Masuk ke folder backend**:
   ```bash
   cd backend
   ```

2. **Buat Virtual Environment** (Opsional, sangat direkomendasikan):
   ```bash
   python -m venv venv
   ```
   *Mengaktifkan virtual environment:*
   - Windows (PowerShell): `.\venv\Scripts\Activate.ps1`
   - Windows (CMD): `.\venv\Scripts\activate.bat`
   - Mac/Linux: `source venv/bin/activate`

3. **Instal dependensi Python**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Konfigurasi file `.env`**:
   Buka file `backend/.env` dan pastikan kredensial database sesuai dengan MySQL Anda:
   ```ini
   DB_HOST=localhost
   DB_PORT=3307
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=skripsi_rekomendasi
   ```

5. **Jalankan server Backend**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   API akan berjalan di `http://localhost:8000` dan dokumentasi Swagger interaktif dapat diakses di `http://localhost:8000/docs`.

---

### 3. Instalasi & Menjalankan Frontend (Vue 3 + Vite)
Buka terminal baru lainnya, lalu ikuti langkah-langkah berikut:

1. **Masuk ke folder frontend**:
   ```bash
   cd frontend
   ```

2. **Instal dependensi Node.js**:
   ```bash
   npm install
   ```

3. **Konfigurasi file `.env`**:
   Pastikan file `frontend/.env` mengarah ke URL API backend Anda:
   ```ini
   VITE_API_BASE_URL=http://localhost:8000
   ```

4. **Jalankan server Frontend**:
   ```bash
   npm run dev
   ```
   Aplikasi Vue akan berjalan (biasanya di `http://localhost:5173` atau `http://localhost:5174`). Buka URL tersebut di browser Anda.

---

### 4. Menjalankan Pipeline Rekomendasi (recommender)
Bagian ini digunakan jika Anda ingin melakukan preprocessing dataset mentah, melatih model, atau mengevaluasi metrik akurasi rekomendasi secara offline.

1. **Masuk ke folder recommender**:
   ```bash
   cd recommender
   ```

2. **Jalankan Preprocessing Data**:
   Untuk menggabungkan data transaksi dan membagi data menjadi Train Set (80%) dan Test Set (20%):
   ```bash
   python preprocessing/data_preprocessing.py
   ```

3. **Jalankan Pipeline Model & Evaluasi**:
   Untuk melatih model CF, CBF, Hybrid, melakukan reranking dengan ACO, mengevaluasi akurasi metrik, serta menyimpan hasil rekomendasi ke CSV:
   ```bash
   python run_recommender.py
   ```
   Hasil csv rekomendasi akan disimpan di folder `recommender/output`.

---

## ⚡ Ringkasan Perintah Cepat (Running State)
Setiap kali ingin menjalankan aplikasi untuk digunakan/demo:
1. **Jalankan MySQL** (XAMPP/Laragon/Docker).
2. **Terminal 1 (Backend)**:
   ```bash
   cd backend
   .\venv\Scripts\activate
   uvicorn app.main:app --reload --port 8000
   ```
3. **Terminal 2 (Frontend)**:
   ```bash
   cd frontend
   npm run dev
   ```
