"""
config.py
---------
Membaca konfigurasi dari file .env menggunakan python-dotenv.
Semua pengaturan sistem (koneksi DB, dll.) terpusat di sini.
"""

import os

from dotenv import load_dotenv

# Muat variabel dari file .env yang ada di folder backend/
load_dotenv()


class Settings:
    """Kelas penampung seluruh konfigurasi aplikasi."""

    # Koneksi MySQL
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3307"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "skripsi_rekomendasi")

    # Pengaturan API
    API_TITLE: str = "Sistem Rekomendasi E-Commerce API"
    API_DESCRIPTION: str = (
        "REST API untuk Sistem Rekomendasi Produk E-Commerce "
        "menggunakan Hybrid CF + CBF dengan Optimasi ACO. "
        "Backend hanya membaca hasil rekomendasi dari database MySQL."
    )
    API_VERSION: str = "1.0.0"

    # CORS: daftar origin yang diizinkan mengakses API
    # Di production, isi ALLOWED_ORIGINS di .env dengan domain frontend
    # Contoh: ALLOWED_ORIGINS=https://myapp.vercel.app,https://myapp.netlify.app
    @property
    def ALLOWED_ORIGINS(self) -> list:
        raw = os.getenv("ALLOWED_ORIGINS", "")
        if raw:
            return [o.strip() for o in raw.split(",") if o.strip()]
        # Default: izinkan localhost untuk development
        return [
            "http://localhost:5173",
            "http://localhost:3000",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:3000",
        ]

    @property
    def DATABASE_URL(self) -> str:
        """Buat URL koneksi SQLAlchemy dari variabel .env."""
        return (
            f"mysql+mysqlconnector://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset=utf8mb4"
        )


# Instance tunggal yang dipakai di seluruh aplikasi
settings = Settings()
