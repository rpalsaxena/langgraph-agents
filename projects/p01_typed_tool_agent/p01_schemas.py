from pydantic import BaseModel


class SupportAnswer(BaseModel):
    answer: str
    order_id: str | None = None
    needs_human: bool = False
