# VisDrone Enhanced Model

## 当前目标

在已完成的 `RTMDet-tiny + VisDrone2019` baseline 基础上，直接推进一版可训练、可对比、可写入论文的增强版模型。

当前确定的增强方案为：

- 模型主体仍使用 `MMYOLO + RTMDet-tiny`
- 输入分辨率由 baseline 的 `640x640` 提升到 `960x960`
- 在 Neck 融合阶段加入轻量注意力模块 `CBAM`
- 训练口径继续固定为 `40 epochs`

## 为什么这样选

这个项目当前目标是尽快形成“baseline 与改进版”的完整结果闭环，服务毕设展示和论文撰写，因此当前不采用变量拆得过细的研究路线，而采用一个整合后的增强版模型。

这次增强版主要基于以下判断：

- baseline 误检漏检分析显示，`pedestrian / people / motor / bicycle` 漏检压力较大
- 误检和漏检最严重的样本集中在密集小目标场景
- `van <-> car`、`people -> pedestrian` 等类别混淆明显，说明融合后的特征表达仍有提升空间

因此，当前优先把改动集中在两个最符合任务瓶颈的方向：

1. 提高输入分辨率，尽量保留更多小目标细节
2. 在 Neck 融合阶段加入轻量注意力，增强多尺度融合后的特征表达

## 当前实现决策

### 1. 结构决策

- 新增 Neck 类型：`CSPNeXtPAFPNCBAM`
- 在 top-down 与 bottom-up 融合输出后插入 `CBAM`
- 暂不修改 Backbone
- 暂不修改检测头
- 暂不额外引入新损失函数

这样做的原因是：

- 改动面相对可控
- 与 baseline 的比较关系清晰
- 训练成本仍然可接受
- 论文中更容易解释为“针对 VisDrone 密集小目标场景的轻量增强”

### 2. 训练决策

