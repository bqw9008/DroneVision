# DroneVision

[English](README.md) | **中文**

DroneVision 是一个基于 MMYOLO 和 RTMDet-tiny 的 VisDrone 目标检测项目。我把它上传到这里，主要用于毕业设计项目留档。仓库包含实验配置、工具脚本，以及一个用于图片、批量图片和视频推理的轻量级 Web 系统。

本仓库只保留可复现的项目代码和说明文档。数据集、模型权重、训练输出、依赖目录、运行时上传文件和无关本地文件均不会提交到 Git。

## ✨ 功能

- VisDrone2019 的 RTMDet-tiny baseline 配置。
- 基于 CBAM 和 CSPNeXt PAFPN 的 RTMDet-tiny 改进配置。
- VisDrone 标注格式转换和检测误差分析工具。
- 用于模型推理的 FastAPI 后端。
- 用于上传图片、视频并查看检测结果的 Vue + Vite 前端。

## 📁 仓库结构

```text
DroneVision/
|-- experiments/
|   |-- configs/          # 训练与评估配置
|   |-- notes/            # 纳入版本管理的实验记录
|   `-- *.md              # 实验总结
|-- system/
|   |-- backend/          # FastAPI 推理服务
|   `-- frontend/         # Vue/Vite Web 界面
|-- tools/                # 数据集转换与分析脚本
|-- baseline/             # baseline 说明与配置记录
|-- env_setup/            # 环境辅助脚本
|-- requirements.txt      # Python 依赖汇总
`-- TODO.md
```

本地目录 `datasets/`、`work_dirs/`、`mmyolo/`、`node_modules/`、运行时输出、模型权重以及项目运行和复现不需要的文件已被 Git 忽略。

## 🧰 环境要求

- Python 3.10
- Node.js 18 或更新版本
- 推荐使用支持 CUDA 的 GPU 进行训练和推理
- Git

Python 依赖记录在 `requirements.txt` 中。建议先根据本机 CUDA 环境安装对应的 PyTorch wheel，再安装其余依赖。

示例：

```powershell
conda create -n dronevision python=3.10 -y
conda activate dronevision

pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

如果需要本地修改 MMYOLO，也可以从源码安装。`mmyolo/` 源码目录不会保存在本仓库中。

## 🗂️ 数据和权重

本仓库不包含数据集和模型权重。

默认期望的本地路径：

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

后端默认权重路径可以通过环境变量修改：

```powershell
$env:DRONEVISION_MODEL_CHECKPOINT="path/to/checkpoint.pth"
```

## 🚀 后端

```powershell
cd system/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

常用环境变量：

```text
DRONEVISION_DEVICE=cuda:0
DRONEVISION_MODEL_CONFIG=experiments/configs/rtmdet_tiny_visdrone_cbam_960.py
DRONEVISION_MODEL_CHECKPOINT=work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth
DRONEVISION_SCORE_THRESHOLD=0.3
```

## 🖥️ 前端

```powershell
cd system/frontend
npm install
npm run dev
```

前端默认请求 `http://127.0.0.1:8000`。如需修改后端地址：

```powershell
$env:VITE_API_BASE_URL="http://127.0.0.1:8000"
npm run dev
```

## 🛠️ 工具脚本

将 VisDrone 检测标注转换为 COCO 格式：

```powershell
python tools/convert_visdrone_det_to_coco.py --help
```

分析检测错误：

```powershell
python tools/analyze_visdrone_errors.py --help
```

## 📝 说明

- `datasets/` 和 `work_dirs/` 仅保存在本地，并已被 Git 忽略。
- 前端依赖通过 `npm install` 恢复，`node_modules/` 不提交。
- 训练输出、日志、模型文件和本地环境记录不会进入仓库。

## 📄 许可证

本项目使用 [MIT License](LICENSE)。
