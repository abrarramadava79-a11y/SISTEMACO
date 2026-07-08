"""
crud.py
-------
Fungsi-fungsi operasi database (Create, Read, Update, Delete).
Pada sistem ini hanya ada operasi READ karena backend bersifat read-only
(semua rekomendasi sudah dihitung secara offline).

Fungsi di sini menerima SQLAlchemy Session dan mengembalikan data model/tuple.
"""

from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app import models

# ============================================================
# CRUD: USERS
# ============================================================


def get_all_users(db: Session, skip: int = 0, limit: int = 100):
    """
    Ambil daftar semua user dengan pagination.

    Returns:
        total (int): total seluruh user di database
        users (list): daftar user pada halaman ini
    """
    total = db.query(func.count(models.User.user_id)).scalar()
    users = (
        db.query(models.User)
        .order_by(models.User.user_id.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return total, users


def get_user_by_id(db: Session, user_id: int):
    """
    Cari satu user berdasarkan user_id.

    Returns:
        User object jika ditemukan, None jika tidak ada.
    """
    return db.query(models.User).filter(models.User.user_id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, username: str, password: str = "123"):
    new_user = models.User(username=username, password=password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# ============================================================
# CRUD: PRODUCTS
# ============================================================


def get_all_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    department: str = None,
    random: bool = False,
    search: str = None,
):
    """
    Ambil daftar semua produk dengan JOIN ke aisles dan departments.
    Mendukung filter departemen/kategori, pencarian nama, dan pengurutan acak.

    Returns:
        total (int): total seluruh produk
        rows (list of tuple): data produk + nama aisle + nama department
    """
    query = (
        db.query(
            models.Product.product_id,
            models.Product.product_name,
            models.Product.aisle_id,
            models.Product.department_id,
            models.Aisle.aisle_name,
            models.Department.department_name,
        )
        .join(models.Aisle, models.Product.aisle_id == models.Aisle.aisle_id)
        .join(
            models.Department,
            models.Product.department_id == models.Department.department_id,
        )
    )

    if department:
        query = query.filter(models.Department.department_name == department)

    if search:
        query = query.filter(models.Product.product_name.like(f"%{search}%"))

    if random:
        query = query.order_by(func.rand())
    else:
        query = query.order_by(models.Product.product_id.asc())

    total = query.count()
    rows = query.offset(skip).limit(limit).all()
    return total, rows


def get_product_by_id(db: Session, product_id: int):
    """
    Cari satu produk berdasarkan product_id, dengan JOIN nama aisle & department.

    Returns:
        tuple (product_id, product_name, aisle_id, dept_id, aisle_name, dept_name)
        atau None jika tidak ditemukan.
    """
    return (
        db.query(
            models.Product.product_id,
            models.Product.product_name,
            models.Product.aisle_id,
            models.Product.department_id,
            models.Aisle.aisle_name,
            models.Department.department_name,
        )
        .join(models.Aisle, models.Product.aisle_id == models.Aisle.aisle_id)
        .join(
            models.Department,
            models.Product.department_id == models.Department.department_id,
        )
        .filter(models.Product.product_id == product_id)
        .first()
    )


# ============================================================
# CRUD: RECOMMENDATIONS
# ============================================================


def get_recommendations_by_user(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
):
    """
    Ambil daftar rekomendasi untuk user tertentu.
    Melakukan JOIN: recommendation_results + products + aisles + departments.
    Diurutkan berdasarkan rank_position ASC (rekomendasi terbaik di atas).

    Returns:
        (total, rows) jika user ditemukan
        (None, None)  jika user tidak ada di database
    """
    # Validasi: pastikan user ada dulu
    user_exists = (
        db.query(models.User.user_id).filter(models.User.user_id == user_id).first()
    )
    if not user_exists:
        return None, None

    # Query utama dengan JOIN tiga tabel
    query = (
        db.query(
            models.RecommendationResult.user_id,
            models.RecommendationResult.rank_position,
            models.RecommendationResult.product_id,
            models.Product.product_name,
            models.Aisle.aisle_name,
            models.Department.department_name,
            models.RecommendationResult.recommendation_score,
            models.RecommendationResult.is_repeat_item,
        )
        .join(
            models.Product,
            models.RecommendationResult.product_id == models.Product.product_id,
        )
        .join(
            models.Aisle,
            models.Product.aisle_id == models.Aisle.aisle_id,
        )
        .join(
            models.Department,
            models.Product.department_id == models.Department.department_id,
        )
        .filter(models.RecommendationResult.user_id == user_id)
        .order_by(models.RecommendationResult.rank_position.asc())
    )

    total = query.count()
    rows = query.offset(skip).limit(limit).all()
    return total, rows


# ============================================================
# CRUD: PURCHASE HISTORY (RIWAYAT TRANSAKSI)
# ============================================================


def get_user_purchase_history(
    db: Session, user_id: int, skip: int = 0, limit: int = 20
):
    """
    Mengambil riwayat transaksi pembelian produk oleh user.
    Menggunakan SQLAlchemy ORM agar lebih terstruktur dan berelasi.
    Dikelompokkan berdasarkan produk, diurutkan dari order terakhir dan frekuensi beli terbanyak.
    """
    # Pastikan user valid
    user_exists = (
        db.query(models.User.user_id).filter(models.User.user_id == user_id).first()
    )
    if not user_exists:
        return None, None

    # Query total produk unik yang dibeli user
    total = (
        db.query(func.count(func.distinct(models.UserPurchaseHistory.product_id)))
        .filter(models.UserPurchaseHistory.user_id == user_id)
        .scalar()
    )

    if total == 0:
        return 0, []

    # Query detail list produk dengan pengelompokan (grouping) & pagination via ORM
    query = (
        db.query(
            models.Product.product_id,
            models.Product.product_name,
            models.Product.aisle_id,
            models.Product.department_id,
            models.Aisle.aisle_name,
            models.Department.department_name,
            func.count(models.UserPurchaseHistory.id).label("purchase_count"),
            func.max(models.UserPurchaseHistory.order_number).label(
                "last_order_number"
            ),
        )
        .join(
            models.Product,
            models.UserPurchaseHistory.product_id == models.Product.product_id,
        )
        .join(models.Aisle, models.Product.aisle_id == models.Aisle.aisle_id)
        .join(
            models.Department,
            models.Product.department_id == models.Department.department_id,
        )
        .filter(models.UserPurchaseHistory.user_id == user_id)
        .group_by(
            models.Product.product_id,
            models.Product.product_name,
            models.Product.aisle_id,
            models.Product.department_id,
            models.Aisle.aisle_name,
            models.Department.department_name,
        )
        .order_by(
            func.max(models.UserPurchaseHistory.order_number).desc(),
            func.count(models.UserPurchaseHistory.id).desc(),
        )
    )

    rows = query.offset(skip).limit(limit).all()
    return total, rows
