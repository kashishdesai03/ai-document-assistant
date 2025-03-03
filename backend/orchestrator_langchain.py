import os
from typing import List, Dict
from dotenv import load_dotenv
load_dotenv()

USE_LANGCHAIN = os.getenv("USE_LANGCHAIN", "false").lower() == "true"

def answer_with_langchain(question: str, contexts: List[str]) -> Dict:
    if not USE_LANGCHAIN:
        raise RuntimeError("LangChain disabled. Set USE_LANGCHAIN=true")
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    llm = ChatOpenAI(model=os.getenv("CHAT_MODEL","gpt-4o-mini"), temperature=0)
    tmpl = ChatPromptTemplate.from_messages([
        ("system", "Use only the provided context. Keep it concise. Cite chunk indices."),
        ("user", "Question: {q}\nContext:\n{ctx}")
    ])
    ctx = "\n---\n".join(contexts)
    msg = tmpl.format_messages(q=question, ctx=ctx)
    content = llm.invoke(msg).content.strip()
    return {"answer": content, "sources": [f"chunk:{i}" for i in range(len(contexts))]}
