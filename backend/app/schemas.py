"""
schemas.py
----------
Definisi schema Pydantic untuk validasi request dan format response API.
Schema ini yang akan muncul di dokumentasi Swagger (/docs).

Pola penamaan:
  - *Base    : field dasar yang dipakai bersama
  - *Response: schema untuk response ke client (frontend Vue.js)
  - Paginated*: response yang sudah dibungkus dengan informasi pagination
"""

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

# Generic type untuk pagination
T = TypeVar("T")


# ============================================================
# SCHEMA PAGINATION - dipakai oleh semua endpoint list
# ============================================================


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Wrapper response untuk data yang menggunakan pagination.
    Frontend bisa membaca 'total' untuk menentukan jumlah halaman.
    """

    total: int = Field(description="Total seluruh data di database")
    skip: int = Field(description="Jumlah data yang dilompati (offset)")
    limit: int = Field(description="Jumlah data per halaman")
    data: List[T] = Field(description="Isi data pada halaman ini")


# ============================================================
# SCHEMA USER
# ============================================================


class UserResponse(BaseModel):
    """Response untuk data satu pengguna."""

    user_id: int = Field(description="ID unik pengguna")
    username: str = Field(description="Username pengguna")

    model_config = {"from_attributes": True}


class RegisterRequest(BaseModel):
    """Schema untuk pendaftaran user baru."""

    username: str = Field(description="Username pengguna")
    password: str = Field(description="Kata sandi pengguna")


class LoginRequest(BaseModel):
    """Schema untuk request login menggunakan username."""

    username: str = Field(description="Username pengguna")
    password: str = Field(description="Kata sandi pengguna")


class LoginByIdRequest(BaseModel):
    """Schema untuk request login menggunakan user_id (integer)."""

    user_id: int = Field(description="ID pengguna (angka)")
    password: str = Field(description="Kata sandi pengguna")


# ============================================================
# SCHEMA PRODUCT
# ============================================================


class ProductResponse(BaseModel):
    """Response untuk data satu produk (dengan nama aisle & department)."""

    product_id: int = Field(description="ID unik produk")
    product_name: str = Field(description="Nama produk")
    aisle_id: int = Field(description="ID lorong produk")
    department_id: int = Field(description="ID departemen produk")
    aisle_name: Optional[str] = Field(None, description="Nama lorong")
    department_name: Optional[str] = Field(None, description="Nama departemen")

    model_config = {"from_attributes": True}


# ============================================================
# SCHEMA RECOMMENDATION
# ============================================================


class RecommendationItem(BaseModel):
    """
    Response untuk satu item rekomendasi.
    Menggabungkan data dari recommendation_results + products + aisles + departments.
    Ini adalah response utama yang dikonsumsi frontend Vue.js.
    """

    user_id: int = Field(description="ID pengguna pemilik rekomendasi")
    rank_position: int = Field(description="Urutan rekomendasi (1 = terbaik)")
    product_id: int = Field(description="ID produk yang direkomendasikan")
    product_name: str = Field(description="Nama produk")
    aisle: str = Field(description="Nama lorong produk")
    department: str = Field(description="Nama departemen produk")
    recommendation_score: float = Field(
        description="Skor akhir rekomendasi dari pipeline ACO"
    )
    is_repeat_item: int = Field(
        description="1 = produk pernah dibeli pengguna, 0 = produk baru"
    )

    model_config = {"from_attributes": True}


# ============================================================
# SCHEMA HISTORY (RIWAYAT TRANSAKSI)
# ============================================================


class UserHistoryItem(BaseModel):
    """Schema untuk item riwayat pembelian produk oleh pengguna."""

    product_id: int = Field(description="ID unik produk")
    product_name: str = Field(description="Nama produk")
    aisle_id: int = Field(description="ID lorong produk")
    department_id: int = Field(description="ID departemen produk")
    aisle_name: Optional[str] = Field(None, description="Nama lorong")
    department_name: Optional[str] = Field(None, description="Nama departemen")
    purchase_count: int = Field(description="Jumlah kali produk dibeli")
    last_order_number: int = Field(description="Nomor order terakhir produk ini dibeli")

    model_config = {"from_attributes": True}
