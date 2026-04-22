from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _find_repo_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "experiments").exists() and (parent / "system").exists():
            return parent
    raise RuntimeError("Failed to locate DroneVision repository root.")


@dataclass(slots=True)
class Settings:
    repo_root: Path = field(default_factory=_find_repo_root)
    app_name: str = "DroneVision API"
    api_prefix: str = "/api"
    model_name: str = field(
        default_factory=lambda: os.getenv(
            "DRONEVISION_MODEL_NAME", "RTMDet-tiny VisDrone Enhanced"
        )
    )
    model_config: str = field(
        default_factory=lambda: os.getenv(
            "DRONEVISION_MODEL_CONFIG",
            "experiments/configs/rtmdet_tiny_visdrone_cbam_960.py",
        )
    )
    model_checkpoint: str = field(
        default_factory=lambda: os.getenv(
            "DRONEVISION_MODEL_CHECKPOINT",
            "work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth",
        )
    )
    device: str = field(
        default_factory=lambda: os.getenv("DRONEVISION_DEVICE", "cuda:0")
    )
    default_score_threshold: float = field(
        default_factory=lambda: float(os.getenv("DRONEVISION_SCORE_THRESHOLD", "0.3"))
    )
    cors_origins: list[str] = field(
        default_factory=lambda: [
            origin.strip()
            for origin in os.getenv(
                "DRONEVISION_CORS_ORIGINS",
                "http://127.0.0.1:5173,http://localhost:5173",
            ).split(",")
            if origin.strip()
        ]
    )

    @property
    def backend_root(self) -> Path:
        return self.repo_root / "system" / "backend"

    @property
    def runtime_root(self) -> Path:
        return self.backend_root / "runtime"

    @property
    def upload_dir(self) -> Path:
        return self.runtime_root / "uploads"

    @property
    def output_dir(self) -> Path:
        return self.runtime_root / "outputs"

    @property
    def resolved_model_config(self) -> Path:
        return self.repo_root / self.model_config

    @property
    def resolved_model_checkpoint(self) -> Path:
        return self.repo_root / self.model_checkpoint


settings = Settings()
