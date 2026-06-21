from pydantic import BaseModel


class Review(BaseModel):
    approved: bool = False

    feedback: str = ""

    reviewer: str = ""