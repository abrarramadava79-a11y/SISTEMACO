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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.dirname(BASE_DIR)
DATASET_DIR = os.path.join(DATA_DIR, "Dataset")
MODEL_DIR = os.path.join(BASE_DIR, "model")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


# Jumlah user yang akan dievaluasi (untuk mempercepat proses, gunakan subset)
# Set ke None jika ingin mengevaluasi SELURUH user (akan memakan waktu sangat lama)
NUM_TEST_USERS = None

def main():
    print("="*60)
    print("  PIPELINE RECOMMENDATION SYSTEM SKRIPSI")
    print("="*60)
    
    # Load data train, test, dan metadata produk
    train_path = os.path.join(OUTPUT_DIR, "train_interactions.csv")
    test_path  = os.path.join(OUTPUT_DIR, "test_interactions.csv")
    
    print("[1/6] Membaca dataset...")
    products_path = os.path.join(DATASET_DIR, "products.csv")
    aisles_path   = os.path.join(DATASET_DIR, "aisles.csv")
    depts_path    = os.path.join(DATASET_DIR, "departments.csv")
    
    if not os.path.exists(train_path) or not os.path.exists(test_path):
        print("ERROR: File train/test tidak ditemukan di:", OUTPUT_DIR)
        return
        
    train_interactions = pd.read_csv(train_path)
    test_interactions  = pd.read_csv(test_path)
    products_df        = pd.read_csv(products_path)
    aisles_df          = pd.read_csv(aisles_path)
    depts_df           = pd.read_csv(depts_path)
    
    # Merge agar kolom 'aisle' dan 'department' tersedia untuk CBF
    products_df = products_df.merge(aisles_df, on='aisle_id', how='left')
    products_df = products_df.merge(depts_df, on='department_id', how='left')
    
    # 2. Inisialisasi & Training
    print("\n[2/6] Memulai Training Model (CF, CBF, Hybrid)...")
    start_train = time.time()
    
    recsys = RecommendationSystem(alpha=0.8, repeat_penalty=0.5)
    recsys.fit(train_interactions, products_df)
    
    print(f"      Waktu Training: {time.time() - start_train:.2f} detik")
    
    # Simpan Model
    model_path = os.path.join(MODEL_DIR, "recommender_model.pkl")
    recsys.save_model(model_path)
    print(f"      -> Model berhasil disimpan ke {model_path}")
    
    # 3. Ekstraksi Ground Truth untuk Evaluasi
    print("\n[3/6] Menyiapkan Ground Truth dari Data Test...")
    # Group item yang benar-benar dibeli oleh setiap user di test set
    ground_truth = test_interactions.groupby('user_id')['product_id'].apply(set).to_dict()
    
    # Ambil daftar user yang ada di test set
    test_users = list(ground_truth.keys())
    if NUM_TEST_USERS is not None:
        print(f"      -> Membatasi evaluasi untuk {NUM_TEST_USERS} user pertama.")
        test_users = test_users[:NUM_TEST_USERS]
        
    # 4. Generate Recommendations & Evaluasi
    print("\n[4/6] Generate Recommendations & Menghitung Metrik...")
    evaluator = Evaluator(tfidf_matrix=recsys.tfidf_matrix, product_mapping=recsys.product_mapping)
    
    all_hybrid_recs = []
    all_final_recs = []
    
    eval_cf = []
    eval_cbf = []
    eval_hybrid = []
    eval_aco = []
    
    for user_id in tqdm(test_users, desc="      Memproses User"):
        # Ground truth
        gt = ground_truth.get(user_id, set())
        if not gt: continue
        
        # --- CF Murni ---
        cf_scores = recsys.get_user_cf_scores(user_id)
        top20_cf_idx = np.argsort(cf_scores)[::-1][:20]
        top20_cf_items = [recsys.idx_mapping[idx] for idx in top20_cf_idx]
        eval_cf.append(evaluator.evaluate_user(top20_cf_items, gt))
        
        # --- CBF Murni ---
        cbf_scores = recsys.get_user_cbf_scores(user_id)
        top20_cbf_idx = np.argsort(cbf_scores)[::-1][:20]
        top20_cbf_items = [recsys.idx_mapping[idx] for idx in top20_cbf_idx]
        eval_cbf.append(evaluator.evaluate_user(top20_cbf_items, gt))
        
        # --- HYBRID (Top 100) ---
        hybrid_100_candidates = recsys.generate_top_100_hybrid(user_id)
        all_hybrid_recs.extend(hybrid_100_candidates)
        
        top20_hybrid_items = [c['product_id'] for c in hybrid_100_candidates[:20]]
        eval_hybrid.append(evaluator.evaluate_user(top20_hybrid_items, gt))
        
        # --- ACO Re-ranking (Top 20) ---
        final_20_candidates = recsys.aco_rerank(hybrid_100_candidates, top_k=20, num_ants=5, iterations=5)
        all_final_recs.extend(final_20_candidates)
        
        top20_aco_items = [c['product_id'] for c in final_20_candidates]
        eval_aco.append(evaluator.evaluate_user(top20_aco_items, gt))

    # 5. Agregasi Evaluasi
    print("\n[5/6] Menyimpan Hasil Evaluasi Metrik...")
    metrics_cf = evaluator.aggregate_metrics(eval_cf)
    metrics_cbf = evaluator.aggregate_metrics(eval_cbf)
    metrics_hybrid = evaluator.aggregate_metrics(eval_hybrid)
    metrics_aco = evaluator.aggregate_metrics(eval_aco)
    
    eval_df = pd.DataFrame([
        {'Model': 'Collaborative Filtering', **metrics_cf},
        {'Model': 'Content-Based Filtering', **metrics_cbf},
        {'Model': 'Weighted Hybrid', **metrics_hybrid},
        {'Model': 'Hybrid + ACO Re-ranking', **metrics_aco}
    ])
    
    eval_out_path = os.path.join(OUTPUT_DIR, "evaluasi_metrik_sistem.csv")
    eval_df.to_csv(eval_out_path, index=False)
    print(f"      -> {eval_out_path}")
    print(eval_df.to_string(index=False))

    # 6. Menyimpan Hasil Rekomendasi
    print("\n[6/6] Menyimpan File Rekomendasi...")
    hybrid_df = pd.DataFrame(all_hybrid_recs)
    hybrid_out_path = os.path.join(OUTPUT_DIR, "hybrid_recommendations.csv")
    hybrid_df.to_csv(hybrid_out_path, index=False)
    print(f"      -> {hybrid_out_path} ({len(hybrid_df)} baris)")
    
    final_df = pd.DataFrame(all_final_recs)
    final_out_path = os.path.join(OUTPUT_DIR, "final_recommendations.csv")
    final_df.to_csv(final_out_path, index=False)
    print(f"      -> {final_out_path} ({len(final_df)} baris)")

    print("="*60)
    print("  SELESAI - Pipeline Berjalan Sukses")
    print("="*60)

if __name__ == "__main__":
    main()
