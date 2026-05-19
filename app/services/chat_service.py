import json
import os
from typing import List

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from app.models.transaction import Transaction

_SYSTEM_TEMPLATE = """You are a helpful financial assistant. You have access to the following bank transaction data:

{transactions_json}

Answer the user's question accurately and concisely based solely on this data."""


def answer_question(question: str, transactions: List[Transaction]) -> str:
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        max_tokens=1024,
    )

    tx_data = [t.model_dump(mode="json") for t in transactions]
    system_prompt = _SYSTEM_TEMPLATE.format(
        transactions_json=json.dumps(tx_data, default=str, indent=2)
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question),
    ]

    response = llm.invoke(messages)
    return response.content
