from __future__ import annotations

from datetime import date
from enum import Enum
from typing import List

from pydantic import BaseModel


class Category(str, Enum):
    FOOD = "Food"
    TRANSPORT = "Transport"
    BILLS = "Bills"
    ENTERTAINMENT = "Entertainment"
    SHOPPING = "Shopping"
    HEALTHCARE = "Healthcare"
    INCOME = "Income"
    TRANSFER = "Transfer"
    OTHER = "Other"


class Transaction(BaseModel):
    date: date
    description: str
    amount: float
    is_debit: bool
    category: Category


class TransactionList(BaseModel):
    transactions: List[Transaction]
