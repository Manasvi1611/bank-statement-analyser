from unittest.mock import MagicMock, patch

from app.services.pdf_parser import extract_text_from_pdf


def _make_mock_pdf(pages_text):
    """Build a pdfplumber context-manager mock with the given list of page texts."""
    mock_pages = []
    for text in pages_text:
        page = MagicMock()
        page.extract_text.return_value = text
        mock_pages.append(page)

    mock_pdf = MagicMock()
    mock_pdf.pages = mock_pages
    mock_pdf.__enter__ = lambda s: s
    mock_pdf.__exit__ = MagicMock(return_value=False)
    return mock_pdf


def test_extract_text_returns_string():
    mock_pdf = _make_mock_pdf(["01/03/2024 TESCO SUPERSTORE -45.30"])
    with patch("app.services.pdf_parser.pdfplumber.open", return_value=mock_pdf):
        result = extract_text_from_pdf(b"fake pdf bytes")
    assert isinstance(result, str)
    assert "TESCO" in result


def test_extract_text_multiple_pages():
    mock_pdf = _make_mock_pdf(["Page 1 text", "Page 2 text"])
    with patch("app.services.pdf_parser.pdfplumber.open", return_value=mock_pdf):
        result = extract_text_from_pdf(b"fake pdf bytes")
    assert "Page 1 text" in result
    assert "Page 2 text" in result


def test_extract_text_skips_none_pages():
    mock_pdf = _make_mock_pdf([None, "Real text"])
    with patch("app.services.pdf_parser.pdfplumber.open", return_value=mock_pdf):
        result = extract_text_from_pdf(b"fake pdf bytes")
    assert result == "Real text"


def test_extract_text_empty_pdf():
    mock_pdf = _make_mock_pdf([])
    with patch("app.services.pdf_parser.pdfplumber.open", return_value=mock_pdf):
        result = extract_text_from_pdf(b"fake pdf bytes")
    assert result == ""
