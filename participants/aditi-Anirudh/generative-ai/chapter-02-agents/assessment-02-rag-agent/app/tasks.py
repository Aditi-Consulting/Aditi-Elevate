
import logging

from app.repositories import (
    SessionLocal,
    get_document_by_id,
    update_document_ingestion_status,
)

from rag.services.ingestion import ingest_document


logger = logging.getLogger(__name__)


def process_document_ingestion(
    document_id: str,
    user_id: str,
):
    db = SessionLocal()

    def update_stage(stage: str):
        """Persist the current ingestion stage."""

        document = get_document_by_id(
            db=db,
            document_id=document_id,
            user_id=user_id,
        )

        if document is None:
            raise ValueError(
                f"Document not found: {document_id}"
            )

        document.ingestion_stage = stage
        db.commit()

        logger.info(
            "Document %s ingestion stage: %s",
            document_id,
            stage,
        )

    try:
        document = get_document_by_id(
            db=db,
            document_id=document_id,
            user_id=user_id,
        )

        if document is None:
            raise ValueError(
                f"Document not found: {document_id}"
            )

        document_path = document.document_path

        update_document_ingestion_status(
            db=db,
            document_id=document_id,
            user_id=user_id,
            status="processing",
        )

        update_stage("extracting")

        result = ingest_document(
            user_id=user_id,
            document_id=document_id,
            document_path=document_path,
            progress_callback=update_stage,
            filename=document.filename,
        )

        update_document_ingestion_status(
            db=db,
            document_id=document_id,
            user_id=user_id,
            status="indexed",
        )

        update_stage("completed")

        logger.info(
            "Ingestion completed. Document=%s Pages=%s Chunks=%s",
            document_id,
            result["pages"],
            result["chunks"],
        )

        return result

    except Exception as error:

        logger.exception(
            "Ingestion failed for document %s",
            document_id,
        )

        db.rollback()

        try:
            update_document_ingestion_status(
                db=db,
                document_id=document_id,
                user_id=user_id,
                status="failed",
                error=str(error)[:2000],
            )

            update_stage("failed")

        except Exception:
            db.rollback()

            logger.exception(
                "Could not update ingestion failure status"
            )

        return {
            "document_id": document_id,
            "status": "failed",
            "error": str(error),
        }

    finally:
        db.close()
