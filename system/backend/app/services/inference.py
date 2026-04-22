from __future__ import annotations

from copy import deepcopy
import sys
import threading
import uuid
from pathlib import Path

import cv2
import mmcv
from mmcv.transforms import Compose

from app.core.config import settings


def _ensure_repo_on_path() -> None:
    candidates = [settings.repo_root]
    local_mmyolo = settings.repo_root / "mmyolo"
    if local_mmyolo.exists():
        candidates.append(local_mmyolo)

    for candidate in candidates:
        candidate_path = str(candidate)
        if candidate_path not in sys.path:
            sys.path.insert(0, candidate_path)


class InferenceService:
    def __init__(self) -> None:
        self._model = None
        self._visualizer = None
        self._video_test_pipeline = None
        self._lock = threading.Lock()

    def _load_model(self) -> None:
        if self._model is not None:
            return

        with self._lock:
            if self._model is not None:
                return

            _ensure_repo_on_path()

            from mmdet.apis import init_detector
            from mmengine.config import Config
            from mmyolo.registry import VISUALIZERS

            config = Config.fromfile(str(settings.resolved_model_config))
            if "init_cfg" in config.model.backbone:
                config.model.backbone.init_cfg = None

            self._model = init_detector(
                config,
                str(settings.resolved_model_checkpoint),
                device=settings.device,
                cfg_options={},
            )
            visualizer_cfg = self._model.cfg.visualizer.copy()
            visualizer_cfg["save_dir"] = str(settings.output_dir)
            self._visualizer = VISUALIZERS.build(visualizer_cfg)
            self._visualizer.dataset_meta = self._model.dataset_meta

            video_pipeline = deepcopy(self._model.cfg.test_dataloader.dataset.pipeline)
            video_pipeline[0].type = "mmdet.LoadImageFromNDArray"
            self._video_test_pipeline = Compose(video_pipeline)

    @property
    def classes(self) -> list[str]:
        self._load_model()
        assert self._model is not None
        return list(self._model.dataset_meta.get("classes", ()))

    def _collect_detections(self, pred_instances) -> list[dict]:
        classes = self.classes
        detections = []
        for bbox, score, label in zip(
            pred_instances.bboxes.cpu().numpy(),
            pred_instances.scores.cpu().numpy(),
            pred_instances.labels.cpu().numpy(),
        ):
            detections.append(
                {
                    "label": classes[int(label)],
                    "score": round(float(score), 4),
                    "bbox": [round(float(value), 2) for value in bbox.tolist()],
                }
            )
        return detections

    def predict_image(self, image_path: Path, score_threshold: float) -> dict:
        self._load_model()
        assert self._model is not None
        assert self._visualizer is not None

        from mmdet.apis import inference_detector

        result = inference_detector(self._model, str(image_path))
        pred_instances = result.pred_instances[
            result.pred_instances.scores > score_threshold
        ]
        detections = self._collect_detections(pred_instances)

        output_name = f"{image_path.stem}_{uuid.uuid4().hex[:8]}.jpg"
        output_path = settings.output_dir / output_name

        image = mmcv.imread(str(image_path))
        image = mmcv.imconvert(image, "bgr", "rgb")
        self._visualizer.add_datasample(
            image_path.name,
            image,
            data_sample=result,
            draw_gt=False,
            show=False,
            wait_time=0,
            out_file=str(output_path),
            pred_score_thr=score_threshold,
        )

        return {
            "filename": image_path.name,
            "detections": detections,
            "score_threshold": score_threshold,
            "input_image_url": f"/static/uploads/{image_path.name}",
            "output_image_url": f"/static/outputs/{output_name}",
        }

    def predict_images(self, image_paths: list[Path], score_threshold: float) -> list[dict]:
        return [self.predict_image(image_path, score_threshold) for image_path in image_paths]

    def predict_video(self, video_path: Path, score_threshold: float) -> dict:
        self._load_model()
        assert self._model is not None
        assert self._visualizer is not None
        assert self._video_test_pipeline is not None

        from mmdet.apis import inference_detector

        video_reader = mmcv.VideoReader(str(video_path))
        if len(video_reader) == 0:
            raise ValueError("Video contains no readable frames.")

        output_name = f"{video_path.stem}_{uuid.uuid4().hex[:8]}.mp4"
        output_path = settings.output_dir / output_name
        fps = float(video_reader.fps or 24.0)
        width = int(video_reader.width)
        height = int(video_reader.height)

        writer = cv2.VideoWriter(
            str(output_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (width, height),
        )

        if not writer.isOpened():
            raise RuntimeError("Failed to create output video writer.")

        frame_count = 0
        try:
            for frame in video_reader:
                result = inference_detector(
                    self._model,
                    frame,
                    test_pipeline=self._video_test_pipeline,
                )
                self._visualizer.add_datasample(
                    name="video_frame",
                    image=frame,
                    data_sample=result,
                    draw_gt=False,
                    show=False,
                    pred_score_thr=score_threshold,
                )
                annotated_frame = self._visualizer.get_image()
                writer.write(annotated_frame)
                frame_count += 1
        finally:
            writer.release()

        return {
            "filename": video_path.name,
            "score_threshold": score_threshold,
            "input_video_url": f"/static/uploads/{video_path.name}",
            "output_video_url": f"/static/outputs/{output_name}",
            "frame_count": frame_count,
            "fps": round(fps, 2),
            "width": width,
            "height": height,
        }


inference_service = InferenceService()
