"""CLEARPATH CDP — CEISA 4.0 Host-to-Host API Mapper."""
import random
import string
from datetime import datetime
from typing import Any

from app.schemas.ceisa import CEISADeclarationHeader, CEISADetailBarang, CEISAPayload
from app.schemas.ocr import BillOfLadingData, InvoiceData, PackingListData
from app.utils.currency_converter import NDPBMFetcher
from app.utils.hs_code_validator import HSCodeValidator


class PortCodeMapper:
    """Mock mapper for UN/LOCODE to CEISA port codes."""
    
    def map_port(self, port_name: str | None) -> str:
        if not port_name:
            return "IDJBK"
        # Mock logic
        port_upper = port_name.upper()
        if "SHANGHAI" in port_upper:
            return "CNSHA"
        elif "YOKOHAMA" in port_upper:
            return "JPYOK"
        return "IDJBK"


class CEISAMapper:
    """
    Memetakan data hasil parsing OCR ke format JSON CEISA 4.0 PIA API.
    Sesuai spesifikasi BC 2.0 (PIB) dan BC 3.0 (PEB) DJBC Indonesia.
    """

    def __init__(self):
        self.port_code_mapper = PortCodeMapper()
        self.hs_validator = HSCodeValidator()
        self.currency_fetcher = NDPBMFetcher()

    def generate_nomor_aju(self, kode_kantor: str, kode_dokumen: str) -> str:
        """
        Format AJU: KKKKKBBBBBBSSSSnnnnnn
        KKKKK = kode kantor (050300 untuk CDP)
        BBBBBB = tanggal (DDMMYY)
        SSSS = kode sistem (4 digit random alfanumerik)
        nnnnnn = nomor urut (mocked random for now)
        """
        date_str = datetime.now().strftime("%d%m%y")
        kode_sistem = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
        nomor_urut = f"{random.randint(1, 999999):06d}"
        return f"{kode_kantor}{date_str}{kode_sistem}{nomor_urut}"

    def map_bol_to_header(self, bol: BillOfLadingData) -> dict[str, Any]:
        """Mapping field B/L ke field header CEISA BC 2.0."""
        return {
            "namaAngkutan": bol.namaAngkutan or "UNKNOWN",
            "nomorVoyage": bol.nomorVoyage or "UNKNOWN",
            "kodePortMuat": self.port_code_mapper.map_port(bol.kodePortMuat),
            "kodePortBongkar": self.port_code_mapper.map_port(bol.kodePortBongkar),
            "nomorBl": bol.nomorBl,
            "tanggalBl": bol.tanggalBl,
            "bruto": bol.bruto or 0.0,
            "netto": bol.netto or 0.0,
            "jumlahKemasan": bol.jumlahKemasan or 0,
            "kodeCaraAngkut": "1",  # 1 = Laut
        }

    def map_invoice_to_header(self, invoice: InvoiceData, ndpbm: float) -> dict[str, Any]:
        """
        Mapping field Invoice ke field header CEISA.
        Hitung CIF = nilaiBarang + asuransi + freight.
        """
        nilai_barang = invoice.nilaiTotal or 0.0
        # Mocking freight & insurance since it's often separate
        asuransi = nilai_barang * 0.005
        freight = nilai_barang * 0.05
        cif = nilai_barang + asuransi + freight
        
        return {
            "nomorInvoice": invoice.nomorInvoice,
            "tanggalInvoice": invoice.tanggalInvoice,
            "kodeValuta": invoice.kodeValuta or "USD",
            "nilaiBarang": nilai_barang,
            "asuransi": asuransi,
            "freight": freight,
            "cif": cif,
            "ndpbm": ndpbm,
            "kodeIncoterm": invoice.kodeIncoterm,
        }

    def map_packing_list_to_detail_barang(
        self, pl: PackingListData, invoice: InvoiceData, ndpbm: float
    ) -> list[CEISADetailBarang]:
        """Mapping setiap item Packing List + Invoice ke format detail barang CEISA."""
        details = []
        
        # Merge logic: In reality, requires complex SKU matching.
        # Here we map 1:1 if counts match, or just use invoice items.
        source_items = invoice.items if invoice.items else []
        
        for idx, item in enumerate(source_items, start=1):
            pos_tarif = self.hs_validator.format_hs_code(item.hsCode or "00000000")
            nilai = item.amount or 0.0
            cif_barang = nilai * 1.055  # Rough proportion allocation
            
            # Pungutan calculation (Mock logic)
            tarif_bm = 7.5
            nilai_bm = (cif_barang * ndpbm) * (tarif_bm / 100)
            tarif_ppn = 11.0
            nilai_ppn = ((cif_barang * ndpbm) + nilai_bm) * (tarif_ppn / 100)
            
            detail = CEISADetailBarang(
                seriBarang=idx,
                posTarif=pos_tarif,
                uraianBarang=item.description or "Barang Impor",
                kodeNegaraAsal="CN",  # Mock default
                kodeKondisiBarang="1",  # 1 = Baik/Baru
                jumlahSatuan=item.quantity or 1.0,
                kodeSatuanBarang=item.unit or "PCE",
                netto=(item.quantity or 1.0) * 0.5,  # Mock weight
                nilaiBarang=nilai,
                hargaSatuan=item.unitPrice or 0.0,
                cifBarang=cif_barang,
                ndpbm=ndpbm,
                tarifBm=tarif_bm,
                nilaiBm=nilai_bm,
                tarifPpn=tarif_ppn,
                nilaiPpn=nilai_ppn,
                tarifPph=2.5,
                nilaiPph=((cif_barang * ndpbm) + nilai_bm) * 0.025,
                pernyataanLartas="T"
            )
            details.append(detail)
            
        return details

    def build_ceisa_payload(
        self,
        bol: BillOfLadingData,
        pl: PackingListData,
        invoice: InvoiceData,
        kode_dokumen: str = "20"
    ) -> CEISAPayload:
        """Gabungkan semua mapping menjadi satu payload CEISA lengkap."""
        from app.core.config import settings
        
        kode_kantor = settings.CDP_KODE_KANTOR
        nomor_aju = self.generate_nomor_aju(kode_kantor, kode_dokumen)
        
        valuta = invoice.kodeValuta or "USD"
        ndpbm = self.currency_fetcher.get_rate(valuta)
        
        header_data = {
            "asalData": "S",
            "nomorAju": nomor_aju,
            "kodeKantor": kode_kantor,
            "kodeDokumen": kode_dokumen,
            # Hardcoded CDP defaults / mock importer data for demo
            "kodeImportir": "012345678912000",
            "namaImportir": "PT IMPORTIR MAJU JAYA",
            "alamatImportir": "Kawasan Industri Jababeka, Cikarang",
            "kodeNpwpImportir": "012345678912000",
            "kodeApiImportir": "0987654321",
            "kodeJenisImpor": "1",  # 1 = Untuk dipakai
            "kodeCaraBayar": "1",   # 1 = Tunai
            "tanggalTiba": datetime.now().strftime("%Y-%m-%d"),
            "kotaTtd": settings.CDP_KOTA_TTD,
            "namaTtd": "Direktur Impor",
            "disclaimer": "1",
        }
        
        header_data.update(self.map_bol_to_header(bol))
        header_data.update(self.map_invoice_to_header(invoice, ndpbm))
        
        header_obj = CEISADeclarationHeader(**header_data)
        barang_list = self.map_packing_list_to_detail_barang(pl, invoice, ndpbm)
        
        return CEISAPayload(header=header_obj, barang=barang_list)
