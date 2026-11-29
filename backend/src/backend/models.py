from sqlmodel import SQLModel, Field

class ShortURL(SQLModel, table=True):
    id: Field(default=None, primary_key=True)
    long_url: str