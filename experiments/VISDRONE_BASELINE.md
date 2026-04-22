# VisDrone Baseline

## 当前目标

基于 `VisDrone2019` 跑通 `MMYOLO + RTMDet-tiny` 的 baseline 训练、验证和测试入口。

## 已补齐内容

- 数据目录：`datasets/visdrone/`
- 标注转换脚本：`tools/convert_visdrone_det_to_coco.py`
- baseline 配置：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- COCO 标注结果：`datasets/visdrone/annotations/instances_{train,val,test-dev}.json`

## 常用入口

- 数据集目录入口：`datasets/visdrone/`
- 标注转换脚本入口：`tools/convert_visdrone_det_to_coco.py`
- baseline 配置入口：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 训练脚本入口：`mmyolo/tools/train.py`
- 测试脚本入口：`mmyolo/tools/test.py`
- 数据浏览脚本入口：`mmyolo/tools/analysis_tools/browse_dataset.py`
- 训练输出目录：`work_dirs/rtmdet_tiny_visdrone_baseline/`
- 数据预览输出目录：`experiments/visualizations/visdrone_val_preview/`

## 类别定义

当前 baseline 使用 VisDrone 检测任务中的 10 个正式类别：

1. `pedestrian`
2. `people`
3. `bicycle`
4. `car`
5. `van`
6. `truck`
7. `tricycle`
8. `awning-tricycle`
9. `bus`
10. `motor`

说明：

- 转换脚本默认跳过 `ignored regions` 等无效标注。
- 训练和验证优先使用 `train / val`。
- `test-dev` 当前也已转换，便于后续补充测试或可视化，但正式 baseline 指标建议先以 `val` 为准。

## 运行顺序

### 1. 转换 VisDrone 标注为 COCO JSON

在项目根目录执行：

```powershell
conda run -n mmyolo_env python tools\convert_visdrone_det_to_coco.py
```

对应入口文件：

- `tools/convert_visdrone_det_to_coco.py`

生成结果：

- `datasets/visdrone/annotations/instances_train.json`
- `datasets/visdrone/annotations/instances_val.json`
- `datasets/visdrone/annotations/instances_test-dev.json`

### 2. 浏览或检查数据集

在项目根目录执行：

```powershell
conda run -n mmyolo_env python mmyolo\tools\analysis_tools\browse_dataset.py experiments\configs\rtmdet_tiny_visdrone_baseline.py --phase val --mode original --show-number 5 --not-show --out-dir experiments\visualizations\visdrone_val_preview
```

对应入口文件：

- `mmyolo/tools/analysis_tools/browse_dataset.py`
- `experiments/configs/rtmdet_tiny_visdrone_baseline.py`

检查位置：

- `experiments/visualizations/visdrone_val_preview/`

### 3. 开始 baseline 训练

在项目根目录执行：

```powershell
conda run -n mmyolo_env python mmyolo\tools\train.py experiments\configs\rtmdet_tiny_visdrone_baseline.py
```

对应入口文件：

- `mmyolo/tools/train.py`
- `experiments/configs/rtmdet_tiny_visdrone_baseline.py`

训练结果默认检查位置：

- `work_dirs/rtmdet_tiny_visdrone_baseline/`
- 重点看 `*.log`、`vis_data/`、`*.pth`

### 4. 验证 checkpoint

示例：

```powershell
conda run -n mmyolo_env python mmyolo\tools\test.py experiments\configs\rtmdet_tiny_visdrone_baseline.py work_dirs\rtmdet_tiny_visdrone_baseline\best_coco_bbox_mAP_epoch_*.pth
```

对应入口文件：

