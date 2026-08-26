"""
SmartShop AI — Phase 7: Sentence Embeddings & Vector Store
==========================================================
Uses `sentence-transformers` (`all-MiniLM-L6-v2`) to embed product descriptions,
specifications, and categories. Stores embeddings in ChromaDB vector store
for Tool 6 (Cross-Platform Comparison) and Tool 9 (RAG Retrieval).
"""

import os
import sqlite3
import pandas as pd
import numpy as np

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")
CHROMA_DIR = os.path.join(SCRIPT_DIR, "chroma_db")

os.makedirs(CHROMA_DIR, exist_ok=True)

MODEL_NAME = "all-MiniLM-L6-v2"

def build_vector_store():
    print("=" * 60)
    print("  Phase 7 — Sentence Embeddings & ChromaDB Vector Store")
    print("=" * 60)

    print(f"📖 Loading product data from SQLite: {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT product_id, platform, category, subcategory, name, brand, price, rating, discount_pct FROM products", conn)
    conn.close()

    print(f"  Loaded {len(df):,} products.")

    print(f"🧠 Loading SentenceTransformer model '{MODEL_NAME}'...")
    embedder = SentenceTransformer(MODEL_NAME)

    # Prepare document texts for embedding
    df['text_for_embedding'] = (
        df['platform'].astype(str) + " " +
        df['brand'].astype(str) + " " +
        df['category'].astype(str) + " " +
        df['subcategory'].astype(str) + " " +
        df['name'].astype(str) + " price ₹" +
        df['price'].astype(str)
    )

    # Initialize ChromaDB persistent client
    print(f"💾 Initializing ChromaDB persistent database at {CHROMA_DIR}...")
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    # Delete existing collection if exists to refresh
    try:
        client.delete_collection("smartshop_products")
    except Exception:
        pass

    collection = client.create_collection(
        name="smartshop_products",
        metadata={"hnsw:space": "cosine"}
    )

    # Sample top 10,000 products for fast vector store demo if dataset is large, or embed all in batches
    # We will embed in batches of 1000
    batch_size = 1000
    total_samples = min(15000, len(df))  # Embed 15,000 products for fast indexing

    sample_df = df.iloc[:total_samples].copy()

    print(f"🚀 Generating embeddings for {total_samples:,} products in batches of {batch_size}...")

    for i in range(0, total_samples, batch_size):
        batch = sample_df.iloc[i:i + batch_size]
        texts = batch['text_for_embedding'].tolist()
        ids = batch['product_id'].astype(str).tolist()

        metadatas = batch[['product_id', 'platform', 'category', 'subcategory', 'brand', 'name', 'price', 'rating']].to_dict('records')

        embeddings = embedder.encode(texts, show_progress_bar=False).tolist()

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

        print(f"   Indexed {min(i + batch_size, total_samples):,}/{total_samples:,} products...")

    print(f"\n✅ ChromaDB Vector Store successfully created with {collection.count():,} items!")
    print(f"{'=' * 60}\n")
    return collection

if __name__ == "__main__":
    build_vector_store()
