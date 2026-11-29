from fastapi import APIRouter, HTTPException

from app.core.dependencies import rag_pipeline
from app.models.query_request import QueryRequest
from app.models.query_response import QueryResponse
router=APIRouter(
    prefix="/chat",
    tags=["Chat"],
    
)
@router.post("/",response_model=QueryResponse)
def ask_question(request:QueryRequest):
    """
    Ask questions using RAG.
    """
    try:
        return rag_pipeline.ask(
            request.query
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )