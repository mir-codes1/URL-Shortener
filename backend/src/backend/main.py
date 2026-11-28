from fastapi import FastAPI

app = FastAPI()

@app.get("/health", include_in_schema=True)
def get_health():
    return {'status': 'ok'}