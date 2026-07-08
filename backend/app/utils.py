"""
utils.py
--------
Fungsi utilitas umum yang dipakai di seluruh aplikasi.
"""

import logging
import sys


def setup_logger(name: str = "recommender_api") -> logging.Logger:
    """
    Buat dan konfigurasi logger standar untuk aplikasi.
    Format log: [LEVEL] YYYY-MM-DD HH:MM:SS - modul - pesan

    Args:
        name: nama logger (default: 'recommender_api')

    Returns:
        logging.Logger yang siap digunakan
    """
    logger = logging.getLogger(name)

    # Hindari menambah handler duplikat jika logger sudah ada
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # Handler: cetak ke terminal (stdout)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)

    formatter = logging.Formatter(
        fmt="[%(levelname)s] %(asctime)s - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger


def validate_pagination(skip: int, limit: int) -> tuple[int, int]:
    """
    Validasi parameter pagination agar tidak melebihi batas wajar.

    Args:
        skip:  offset (minimal 0)
        limit: jumlah data per halaman (minimal 1, maksimal 100)

    Returns:
        (skip, limit) yang sudah divalidasi
    """
    skip  = max(0, skip)
    limit = max(1, min(limit, 100))  # batas maksimal 100 item per request
    return skip, limit
