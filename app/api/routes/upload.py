from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter,File,HTTPException,UploadFile
from app.core.dependencies import ingestion_service
from app.models.upload_response import UploadResponse
router=APIRouter(
    prefix="/documents",
    tags=["Documents"]
    # swagger documentation
)
UPLOAD_DIR=Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload",response_model=UploadResponse)
async def upload_pdf(file:UploadFile=File(...)):
    """
    Upload and ingest a PDF.
    """
    if file.content_type!="application/pdf":
        raise HTTPException(status_code=400,
            detail="Only PDF files are allowed.")
    document_id = str(uuid4())
    file_path=UPLOAD_DIR/file.filename
    try:
        with open(file_path,"wb") as buffer:
            buffer.write(await file.read())
        ingestion_service.ingest(document_id,file_path)
        return UploadResponse(
            document_id=document_id,
            filename=file.filename,
            message="Document ingested successfully.",
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

        