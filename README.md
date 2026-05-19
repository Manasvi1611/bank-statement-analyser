# AI-Powered Bank Statement Analyser

Upload a bank statement PDF and get instant AI-powered transaction categorisation, spend analysis, anomaly detection, and a natural language chat interface to ask questions about your finances.

---

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-0.2-purple)
![Claude API](https://img.shields.io/badge/Anthropic-Claude_API-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?logo=streamlit)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue?logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)
![pytest](https://img.shields.io/badge/tested_with-pytest-yellow)

---

## What It Does

Most people don't analyse their bank statements because it's tedious. This tool automates the entire process using LLMs:

1. **Upload** a bank statement PDF
2. **Extract** transactions automatically using Claude API + LangChain
3. **Categorise** spend (Food, Transport, Bills, Entertainment, etc.)
4. **Visualise** breakdown with interactive Plotly charts
5. **Detect** anomalies — unusual transactions flagged automatically
6. **Chat** — ask natural language questions like *"How much did I spend on food in March?"* or *"What was my biggest single transaction?"*

---

## Architecture

```
[User uploads PDF]
        │
        ▼
[FastAPI Backend]
        │
        ├──► [PDF Parser] ──► raw text
        │
        ├──► [LangChain + Claude API]
        │         │
        │         ├── Extract transactions (structured JSON output)
        │         ├── Categorise merchants
        │         └── Detect anomalies
        │
        ├──► [PostgreSQL] ── store parsed transactions
        │
        └──► [REST API] ──► [Streamlit Frontend]
                                    │
                                    ├── Spend breakdown charts (Plotly)
                                    ├── Anomaly highlights
                                    └── Chat interface (LLM Q&A)
```

---

## Project Structure

```
bank-statement-analyser/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── routers/
│   │   ├── upload.py            # POST /upload — accept PDF
│   │   ├── transactions.py      # GET /transactions — query parsed data
│   │   └── chat.py              # POST /chat — natural language Q&A
│   ├── services/
│   │   ├── pdf_parser.py        # PDF text extraction
│   │   ├── llm_extractor.py     # LangChain + Claude — extract & categorise
│   │   ├── anomaly_detector.py  # Flag unusual transactions
│   │   └── chat_service.py      # LLM-powered Q&A over transactions
│   ├── models/
│   │   └── transaction.py       # Pydantic v2 schemas
│   └── db/
│       ├── database.py
│       └── models.py            # SQLAlchemy ORM models
├── dashboard/
│   └── app.py                   # Streamlit UI
├── tests/
│   ├── test_pdf_parser.py       # pytest — PDF extraction tests
│   ├── test_llm_extractor.py    # pytest — mock LLM response parsing
│   └── test_anomaly.py          # pytest — anomaly detection logic
├── docker-compose.yml
├── Dockerfile
├── .env.example                 # ANTHROPIC_API_KEY, DATABASE_URL
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Anthropic API key → get one at [console.anthropic.com](https://console.anthropic.com)

### Run with Docker

```bash
git clone https://github.com/YOUR_USERNAME/bank-statement-analyser
cd bank-statement-analyser
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
docker-compose up --build
```

Services:
- Streamlit Dashboard → `http://localhost:8501`
- FastAPI API → `http://localhost:8000`
- API docs → `http://localhost:8000/docs`

### Run Locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set env vars
export ANTHROPIC_API_KEY=your_key_here
export DATABASE_URL=postgresql://user:pass@localhost/statements

uvicorn app.main:app --reload
# In another terminal:
streamlit run dashboard/app.py
```

---

## How the LLM Extraction Works

The PDF text is chunked and passed to Claude with a structured output prompt:

```python
from langchain_anthropic import ChatAnthropic
from langchain.output_parsers import PydanticOutputParser

parser = PydanticOutputParser(pydantic_object=TransactionList)

prompt = PromptTemplate(
    template="""Extract all transactions from this bank statement text.
    For each transaction identify: date, description, amount, debit/credit.
    Then categorise each transaction into one of: Food, Transport, Bills,
    Entertainment, Shopping, Healthcare, Income, Transfer, Other.
    
    {format_instructions}
    
    Statement text:
    {statement_text}
    """,
    input_variables=["statement_text"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)
```

Structured output constraints ensure the LLM returns parseable JSON every time, not free-form text.

---

## Running Tests

```bash
pytest tests/ -v --cov=app
```

Tests use mocked LLM responses so you don't need an API key to run them:

```python
# tests/test_llm_extractor.py
@patch("app.services.llm_extractor.ChatAnthropic")
def test_extract_transactions(mock_llm):
    mock_llm.return_value.invoke.return_value = MOCK_RESPONSE
    result = extract_transactions(SAMPLE_PDF_TEXT)
    assert len(result.transactions) == 5
    assert result.transactions[0].category == "Food"
```

---

## Sample Output

Given a bank statement, the dashboard shows:

- **Spend by category** — pie chart + bar chart breakdown
- **Daily spend timeline** — line chart over the statement period
- **Top merchants** — ranked by total spend
- **Anomaly flags** — transactions > 2 standard deviations from your typical spend
- **Chat** — *"What were my top 3 spending categories?"* → instant answer

---

## Key Design Decisions

| Decision | Rationale |
|---|---|
| LangChain for orchestration | Manages prompt templates, output parsing, and retries cleanly |
| Structured output prompting | Forces Claude to return valid JSON; eliminates brittle regex parsing |
| PostgreSQL for storage | Enables SQL queries in the chat backend — more reliable than asking LLM to search raw text |
| Mocked LLM tests | Tests run without API calls; fast CI and no cost during development |

---

## Roadmap
- [ ] Support for multiple statement formats (HDFC, SBI, ICICI, Axis)
- [ ] Month-over-month comparison view
- [ ] Budget setting and alerts
- [ ] Deploy to Streamlit Cloud with demo account
