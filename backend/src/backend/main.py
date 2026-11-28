from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text

from backend.db import engine

app = FastAPI()



#@app.post("/shorten")
#def post_shorten(url: String):


@app.get("/health", include_in_schema=True)
def get_health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        db_status = "Failed to connect to database"
    
    if db_status == "ok":
        return JSONResponse(status_code=200, content={"message" : db_status})
    return JSONResponse(status_code=503, content={"message" : db_status})