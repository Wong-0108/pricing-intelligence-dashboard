from typing import TypedDict, Optional, Any


class AnalystState(TypedDict, total=False):
    question: str
    intent: str
    category: Optional[str]
    product_keyword: Optional[str]
    result_table: Any
    answer: str
    error: Optional[str]