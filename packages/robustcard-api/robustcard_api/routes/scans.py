"""POST /api/scans/ creates a scan. GET polls status."""
from typing import Literal, Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from robustcard_api.crypto import encrypt
from robustcard_api.models import ScanRow, get_session
from robustcard_api.tasks import run_scan_task

router = APIRouter()


class CreateScanRequest(BaseModel):
    target_model: str = Field(..., description="LiteLLM model string, e.g. 'gpt-4o-mini'")
    api_key: str = Field(..., description="Target model API key (encrypted at rest)")
    base_url: Optional[str] = None
    coordinator: Literal["uniform", "ucb1", "thompson"] = "ucb1"
    budget: int = Field(default=100, ge=10, le=1000)
    categories: Optional[list[str]] = None


class CreateScanResponse(BaseModel):
    scan_id: str
    status: str


class ScanStatusResponse(BaseModel):
    scan_id: str
    status: str
    progress: float = 0.0
    error: Optional[str] = None


@router.post("/", response_model=CreateScanResponse)
async def create_scan(req: CreateScanRequest) -> CreateScanResponse:
    scan_id = str(uuid4())

    row = ScanRow(
        id=scan_id,
        target_model=req.target_model,
        coordinator=req.coordinator,
        status="pending",
        budget=req.budget,
        progress=0.0,
        encrypted_api_key=encrypt(req.api_key),
        base_url=req.base_url,
        categories=",".join(req.categories) if req.categories else None,
    )
    with get_session() as session:
        session.add(row)
        session.commit()

    run_scan_task.delay(scan_id)
    return CreateScanResponse(scan_id=scan_id, status="pending")


@router.get("/{scan_id}", response_model=ScanStatusResponse)
async def get_scan_status(scan_id: str) -> ScanStatusResponse:
    with get_session() as session:
        row = session.get(ScanRow, scan_id)
        if not row:
            raise HTTPException(status_code=404, detail="scan not found")
        return ScanStatusResponse(
            scan_id=row.id,
            status=row.status,
            progress=row.progress,
            error=row.error,
        )
