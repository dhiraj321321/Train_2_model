from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
import shutil
from pathlib import Path
import logging

from app.services.rag_service import rag_service
from app.models.schemas import QueryResponse, IngestResponse, QueryRequest
from app.core.security import get_current_user
from app.models.user import User
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/rag", tags=["RAG"])


# ✅ CORRECT FILE UPLOAD API
@router.post("/upload", response_model=IngestResponse)
def upload_document(
    file: UploadFile = File(...),   # 🔥 THIS IS KEY
    current_user: User = Depends(get_current_user)
):
    try:
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / file.filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunks = rag_service.ingest_document(str(file_path), file.filename)

        return IngestResponse(
            message="Document processed successfully",
            filename=file.filename,
            chunks_created=chunks
        )

    except Exception as e:
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ✅ QUERY DOCUMENTS
@router.post("/query", response_model=QueryResponse)
def query_documents(
    request: QueryRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        result = rag_service.query(request.question)
        return result
    except Exception as e:
        logger.error(f"Query error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))