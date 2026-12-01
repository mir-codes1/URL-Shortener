from sqlmodel import SQLModel, Field
from datetime import datetime

class ShortURL(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime
    long_url: str
