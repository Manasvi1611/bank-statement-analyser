from datetime import date
from unittest.mock import MagicMock, patch

from app.models.transaction import Category, Transaction, TransactionList
from app.services.llm_extractor import extract_transactions

SAMPLE_PDF_TEXT = """
Account Statement - March 2024
01/03/2024 TESCO SUPERSTORE -45.30
02/03/2024 TFL TRAVEL -15.50
03/03/2024 NETFLIX -17.99
04/03/2024 SALARY PAYMENT +3500.00
05/03/2024 AMAZON -89.99
"""

MOCK_TRANSACTION_LIST = TransactionList(
    transactions=[
        Transaction(date=date(2024, 3, 1), description="TESCO SUPERSTORE", amount=45.30, is_debit=True, category=Category.FOOD),
        Transaction(date=date(2024, 3, 2), description="TFL TRAVEL", amount=15.50, is_debit=True, category=Category.TRANSPORT),
        Transaction(date=date(2024, 3, 3), description="NETFLIX", amount=17.99, is_debit=True, category=Category.ENTERTAINMENT),
        Transaction(date=date(2024, 3, 4), description="SALARY PAYMENT", amount=3500.00, is_debit=False, category=Category.INCOME),
        Transaction(date=date(2024, 3, 5), description="AMAZON", amount=89.99, is_debit=True, category=Category.SHOPPING),
    ]
)


def _setup_mocks(mock_anthropic, mock_parser_class):
    """Wire up mock LLM and parser so no real API call is made."""
    mock_llm = mock_anthropic.return_value
    mock_llm.invoke.return_value = MagicMock(content='{"transactions": []}')

    mock_parser = mock_parser_class.return_value
    mock_parser.get_format_instructions.return_value = ""
    mock_parser.parse.return_value = MOCK_TRANSACTION_LIST

    return mock_llm, mock_parser


# Decorators are applied bottom-up: ChatAnthropic → first arg, PydanticOutputParser → second arg
_ANTHROPIC = "app.services.llm_extractor.ChatAnthropic"
_PARSER = "app.services.llm_extractor.PydanticOutputParser"


@patch(_PARSER)
@patch(_ANTHROPIC)
def test_extract_transactions_count(mock_anthropic, mock_parser_class):
    _setup_mocks(mock_anthropic, mock_parser_class)
    result = extract_transactions(SAMPLE_PDF_TEXT)
    assert len(result.transactions) == 5


@patch(_PARSER)
@patch(_ANTHROPIC)
def test_extract_transactions_first_category(mock_anthropic, mock_parser_class):
    _setup_mocks(mock_anthropic, mock_parser_class)
    result = extract_transactions(SAMPLE_PDF_TEXT)
    assert result.transactions[0].category == Category.FOOD


@patch(_PARSER)
@patch(_ANTHROPIC)
def test_extract_transactions_returns_transaction_list(mock_anthropic, mock_parser_class):
    _setup_mocks(mock_anthropic, mock_parser_class)
    result = extract_transactions(SAMPLE_PDF_TEXT)
    assert isinstance(result, TransactionList)
    assert all(isinstance(t, Transaction) for t in result.transactions)


@patch(_PARSER)
@patch(_ANTHROPIC)
def test_llm_invoke_called_once(mock_anthropic, mock_parser_class):
    mock_llm, _ = _setup_mocks(mock_anthropic, mock_parser_class)
    extract_transactions(SAMPLE_PDF_TEXT)
    mock_llm.invoke.assert_called_once()
