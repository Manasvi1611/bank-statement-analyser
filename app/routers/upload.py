import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import TransactionDB
from app.services.llm_extractor import extract_transactions
from app.services.pdf_parser import extract_text_from_pdf

router = APIRouter()


@router.post("/upload")
async def upload_statement(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    text = extract_text_from_pdf(file_bytes)

    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    tx_list = extract_transactions(text)
    statement_id = str(uuid.uuid4())

    for tx in tx_list.transactions:
        db.add(TransactionDB(
            statement_id=statement_id,
            date=tx.date,
            description=tx.description,
            amount=tx.amount,
            is_debit=tx.is_debit,
            category=tx.category.value,
        ))
    db.commit()

    return {
        "statement_id": statement_id,
        "transactions_count": len(tx_list.transactions),
        "transactions": [tx.model_dump(mode="json") for tx in tx_list.transactions],
    }