- `mmyolo/tools/test.py`
- `experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- `work_dirs/rtmdet_tiny_visdrone_baseline/*.pth`

建议检查位置：

- 测试日志输出终端信息
- `work_dirs/rtmdet_tiny_visdrone_baseline/` 下的最佳权重和最近权重

## 检查顺序

建议你后续每次都按下面顺序检查：

1. 先看 `datasets/visdrone/annotations/` 里的 JSON 是否存在
2. 再看 `experiments/configs/rtmdet_tiny_visdrone_baseline.py` 是否仍指向当前数据目录
3. 训练后检查 `work_dirs/rtmdet_tiny_visdrone_baseline/` 是否生成日志和权重
4. 测试时确认使用的是你想评估的 checkpoint

## 当前配置说明

- 配置基于官方 `rtmdet_tiny_syncbn_fast_8xb32-300e_coco.py`
- 当前将训练 epoch 调整为 `40`
- `train_batch_size_per_gpu = 8`
- 学习率按 batch size 相对官方配置做了线性缩放
- 当前优先目标是先建立可复现 baseline，不先做结构改动

## 当前验证结果

- 配置文件已通过 `mmengine` 加载校验
- 训练集数据实例已成功构建
- 当前转换后的标注规模：
  - `train`: `6471` 张图，`343204` 个标注
  - `val`: `548` 张图，`38759` 个标注
  - `test-dev`: `1610` 张图，`75102` 个标注

## 当前训练进展补充

- 当前这轮正式训练于 `2026-04-09 09:03:50` 左右启动。
- 当前 baseline 结果口径统一按 `40 epochs` 处理。
- 当前输出目录下已经生成：
  - `epoch_20.pth`
  - `epoch_30.pth`
  - `epoch_40.pth`
  - `best_coco_bbox_mAP_epoch_40.pth`
- `epoch 40` 已完成训练、验证与 checkpoint 保存。

说明：

- 后续模型对比实验统一以 `epoch 40` 的 baseline 结果为参照。
- `last_checkpoint` 当前仍指向 `work_dirs/rtmdet_tiny_visdrone_baseline/epoch_40.pth`。

## 训练耗时现象记录

本轮训练中，迭代耗时并没有始终保持在最初的较快水平。早期阶段单次日志窗口内的 `time` 一度在 `0.15s` 左右，后续在训练推进过程中出现了明显抬升，中间曾出现 `1s` 以上甚至更高的窗口均值。

当前已确认的现象包括：

- `data_time` 长时间保持在较低水平，说明问题不像是数据读取瓶颈。
- GPU 时钟和功耗并未表现出典型的过热降频现象。
- 耗时抬升更像是训练过程中存在 GPU 调度干扰、桌面图形进程抢占，或不同 batch 计算复杂度波动较大。
- 当前日志中的 `time` 还受到滑动窗口统计的影响，因此恢复后不会立刻回到最初显示值。

当前判断：

- 该问题更像“训练速度波动和变慢”，而不是训练逻辑本身报错。
- 因此本轮 baseline 不再继续追加轮次，直接固定为 `40 epochs`。

## 当前可用结果整理

截至本轮训练被手动停止时，当前已经获得的完整验证结果如下：

| Epoch | bbox mAP | mAP@50 | mAP@75 | mAP(s) | mAP(m) | mAP(l) |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 0.139 | 0.241 | 0.139 | 0.063 | 0.225 | 0.358 |
| 20 | 0.164 | 0.280 | 0.165 | 0.073 | 0.265 | 0.430 |
| 30 | 0.168 | 0.288 | 0.169 | 0.078 | 0.272 | 0.437 |
| 40 | 0.172 | 0.294 | 0.173 | 0.081 | 0.279 | 0.428 |

当前结论：

- 当前最佳完整验证结果出现在 `epoch 40`。
- 对应最佳权重文件为 `work_dirs/rtmdet_tiny_visdrone_baseline/best_coco_bbox_mAP_epoch_40.pth`。
- 后续模型训练统一按 `40 epochs` 与该 baseline 做对比。

## 当前已保存产物清单

当前这轮 baseline 后续做对比实验时，优先使用以下已经保存到位的文件：

- 数据集目录：`datasets/visdrone/`
- COCO 标注：
  - `datasets/visdrone/annotations/instances_train.json`
  - `datasets/visdrone/annotations/instances_val.json`
  - `datasets/visdrone/annotations/instances_test-dev.json`
- 训练配置：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 训练日志：`work_dirs/rtmdet_tiny_visdrone_baseline/20260409_090350/20260409_090350.log`
- 标量记录：`work_dirs/rtmdet_tiny_visdrone_baseline/20260409_090350/vis_data/scalars.json`
- checkpoint：
  - `work_dirs/rtmdet_tiny_visdrone_baseline/epoch_20.pth`
  - `work_dirs/rtmdet_tiny_visdrone_baseline/epoch_30.pth`
  - `work_dirs/rtmdet_tiny_visdrone_baseline/epoch_40.pth`
- 最佳 baseline 权重：`work_dirs/rtmdet_tiny_visdrone_baseline/best_coco_bbox_mAP_epoch_40.pth`

说明：

- 后续若做改进模型，对比口径统一使用 `40 epochs`。
- baseline 侧优先对比 `best_coco_bbox_mAP_epoch_40.pth` 的结果。

## 误检与漏检整理结果

当前已经基于 `epoch 40` 的最佳 baseline 权重，对 `val` 集结果完成了误检与漏检整理。对应产物如下：

- 预测导出结果：`experiments/metrics/visdrone_baseline_epoch40/val_predictions.pkl`
- 误检漏检摘要：`experiments/metrics/visdrone_baseline_epoch40/error_summary.json`
- 分析说明：`experiments/notes/visdrone_baseline_epoch40_error_analysis.md`
- 混淆矩阵：`experiments/visualizations/visdrone_baseline_epoch40/confusion_matrix.png`
- 误检样例图：`experiments/visualizations/visdrone_baseline_epoch40/false_positives/`
- 漏检样例图：`experiments/visualizations/visdrone_baseline_epoch40/false_negatives/`

当前值得优先关注的现象包括：

- 类别混淆较明显的几组为：
  - `van -> car`
  - `car -> van`
  - `people -> pedestrian`
  - `truck -> car`
  - `motor -> pedestrian`
- 漏检压力最大的类别仍然集中在：
  - `pedestrian`
  - `people`
  - `motor`
  - `bicycle`
- 误检和漏检都较严重的图片主要集中在目标特别密集的验证样本上，说明当前 baseline 在密集小目标场景中的召回和分类稳定性都还有提升空间。
