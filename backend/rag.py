import os, io
import numpy as np
from typing import List, Dict
from dotenv import load_dotenv
from pdfminer.high_level import extract_text
from .store_faiss import FAISSStore
from .guardrails import redact_pii, validate_answer
from .schemas import AnswerResponse, AnswerChunk
import tiktoken

def _openai_client():
    from openai import OpenAI
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

load_dotenv()
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")

def _chunks(text: str, chunk_tokens: int = 350, overlap_tokens: int = 40) -> List[str]:
    enc = tiktoken.get_encoding("cl100k_base")
    toks = enc.encode(text)
    chunks = []
    i = 0
    while i < len(toks):
        window = toks[i:i+chunk_tokens]
        chunks.append(enc.decode(window))
        i += (chunk_tokens - overlap_tokens)
    return chunks

class RAGPipeline:
    def __init__(self, dim: int = 1536):
        self.store = FAISSStore(dim=dim)
        self.dim = dim

    def _embed(self, texts: List[str]):
        client = _openai_client()
        resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
        vecs = [d.embedding for d in resp.data]
        return np.array(vecs, dtype="float32")

    def _llm_answer(self, question: str, contexts: List[str]):
        client = _openai_client()
        system = "You are a concise assistant. Cite sources as IDs."
        prompt = f"Answer the question using only the provided context.\n\nQuestion: {question}\n\nContext:\n" + "\n---\n".join(contexts)
        prompt = redact_pii(prompt)
        resp = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0
        )
        answer = resp.choices[0].message.content.strip()
        return validate_answer({"answer": answer, "sources": [f"chunk:{i}" for i in range(len(contexts))]})

    def ingest_bytes(self, data: bytes, filename: str, doctype: str, version: str) -> str:
        text = ""
        if filename.lower().endswith(".pdf"):
            with io.BytesIO(data) as f:
                text = extract_text(f)
        else:
            text = data.decode("utf-8", errors="ignore")
        if not text.strip():
            raise ValueError("No text extracted from file.")
        chunks = _chunks(text)
        embs = self._embed(chunks)
        source_id = f"{doctype}:{version}:{filename}"
        metas = [{"source_id": source_id, "chunk_text": c, "doctype": doctype, "version": version} for c in chunks]
        self.store.add(embs, metas)
        return source_id

    def answer(self, question: str) -> Dict:
        q_emb = self._embed([question])
        hits = self.store.search(q_emb, k=5)
        contexts, cited = [], []
        for idx, score in hits:
            meta = self.store.get_meta(idx)
            contexts.append(meta["chunk_text"])
            cited.append((meta["source_id"], score))
        llm = self._llm_answer(question, contexts)
        sources = [AnswerChunk(text="(omitted)", source_id=src, score=float(score)).model_dump() for (src, score) in cited]
        return AnswerResponse(answer=llm["answer"], sources=sources).model_dump()
