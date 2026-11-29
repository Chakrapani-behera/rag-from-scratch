from pydantic import BaseModel
class PDFPage(BaseModel):
    page_number:int
    text:str