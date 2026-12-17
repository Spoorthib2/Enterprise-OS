from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status

from app.core.config import settings
from app.services.pdf_text_extractor import PdfExtractionError, extract_pdf_text
from app.services.text_chunker import chunk_text
from app.services.text_embedder import EmbeddingError, embed_texts
from app.services.weaviate_storage import store_chunk


router = APIRouter(prefix="/documents")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def validate_pdf(filename: str, content_type: str | None) -> None:
    """Validate that the uploaded file is a PDF."""
    if not filename.lower().endswith(".pdf") or content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported.",
        )


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)) -> dict[str, str | int]:
    """Upload a PDF and index its chunks in Weaviate."""

    filename = Path(file.filename or "").name
    validate_pdf(filename, file.content_type)

    try:
        file_bytes = await file.read()

        # Save the original PDF locally.
        settings.uploads_directory.mkdir(parents=True, exist_ok=True)
        destination = settings.uploads_directory / filename
        destination.write_bytes(file_bytes)

        # Extract text.
        extracted_pdf = extract_pdf_text(file_bytes)

        # Split text into chunks.
        text_chunks = chunk_text(
            extracted_pdf.text,
            chunk_size=1000,
            chunk_overlap=200,
        )

        if not text_chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from the PDF.",
            )

        # Generate embeddings for all chunks.
        embedded_chunks = embed_texts(
            [chunk.text for chunk in text_chunks],
            EMBEDDING_MODEL,
        )

        # Store every chunk and its vector in Weaviate.
        for chunk, embedded in zip(text_chunks, embedded_chunks):
            store_chunk(
                filename=filename,
                chunk_index=chunk.index,
                text=chunk.text,
                embedding=embedded.vector,
                embedding_model=EMBEDDING_MODEL,
            )

        return {
            "filename": filename,
            "message": "PDF uploaded and indexed successfully.",
            "pages_processed": extracted_pdf.page_count,
            "chunks_stored": len(text_chunks),
        }

    except PdfExtractionError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to extract text from the uploaded PDF.",
        ) from error

    except EmbeddingError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate embeddings for the PDF.",
        ) from error

    finally:
        await file.close()


@router.post("/extract-text")
async def extract_document_text(file: UploadFile = File(...)) -> dict[str, str | int]:
    """Extract text from every page of an uploaded PDF without storing it."""

    filename = Path(file.filename or "").name
    validate_pdf(filename, file.content_type)

    try:
        extracted_pdf = extract_pdf_text(await file.read())
    except PdfExtractionError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to extract text from the uploaded PDF.",
        ) from error
    finally:
        await file.close()

    return {
        "filename": filename,
        "pages_processed": extracted_pdf.page_count,
        "extracted_text": extracted_pdf.text,
    }


@router.post("/chunk-text")
async def chunk_document_text(
    file: UploadFile = File(...),
    chunk_size: int = Query(default=1000, ge=1),
    chunk_overlap: int = Query(default=200, ge=0),
) -> dict[str, str | int | list[dict[str, str | int]]]:
    """Extract and split an uploaded PDF into ordered text chunks."""

    filename = Path(file.filename or "").name
    validate_pdf(filename, file.content_type)

    try:
        extracted_pdf = extract_pdf_text(await file.read())

        text_chunks = chunk_text(
            extracted_pdf.text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    except PdfExtractionError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to extract text from the uploaded PDF.",
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    finally:
        await file.close()

    return {
        "filename": filename,
        "pages_processed": extracted_pdf.page_count,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "chunks": [
            {
                "chunk_index": chunk.index,
                "character_count": chunk.character_count,
                "text": chunk.text,
            }
            for chunk in text_chunks
        ],
    }