# Enhanced Model File Map

## 说明

本文档用于集中说明增强版模型相对于 baseline 的改动位置，方便后续论文撰写、答辩说明和代码回溯。

当前增强版模型主线为：

- `RTMDet-tiny`
- `VisDrone2019`
- `960x960` 输入
- `Neck-CBAM`

## 1. 配置层改动

### baseline 配置

- 文件：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 作用：作为 VisDrone 上的 baseline 训练配置
- 关键特点：
  - 输入口径延续 RTMDet 默认 `640x640`
  - 不包含额外 CBAM Neck 改动
  - 训练口径固定为 `40 epochs`

### 增强版配置

- 文件：`experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 作用：作为增强版模型正式训练配置
- 相对 baseline 的主要改动：
  - 输入分辨率提升到 `960x960`
  - 训练 batch size 从 `8` 调整为 `4`
  - 验证 batch size 从 `4` 调整为 `2`
  - Neck 类型从 `CSPNeXtPAFPN` 改为 `CSPNeXtPAFPNCBAM`
  - 保持训练轮次仍为 `40 epochs`

### 验证集导出配置

- 文件：`experiments/configs/rtmdet_tiny_visdrone_cbam_960_val_export.py`
- 作用：用于将增强版最佳权重切换到 `val` 集测试导出，保证与 baseline 分析口径一致

## 2. 结构层改动

### 原始 Neck

- 文件：`mmyolo/mmyolo/models/necks/cspnext_pafpn.py`
- 作用：RTMDet / CSPNeXt 路线下的原始 Neck 实现

### 增强版 Neck

- 文件：`mmyolo/mmyolo/models/necks/cspnext_pafpn_cbam.py`
- 作用：当前项目新增的增强版 Neck 实现
- 主要改动：
  - 新增类：`CSPNeXtPAFPNCBAM`
  - 在 top-down 融合输出后加入 `CBAM`
  - 在 bottom-up 融合输出后加入 `CBAM`
  - 保留原始 RTMDet Neck 的总体结构，不修改 Backbone 和 Head

### 现成注意力模块

- 文件：`mmyolo/mmyolo/models/plugins/cbam.py`
- 作用：提供 `CBAM` 模块实现
- 当前增强版 Neck 直接调用该模块，不再重复实现注意力结构

## 3. 注册层改动

### Neck 注册入口

- 文件：`mmyolo/mmyolo/models/necks/__init__.py`
- 作用：将新增的 `CSPNeXtPAFPNCBAM` 注册到 MMYOLO neck 模块入口中，供配置文件直接调用

## 4. 结果与产物对应位置

### baseline 结果

- 配置：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 最佳权重：`work_dirs/rtmdet_tiny_visdrone_baseline/best_coco_bbox_mAP_epoch_40.pth`
- 结果说明：`experiments/VISDRONE_BASELINE.md`
- 误检漏检分析：`experiments/notes/visdrone_baseline_epoch40_error_analysis.md`

### 增强版结果

- 配置：`experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 最佳权重：`work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth`
- 结果说明：`experiments/VISDRONE_ENHANCED_MODEL.md`
- 预测导出：`experiments/metrics/visdrone_cbam_960_epoch39/val_predictions.pkl`
- 误检漏检摘要：`experiments/metrics/visdrone_cbam_960_epoch39/error_summary.json`
- 分析说明：`experiments/notes/visdrone_cbam_960_epoch39_error_analysis.md`
- 精选可视化：`experiments/visualizations/visdrone_cbam_960_epoch39_curated/`

## 5. 论文中建议如何表述

如果后续在论文中需要交代“改了哪里”，可以直接概括为：

1. 在配置层，将输入分辨率由 `640x640` 提升到 `960x960`，并相应调整 batch size。
2. 在结构层，基于 MMYOLO 原始 `CSPNeXtPAFPN` 新增 `CSPNeXtPAFPNCBAM`，在 Neck 的 top-down 与 bottom-up 融合阶段引入轻量级 `CBAM` 注意力模块。
3. 在实验层，保持 `40 epochs` 的统一训练口径，与 baseline 进行直接对比。
