# Baseline 阶段记录

## 1. 这部分记录什么

这份文档主要记录我在毕设第二阶段已经完成的 baseline 工作，方便后面写论文和答辩时证明我已经实际把模型跑起来了。

当前 baseline 路线：

- 环境：`mmyolo_env`
- 框架：`MMYOLO`
- 模型：`RTMDet-tiny`

## 2. 使用的配置和权重

- 配置文件：`config_records/rtmdet_tiny_syncbn_fast_8xb32-300e_coco.py`
- 权重文件：`checkpoints/rtmdet_tiny_syncbn_fast_8xb32-300e_coco.pth`

## 3. 已经完成的测试

### 3.1 官方 demo 图片

我先用 MMYOLO 自带的 `demo.jpg` 跑了一次，主要是确认：

- 环境没问题
- 配置能读
- 权重能加载
- 推理流程能正常走通

结果文件：

- 原结果图：`demo_results/demo.jpg`
- 整理后的截图：`inference_screenshots/rtmdet_tiny_demo.jpg`

结果预览：

![RTMDet-tiny demo result](./inference_screenshots/rtmdet_tiny_demo.jpg)

### 3.2 自己拍摄的图片

在官方 demo 跑通之后，我又拿自己拍的一张图 `test_img.jpg` 做了测试。

相关文件：

- 输入图片：`test_inputs/test_img.jpg`
- 推理结果图：`demo_results/test_img.jpg`
- 整理后的截图：`inference_screenshots/rtmdet_tiny_test_img.jpg`

原图：

![Input test image](./test_inputs/test_img.jpg)

推理结果：

![RTMDet-tiny test image result](./inference_screenshots/rtmdet_tiny_test_img.jpg)

## 4. 实际跑过的命令

官方 demo：

```powershell
conda run -n mmyolo_env python demo\image_demo.py demo\demo.jpg configs\rtmdet\rtmdet_tiny_syncbn_fast_8xb32-300e_coco.py ..\baseline\checkpoints\rtmdet_tiny_syncbn_fast_8xb32-300e_coco.pth --device cuda:0 --out-dir ..\baseline\demo_results
```

自己图片测试：

```powershell
conda run -n mmyolo_env python demo\image_demo.py ..\baseline\test_inputs\test_img.jpg configs\rtmdet\rtmdet_tiny_syncbn_fast_8xb32-300e_coco.py ..\baseline\checkpoints\rtmdet_tiny_syncbn_fast_8xb32-300e_coco.pth --device cuda:0 --out-dir ..\baseline\demo_results
```

## 5. 当前结论

到目前为止，我已经把 `RTMDet-tiny` 的基础 baseline 跑通了，可以确认：

- 当前环境可以正常完成 GPU 推理
- 官方配置和权重可以正常运行
- 自己的图片也已经能跑出检测结果

这部分内容后面可以直接作为我第二阶段已经完成工作的记录。

## 6. VisDrone baseline 训练进展补记

在完成推理验证之后，当前工作已经进一步推进到 `VisDrone2019` 数据集上的正式 baseline 训练阶段。

当前训练配置与输出情况：

- 训练配置：`experiments/configs/rtmdet_tiny_visdrone_baseline.py`
- 训练输出目录：`work_dirs/rtmdet_tiny_visdrone_baseline/`
- 当前目标总 epoch：`40`
- 当前已生成 checkpoint：`epoch_20.pth`、`epoch_30.pth`、`epoch_40.pth`
- 当前最佳验证权重：`best_coco_bbox_mAP_epoch_40.pth`

这说明当前 baseline 已经不再只是“能做 demo 推理”，而是已经进入了正式训练、验证和结果积累阶段。

## 7. 本轮训练中的耗时问题记录

这次 VisDrone baseline 训练过程中，日志中的单轮耗时 `time` 在不同阶段出现了明显波动。训练前期一度较快，后面又逐步抬升，并在中后段持续高于启动初期。

目前对这一现象的记录与判断如下：

- `data_time` 整体较低，因此暂时不把问题优先归因于数据读取。
- 更可能的原因是 GPU 调度干扰、桌面图形程序抢占，或者不同 batch 本身计算复杂度差异较大。
- 当前日志中的 `time` 采用窗口平均方式统计，因此恢复后数值也会滞后一段时间，不会立刻掉回最初水平。

因此，当前更适合把它记录为“训练速度异常波动现象”，后续再结合续训前后的表现继续判断。

## 8. 训练轮次取舍调整

结合当前训练速度波动情况和毕设推进节奏，当前不再继续以 `80 epochs` 作为 baseline 的目标，而是直接将 baseline 固定为 `40 epochs`。

这样处理的考虑主要有两点：

- 一是 `40 epochs` 已经形成了完整的 baseline 训练、验证和权重保存结果。
- 二是继续向后训练虽然可能还能进一步提升指标，但在当前机器环境下训练耗时波动较明显，继续拉长轮次的性价比不高。

因此，当前记录口径调整为：

- 本轮 baseline 统一以 `epoch 40` 的完整结果为准。
- 后续模型实验统一按 `40 epochs` 与该 baseline 对比。
- 若后面继续训练或重新训练，视为新的实验，不再并入当前 baseline 记录。

## 9. 当前结果整理

当前已经拿到的完整验证结果如下：

| Epoch | bbox mAP | mAP@50 | mAP@75 | mAP(s) | mAP(m) | mAP(l) |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 0.139 | 0.241 | 0.139 | 0.063 | 0.225 | 0.358 |
| 20 | 0.164 | 0.280 | 0.165 | 0.073 | 0.265 | 0.430 |
| 30 | 0.168 | 0.288 | 0.169 | 0.078 | 0.272 | 0.437 |
| 40 | 0.172 | 0.294 | 0.173 | 0.081 | 0.279 | 0.428 |

当前可用于后续测试、可视化和论文引用的主要文件为：

- 最佳权重：`work_dirs/rtmdet_tiny_visdrone_baseline/best_coco_bbox_mAP_epoch_40.pth`
- 最近完整训练权重：`work_dirs/rtmdet_tiny_visdrone_baseline/epoch_40.pth`
- 训练日志：`work_dirs/rtmdet_tiny_visdrone_baseline/20260409_090350/20260409_090350.log`
