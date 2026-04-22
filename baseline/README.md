# baseline

## 说明

本文件夹用于存放当前第二阶段的相关内容。

## 建议放置内容

- demo结果图
- config记录
- 推理截图

## 当前已整理内容

- `demo_results/`：存放 demo 推理结果图
- `config_records/`：存放当前使用过的模型配置文件
- `inference_screenshots/`：存放可直接用于记录的推理结果截图
- `checkpoints/`：存放当前阶段使用过的模型权重
- `test_inputs/`：存放当前阶段实际测试使用的输入图片

## 当前文件

- `demo_results/demo.jpg`：RTMDet-tiny 官方 demo 图像推理结果
- `demo_results/test_img.jpg`：使用我自己拍摄图片得到的推理结果
- `config_records/rtmdet_tiny_syncbn_fast_8xb32-300e_coco.py`：本次 demo 使用的配置文件
- `inference_screenshots/rtmdet_tiny_demo.jpg`：整理后的推理截图
- `inference_screenshots/rtmdet_tiny_test_img.jpg`：使用我自己图片得到的推理截图
- `checkpoints/rtmdet_tiny_syncbn_fast_8xb32-300e_coco.pth`：本次 demo 使用的官方权重
- `test_inputs/test_img.jpg`：我自己拍摄并用于测试的原始输入图片
- `BASELINE_PROGRESS.md`：用于记录当前阶段已经完成的 baseline 工作和结果图
