"""Convert VisDrone DET annotations to COCO JSON files.

VisDrone DET annotation format per line:
    bbox_left, bbox_top, bbox_width, bbox_height,
    score, category, truncation, occlusion

For training annotations, `score=0` usually marks ignored regions.
This converter keeps only the 10 standard detection categories and
skips ignored / invalid entries by default.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


VISDRONE_CATEGORIES = {
    1: "pedestrian",
    2: "people",
    3: "bicycle",
    4: "car",
    5: "van",
    6: "truck",
    7: "tricycle",
    8: "awning-tricycle",
    9: "bus",
    10: "motor",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert VisDrone DET annotations to COCO format.")
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("datasets/visdrone"),
        help="Path to the VisDrone dataset root.",
    )
    parser.add_argument(
        "--splits",
        nargs="+",
        default=["train", "val", "test-dev"],
        choices=["train", "val", "test-dev"],
        help="Dataset splits to convert.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for converted COCO json files. Defaults to "
        "<data-root>/annotations.",
    )
    return parser.parse_args()


def read_image_size(image_path: Path) -> tuple[int, int]:
    try:
        from PIL import Image

        with Image.open(image_path) as image:
            width, height = image.size
        return width, height
    except ImportError:
        import cv2

        image = cv2.imread(str(image_path))
        if image is None:
            raise FileNotFoundError(f"Failed to read image: {image_path}")
        height, width = image.shape[:2]
        return width, height


def convert_split(data_root: Path, split_name: str, output_dir: Path) -> Path:
    split_dir = data_root / f"VisDrone2019-DET-{split_name}"
    image_dir = split_dir / "images"
    ann_dir = split_dir / "annotations"

    if not image_dir.is_dir() or not ann_dir.is_dir():
        raise FileNotFoundError(
            f"Missing images/annotations for split '{split_name}' under "
            f"{split_dir}"
        )

    images = []
    annotations = []
    annotation_id = 1

    image_files = sorted(image_dir.glob("*.jpg"))
    for image_id, image_path in enumerate(image_files, start=1):
        width, height = read_image_size(image_path)
        images.append(
            {
                "id": image_id,
                "file_name": image_path.name,
                "width": width,
                "height": height,
            }
        )

        ann_path = ann_dir / f"{image_path.stem}.txt"
        if not ann_path.exists():
            continue

        for raw_line in ann_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue

            parts = [item.strip() for item in line.split(",") if item.strip()]
            values = [int(float(item)) for item in parts]
            if len(values) != 8:
                raise ValueError(f"Unexpected annotation format: {ann_path}")

            x, y, w, h, score, category_id, truncation, occlusion = values

            if score == 0:
                continue
            if category_id not in VISDRONE_CATEGORIES:
                continue
            if w <= 0 or h <= 0:
                continue

            annotations.append(
                {
                    "id": annotation_id,
                    "image_id": image_id,
                    "category_id": category_id,
                    "bbox": [x, y, w, h],
                    "area": w * h,
                    "iscrowd": 0,
                    "truncation": truncation,
                    "occlusion": occlusion,
                }
            )
            annotation_id += 1

    categories = [
        {"id": category_id, "name": name}
        for category_id, name in VISDRONE_CATEGORIES.items()
    ]
    coco = {
        "images": images,
        "annotations": annotations,
        "categories": categories,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"instances_{split_name}.json"
    output_path.write_text(
        json.dumps(coco, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def main() -> int:
    args = parse_args()
    data_root = args.data_root.resolve()
    output_dir = (
        args.output_dir.resolve()
        if args.output_dir is not None
        else (data_root / "annotations").resolve()
    )

    print(f"VisDrone data root: {data_root}")
    print(f"Output directory: {output_dir}")

    for split_name in args.splits:
        output_path = convert_split(data_root, split_name, output_dir)
        print(f"Converted {split_name} -> {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
