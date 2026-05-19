from sqlalchemy import Boolean, Column, Date, Float, Integer, String

from app.db.database import Base


class TransactionDB(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    statement_id = Column(String, index=True)
    date = Column(Date)
    description = Column(String)
    amount = Column(Float)
    is_debit = Column(Boolean)
    category = Column(String)
