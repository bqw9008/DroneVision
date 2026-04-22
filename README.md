# DroneVision

**English** | [中文](README.zh-CN.md)

DroneVision is a VisDrone object detection project based on MMYOLO and RTMDet-tiny. It was uploaded here as an archive for my undergraduate graduation project. The repository contains experiment configs, utility scripts, and a lightweight web system for image, batch image, and video inference.

This repository keeps reproducible project code and documentation only. Datasets, checkpoints, training outputs, dependency folders, runtime uploads, and unrelated local files are intentionally excluded from Git.

## ✨ Features

- RTMDet-tiny baseline configuration for VisDrone2019.
- Enhanced RTMDet-tiny configuration with a CBAM-based CSPNeXt PAFPN neck.
- VisDrone annotation conversion and error-analysis utilities.
- FastAPI backend for model inference.
- Vue + Vite frontend for uploading images or videos and viewing detection results.

## 📁 Repository Layout

```text
DroneVision/
|-- experiments/
|   |-- configs/          # Training and evaluation configs
|   |-- notes/            # Experiment notes kept in source control
|   `-- *.md              # Experiment summaries
|-- system/
|   |-- backend/          # FastAPI inference service
|   `-- frontend/         # Vue/Vite web UI
|-- tools/                # Dataset conversion and analysis scripts
|-- baseline/             # Baseline notes and config records
|-- env_setup/            # Environment helper scripts
|-- requirements.txt      # Python dependency summary
`-- TODO.md
```

Excluded local directories include `datasets/`, `work_dirs/`, `mmyolo/`, `node_modules/`, runtime outputs, model checkpoints, and other files not required to run or reproduce the project.

## 🧰 Requirements

- Python 3.10
- Node.js 18 or newer
- CUDA-capable GPU recommended for inference and training
- Git

Python dependencies are listed in `requirements.txt`. Install PyTorch with the CUDA wheel that matches your environment, then install the remaining dependencies.

Example:

```powershell
conda create -n dronevision python=3.10 -y
conda activate dronevision

pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

MMYOLO may also be installed from source if local customization is required. The `mmyolo/` source checkout is not stored in this repository.

## 🗂️ Data And Checkpoints

This repository does not include datasets or model weights.

Expected local paths:

```text
datasets/visdrone/
|-- annotations/
|   |-- instances_train.json
|   |-- instances_val.json
|   `-- instances_test-dev.json
|-- VisDrone2019-DET-train/images/
|-- VisDrone2019-DET-val/images/
`-- VisDrone2019-DET-test-dev/images/

work_dirs/
`-- rtmdet_tiny_visdrone_cbam_960/
    `-- best_coco_bbox_mAP_epoch_39.pth
```

The default backend checkpoint path can be changed with:

```powershell
$env:DRONEVISION_MODEL_CHECKPOINT="path/to/checkpoint.pth"
```

## 🚀 Backend

```powershell
cd system/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Useful environment variables:

```text
DRONEVISION_DEVICE=cuda:0
DRONEVISION_MODEL_CONFIG=experiments/configs/rtmdet_tiny_visdrone_cbam_960.py
DRONEVISION_MODEL_CHECKPOINT=work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth
DRONEVISION_SCORE_THRESHOLD=0.3
```

## 🖥️ Frontend

```powershell
cd system/frontend
npm install
npm run dev
```

By default, the frontend calls `http://127.0.0.1:8000`. To override it:

```powershell
$env:VITE_API_BASE_URL="http://127.0.0.1:8000"
npm run dev
```

## 🛠️ Tools

Convert VisDrone detection annotations to COCO format:

```powershell
python tools/convert_visdrone_det_to_coco.py --help
```

Analyze detection errors:

```powershell
python tools/analyze_visdrone_errors.py --help
```

## 📝 Notes

- `datasets/` and `work_dirs/` are local-only and ignored by Git.
- Frontend dependencies are restored with `npm install`; `node_modules/` is ignored.
- Training outputs, logs, model artifacts, and local environment logs are not part of the repository.

## 📄 License

This project is licensed under the [MIT License](LICENSE).
