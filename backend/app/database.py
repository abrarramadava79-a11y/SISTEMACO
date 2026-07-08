"""
database.py
-----------
Konfigurasi koneksi database menggunakan SQLAlchemy.
Menyediakan:
  - engine   : koneksi ke MySQL
  - SessionLocal : factory untuk membuat sesi database
  - Base     : kelas dasar untuk semua model ORM
  - get_db   : dependency FastAPI untuk inject sesi ke setiap endpoint
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

# Engine: koneksi utama ke MySQL
# pool_pre_ping=True -> otomatis cek koneksi sebelum dipakai (mencegah stale connection)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,        # maksimal 10 koneksi simultan
    max_overflow=20,     # tambahan 20 jika pool penuh
)

# SessionLocal: factory untuk membuat sesi database baru
# autocommit=False -> kita kontrol commit secara manual
# autoflush=False  -> tidak otomatis flush sebelum query
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Kelas dasar untuk semua model ORM SQLAlchemy."""
    pass


def get_db():
    """
    Dependency FastAPI untuk menyediakan sesi database ke setiap endpoint.
    Sesi dibuka saat request masuk dan ditutup otomatis setelah request selesai.

    Cara pakai di router:
        db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
