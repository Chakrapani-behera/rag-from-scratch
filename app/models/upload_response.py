from pydantic import BaseModel


class UploadResponse(BaseModel):
    """
    Response after PDF ingestion.
    """

    document_id: str
    filename: str
    message: str