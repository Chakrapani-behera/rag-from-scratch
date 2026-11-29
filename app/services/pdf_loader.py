from pathlib import Path
# PyMuPDF
import fitz
from app.core.logger import logger
from app.models.pdf_page import PDFPage

class PDFLoader:
    """
    Service responsible for loading and extracting text from PDF files.
    """

    MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB
    MAX_PAGES = 500

    def load(self, file_path: Path) -> list[PDFPage]:
        """
        Load a PDF and extract its text.

        Args:
            file_path: Path to the PDF file.

        Returns:
            Extracted text as a single string.

        Raises:
            FileNotFoundError:
                If the file does not exist.

            ValueError:
                If the file is invalid, empty, too large,
                has too many pages, or contains no extractable text.
        """

        logger.info("Starting PDF loading: %s", file_path)

        # -----------------------------
        # Check if file exists
        # -----------------------------
        if not file_path.exists():
            logger.error("PDF file not found: %s", file_path)
            raise FileNotFoundError(f"File not found: {file_path}")

        # -----------------------------
        # Validate extension
        # -----------------------------
        if file_path.suffix.lower() != ".pdf":
            logger.warning("Invalid file extension: %s", file_path.name)
            raise ValueError("Only PDF files are allowed.")

        # -----------------------------
        # Validate file size
        # -----------------------------
        file_size = file_path.stat().st_size

        if file_size > self.MAX_FILE_SIZE:
            logger.warning(
                "PDF exceeds maximum size (%d bytes): %s",
                file_size,
                file_path.name,
            )
            raise ValueError("PDF exceeds maximum allowed size.")

        try:
            with fitz.open(file_path) as document:

                logger.info(
                    "PDF opened successfully. Total pages: %d",
                    document.page_count,
                )

                # -----------------------------
                # Empty PDF
                # -----------------------------
                if document.page_count == 0:
                    logger.warning("PDF contains no pages.")
                    raise ValueError("PDF contains no pages.")

                # -----------------------------
                # Maximum page validation
                # -----------------------------
                if document.page_count > self.MAX_PAGES:
                    logger.warning(
                        "PDF has %d pages. Maximum allowed is %d.",
                        document.page_count,
                        self.MAX_PAGES,
                    )
                    raise ValueError("PDF exceeds maximum allowed pages.")

                pages = []

                # -----------------------------
                # Extract text
                # -----------------------------
                for page_number, page in enumerate(document, start=1):

                    logger.debug(
                        "Extracting page %d",
                        page_number,
                    )

                    page_text = page.get_text().strip()

                    if page_text:

                        pages.append(
                            PDFPage(
                                page_number=page_number,
                                text=page_text,
                            )
                        )

                # -----------------------------
                # Validate extracted text
                # -----------------------------
                if not pages:
                    raise ValueError(
                        "No extractable text found. "
                        "The PDF may be scanned or image-based."
                    )
                return pages

        except ValueError:
            # Re-raise validation errors
            raise

        except Exception:
            logger.exception(
                "Unexpected error while processing PDF: %s",
                file_path.name,
            )
            raise ValueError(
                "Failed to process PDF. "
                "The file may be corrupted or invalid."
            )