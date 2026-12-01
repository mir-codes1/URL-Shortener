import os
from datetime import timezone, datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import text
from sqlmodel import Session, select
from backend.base62 import encode_base_62, decode_base_62
from backend.models import ShortURL

from backend.db import engine

app = FastAPI()

@app.post("/shorten")
def post_shorten(auth_key: str, url: str) -> str:
    # save url to db
    server_secret = os.environ["SERVER_SECRET"]
    if auth_key != server_secret:
        raise HTTPException(status_code=401, detail="Incorrect Server Secret")
    with Session(engine) as session:
        entry = ShortURL(long_url=url, created_at=datetime.now(timezone.utc))
        session.add(entry)
        session.commit()
        session.refresh(entry)
        # generate code from the entry's unique id
        code = encode_base_62(entry.id)
        return {"code" : code}

@app.get("/{code}")
def redirect_to_url(auth_key: str, code: str) -> RedirectResponse:
    server_secret = os.environ["SERVER_SECRET"]
    if auth_key != server_secret:
        raise HTTPException(status_code=401, detail="Incorrect Server Secret")
    
    id = decode_base_62(code)
    with Session(engine) as session:
        result = session.get(ShortURL, id)
        if not result:
            raise HTTPException(status_code=404, detail="URL was not found in database")
        return RedirectResponse(status_code=307, url=result.long_url)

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
