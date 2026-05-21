"""CLEARPATH CDP — Document Parsers for B/L, Packing List, Invoice."""
import re
from typing import Any

from app.schemas.ocr import (
    BillOfLadingData,
    InvoiceData,
    InvoiceItem,
    PackingListData,
    PackingListItem,
)


class BillOfLadingParser:
    """Parser khusus untuk dokumen Bill of Lading."""

    FIELD_PATTERNS = {
        "nomorBl": r"B/?L\s*(?:No|Number|#)[:\s]+([A-Z0-9-]+)",
        "tanggalBl": r"(?:Date|Tanggal)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        "namaAngkutan": r"(?:Vessel|Vessel Name|Kapal)[:\s]+([A-Z\s]+)",
        "nomorVoyage": r"(?:Voyage|Voy)[:\s#]+([A-Z0-9]+)",
        "kodePortMuat": r"(?:Port of Loading|POL)[:\s]+([A-Z\s,]+)",
        "kodePortBongkar": r"(?:Port of Discharge|POD)[:\s]+([A-Z\s,]+)",
        "namaShipper": r"(?:Shipper|Pengirim)[:\s\n]+([A-Z][A-Z\s,\.]+)",
        "namaConsignee": r"(?:Consignee|Penerima)[:\s\n]+([A-Z][A-Z\s,\.]+)",
        "nomorContainer": r"([A-Z]{4}\d{7})",
        "sealNumber": r"(?:Seal|No\.?\s*Segel)[:\s]+([A-Z0-9]+)",
        "bruto": r"(?:Gross Weight|Berat Kotor)[:\s]+([\d,\.]+)\s*[Kk][Gg]",
        "netto": r"(?:Net Weight|Berat Bersih)[:\s]+([\d,\.]+)\s*[Kk][Gg]",
        "jumlahKemasan": r"(?:Packages|Kemasan|Colly)[:\s]+([\d]+)",
    }

    def parse(self, raw_text: str) -> BillOfLadingData:
        """
        Extract B/L fields using regex patterns.

        Args:
            raw_text: Raw OCR text output.

        Returns:
            BillOfLadingData Pydantic schema with extracted values.
        """
        extracted: dict[str, Any] = {}
        for field, pattern in self.FIELD_PATTERNS.items():
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                # Handle numeric conversions
                if field in ("bruto", "netto"):
                    try:
                        extracted[field] = float(value.replace(",", ""))
                    except ValueError:
                        extracted[field] = None
                elif field == "jumlahKemasan":
                    try:
                        extracted[field] = int(value.replace(",", ""))
                    except ValueError:
                        extracted[field] = None
                else:
                    extracted[field] = value

        return BillOfLadingData(**extracted)


class PackingListParser:
    """Parser khusus untuk Packing List — fokus pada ekstraksi tabel."""

    def parse(self, raw_text: str, table_data: list[list[str]]) -> PackingListData:
        """
        Parse Packing List data, focusing primarily on table structures.

        Args:
            raw_text: Raw OCR text.
            table_data: Pre-extracted table cells from image processing.

        Returns:
            PackingListData Pydantic schema.
        """
        items = []
        total_net = 0.0
        total_gross = 0.0

        if not table_data:
            # Fallback to naive regex if no table provided (mock implementation)
            return PackingListData()

        # Simple table heuristic (assuming standard PL format)
        # Skip header rows
        data_rows = table_data[1:] if len(table_data) > 1 else []

        for row in data_rows:
            if len(row) >= 4:
                try:
                    qty = float(re.sub(r"[^\d.]", "", row[1])) if row[1] else None
                    nw = float(re.sub(r"[^\d.]", "", row[2])) if row[2] else None
                    gw = float(re.sub(r"[^\d.]", "", row[3])) if row[3] else None

                    item = PackingListItem(
                        description=row[0],
                        quantity=qty,
                        unit="PCS",  # Defaulting, would need better logic
                        net_weight=nw,
                        gross_weight=gw,
                    )
                    items.append(item)
                    if nw:
                        total_net += nw
                    if gw:
                        total_gross += gw
                except ValueError:
                    continue

        return PackingListData(
            items=items,
            total_net_weight=total_net if total_net > 0 else None,
            total_gross_weight=total_gross if total_gross > 0 else None,
            total_packages=len(items) if items else None,
        )


class InvoiceParser:
    """Parser khusus untuk Commercial Invoice / CIPL."""

    FIELD_PATTERNS = {
        "nomorInvoice": r"(?:Invoice\s*No|No\.?\s*Invoice)[:\s]+([A-Z0-9/-]+)",
        "tanggalInvoice": r"(?:Invoice\s*Date|Date)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        "kodeValuta": r"\b(USD|EUR|JPY|CNY|SGD|GBP|AUD|KRW|IDR)\b",
        "nilaiTotal": r"(?:Total\s*Amount|Grand\s*Total)[:\s]+([\d,\.]+)",
        "kodeIncoterm": r"\b(EXW|FOB|CFR|CIF|DAP|DDP|FCA|CPT|CIP|DPU)\b",
        "namaShipper": r"(?:Sold\s*By|Seller|From|Shipper)[:\s\n]+([A-Z][A-Z\s,\.]+)",
        "namaConsignee": r"(?:Sold\s*To|Buyer|To|Consignee)[:\s\n]+([A-Z][A-Z\s,\.]+)",
    }

    # Naive item extraction pattern for demonstration
    ITEM_REGEX = r"(\d{4}\.\d{2}\.\d{2,4})\s+([A-Za-z\s,\-\(\)]+)\s+([\d,\.]+)\s*(PCS|PCE|EA|SET|KGS|MTS|CTN|BOX)\s+([\d,\.]+)\s+([\d,\.]+)"

    def parse(self, raw_text: str) -> InvoiceData:
        """
        Parse Invoice fields and line items.

        Args:
            raw_text: Raw OCR text output.

        Returns:
            InvoiceData Pydantic schema.
        """
        extracted: dict[str, Any] = {}
        for field, pattern in self.FIELD_PATTERNS.items():
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                if field == "nilaiTotal":
                    try:
                        extracted[field] = float(value.replace(",", ""))
                    except ValueError:
                        extracted[field] = None
                else:
                    extracted[field] = value

        # Parse items (very naive regex for demo purposes)
        items = []
        for item_match in re.finditer(self.ITEM_REGEX, raw_text):
            try:
                items.append(
                    InvoiceItem(
                        hsCode=item_match.group(1),
                        description=item_match.group(2).strip(),
                        quantity=float(item_match.group(3).replace(",", "")),
                        unit=item_match.group(4),
                        unitPrice=float(item_match.group(5).replace(",", "")),
                        amount=float(item_match.group(6).replace(",", "")),
                    )
                )
            except ValueError:
                continue

        extracted["items"] = items
        return InvoiceData(**extracted)
