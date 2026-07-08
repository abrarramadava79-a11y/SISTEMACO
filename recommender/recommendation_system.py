import os
import pickle
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import warnings

# Mengabaikan warning runtime yang tidak perlu
warnings.filterwarnings('ignore')

class RecommendationSystem:
    """
    Sistem Rekomendasi Hybrid yang menggabungkan:
    1. Item-Based Collaborative Filtering (Co-occurrence)
    2. Content-Based Filtering (TF-IDF pada metadata produk)
    3. Weighted Hybrid (alpha * CF + (1 - alpha) * CBF)
    4. Soft Repeat Control (Memberikan penalty pada barang yang sudah pernah dibeli)
    5. Ant Colony Optimization (ACO) untuk Re-ranking
    """
    def __init__(self, alpha=0.8, repeat_penalty=0.5):
        self.alpha = alpha
        self.repeat_penalty = repeat_penalty
        
        self.user_item_matrix = None
        self.tfidf_matrix = None
        self.product_mapping = {}  # product_id -> index
        self.idx_mapping = {}      # index -> product_id
        self.user_mapping = {}     # user_id -> index
        self.user_history = {}     # user_id -> set(product_id)

    def fit(self, train_interactions, products_df):
        """
        Melatih model CF dan CBF.
        """
        print("    [Train] Building Collaborative Filtering (CF) Matrix...")
        
        # Mengubah user_id dan product_id menjadi index kategori untuk matriks sparse
        users = train_interactions['user_id'].astype('category')
        items = train_interactions['product_id'].astype('category')
        
        self.product_mapping = {item: idx for idx, item in enumerate(items.cat.categories)}
        self.idx_mapping = {idx: item for idx, item in enumerate(items.cat.categories)}
        
        self.user_ids = users.cat.categories.values
        self.user_mapping = {u: i for i, u in enumerate(self.user_ids)}
        
        # Membuat User-Item Sparse Matrix (Baris: User, Kolom: Item)
        self.user_item_matrix = csr_matrix(
            (train_interactions['interaction'].values, 
             (users.cat.codes, items.cat.codes)),
            shape=(len(self.user_ids), len(self.product_mapping))
        )
        
        # Menyimpan history pengguna untuk lookup cepat
        print("    [Train] Building User History Mapping...")
        grouped = train_interactions.groupby('user_id')['product_id'].apply(set)
        self.user_history = grouped.to_dict()

        print("    [Train] Building Content-Based Filtering (CBF) TF-IDF Matrix...")
        
        # Memfilter data produk agar hanya memproses produk yang relevan (ada di mapping)
        valid_products = products_df[products_df['product_id'].isin(self.product_mapping.keys())].copy()
        valid_products['idx'] = valid_products['product_id'].map(self.product_mapping)
        valid_products = valid_products.sort_values('idx')
        
        # Menangani nilai null
        valid_products['product_name'] = valid_products['product_name'].fillna('')
        valid_products['aisle'] = valid_products['aisle'].fillna('')
        valid_products['department'] = valid_products['department'].fillna('')
        
        # Menggabungkan fitur teks (product_name, aisle, department)
        valid_products['combined_text'] = (
            valid_products['product_name'] + " " + 
            valid_products['aisle'] + " " + 
            valid_products['department']
        )
        
        # Proses TF-IDF
        vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = vectorizer.fit_transform(valid_products['combined_text'])
        print("    [Train] Model fitting complete.")

    def get_user_cf_scores(self, user_id):
        if user_id not in self.user_mapping:
            return np.zeros(len(self.product_mapping))
            
        u_idx = self.user_mapping[user_id]
        u_vec = self.user_item_matrix[u_idx, :]
        u_items = u_vec.indices # Produk-produk yang dibeli user ini
        
        if len(u_items) == 0:
            return np.zeros(len(self.product_mapping))
            
        # Hitung Item-Item Cosine Similarity antara barang user vs SELURUH barang secara on-the-fly
        # Ini sangat efisien karena beroperasi secara langsung pada sparse matrix
        sims = cosine_similarity(self.user_item_matrix[:, u_items].T, self.user_item_matrix.T, dense_output=False)
        
        # Rata-rata kemiripan dari seluruh barang yang dibeli
        cf_scores = np.asarray(sims.sum(axis=0)).flatten() / len(u_items)
        return cf_scores

    def get_user_cbf_scores(self, user_id):
        if user_id not in self.user_history:
            return np.zeros(len(self.product_mapping))
        
        # Dapatkan index produk yang dibeli
        history_idx = [self.product_mapping[pid] for pid in self.user_history[user_id] if pid in self.product_mapping]
        if not history_idx:
            return np.zeros(len(self.product_mapping))
            
        # Bentuk User Profile dari rata-rata vektor TF-IDF barang yang pernah dibeli
        user_profile = self.tfidf_matrix[history_idx, :].mean(axis=0)
        
        # Hitung Cosine Similarity antara User Profile dengan seluruh produk
        cbf_scores = cosine_similarity(np.asarray(user_profile), self.tfidf_matrix).flatten()
        return cbf_scores

    def generate_top_100_hybrid(self, user_id):
        cf_scores = self.get_user_cf_scores(user_id)
        cbf_scores = self.get_user_cbf_scores(user_id)
        
        # Min-Max Normalization
        if cf_scores.max() > 0: cf_scores = cf_scores / cf_scores.max()
        if cbf_scores.max() > 0: cbf_scores = cbf_scores / cbf_scores.max()
        
        # Hybrid Scoring
        hybrid_scores = (self.alpha * cf_scores) + ((1 - self.alpha) * cbf_scores)
        
        # Soft Repeat Control
        history = self.user_history.get(user_id, set())
        history_indices = [self.product_mapping[pid] for pid in history if pid in self.product_mapping]
        hybrid_scores[history_indices] *= self.repeat_penalty
        
        # Get Top-100 Kandidat
        top_100_idx = np.argsort(hybrid_scores)[::-1][:100]
        
        candidates = []
        for idx in top_100_idx:
            pid = self.idx_mapping[idx]
            candidates.append({
                'user_id': user_id,
                'product_id': pid,
                'hybrid_score': hybrid_scores[idx],
                'cf_score': cf_scores[idx],
                'cbf_score': cbf_scores[idx],
                'is_repeat_item': int(pid in history)
            })
        return candidates

    def aco_rerank(self, candidates, top_k=20, num_ants=10, iterations=5, rho=0.1, alpha_aco=1.0, beta_aco=2.0, diversity_weight=0.3):
        """
        Ant Colony Optimization (ACO) untuk melakukan re-ranking Top-100 menjadi Top-20.
        Objective: Memaksimalkan Relevance (Hybrid Score) dan Diversity (Jarak antar TF-IDF).
        """
        if len(candidates) <= top_k:
            return candidates[:top_k]
            
        items = [c['product_id'] for c in candidates]
        hybrid_scores = np.array([c['hybrid_score'] for c in candidates])
        
        # Heuristik (Relevance)
        heuristics = hybrid_scores / (hybrid_scores.max() + 1e-9)
        pheromones = np.ones(len(candidates))
        
        # Diversity matrix (1 - Cosine Similarity TF-IDF)
        indices = [self.product_mapping[pid] for pid in items]
        subset_tfidf = self.tfidf_matrix[indices, :]
        sim_matrix = cosine_similarity(subset_tfidf)
        dist_matrix = 1.0 - sim_matrix
        
        best_path = None
        best_fitness = -1.0
        
        for _ in range(iterations):
            for ant in range(num_ants):
                prob = (pheromones ** alpha_aco) * (heuristics ** beta_aco)
                
                path_indices = []
                available = list(range(len(candidates)))
                
                # Memilih top_k barang
                for step in range(top_k):
                    if not available: break
                    p = prob[available]
                    if p.sum() == 0: p = np.ones(len(available))
                    p = p / p.sum()
                    
                    choice = np.random.choice(available, p=p)
                    path_indices.append(choice)
                    available.remove(choice)
                    
                # Fitness Evaluation
                rel = np.mean([heuristics[i] for i in path_indices])
                if len(path_indices) > 1:
                    div = np.mean([dist_matrix[i, j] for i in path_indices for j in path_indices if i != j])
                else:
                    div = 0.0
                    
                fitness = ((1 - diversity_weight) * rel) + (diversity_weight * div)
                
                if fitness > best_fitness:
                    best_fitness = fitness
                    best_path = path_indices
            
            # Pheromone Update (Evaporation + Elitist Deposit)
            pheromones *= (1 - rho)
            for i in best_path:
                pheromones[i] += best_fitness
                
        # Format output akhir
        final_recs = []
        for rank, idx in enumerate(best_path):
            c = candidates[idx].copy()
            c['rank'] = rank + 1
            c['recommendation_score'] = c['hybrid_score']  # Keep original scale
            final_recs.append(c)
            
        return final_recs

    def recommend(self, user_id):
        """Menghasilkan Hybrid dan Final (ACO) recommendations untuk 1 user."""
        hybrid_top100 = self.generate_top_100_hybrid(user_id)
        final_top20 = self.aco_rerank(hybrid_top100, top_k=20)
        return hybrid_top100, final_top20

    def save_model(self, path):
        with open(path, 'wb') as f:
            pickle.dump({
                'product_mapping': self.product_mapping,
                'idx_mapping': self.idx_mapping,
                'user_history': self.user_history,
                'user_item_matrix': self.user_item_matrix,
                'user_mapping': self.user_mapping,
                'tfidf_matrix': self.tfidf_matrix,
                'alpha': self.alpha,
                'repeat_penalty': self.repeat_penalty
            }, f)
            
    def load_model(self, path):
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.product_mapping = data['product_mapping']
            self.idx_mapping = data['idx_mapping']
            self.user_history = data['user_history']
            self.user_item_matrix = data['user_item_matrix']
            self.user_mapping = data['user_mapping']
            self.tfidf_matrix = data['tfidf_matrix']
            self.alpha = data['alpha']
            self.repeat_penalty = data['repeat_penalty']
