from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import TransactionDB
from app.models.transaction import Category, Transaction
from app.services.chat_service import answer_question

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    statement_id: Optional[str] = None


@router.post("/chat")
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    query = db.query(TransactionDB)
    if request.statement_id:
        query = query.filter(TransactionDB.statement_id == request.statement_id)

    db_transactions = query.all()
    if not db_transactions:
        raise HTTPException(status_code=404, detail="No transactions found")

    transactions = [
        Transaction(
            date=tx.date,
            description=tx.description,
            amount=tx.amount,
            is_debit=tx.is_debit,
            category=Category(tx.category),
        )
        for tx in db_transactions
    ]

    return {"answer": answer_question(request.question, transactions)}
