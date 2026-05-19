import statistics
from typing import List

from app.models.transaction import Transaction


def detect_anomalies(transactions: List[Transaction], z_threshold: float = 2.0) -> List[Transaction]:
    """Return debit transactions whose amount is more than z_threshold std devs above the mean."""
    debits = [t for t in transactions if t.is_debit]
    if len(debits) < 2:
        return []

    amounts = [t.amount for t in debits]
    mean = statistics.mean(amounts)
    stdev = statistics.stdev(amounts)

    if stdev == 0:
        return []

    return [t for t in debits if (t.amount - mean) / stdev > z_threshold]
