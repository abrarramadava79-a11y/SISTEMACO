"""
=============================================================================
run_alpha_experiment.py
=============================================================================
Eksperimen Pengujian Pengaruh Parameter Alpha (a) terhadap Kualitas Rekomendasi.

Tujuan:
    Menguji 6 nilai alpha [0.0, 0.2, 0.4, 0.6, 0.8, 1.0] menggunakan
    SELURUH test user pada model yang sudah terlatih (tidak training ulang).

Output:
    output/alpha_experiment_results.csv  -- tabel metrik per nilai alpha

Grafik dibuat terpisah oleh: generate_final_graphs.py

Cara menjalankan (dari folder recommender/):
    python run_alpha_experiment.py
=============================================================================
"""

import os
import time
import numpy as np
import pandas as pd
from tqdm import tqdm

from recommendation_system import RecommendationSystem
from evaluation import Evaluator

# =============================================================================
# KONFIGURASI PATH
# =============================================================================
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.dirname(BASE_DIR)
DATASET_DIR = os.path.join(DATA_DIR, "Dataset")
MODEL_DIR   = os.path.join(BASE_DIR, "model")
OUTPUT_DIR  = os.path.join(BASE_DIR, "output")
MODEL_PATH  = os.path.join(MODEL_DIR, "recommender_model.pkl")

# =============================================================================
# KONFIGURASI EKSPERIMEN
# =============================================================================
ALPHA_VALUES   = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
K_LIST         = [5, 10]
NUM_TEST_USERS = None  # None = pakai SELURUH test user


# =============================================================================
# FUNGSI
# =============================================================================

def load_data():
    """Load data test dan produk."""
    print("[1/3] Memuat data...")

    test_path     = os.path.join(OUTPUT_DIR, "test_interactions.csv")
    products_path = os.path.join(DATASET_DIR, "products.csv")
    aisles_path   = os.path.join(DATASET_DIR, "aisles.csv")
    depts_path    = os.path.join(DATASET_DIR, "departments.csv")

    if not os.path.exists(test_path):
        raise FileNotFoundError(f"File test tidak ditemukan: {test_path}")
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model PKL tidak ditemukan: {MODEL_PATH}\n"
            f"Jalankan run_recommender.py terlebih dahulu!"
        )

    test_interactions = pd.read_csv(test_path)
    products_df       = pd.read_csv(products_path)
    aisles_df         = pd.read_csv(aisles_path)
    depts_df          = pd.read_csv(depts_path)

    products_df = products_df.merge(aisles_df, on='aisle_id',      how='left')
    products_df = products_df.merge(depts_df,  on='department_id', how='left')

    ground_truth = test_interactions.groupby('user_id')['product_id'].apply(set).to_dict()
    test_users   = list(ground_truth.keys())

    if NUM_TEST_USERS is not None:
        test_users = test_users[:NUM_TEST_USERS]

    print(f"      -> Total test user : {len(test_users):,}")
    print(f"      -> Total produk    : {len(products_df):,}")
    return ground_truth, test_users, products_df


def load_model():
    """Load model PKL yang sudah ada (tidak training ulang)."""
    print("[2/3] Memuat model terlatih dari PKL...")
    recsys = RecommendationSystem()
    recsys.load_model(MODEL_PATH)
    print(f"      -> Model dimuat dari: {MODEL_PATH}")
    return recsys


def evaluate_alpha(alpha_val, recsys, evaluator, test_users, ground_truth):
    """Evaluasi sistem untuk satu nilai alpha (hanya ganti recsys.alpha, tanpa re-train)."""
    recsys.alpha = alpha_val
    results = []

    for user_id in tqdm(test_users, desc=f"      alpha={alpha_val:.1f}", ncols=75):
        gt = ground_truth.get(user_id, set())
        if not gt:
            continue
        candidates   = recsys.generate_top_100_hybrid(user_id)
        top20_items  = [c['product_id'] for c in candidates[:20]]
        results.append(evaluator.evaluate_user(top20_items, gt, k_list=K_LIST))

    return evaluator.aggregate_metrics(results)


def run_experiment(recsys, ground_truth, test_users):
    """Loop eksperimen untuk semua nilai alpha."""
    print(f"\n[3/3] Menjalankan eksperimen alpha...\n")

    evaluator = Evaluator(
        tfidf_matrix=recsys.tfidf_matrix,
        product_mapping=recsys.product_mapping
    )

    rows = []
    for alpha_val in ALPHA_VALUES:
        label = "CBF murni" if alpha_val == 0.0 else \
                "CF murni"  if alpha_val == 1.0 else \
                f"Hybrid alpha={alpha_val}"

        print(f"  -- Menguji alpha = {alpha_val} ({label}) --")
        start   = time.time()
        metrics = evaluate_alpha(alpha_val, recsys, evaluator, test_users, ground_truth)
        elapsed = time.time() - start

        rows.append({'alpha': alpha_val, 'keterangan': label, **metrics})

        p10 = metrics.get('Precision@10', 0)
        r10 = metrics.get('Recall@10',    0)
        n10 = metrics.get('NDCG@10',      0)
        i10 = metrics.get('ILD@10',       0)
        print(f"      Precision@10={p10:.4f} | Recall@10={r10:.4f} | "
              f"NDCG@10={n10:.4f} | ILD@10={i10:.4f} | Waktu={elapsed:.1f}s\n")

    return pd.DataFrame(rows)


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 70)
    print("  EKSPERIMEN PARAMETER ALPHA - HYBRID RECOMMENDATION")
    print("=" * 70)
    print(f"  Alpha yang diuji : {ALPHA_VALUES}")
    print(f"  Test user        : {'SELURUH' if NUM_TEST_USERS is None else NUM_TEST_USERS}")
    print("=" * 70 + "\n")

    total_start = time.time()

    ground_truth, test_users, _ = load_data()
    recsys                      = load_model()
    df_results                  = run_experiment(recsys, ground_truth, test_users)

    # Simpan CSV
    out_path = os.path.join(OUTPUT_DIR, "alpha_experiment_results.csv")
    df_results.to_csv(out_path, index=False)

    total_elapsed = time.time() - total_start
    print("=" * 70)
    print(f"  SELESAI - Total waktu: {total_elapsed/60:.1f} menit")
    print(f"  Hasil disimpan ke   : {out_path}")
    print("=" * 70)

    # Ringkasan per metrik
    print("\n[RINGKASAN HASIL]")
    print("-" * 70)
    cols = ['alpha', 'keterangan', 'Precision@10', 'Recall@10', 'NDCG@10', 'ILD@10']
    avail = [c for c in cols if c in df_results.columns]
    print(df_results[avail].to_string(index=False))
    print("-" * 70)

    print("\n[ALPHA TERBAIK per Metrik (@10)]")
    for metric in ['Precision@10', 'Recall@10', 'NDCG@10', 'ILD@10']:
        if metric in df_results.columns:
            best = df_results.loc[df_results[metric].idxmax()]
            print(f"   {metric:<15}: alpha={best['alpha']} "
                  f"({best['keterangan']}) -> {best[metric]:.4f}")

    print("\n  Untuk membuat grafik, jalankan: python generate_final_graphs.py")


if __name__ == "__main__":
    main()
