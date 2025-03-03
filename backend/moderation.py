import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

def check_moderation(text: str) -> Optional[str]:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.moderations.create(model="omni-moderation-latest", input=text)
        res = resp.results[0]
        if res.flagged:
            return "unsafe"
    except Exception:
        return None
    return None