- 配置文件：`experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 训练轮次：`40 epochs`
- 训练 batch size：`4`
- 验证 batch size：`2`
- 计划输出目录：`work_dirs/rtmdet_tiny_visdrone_cbam_960/`

说明：

- 分辨率提升到 `960x960` 后，显存压力明显高于 baseline，因此 batch size 从 `8` 下调到 `4`
- 学习率继续按 batch size 变化做线性缩放，尽量保持和 baseline 一致的训练口径

## 当前进展

- 本轮增强版训练已于 `2026-04-09 16:04:29` 左右启动
- 当前工作目录：`work_dirs/rtmdet_tiny_visdrone_cbam_960/`
- 当前日志目录：`work_dirs/rtmdet_tiny_visdrone_cbam_960/20260409_160422/`
- 当前训练日志：`work_dirs/rtmdet_tiny_visdrone_cbam_960/20260409_160422/20260409_160422.log`

启动阶段已确认：

- 配置文件可正常加载
- 自定义 `CSPNeXtPAFPNCBAM` 可正常构建
- VisDrone 训练集与验证集可按增强版配置正常实例化
- 训练已进入 `epoch 1`

补充说明：

- 真正完成训练并产出完整结果的本轮目录为 `work_dirs/rtmdet_tiny_visdrone_cbam_960/20260409_160835/`
- 当前最佳权重文件为 `work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth`
- 最近完整权重文件为 `work_dirs/rtmdet_tiny_visdrone_cbam_960/epoch_40.pth`

## 当前验证结果

增强版模型在本轮训练中的关键验证结果如下：

| Epoch | bbox mAP | mAP@50 | mAP@75 | mAP(s) | mAP(m) | mAP(l) |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 0.217 | 0.362 | 0.218 | 0.120 | 0.338 | 0.480 |
| 20 | 0.233 | 0.387 | 0.241 | 0.135 | 0.357 | 0.490 |
| 29 | 0.243 | 0.402 | 0.250 | 0.143 | 0.368 | 0.524 |
| 30 | 0.244 | 0.404 | 0.252 | 0.145 | 0.369 | 0.535 |
| 31 | 0.246 | 0.408 | 0.253 | 0.147 | 0.372 | 0.536 |
| 35 | 0.253 | 0.418 | 0.259 | 0.153 | 0.384 | 0.549 |
| 36 | 0.254 | 0.419 | 0.261 | 0.154 | 0.386 | 0.543 |
| 37 | 0.255 | 0.421 | 0.265 | 0.154 | 0.388 | 0.538 |
| 38 | 0.256 | 0.421 | 0.265 | 0.155 | 0.390 | 0.554 |
| 39 | 0.257 | 0.423 | 0.264 | 0.155 | 0.389 | 0.554 |
| 40 | 0.257 | 0.423 | 0.264 | 0.155 | 0.390 | 0.555 |

当前结论：

- 从 `bbox mAP` 看，最佳 checkpoint 出现在 `epoch 39`
- 从最终结果看，`epoch 39` 和 `epoch 40` 的总体 mAP 持平
- 从 `mAP(l)` 看，`epoch 40` 略高于 `epoch 39`
- 因为 `save_best='auto'` 以 `bbox mAP` 为准，所以当前保留的最佳权重是 `best_coco_bbox_mAP_epoch_39.pth`

## 与 baseline 对比

当前 baseline 结果口径为 `epoch 40`，对应指标如下：

| Model | bbox mAP | mAP@50 | mAP@75 | mAP(s) | mAP(m) | mAP(l) |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline (`640`, no CBAM) | 0.172 | 0.294 | 0.173 | 0.081 | 0.279 | 0.428 |
| Enhanced (`960 + CBAM`) | 0.257 | 0.423 | 0.264 | 0.155 | 0.390 | 0.555 |
| Delta | +0.085 | +0.129 | +0.091 | +0.074 | +0.111 | +0.127 |

阶段性判断：

- 这轮增强版结果明显优于 baseline，不是边际提升
- 小目标指标 `mAP(s)` 从 `0.081` 提升到 `0.155`，说明改进方向和当前任务瓶颈是对齐的
- 中大目标指标也同步提升，说明改动没有只对某一个尺度有效
- 从毕设角度，这一版已经足够作为“改进模型”进入后续论文撰写与结果展示

## 运行入口

### 1. 开始训练

```powershell
conda run -n mmyolo_env python mmyolo\tools\train.py experiments\configs\rtmdet_tiny_visdrone_cbam_960.py
```

### 2. 验证最佳权重

```powershell
conda run -n mmyolo_env python mmyolo\tools\test.py experiments\configs\rtmdet_tiny_visdrone_cbam_960.py work_dirs\rtmdet_tiny_visdrone_cbam_960\best_coco_bbox_mAP_epoch_*.pth
```

### 3. 导出验证集预测结果

```powershell
conda run -n mmyolo_env python mmyolo\tools\test.py experiments\configs\rtmdet_tiny_visdrone_cbam_960.py work_dirs\rtmdet_tiny_visdrone_cbam_960\best_coco_bbox_mAP_epoch_*.pth --out experiments\metrics\visdrone_cbam_960_epoch40\val_predictions.pkl
```

### 4. 误检漏检分析

```powershell
conda run -n mmyolo_env python tools\analyze_visdrone_errors.py experiments\configs\rtmdet_tiny_visdrone_cbam_960.py experiments\metrics\visdrone_cbam_960_epoch40\val_predictions.pkl experiments\metrics\visdrone_cbam_960_epoch40
```

## 建议保留的结果产物

后续论文、答辩和对比分析时，建议优先保留以下产物：

- 训练日志：`work_dirs/rtmdet_tiny_visdrone_cbam_960/*/*.log`
- 标量记录：`work_dirs/rtmdet_tiny_visdrone_cbam_960/*/vis_data/scalars.json`
- 最佳权重：`work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_*.pth`
- 预测导出：`experiments/metrics/visdrone_cbam_960_epoch39/val_predictions.pkl`
- 误检漏检摘要：`experiments/metrics/visdrone_cbam_960_epoch39/error_summary.json`
- 分析说明：`experiments/metrics/visdrone_cbam_960_epoch39/error_analysis.md`
- 误检样例图：`experiments/visualizations/visdrone_cbam_960_epoch39_curated/false_positives/`
- 漏检样例图：`experiments/visualizations/visdrone_cbam_960_epoch39_curated/false_negatives/`

## 后续记录建议

等训练跑完后，这一版增强模型建议至少补齐以下信息：

- 最佳 epoch
- `bbox mAP / mAP@50 / mAP@75 / mAP(s)` 与 baseline 的对比
- `pedestrian / people / motor / bicycle` 这几类的变化
- 误检和漏检最集中的样本是否改善
- 主要混淆对是否缓解，例如 `van -> car`、`people -> pedestrian`
