# Optional Pinecone store skeleton. Requires PINECONE_API_KEY and existing index.
import os, numpy as np
from typing import List, Tuple, Dict

class PineconeStore:
    def __init__(self, dim: int):
        from pinecone import Pinecone
        self.dim = dim
        self.pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        self.index = self.pc.Index(os.getenv("PINECONE_INDEX","ai-doc-assistant"))

    def add(self, embeddings: np.ndarray, metadatas: List[Dict]):
        vectors = []
        for i, (vec, meta) in enumerate(zip(embeddings, metadatas)):
            vectors.append({"id": f"v-{i}", "values": vec.tolist(), "metadata": meta})
        self.index.upsert(vectors=vectors)

    def search(self, query_emb: np.ndarray, k: int = 5):
        res = self.index.query(vector=query_emb[0].tolist(), top_k=k, include_metadata=True)
        hits = []
        for m in res.matches:
            hits.append((m.id, float(m.score), m.metadata))
        return hits
