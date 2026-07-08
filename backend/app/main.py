"""
main.py
-------
Titik masuk utama aplikasi FastAPI.

Tugas file ini:
  1. Membuat instance aplikasi FastAPI
  2. Mengkonfigurasi CORS (agar Vue.js bisa mengakses API)
  3. Mendaftarkan semua router (users, products, recommendations)
  4. Menyediakan endpoint health-check (/ping)
  5. Menjalankan logging saat startup

Cara menjalankan:
  cd backend
  uvicorn app.main:app --reload --port 8000

Dokumentasi API otomatis tersedia di:
  http://localhost:8000/docs     (Swagger UI)
  http://localhost:8000/redoc    (ReDoc)
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import products, recommendations, users
from app.utils import setup_logger

logger = setup_logger("main")


# ============================================================
# LIFESPAN (startup & shutdown)
# ============================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Dijalankan saat server mulai dan dimatikan."""
    logger.info("=" * 55)
    logger.info(f"  {settings.API_TITLE} v{settings.API_VERSION}")
    logger.info(
        f"  Database  : {settings.DB_NAME} @ {settings.DB_HOST}:{settings.DB_PORT}"
    )
    logger.info("  Docs      : /docs")
    logger.info("=" * 55)
    yield
    logger.info("Server dimatikan.")


# ============================================================
# INISIALISASI APLIKASI
# ============================================================

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ============================================================
# CORS MIDDLEWARE
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# ============================================================
# REGISTRASI ROUTER
# Semua endpoint dikelompokkan per resource
# ============================================================

app.include_router(users.router)
app.include_router(products.router)
app.include_router(recommendations.router)

# ============================================================
# ENDPOINT HEALTH CHECK
# ============================================================


@app.get(
    "/ping",
    tags=["Health"],
    summary="Health Check",
    description="Cek apakah server API sedang berjalan.",
)
def ping():
    """
    Endpoint sederhana untuk memastikan server aktif.
    Berguna untuk monitoring atau pengecekan awal dari frontend.
    """
    return {
        "status": "ok",
        "message": "Server aktif",
        "api": settings.API_TITLE,
        "version": settings.API_VERSION,
    }
