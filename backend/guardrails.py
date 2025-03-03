import re
from pydantic import BaseModel, ValidationError

PII_PATTERNS = [
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b\d{16}\b"),
    re.compile(r"[\w\.-]+@[\w\.-]+")
]

def redact_pii(text: str) -> str:
    redacted = text
    for pat in PII_PATTERNS:
        redacted = pat.sub("[REDACTED]", redacted)
    return redacted

class AnswerSchema(BaseModel):
    answer: str
    sources: list[str]

def validate_answer(payload: dict) -> dict:
    try:
        obj = AnswerSchema(**payload)
        return obj.model_dump()
    except ValidationError:
        ans = payload.get("answer") or ""
        sources = payload.get("sources") or []
        if not isinstance(sources, list):
            sources = [str(sources)]
        return {"answer": str(ans), "sources": [str(s) for s in sources]}
