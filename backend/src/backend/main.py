from datetime import timezone, datetime
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlmodel import Session
from backend.base62 import encode_base_62, decode_base_62
from backend.models import ShortURL

from backend.db import engine

app = FastAPI()

@app.post("/shorten")
def post_shorten(url: str):
    # save url to db
    with Session(engine) as session:
        entry = ShortURL(long_url=url, created_at=datetime.now(timezone.utc))
        session.add(entry)
        session.commit()
        session.refresh(entry)
        # generate code from the entry's unique id
        code = encode_base_62(entry.id)
        return {"code" : code}

@app.get("/health")
def get_health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "Failed to connect to database"
    
    if db_status == "ok":
        return JSONResponse(status_code=200, content={"message" : db_status})
    return JSONResponse(status_code=503, content={"message" : db_status})
