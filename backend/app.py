from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query, Path
from fastapi.responses import JSONResponse
from .rag import RAGPipeline
from .schemas import QueryRequest
from .moderation import check_moderation
from .observability import timed, init_otel
from .orchestrator_langchain import answer_with_langchain, USE_LANGCHAIN

app = FastAPI(title="AI Document Assistant")
pipeline = RAGPipeline()
tracer = init_otel()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest")
async def ingest(file: UploadFile = File(...), doctype: str = Form("generic"), version: str = Form("1.0")):
    try:
        content = await file.read()
        source_id = pipeline.ingest_bytes(content, filename=file.filename, doctype=doctype, version=version)
        return {"ok": True, "source_id": source_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/search")
def search(q: str = Query(..., min_length=2), k: int = 5, doctype: str | None = None, version: str | None = None):
    with timed("search"):
        q_emb = pipeline._embed([q])
        raw_hits = pipeline.store.search(q_emb, k=k)
        results = []
        for idx, score in raw_hits:
            meta = pipeline.store.get_meta(idx)
            if doctype and meta.get("doctype") != doctype:
                continue
            if version and meta.get("version") != version:
                continue
            results.append({"idx": idx, "score": float(score), "meta": meta})
        return {"hits": results}

@app.get("/sources/{idx}")
def get_source(idx: int = Path(..., ge=0)):
    meta = pipeline.store.get_meta(idx)
    return {"meta": meta, "text": meta.get("chunk_text","")}

@app.post("/query")
async def query(req: QueryRequest):
    try:
        answer = pipeline.answer(req.question)
        return JSONResponse(content=answer)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/query/advanced")
async def query_advanced(req: QueryRequest, k: int = 5):
    mod = check_moderation(req.question)
    if mod:
        return JSONResponse(content={"answer": "Question flagged by moderation.", "sources": [], "reason": mod})
    with timed("query"):
        q_emb = pipeline._embed([req.question])
        raw_hits = pipeline.store.search(q_emb, k=k)
        contexts = []
        cited = []
        for idx, score in raw_hits:
            meta = pipeline.store.get_meta(idx)
            contexts.append(meta["chunk_text"])
            cited.append((meta["source_id"], score))
        if USE_LANGCHAIN:
            llm = answer_with_langchain(req.question, contexts)
        else:
            llm = pipeline._llm_answer(req.question, contexts)
        sources = [{"text":"(omitted)", "source_id": src, "score": float(score)} for (src, score) in cited]
        return {"answer": llm["answer"], "sources": sources}
