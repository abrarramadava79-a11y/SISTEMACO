"""
routers/users.py
----------------
Endpoint untuk data pengguna (users).

Endpoint tersedia:
  GET /users             - daftar semua user (dengan pagination)
  GET /users/{user_id}   - detail satu user berdasarkan ID
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import (
    LoginByIdRequest,
    LoginRequest,
    PaginatedResponse,
    RegisterRequest,
    UserHistoryItem,
    UserResponse,
)
from app.utils import setup_logger, validate_pagination

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

logger = setup_logger("router.users")


@router.post(
    "/login",
    summary="Login User",
    description="Endpoint untuk autentikasi user.",
)
def login_user(
    req: LoginRequest,
    db: Session = Depends(get_db),
):
    user = crud.get_user_by_username(db, username=req.username)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="Username tidak ditemukan.",
        )
    if user.password != req.password:
        raise HTTPException(
            status_code=401,
            detail="Password salah.",
        )
    return {
        "message": "Login berhasil",
        "user_id": user.user_id,
        "username": user.username,
    }


@router.post(
    "/login-by-id",
    summary="Login dengan User ID",
    description="Endpoint login menggunakan user_id (angka) dan password.",
)
def login_by_id(
    req: LoginByIdRequest,
    db: Session = Depends(get_db),
):
    user = crud.get_user_by_id(db, user_id=req.user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User ID tidak ditemukan.",
        )
    if user.password != req.password:
        raise HTTPException(
            status_code=401,
            detail="Password salah.",
        )
    logger.info(f"POST /users/login-by-id | user_id={user.user_id} | OK")
    return {
        "message": "Login berhasil",
        "user_id": user.user_id,
        "username": user.username,
    }


@router.post(
    "/register",
    summary="Register User Baru",
    description="Mendaftarkan pengguna baru dengan username dan password.",
)
def register_user(
    req: RegisterRequest,
    db: Session = Depends(get_db),
):
    user = crud.get_user_by_username(db, username=req.username)
    if user:
        raise HTTPException(
            status_code=400,
            detail="Username sudah terdaftar.",
        )
    new_user = crud.create_user(db, username=req.username, password=req.password)
    return {
        "message": "Daftar berhasil",
        "user_id": new_user.user_id,
        "username": new_user.username,
    }


@router.get(
    "/",
    response_model=PaginatedResponse[UserResponse],
    summary="Daftar Semua User",
    description="Mengembalikan daftar seluruh user dengan pagination.",
)
def list_users(
    skip: int = Query(
        default=0, ge=0, description="Offset (mulai dari baris ke berapa)"
    ),
    limit: int = Query(
        default=100, ge=1, le=100, description="Jumlah data per halaman (maks 100)"
    ),
    db: Session = Depends(get_db),
):
    skip, limit = validate_pagination(skip, limit)
    total, users = crud.get_all_users(db, skip=skip, limit=limit)
    logger.info(f"GET /users | skip={skip} limit={limit} | total={total}")
    return PaginatedResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=users,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Detail User",
    description="Mengembalikan detail satu user berdasarkan user_id.",
    responses={
        404: {"description": "User tidak ditemukan"},
    },
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user:
        logger.warning(f"GET /users/{user_id} | 404 Not Found")
        raise HTTPException(
            status_code=404,
            detail=f"User dengan ID {user_id} tidak ditemukan.",
        )
    logger.info(f"GET /users/{user_id} | OK")
    return user


@router.get(
    "/{user_id}/history",
    response_model=PaginatedResponse[UserHistoryItem],
    summary="Riwayat Belanja User",
    description="Mengambil daftar produk yang pernah dibeli oleh user secara historis, terkelompok berdasarkan frekuensi pembelian.",
    responses={
        404: {"description": "User tidak ditemukan"},
    },
)
def get_user_history(
    user_id: int,
    skip: int = Query(default=0, ge=0, description="Offset pagination"),
    limit: int = Query(
        default=20, ge=1, le=100, description="Jumlah data per halaman (maks 100)"
    ),
    db: Session = Depends(get_db),
):
    skip, limit = validate_pagination(skip, limit)
    total, rows = crud.get_user_purchase_history(
        db, user_id=user_id, skip=skip, limit=limit
    )

    if total is None:
        logger.warning(f"GET /users/{user_id}/history | 404 User Not Found")
        raise HTTPException(
            status_code=404,
            detail=f"User dengan ID {user_id} tidak ditemukan.",
        )

    logger.info(
        f"GET /users/{user_id}/history | total={total} skip={skip} limit={limit}"
    )

    # Map row tuples/dicts to schema dicts
    data = []
    for r in rows:
        data.append(
            UserHistoryItem(
                product_id=r.product_id,
                product_name=r.product_name,
                aisle_id=r.aisle_id,
                department_id=r.department_id,
                aisle_name=r.aisle_name,
                department_name=r.department_name,
                purchase_count=r.purchase_count,
                last_order_number=r.last_order_number,
            )
        )

    return PaginatedResponse(total=total, skip=skip, limit=limit, data=data)
