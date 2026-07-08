"""
routers/products.py
-------------------
Endpoint untuk data produk (products).

Endpoint tersedia:
  GET /products                  - daftar semua produk (dengan pagination)
  GET /products/{product_id}     - detail satu produk berdasarkan ID
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import PaginatedResponse, ProductResponse
from app.utils import setup_logger, validate_pagination

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

logger = setup_logger("router.products")


def _row_to_product(row) -> ProductResponse:
    """Konversi tuple hasil query SQLAlchemy ke schema ProductResponse."""
    return ProductResponse(
        product_id=row.product_id,
        product_name=row.product_name,
        aisle_id=row.aisle_id,
        department_id=row.department_id,
        aisle_name=row.aisle_name,
        department_name=row.department_name,
    )


@router.get(
    "/",
    response_model=PaginatedResponse[ProductResponse],
    summary="Daftar Semua Produk",
    description="Mengembalikan daftar seluruh produk beserta nama aisle dan departemennya. Mendukung pencarian, kategori, dan pengurutan acak.",
)
def list_products(
    skip: int = Query(default=0, ge=0, description="Offset pagination"),
    limit: int = Query(
        default=50, ge=1, le=100, description="Jumlah data per halaman (maks 100)"
    ),
    department: str = Query(default=None, description="Filter berdasarkan departemen"),
    random: bool = Query(default=False, description="Urutan acak jika True"),
    search: str = Query(default=None, description="Cari berdasarkan nama produk"),
    db: Session = Depends(get_db),
):
    skip, limit = validate_pagination(skip, limit)
    total, rows = crud.get_all_products(
        db, skip=skip, limit=limit, department=department, random=random, search=search
    )
    logger.info(
        f"GET /products | skip={skip} limit={limit} | department={department} random={random} search={search} | total={total}"
    )
    return PaginatedResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=[_row_to_product(r) for r in rows],
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Detail Produk",
    description="Mengembalikan detail satu produk berdasarkan product_id.",
    responses={
        404: {"description": "Produk tidak ditemukan"},
    },
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    row = crud.get_product_by_id(db, product_id=product_id)
    if not row:
        logger.warning(f"GET /products/{product_id} | 404 Not Found")
        raise HTTPException(
            status_code=404,
            detail=f"Produk dengan ID {product_id} tidak ditemukan.",
        )
    logger.info(f"GET /products/{product_id} | OK")
    return _row_to_product(row)
