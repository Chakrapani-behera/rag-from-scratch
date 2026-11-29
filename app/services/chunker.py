from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings
class TextChunker:
    def __init__(self)->None:
        self.text_splitter=RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=[
                "\n\n",
                "\n",
                ". ",
                "! ",
                "? ",
                "; ",
                ", ",
                " ",
                ""
            ],
        )
    def split(self,text:str)->list[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Raw document text.

        Returns:
            List[str]: List of chunks.
        """
        if not text:
            return []
        text=text.strip()
        return self.text_splitter.split_text(text)