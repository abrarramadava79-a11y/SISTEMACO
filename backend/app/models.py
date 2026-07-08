"""
models.py
---------
Definisi model ORM (Object-Relational Mapping) menggunakan SQLAlchemy.
Setiap kelas merepresentasikan satu tabel di database MySQL.

Tabel yang ada di database (hasil preprocessing offline):
  - aisles              : master lorong produk
  - departments         : master departemen produk
  - products            : master produk
  - users               : master pengguna
  - orders              : riwayat pesanan
  - recommendation_results : hasil rekomendasi ACO (offline)
"""

from sqlalchemy import (
    BigInteger,
    Column,
    Float,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Aisle(Base):
    """Tabel aisles: master kategori lorong di toko."""

    __tablename__ = "aisles"

    aisle_id = Column(Integer, primary_key=True)
    aisle_name = Column(String(255), nullable=False)

    # Relasi: satu aisle memiliki banyak produk
    products = relationship("Product", back_populates="aisle")


class Department(Base):
    """Tabel departments: master departemen produk."""

    __tablename__ = "departments"

    department_id = Column(Integer, primary_key=True)
    department_name = Column(String(100), nullable=False)

    # Relasi: satu department memiliki banyak produk
    products = relationship("Product", back_populates="department")


class Product(Base):
    """Tabel products: master seluruh produk e-commerce."""

    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True)
    product_name = Column(String(255), nullable=False)
    aisle_id = Column(Integer, ForeignKey("aisles.aisle_id"), nullable=False)
    department_id = Column(
        Integer, ForeignKey("departments.department_id"), nullable=False
    )

    # Relasi ke tabel master
    aisle = relationship("Aisle", back_populates="products")
    department = relationship("Department", back_populates="products")

    # Relasi ke hasil rekomendasi
    recommendation_results = relationship(
        "RecommendationResult", back_populates="product"
    )


class User(Base):
    """Tabel users: daftar seluruh pengguna sistem."""

    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True)
    password = Column(String(255), default="123")

    # Relasi ke orders dan hasil rekomendasi
    orders = relationship("Order", back_populates="user")
    recommendation_results = relationship("RecommendationResult", back_populates="user")


class Order(Base):
    """
    Tabel orders: riwayat pesanan pengguna.
    Digunakan untuk konteks historis (tidak untuk training ulang).
    """

    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    eval_set = Column(String(10))
    order_number = Column(Integer)
    order_dow = Column(SmallInteger, comment="0=Minggu, 6=Sabtu")
    order_hour_of_day = Column(SmallInteger, comment="Jam pemesanan 0-23")
    days_since_prior_order = Column(Float, comment="NULL jika order pertama")

    # Relasi ke user
    user = relationship("User", back_populates="orders")

    __table_args__ = (Index("idx_orders_user", "user_id"),)


class RecommendationResult(Base):
    """
    Tabel recommendation_results: hasil rekomendasi akhir pipeline offline.
    Data berasal dari: CF -> CBF -> Weighted Hybrid -> ACO Re-ranking.
    Backend hanya MEMBACA tabel ini, tidak pernah menulis.
    """

    __tablename__ = "recommendation_results"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False)
    rank_position = Column(
        Integer, nullable=False, comment="Urutan rekomendasi (1=terbaik)"
    )
    recommendation_score = Column(
        Float, nullable=False, comment="Skor akhir dari ACO re-ranking"
    )
    is_repeat_item = Column(
        SmallInteger, nullable=False, comment="1=pernah dibeli, 0=produk baru"
    )

    # Relasi
    user = relationship("User", back_populates="recommendation_results")
    product = relationship("Product", back_populates="recommendation_results")

    __table_args__ = (
        Index("idx_rec_user", "user_id"),
        Index("idx_rec_product", "product_id"),
        Index("idx_rec_rank", "rank_position"),
    )


class UserPurchaseHistory(Base):
    """
    Tabel user_purchase_history: histori pembelian flat dari dataset awal.
    Di-mapping secara ORM agar lebih berelasi dengan entitas lain.
    """

    __tablename__ = "user_purchase_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False)
    order_number = Column(Integer)

    # Relasi
    user = relationship("User", backref="purchase_history")
    product = relationship("Product", backref="purchase_history")

    __table_args__ = (
        Index("idx_uph_user", "user_id"),
        Index("idx_uph_product", "product_id"),
    )
