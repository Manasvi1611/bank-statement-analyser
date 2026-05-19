from datetime import date

import pytest

from app.models.transaction import Category, Transaction
from app.services.anomaly_detector import detect_anomalies


def make_tx(amount: float, is_debit: bool = True, desc: str = "Merchant") -> Transaction:
    return Transaction(
        date=date(2024, 3, 1),
        description=desc,
        amount=amount,
        is_debit=is_debit,
        category=Category.OTHER,
    )


def test_flags_clear_outlier():
    # 9 normal transactions (~50-58) + 1 at 500.
    # With N=10: mean≈98.6, stdev≈141, z(500)≈2.84 — exceeds threshold of 2.
    normal = [make_tx(float(50 + i)) for i in range(9)]
    outlier = make_tx(500.0, desc="SUSPICIOUS")
    anomalies = detect_anomalies(normal + [outlier])
    assert len(anomalies) == 1
    assert anomalies[0].description == "SUSPICIOUS"


def test_no_anomalies_for_similar_amounts():
    # All values close together — no z-score exceeds 2.
    transactions = [make_tx(50.0), make_tx(55.0), make_tx(52.0)]
    assert detect_anomalies(transactions) == []


def test_ignores_credit_transactions():
    # A large credit should never appear in the anomaly list.
    normal_debits = [make_tx(float(50 + i)) for i in range(9)]
    large_credit = make_tx(10000.0, is_debit=False, desc="BIG_CREDIT")
    anomalies = detect_anomalies(normal_debits + [large_credit])
    assert all(t.is_debit for t in anomalies)
    assert not any(t.description == "BIG_CREDIT" for t in anomalies)


def test_insufficient_data_returns_empty():
    assert detect_anomalies([make_tx(100.0)]) == []


def test_empty_list_returns_empty():
    assert detect_anomalies([]) == []


def test_uniform_amounts_returns_empty():
    # stdev == 0 → no anomaly possible.
    transactions = [make_tx(100.0) for _ in range(5)]
    assert detect_anomalies(transactions) == []


def test_custom_threshold():
    # With a very tight threshold of 0.5, several transactions should be flagged.
    transactions = [make_tx(float(50 + i)) for i in range(10)]
    anomalies = detect_anomalies(transactions, z_threshold=0.5)
    assert len(anomalies) > 0
