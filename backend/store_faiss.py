import os
import faiss
import numpy as np
import pickle
from typing import List, Tuple

class FAISSStore:
    def __init__(self, dim: int, store_dir: str = ".faiss_store"):
        self.dim = dim
        self.store_dir = store_dir
        os.makedirs(self.store_dir, exist_ok=True)
        self.index_path = os.path.join(self.store_dir, "index.faiss")
        self.meta_path = os.path.join(self.store_dir, "meta.pkl")
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
        else:
            self.index = faiss.IndexFlatIP(self.dim)  # cosine via normalized vectors
        if os.path.exists(self.meta_path):
            import pickle
            with open(self.meta_path, "rb") as f:
                self.meta = pickle.load(f)
        else:
            self.meta = []

    def _persist(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "wb") as f:
            pickle.dump(self.meta, f)

    def add(self, embeddings: np.ndarray, metadatas: List[dict]):
        assert embeddings.shape[1] == self.dim, "Dimension mismatch"
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-12
        normed = embeddings / norms
        self.index.add(normed.astype("float32"))
        self.meta.extend(metadatas)
        self._persist()

    def search(self, query_emb: np.ndarray, k: int = 5) -> List[Tuple[int, float]]:
        norms = np.linalg.norm(query_emb, axis=1, keepdims=True) + 1e-12
        qn = query_emb / norms
        D, I = self.index.search(qn.astype("float32"), k)
        return list(zip(I[0].tolist(), D[0].tolist()))

    def get_meta(self, idx: int) -> dict:
        return self.meta[idx]
