"""CLEARPATH CDP — Simulator CEISA API Router."""
import asyncio
import random
from typing import Any

from fastapi import APIRouter

router = APIRouter()

#
# Ini adalah MOCK/SIMULATOR CEISA API yang di-host di server yang sama
# hanya untuk keperluan demonstrasi/testing sesuai instruksi.
#

@router.post("/oauth/token")
async def mock_token(data: dict[Any, Any] = None) -> dict:
    """Mock OAuth2 Token Endpoint."""
    return {
        "access_token": "mock-ceisa-jwt-token-12345",
        "token_type": "Bearer",
        "expires_in": 3600
    }

@router.post("/openapi/validate")
async def mock_validate(payload: dict) -> dict:
    """Mock pre-validation."""
    # Simulate network delay
    await asyncio.sleep(1)
    return {
        "status": "success",
        "pesanRespon": "Validasi struktur JSON berhasil"
    }

@router.post("/openapi/document")
async def mock_submit(payload: dict) -> dict:
    """Mock document submission."""
    await asyncio.sleep(2)
    
    # Randomly simulate different outcomes
    outcome = random.random()
    
    if outcome < 0.1:
        # 10% chance of hard reject (HTTP 400)
        return {
            "kodeRespon": "REJ-01",
            "pesanRespon": "Nomor Aju sudah digunakan atau format salah"
        }
        
    # 90% chance of acceptance
    return {
        "kodeRespon": "ACC-01",
        "pesanRespon": "Dokumen berhasil diterima CEISA",
        "nomorDaftar": f"{random.randint(100000, 999999)}",
        "kodeJalur": random.choice(["M", "K", "H"]), # Merah, Kuning, Hijau
        "sppbNomor": f"SPPB-{random.randint(100000, 999999)}" if outcome > 0.5 else None
    }
