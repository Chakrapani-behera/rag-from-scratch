from fastapi import APIRouter

from app.core.dependencies import vector_store


router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("/")
def health():
    """
    Health check endpoint.
    """

    return {
        "status": "healthy",
        "vector_store": vector_store.health_check(),
    }