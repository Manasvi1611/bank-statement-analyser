from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import TransactionDB

router = APIRouter()


@router.get("/transactions")
def get_transactions(
    statement_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(TransactionDB)
    if statement_id:
        query = query.filter(TransactionDB.statement_id == statement_id)
    if category:
        query = query.filter(TransactionDB.category == category)

    return [
        {
            "id": tx.id,
            "statement_id": tx.statement_id,
            "date": str(tx.date),
            "description": tx.description,
            "amount": tx.amount,
            "is_debit": tx.is_debit,
            "category": tx.category,
        }
        for tx in query.all()
    ]
