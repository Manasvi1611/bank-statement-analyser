from fastapi import FastAPI

from app.db import models
from app.db.database import engine
from app.routers import chat, transactions, upload

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bank Statement Analyser", version="1.0.0")

app.include_router(upload.router)
app.include_router(transactions.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok"}
