from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """
    Request model for question answering.
    """

    query: str = Field(
        ...,
        min_length=1,
        description="User question."
    )