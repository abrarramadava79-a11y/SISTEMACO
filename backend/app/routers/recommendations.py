"""
routers/recommendations.py
--------------------------
Endpoint utama sistem rekomendasi.

Endpoint tersedia:
  GET /recommendations/{user_id}
    Mengambil seluruh rekomendasi produk untuk user tertentu.
    Data diambil dari tabel recommendation_results dengan JOIN ke:
      - products (nama produk)
      - aisles   (nama lorong)
      - departments (nama departemen)

PENTING: Backend HANYA MEMBACA hasil rekomendasi yang sudah tersimpan di database.
Backend TIDAK menghitung CF, CBF, Hybrid, atau ACO sama sekali.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import PaginatedResponse, RecommendationItem
from app.utils import setup_logger, validate_pagination

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)

logger = setup_logger("router.recommendations")


def _row_to_recommendation(row) -> RecommendationItem:
    """
    Konversi tuple hasil JOIN query ke schema RecommendationItem.
    Kolom urutan query: user_id, rank_position, product_id,
                        product_name, aisle_name, department_name,
                        recommendation_score, is_repeat_item
    """
    return RecommendationItem(
        user_id=row.user_id,
        rank_position=row.rank_position,
        product_id=row.product_id,
        product_name=row.product_name,
        aisle=row.aisle_name,
        department=row.department_name,
        recommendation_score=row.recommendation_score,
        is_repeat_item=row.is_repeat_item,
    )


@router.get(
    "/{user_id}",
    response_model=PaginatedResponse[RecommendationItem],
    summary="Rekomendasi Produk untuk User",
    description=(
        "Mengambil daftar rekomendasi produk untuk pengguna tertentu. "
        "Hasil diurutkan berdasarkan rank_position (1 = paling direkomendasikan). "
        "Data berasal dari pipeline offline: CF -> CBF -> Hybrid -> ACO Re-ranking."
    ),
    responses={
        200: {"description": "Daftar rekomendasi berhasil diambil"},
        404: {"description": "User tidak ditemukan"},
    },
)
def get_recommendations(
    user_id: int,
    skip: int = Query(default=0, ge=0, description="Offset pagination"),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Jumlah rekomendasi per halaman (default 20, maks 100)",
    ),
    db: Session = Depends(get_db),
):
    """
    Endpoint utama yang dikonsumsi frontend Vue.js.

    Contoh request:
        GET /recommendations/1
        GET /recommendations/1?skip=0&limit=20

    Contoh response:
        {
          "total": 20,
          "skip": 0,
          "limit": 20,
          "data": [
            {
              "user_id": 1,
              "rank_position": 1,
              "product_id": 32455,
              "product_name": "Whole Grain Cheddar Baked Snacks",
              "aisle": "crackers",
              "department": "snacks",
              "recommendation_score": 0.4399,
              "is_repeat_item": 0
            },
            ...
          ]
        }
    """
    skip, limit = validate_pagination(skip, limit)

    total, rows = crud.get_recommendations_by_user(
        db, user_id=user_id, skip=skip, limit=limit
    )

    # Jika total=None berarti user tidak ditemukan di database
    if total is None:
        logger.warning(f"GET /recommendations/{user_id} | 404 User Not Found")
        raise HTTPException(
            status_code=404,
            detail=f"User dengan ID {user_id} tidak ditemukan dalam database.",
        )

    # User ada tapi belum punya rekomendasi
    if total == 0:
        logger.info(f"GET /recommendations/{user_id} | 200 OK | 0 rekomendasi")
        return PaginatedResponse(total=0, skip=skip, limit=limit, data=[])

    logger.info(
        f"GET /recommendations/{user_id} | 200 OK | "
        f"total={total} skip={skip} limit={limit}"
    )
    return PaginatedResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=[_row_to_recommendation(r) for r in rows],
    )
