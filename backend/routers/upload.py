from __future__ import annotations

import uuid
from pathlib import PurePath

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile

from models import database as db
from services.chunker import chunk_text_sections
from services.parser import parse_document
from services.report_generator import generate_report
from services import embedder
from utils.auth import require_clerk_sub
from utils.storage import upload_document_bytes, storage_path

router = APIRouter(prefix="/upload", tags=["upload"])


async def process_document_background(
    document_id: str,
    clerk_id: str,
    parsed_text: str,
    sections: list[str],
    document_type: str,
):
    """Background task to generate report and update document status"""
    try:
        # Create sections list for chunking
        section_data = sections or [parsed_text]
        
        # Generate embeddings and store chunks
        chunks_meta = chunk_text_sections(section_data)
        texts = [c["text"] for c in chunks_meta if c.get("text")]
        if texts:
            try:
                embs = embedder.embed_texts(texts)
                from services.vector_store import upsert_chunks
                upsert_chunks(document_id, clerk_id, chunks_meta[: len(texts)], texts, embs)
            except Exception:
                pass  # Non-fatal if embeddings fail

        # Generate report
        from services.parser import ParsedDocument
        parsed_doc = ParsedDocument(raw_text=parsed_text, sections=sections)
        report = await generate_report(parsed_doc, uuid.UUID(document_id), document_type)
        
        # Store report and update status
        blob = report.model_dump(mode="json")
        db.insert_report(document_id, blob, report.risk_score)
        db.update_document_status(document_id, "completed")
        
    except Exception as e:
        # Mark as failed on any error
        db.update_document_status(document_id, "failed")
        print(f"Background processing failed for {document_id}: {e}")


@router.post("")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    document_type: str = Form(default="generic"),
    auth: tuple[str, dict] = Depends(require_clerk_sub),
):
    clerk_id, jwt_payload = auth
    email = jwt_payload.get("email") if isinstance(jwt_payload, dict) else None

    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Empty file")

    filename = PurePath(file.filename or "upload.bin").name
    user_row = db.upsert_user(clerk_id, str(email) if email else None)
    uid = uuid.uuid4()
    path = storage_path(clerk_id, str(uid), filename)

    ext = PurePath(filename).suffix.lower().lstrip(".")
    ctype = (
        "application/pdf"
        if ext == "pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        if ext == "docx"
        else "text/plain"
    )

    parsed = parse_document(raw, filename)

    try:
        upload_document_bytes(raw, path, ctype)
    except Exception as e:
        raise HTTPException(500, f"Storage upload failed: {e}") from e

    doc_row = db.insert_document(
        user_row["id"],
        filename,
        path,
        document_type=document_type or "generic",
        status="processing",
        document_id=str(uid),
    )

    # Schedule background processing
    background_tasks.add_task(
        process_document_background,
        doc_row["id"],
        clerk_id,
        parsed.raw_text,
        parsed.sections,
        document_type,
    )

    # Return immediately with document_id and processing status
    return {
        "document_id": doc_row["id"],
        "status": "processing",
        "message": "Document uploaded successfully. Processing will complete in the background.",
    }
