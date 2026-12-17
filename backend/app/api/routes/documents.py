from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.app.core.dependencies import AppServices, get_services
from backend.app.schemas.documents import (
    DocumentListResponse,
    DocumentResponse,
    UploadResponse,
)
from backend.app.services.document_service import (
    DocumentNotFoundError,
    DocumentService,
    InvalidPdfError,
)


router = APIRouter()


@router.post(
    "/upload",
    response_model=UploadResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    file: UploadFile = File(...),
    services: AppServices = Depends(get_services),
) -> UploadResponse:
    try:
        document = services.documents.upload_pdf(file.filename, file.file)
    except InvalidPdfError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        ) from error

    return UploadResponse(
        message="PDF uploaded and indexed.",
        document=DocumentResponse.from_stored_document(document),
    )


@router.get("", response_model=DocumentListResponse)
def list_documents(
    services: AppServices = Depends(get_services),
) -> DocumentListResponse:
    return DocumentListResponse(
        documents=[
            DocumentResponse.from_stored_document(document)
            for document in services.documents.list_documents()
        ]
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    document_id: str,
    services: AppServices = Depends(get_services),
) -> None:
    try:
        services.documents.delete_document(document_id)
    except DocumentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
