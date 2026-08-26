"""
SmartShop AI — RAG Retriever Module
===================================
Queries ChromaDB vector database and SQLite products database
to retrieve relevant product documents & specs for user questions.
"""

import os
import sqlite3
from sentence_transformers import SentenceTransformer
import chromadb

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")
CHROMA_DIR = os.path.join(BASE_DIR, "embeddings", "chroma_db")

MODEL_NAME = "all-MiniLM-L6-v2"

class RAGRetriever:
    def __init__(self):
        self.embedder = None
        self.chroma_client = None
        self.collection = None

    def _init_chroma(self):
        if self.collection is None:
            self.embedder = SentenceTransformer(MODEL_NAME)
            self.chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
            try:
                self.collection = self.chroma_client.get_collection("smartshop_products")
            except Exception:
                self.collection = None

    def retrieve_relevant_products(self, query: str, top_k: int = 5, platform_filter: str = None) -> list:
        self._init_chroma()
        if self.collection is None:
            # Fallback to SQL keyword search using parameterized queries (no SQL injection)
            try:
                conn = sqlite3.connect(DB_PATH)
                # Split query into individual keywords and build safe parameterized OR conditions
                stop = {"a", "an", "the", "for", "in", "on", "at", "to", "of", "and", "or", "is",
                        "are", "want", "buy", "find", "show", "me", "under", "below", "best", "top"}
                keywords = [w.lower() for w in query.split() if len(w) > 2 and w.lower() not in stop]
                if not keywords:
                    keywords = [query.lower()]

                # Build WHERE: name LIKE ? OR subcategory LIKE ? for each keyword
                kw_conditions = []
                params = []
                for kw in keywords[:5]:   # limit to first 5 keywords
                    kw_conditions.append("(LOWER(name) LIKE ? OR LOWER(subcategory) LIKE ? OR LOWER(category) LIKE ?)")
                    like = f"%{kw}%"
                    params.extend([like, like, like])

                where = " OR ".join(kw_conditions)
                sql = f"SELECT * FROM products WHERE {where} LIMIT ?"
                params.append(top_k)

                cur = conn.cursor()
                cur.execute(sql, params)
                columns = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                conn.close()
                return [dict(zip(columns, row)) for row in rows]
            except Exception as e:
                print(f"[RAGRetriever] SQL fallback error: {e}")
                return []


        query_embedding = self.embedder.encode([query]).tolist()

        where_clause = {}
        if platform_filter:
            where_clause = {"platform": platform_filter.lower()}

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            where=where_clause if where_clause else None
        )

        retrieved = []
        if results and 'metadatas' in results and results['metadatas']:
            for meta in results['metadatas'][0]:
                retrieved.append(meta)
        return retrieved

rag_retriever = RAGRetriever()
