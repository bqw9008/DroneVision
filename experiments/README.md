# experiments

## 说明

本文件夹用于存放改进实验相关内容。

当前实验主线已经确定为：

- 数据集：`VisDrone2019`
- baseline 模型：`MMYOLO + RTMDet-tiny`
- 当前优先事项：先完成增强版模型训练，再补结果整理与对比分析

## 建议放置内容

- 实验记录
- 对比结果
- 训练日志
- 评估结果表
- 误检与漏检样例
- 实验配置备份

## 建议后续结构

```text
experiments/
├── README.md
├── logs/
├── metrics/
├── configs/
├── visualizations/
└── notes/
```

## 当前说明

- 数据集已整理到 `datasets/visdrone/`
- VisDrone 的 COCO 格式标注已生成到 `datasets/visdrone/annotations/`
- baseline 推理相关内容继续保留在 `baseline/`
- 从现在开始，真正的数据集训练、验证、对比实验记录优先整理在本目录
- VisDrone baseline 入口说明见 `VISDRONE_BASELINE.md`
- VisDrone 增强版实验说明见 `VISDRONE_ENHANCED_MODEL.md`
- 增强版改动位置说明见 `ENHANCED_MODEL_FILE_MAP.md`

## 运行入口

- baseline 总说明：`experiments/VISDRONE_BASELINE.md`
- baseline 配置：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 增强版总说明：`experiments/VISDRONE_ENHANCED_MODEL.md`
- 增强版配置：`experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 增强版改动位置说明：`experiments/ENHANCED_MODEL_FILE_MAP.md`
- 数据预览输出：`experiments/visualizations/visdrone_val_preview/`
- 后续建议将实验日志、指标表和可视化结果统一归档到本目录下
