import os

from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from app.models.transaction import TransactionList

_PROMPT_TEMPLATE = """Extract all transactions from the bank statement text below.
For each transaction identify: date, description, amount, and whether it is a debit (money out) or credit (money in).
Then categorise each transaction into exactly one of: Food, Transport, Bills, Entertainment, Shopping, Healthcare, Income, Transfer, Other.

{format_instructions}

Statement text:
{statement_text}
"""


def extract_transactions(statement_text: str) -> TransactionList:
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        max_tokens=4096,
    )
    parser = PydanticOutputParser(pydantic_object=TransactionList)

    prompt = PromptTemplate(
        template=_PROMPT_TEMPLATE,
        input_variables=["statement_text"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    formatted = prompt.format(statement_text=statement_text)
    response = llm.invoke(formatted)
    return parser.parse(response.content)
