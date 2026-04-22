from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import settings
from app.schemas.detection import (
    BatchPredictResponse,
    HealthResponse,
    ModelInfoResponse,
    PredictResponse,
    VideoPredictResponse,
)
from app.services.inference import inference_service

router = APIRouter()

ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ALLOWED_VIDEO_SUFFIXES = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


def _validate_score_threshold(score_thr: float) -> None:
    if not 0 <= score_thr <= 1:
        raise HTTPException(status_code=400, detail="score_thr must be in [0, 1].")


def _save_upload_file(file: UploadFile, allowed_suffixes: set[str]) -> Path:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed_suffixes:
        raise HTTPException(status_code=400, detail="Unsupported file format.")

    unique_name = f"{Path(file.filename).stem}_{uuid.uuid4().hex[:8]}{suffix}"
    upload_path = settings.upload_dir / unique_name
    with upload_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return upload_path


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/model", response_model=ModelInfoResponse)
def model_info() -> ModelInfoResponse:
    classes = inference_service.classes
    return ModelInfoResponse(
        model_name=settings.model_name,
        config_path=str(settings.resolved_model_config),
        checkpoint_path=str(settings.resolved_model_checkpoint),
        device=settings.device,
        classes=classes,
        default_score_threshold=settings.default_score_threshold,
    )


@router.post("/predict", response_model=PredictResponse)
def predict(
    file: UploadFile = File(...),
    score_thr: float = Form(default=settings.default_score_threshold),
) -> PredictResponse:
    _validate_score_threshold(score_thr)
    upload_path = _save_upload_file(file, ALLOWED_SUFFIXES)

    try:
        payload = inference_service.predict_image(upload_path, score_thr)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Inference failed: {exc}") from exc
    finally:
        file.file.close()

    return PredictResponse(**payload)


@router.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(
    files: list[UploadFile] = File(...),
    score_thr: float = Form(default=settings.default_score_threshold),
) -> BatchPredictResponse:
    _validate_score_threshold(score_thr)
    if not files:
        raise HTTPException(status_code=400, detail="No image files were uploaded.")

    upload_paths: list[Path] = []
    try:
        for file in files:
            upload_paths.append(_save_upload_file(file, ALLOWED_SUFFIXES))
        payloads = inference_service.predict_images(upload_paths, score_thr)
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Batch inference failed: {exc}") from exc
    finally:
        for file in files:
            file.file.close()

    return BatchPredictResponse(
        items=[PredictResponse(**payload) for payload in payloads],
        score_threshold=score_thr,
        total_files=len(payloads),
    )


@router.post("/predict/video", response_model=VideoPredictResponse)
def predict_video(
    file: UploadFile = File(...),
    score_thr: float = Form(default=settings.default_score_threshold),
) -> VideoPredictResponse:
    _validate_score_threshold(score_thr)
    upload_path = _save_upload_file(file, ALLOWED_VIDEO_SUFFIXES)

    try:
        payload = inference_service.predict_video(upload_path, score_thr)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Video inference failed: {exc}") from exc
    finally:
        file.file.close()

    return VideoPredictResponse(**payload)
