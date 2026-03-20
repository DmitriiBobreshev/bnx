from fastapi import FastAPI
from sqlalchemy import text

from app.database import SessionDep

app = FastAPI(title="BaronEx")

@app.get("/health")
async def health(session: SessionDep) -> dict:
    await session.execute(text("SELECT 1"))
    return {"status": "ok"}
