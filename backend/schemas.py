from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)

class AnswerChunk(BaseModel):
    text: str
    source_id: str
    score: float

class AnswerResponse(BaseModel):
    answer: str
    sources: list[AnswerChunk]
