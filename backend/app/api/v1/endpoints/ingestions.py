from fastapi import APIRouter, BackgroundTasks, HTTPException, status

from app.models.schemas import IngestionCreateRequest, IngestionJobResponse
from app.services.dependencies import get_ingestion_service


router = APIRouter()


@router.post("/ingestions", response_model=IngestionJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_ingestion_job(
    payload: IngestionCreateRequest,
    background_tasks: BackgroundTasks,
) -> IngestionJobResponse:
    service = get_ingestion_service()
    job = service.create_job(payload.file_ids)
    background_tasks.add_task(service.process_job, job.id)
    return job


@router.get("/ingestions/{job_id}", response_model=IngestionJobResponse)
async def get_ingestion_job(job_id: str) -> IngestionJobResponse:
    service = get_ingestion_service()
    job = service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingestion job not found.")
    return job
