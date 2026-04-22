from __future__ import annotations

from pydantic import BaseModel, Field


class Detection(BaseModel):
    label: str
    score: float
    bbox: list[float] = Field(description="[x1, y1, x2, y2]")


class HealthResponse(BaseModel):
    status: str


class ModelInfoResponse(BaseModel):
    model_name: str
    config_path: str
    checkpoint_path: str
    device: str
    classes: list[str]
    default_score_threshold: float


class PredictResponse(BaseModel):
    filename: str
    detections: list[Detection]
    score_threshold: float
    input_image_url: str
    output_image_url: str


class BatchPredictResponse(BaseModel):
    items: list[PredictResponse]
    score_threshold: float
    total_files: int


class VideoPredictResponse(BaseModel):
    filename: str
    score_threshold: float
    input_video_url: str
    output_video_url: str
    frame_count: int
    fps: float
    width: int
    height: int
