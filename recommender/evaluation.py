import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

class Evaluator:
    """
    Kelas untuk menghitung metrik evaluasi Sistem Rekomendasi.
    Metrik yang didukung:
    - Precision@K
    - Recall@K
    - NDCG@K
    - Intra-List Diversity (ILD@K)
    """
    def __init__(self, tfidf_matrix=None, product_mapping=None):
        self.tfidf_matrix = tfidf_matrix
        self.product_mapping = product_mapping

    def evaluate_user(self, recommended_items, ground_truth, k_list=[5, 10]):
        """
        Mengevaluasi hasil rekomendasi untuk 1 user.
        recommended_items: list of product_ids terurut dari rank 1 ke bawah.
        ground_truth: set of product_ids yang benar-benar dibeli user di data Test.
        """
        result = {}
        for k in k_list:
            top_k = recommended_items[:k]
            hits = [1 if item in ground_truth else 0 for item in top_k]
            num_hits = sum(hits)
            
            # Precision & Recall
            precision = num_hits / k
            recall = num_hits / len(ground_truth) if len(ground_truth) > 0 else 0.0
            
            # NDCG
            dcg = sum([hit / np.log2(idx + 2) for idx, hit in enumerate(hits)])
            idcg = sum([1 / np.log2(idx + 2) for idx in range(min(k, len(ground_truth)))])
            ndcg = dcg / idcg if idcg > 0 else 0.0
            
            # ILD (Intra-List Diversity)
            ild = 0.0
            if self.tfidf_matrix is not None and self.product_mapping is not None and len(top_k) > 1:
                indices = [self.product_mapping[item] for item in top_k if item in self.product_mapping]
                if len(indices) > 1:
                    subset_tfidf = self.tfidf_matrix[indices, :]
                    sim_matrix = cosine_similarity(subset_tfidf)
                    # Ambil rata-rata dari upper triangle tanpa diagonal (jarak = 1 - similarity)
                    # Karena matrix simetris, kita bisa hitung (sum_all - sum_diag) / (N*(N-1))
                    sum_all = sim_matrix.sum()
                    sum_diag = sim_matrix.diagonal().sum()
                    n = len(indices)
                    avg_sim = (sum_all - sum_diag) / (n * (n - 1))
                    ild = 1.0 - avg_sim
            
            result[f'Precision@{k}'] = precision
            result[f'Recall@{k}'] = recall
            result[f'NDCG@{k}'] = ndcg
            result[f'ILD@{k}'] = ild
            
        return result

    def aggregate_metrics(self, results_list):
        """Merata-ratakan hasil dari seluruh user."""
        if not results_list:
            return {}
        
        aggregated = {}
        keys = results_list[0].keys()
        for key in keys:
            aggregated[key] = np.mean([res[key] for res in results_list])
            
        return aggregated
