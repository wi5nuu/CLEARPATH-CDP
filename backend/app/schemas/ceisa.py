"""CLEARPATH CDP — CEISA 4.0 Payload schemas."""
from typing import Literal

from pydantic import BaseModel, Field


class CEISADetailBarang(BaseModel):
    seriBarang: int
    posTarif: str = Field(..., max_length=10)
    uraianBarang: str
    merk: str | None = None
    tipe: str | None = None
    spesifikasiLain: str | None = None
    kodeNegaraAsal: str = Field(..., min_length=2, max_length=2)
    kodeKondisiBarang: str
    jumlahSatuan: float
    kodeSatuanBarang: str
    jumlahKemasan: int | None = None
    kodeJenisKemasan: str | None = None
    netto: float
    nilaiBarang: float
    hargaSatuan: float
    cifBarang: float
    ndpbm: float
    tarifBm: float
    nilaiBm: float
    tarifPpn: float = 11.0
    nilaiPpn: float
    tarifPph: float
    nilaiPph: float
    tarifBmad: float = 0.0
    nilaiBmad: float = 0.0
    pernyataanLartas: Literal["Y", "T"]


class CEISADeclarationHeader(BaseModel):
    asalData: Literal["S"] = "S"
    nomorAju: str = Field(..., max_length=26)
    kodeKantor: str = Field(..., max_length=6)
    kodeDokumen: str = Field(..., max_length=2)
    kodeImportir: str = Field(..., max_length=15)
    namaImportir: str
    alamatImportir: str
    kodeNpwpImportir: str
    kodeApiImportir: str | None = None
    kodeJenisImpor: str
    kodeCaraBayar: str
    namaAngkutan: str
    nomorVoyage: str
    kodeCaraAngkut: str
    tanggalTiba: str
    kodePortMuat: str
    kodePortBongkar: str
    nomorBl: str | None = None
    tanggalBl: str | None = None
    nomorInvoice: str | None = None
    tanggalInvoice: str | None = None
    kodeValuta: str
    ndpbm: float
    nilaiBarang: float
    asuransi: float
    freight: float
    cif: float
    bruto: float
    netto: float
    jumlahKemasan: int
    kodeJenisKemasan: str | None = None
    kodeIncoterm: str | None = None
    kotaTtd: str
    namaTtd: str
    disclaimer: Literal["1"] = "1"


class CEISAPayload(BaseModel):
    header: CEISADeclarationHeader
    barang: list[CEISADetailBarang]
