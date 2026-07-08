"""
=============================================================================
Data Preprocessing dan Temporal Split
=============================================================================
Deskripsi  : untuk membentuk dataset interaksi (interactions) 
             yang siap digunakan untuk melatih model sistem rekomendasi.
Konsep Split (80/20):
    - Seluruh histori digabung lalu dipisah 80% untuk Train Set dan 20% untuk Test Set
    - Split dilakukan secara *stratified* per `user_id` agar proporsi tiap user seimbang.
=============================================================================
"""

import os
import pandas as pd
from sklearn.model_selection import train_test_split

DATASET_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "Dataset"
)

def create_interactions(orders_df, order_products_df):
    """
    Menggabungkan dataframe orders dengan order_products untuk 
    menghasilkan dataset interaksi antara user dan item (product).
    """
    # Ambil kolom yang dipakai (id order, id user, dan urutan ordernya)
    orders_subset = orders_df[['order_id', 'user_id', 'order_number']]
    
    # Gabungkan data keranjang belanja dengan data transaksinya lewat order_id
    interactions = pd.merge(order_products_df, orders_subset, on='order_id', how='inner')
    
    # Beri label 1, yang artinya user beneran ngebeli produk ini (implicit feedback)
    interactions['interaction'] = 1
    
    # Pilih kolom-kolom inti yang dibutuhin buat dilatih ke model
    final_interactions = interactions[['user_id', 'product_id', 'order_number', 'interaction']]
    
    # Urutkan datanya per user dari order yang paling lama ke yang paling baru
    final_interactions = final_interactions.sort_values(by=['user_id', 'order_number'])
    
    return final_interactions

def main():
    print("="*60)
    print("  MEMBENTUK DATASET INTERAKSI (TEMPORAL SPLIT)")
    print("="*60)
    
    # 1. Load dataset orders dan order_products
    print("[1/3] Membaca dataset orders dan order_products...")
    path_orders = os.path.join(DATASET_DIR, "orders.csv")
    path_prior  = os.path.join(DATASET_DIR, "order_products__prior.csv")
    path_train  = os.path.join(DATASET_DIR, "order_products__train.csv")
    
    df_orders = pd.read_csv(path_orders)
    df_prior  = pd.read_csv(path_prior)
    df_train  = pd.read_csv(path_train)
    
    # 2. Bikin Train set sama Test set (80/20 Split)
    print("[2/3] Menggabungkan seluruh data dan memproses split 80/20...")
    # Gabung semua order products
    df_all_order_products = pd.concat([df_prior, df_train], ignore_index=True)
    
    # Buat seluruh interaksi
    all_interactions = create_interactions(df_orders, df_all_order_products)
    
    # Split 80/20 stratified berdasarkan user_id (agar semua user punya data train & test)
    train_interactions, test_interactions = train_test_split(
        all_interactions, test_size=0.2, random_state=42, stratify=all_interactions['user_id']
    )
    
    print(f"      -> Total Interaksi        : {len(all_interactions):,} baris")
    print(f"      -> Train Interactions (80%) : {len(train_interactions):,} baris")
    print(f"      -> Test Interactions  (20%) : {len(test_interactions):,} baris")
    
    # 3. Save hasilnya ke CSV biar gampang dipake sama model sistem rekomendasi nanti
    print("[3/3] Menyimpan file train_interactions.csv & test_interactions.csv...")
    
    OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
    
    path_train_out = os.path.join(OUTPUT_DIR, "train_interactions.csv")
    path_test_out  = os.path.join(OUTPUT_DIR, "test_interactions.csv")
    
    train_interactions.to_csv(path_train_out, index=False)
    test_interactions.to_csv(path_test_out, index=False)
    
    print("\n[SELESAI] Data siap digunakan oleh Model Recommender (Collaborative Filtering, dll)!")
    print("="*60)

if __name__ == "__main__":
    main()
