"""CLEARPATH CDP — CEISA API HTTP Client."""
import httpx
import structlog
from fastapi import HTTPException

from app.core.config import settings

log = structlog.get_logger(__name__)


class CEISAClient:
    """HTTP client ke simulator/real CEISA Host-to-Host API."""

    def __init__(self):
        self.base_url = settings.CEISA_SIM_BASE_URL
        self.client_id = settings.CEISA_SIM_CLIENT_ID
        self.client_secret = settings.CEISA_SIM_CLIENT_SECRET
        self.token_url = settings.CEISA_OAUTH_TOKEN_URL
        self._access_token = None

    async def _get_token(self) -> str:
        """Fetch OAuth2 token using client credentials."""
        if self._access_token:
            return self._access_token
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.token_url,
                    data={
                        "grant_type": "client_credentials",
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                    },
                )
                response.raise_for_status()
                data = response.json()
                self._access_token = data.get("access_token")
                return self._access_token
            except httpx.HTTPError as e:
                log.error("ceisa_token_fetch_failed", error=str(e))
                raise HTTPException(status_code=502, detail="Failed to authenticate with CEISA API")

    async def submit_document(self, payload: dict) -> dict:
        """Kirim dokumen pabean ke CEISA."""
        token = await self._get_token()
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/openapi/document",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    },
                )
                return {
                    "status_code": response.status_code,
                    "body": response.json() if response.content else {}
                }
            except httpx.HTTPError as e:
                log.error("ceisa_submit_failed", error=str(e))
                return {
                    "status_code": 503,
                    "body": {"pesanRespon": "Gagal terhubung ke server CEISA"}
                }

    async def check_status(self, nomor_aju: str) -> dict:
        """Cek status dokumen ke CEISA."""
        token = await self._get_token()
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.get(
                    f"{self.base_url}/openapi/document/{nomor_aju}/status",
                    headers={"Authorization": f"Bearer {token}"},
                )
                return response.json()
            except httpx.HTTPError as e:
                log.error("ceisa_status_check_failed", aju=nomor_aju, error=str(e))
                raise HTTPException(status_code=502, detail="Failed to fetch status from CEISA")

    async def validate_document(self, payload: dict) -> dict:
        """Validasi payload sebelum submit resmi (pre-validation)."""
        token = await self._get_token()
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/openapi/validate",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json",
                    },
                )
                return {
                    "status_code": response.status_code,
                    "body": response.json() if response.content else {}
                }
            except httpx.HTTPError as e:
                log.error("ceisa_validate_failed", error=str(e))
                raise HTTPException(status_code=502, detail="Failed to validate document with CEISA")
