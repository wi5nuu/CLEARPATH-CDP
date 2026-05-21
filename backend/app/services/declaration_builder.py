"""CLEARPATH CDP — Declaration Builder."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.declaration import CustomsDeclaration
from app.models.document import Document
from app.schemas.ceisa import CEISAPayload
from app.schemas.ocr import BillOfLadingData, InvoiceData, PackingListData
from app.services.ceisa_mapper import CEISAMapper


class DeclarationBuilder:
    """Builds and orchestrates customs declarations from documents."""

    def __init__(self):
        self.mapper = CEISAMapper()

    async def build_from_documents(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        bol_doc: Document,
        pl_doc: Document,
        inv_doc: Document,
        kode_dokumen: str = "20"
    ) -> CustomsDeclaration:
        """
        Extract parsed data from documents and build a CustomsDeclaration.
        """
        # Extract parsed data from OCR results
        # In a real app, these might be missing or need validation
        bol_data = BillOfLadingData(**(bol_doc.ocr_result.parsed_data if bol_doc.ocr_result else {}))
        pl_data = PackingListData(**(pl_doc.ocr_result.parsed_data if pl_doc.ocr_result else {}))
        inv_data = InvoiceData(**(inv_doc.ocr_result.parsed_data if inv_doc.ocr_result else {}))

        # Build CEISA Payload
        payload: CEISAPayload = self.mapper.build_ceisa_payload(
            bol=bol_data,
            pl=pl_data,
            invoice=inv_data,
            kode_dokumen=kode_dokumen
        )

        # Create DB record
        declaration = CustomsDeclaration(
            user_id=user_id,
            nomor_aju=payload.header.nomorAju,
            kode_dokumen=kode_dokumen,
            bol_document_id=bol_doc.id,
            packing_list_document_id=pl_doc.id,
            invoice_document_id=inv_doc.id,
            ceisa_payload=payload.model_dump(),
            status="DRAFT"
        )
        
        db.add(declaration)
        await db.commit()
        await db.refresh(declaration)
        return declaration
