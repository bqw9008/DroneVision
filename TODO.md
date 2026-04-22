# TODO

## 当前主题框架

- 项目主题：低空遥感图像目标检测系统设计与实现
- 当前模型路线：`MMYOLO + RTMDet-tiny`
- 当前统一环境：`mmyolo_env`
- 当前 baseline 状态：已经跑通官方 demo，也已经跑通自己拍摄图片的推理
- 当前实验数据集：`VisDrone2019`
- 当前数据集状态：已整理到 `datasets/visdrone/`，包含 `train / val / test-dev` 官方目录
- 当前改进主方向：采用整合增强方案，即 `960 输入 + Neck-CBAM`
- 当前不优先做的内容：暂时不先大改 Backbone，也不先做论文正式排版
- 当前文档用途：以 `.md` 记录环境、baseline、模型理解和实验思路，后面作为论文参考材料
- 新对话继续时的重点：优先继续细化系统功能、整理系统说明文档，并推进论文结果与系统实现部分

## 当前优先级

- [x] 生成 `VisDrone2019` 的 COCO 格式标注并完成校验
- [x] 基于 `VisDrone2019` 补齐 MMYOLO 数据集配置
- [x] 跑通 `RTMDet-tiny` 在 `VisDrone2019` 上的 baseline 训练/验证
- [x] 整理 baseline 的指标、误检和漏检样例
- [x] 在 baseline 稳定后确定增强版实验方案：`960 输入 + Neck-CBAM`
- [x] 跑通增强版模型训练并整理结果
- [x] 保存增强版验证集预测、误检漏检摘要和可视化样例
- [x] 整理论文可直接引用的对比表和结果分析草稿
- [ ] 补充图注与正式论文排版内容

## 模型部分

- [x] 搭建 `mmyolo_env`
- [x] 安装并验证 `MMYOLO`
- [x] 跑通 `RTMDet-tiny` baseline
- [x] 用官方 demo 图片完成推理
- [x] 用自己拍摄图片完成推理
- [x] 完成 `VisDrone2019` 数据配置与类别映射
- [x] 跑通 `VisDrone2019` baseline 训练与评估
- [x] 选择轻量注意力模块：`CBAM`
- [x] 在 Neck 融合处加入注意力模块
- [x] 评估是否需要进一步尝试更高分辨率检测层：当前阶段先不继续追加
- [x] 记录误检和漏检样例

## 实验部分

- [x] 整理 `VisDrone2019` 原始数据目录
- [x] 固定训练集 / 验证集 / 测试集的实验入口
- [x] 完成整合增强版实验：`960 输入 + Neck-CBAM`
- [ ] 视答辩或老师要求决定是否补单因素对比实验
- [x] 完成增强版模型 `960 输入 + Neck-CBAM` 正式训练
- [ ] 做 Neck 改进前后的消融实验
- [ ] 对比 `RTMDet-tiny` 与 `RTMDet-s`
- [x] 整理 baseline 实验结果图和表格
- [x] 保存增强版实验核心产物
- [ ] 整理增强版实验结果图和表格
- [x] 整理 baseline 与增强版的最终对比表

## 系统部分

- [x] 明确前后端系统的整体结构
- [x] 确定模型推理接口形式
- [x] 开始实现图像上传与结果展示流程
- [x] 搭建 `FastAPI + Vue3` 第一版系统骨架
- [x] 接入增强版模型并完成单图推理
- [x] 支持多图 / 图片文件夹批量推理
- [x] 支持视频推理
- [x] 支持结果图、结果视频与检测明细导出
- [x] 支持原图 / 结果图联动查看与检测明细高亮
- [x] 整理系统搭建主文档
- [ ] 视需要继续补充主页面直接高亮、模型切换、历史记录等功能

## 参考文档

- [x] 整理环境配置记录
- [x] 整理 baseline 阶段记录
- [x] 整理 RTMDet-tiny 学习笔记
- [x] 建立可供后续参考的草稿文档
- [ ] 继续补充模型分析笔记
- [x] 继续整理实验记录文档
- [ ] 继续整理可直接引用的图片说明和图注
- [x] 补一版论文结果章节可直接复用的文字草稿

## 备注

- 当前数据集统一放在 `datasets/visdrone/`
- 当前 baseline 结果口径统一按 `40 epochs`
- 当前 baseline 最佳权重为 `work_dirs/rtmdet_tiny_visdrone_baseline/best_coco_bbox_mAP_epoch_40.pth`
- 当前 baseline 误检漏检整理结果见 `experiments/notes/visdrone_baseline_epoch40_error_analysis.md`
- 当前增强版配置为 `experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 当前增强版实验说明见 `experiments/VISDRONE_ENHANCED_MODEL.md`
- 当前模型主线已切换为 `960 输入 + Neck-CBAM`
- 当前增强版训练已完成，最佳权重为 `work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth`
- 当前增强版最终结果约为：`bbox mAP 0.257`，`mAP(s) 0.155`
- 当前增强版结果产物已归档到：
- `experiments/metrics/visdrone_cbam_960_epoch39/`
- `experiments/notes/visdrone_cbam_960_epoch39_error_analysis.md`
- `experiments/visualizations/visdrone_cbam_960_epoch39_curated/`
- 当前论文结果对比稿见 `paper_materials/drafts/VISDRONE_RESULT_COMPARISON_DRAFT.md`
- 当前系统主文档见 `system/SYSTEM_BUILD_AND_IMPLEMENTATION.md`
- 当前系统已支持：单图、多图 / 文件夹、视频推理，以及检测结果导出和高亮联动查看
- 从当前结果看，增强版已经足够作为毕设“改进模型”使用，后续以结果整理和论文落稿为先
