"""CLEARPATH CDP — OCR schemas."""
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BillOfLadingData(BaseModel):
    nomorBl: str | None = None
    tanggalBl: str | None = None
    namaAngkutan: str | None = None
    nomorVoyage: str | None = None
    kodePortMuat: str | None = None
    kodePortBongkar: str | None = None
    namaShipper: str | None = None
    namaConsignee: str | None = None
    nomorContainer: str | None = None
    sealNumber: str | None = None
    bruto: float | None = None
    netto: float | None = None
    jumlahKemasan: int | None = None


class PackingListItem(BaseModel):
    description: str | None = None
    quantity: float | None = None
    unit: str | None = None
    net_weight: float | None = None
    gross_weight: float | None = None


class PackingListData(BaseModel):
    items: list[PackingListItem] = Field(default_factory=list)
    total_net_weight: float | None = None
    total_gross_weight: float | None = None
    total_packages: int | None = None


class InvoiceItem(BaseModel):
    hsCode: str | None = None
    description: str | None = None
    quantity: float | None = None
    unit: str | None = None
    unitPrice: float | None = None
    amount: float | None = None


class InvoiceData(BaseModel):
    nomorInvoice: str | None = None
    tanggalInvoice: str | None = None
    kodeValuta: str | None = None
    nilaiTotal: float | None = None
    kodeIncoterm: str | None = None
    namaShipper: str | None = None
    namaConsignee: str | None = None
    items: list[InvoiceItem] = Field(default_factory=list)


class OCRResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    parsed_data: dict[str, Any]
    confidence_score: float | None
    error_message: str | None
