# System Build And Implementation

## 1. 文档定位

本文档作为 `system/` 目录下关于“系统搭建与实现”的主文档，集中记录：

- 系统搭建背景与目标
- 技术路线选择
- 当前目录结构
- 后端实现过程与接口设计
- 前端实现过程与交互设计
- 当前推荐启动方式
- 备选启动脚本说明
- 当前实现状态与后续扩展方向

`system/README.md` 后续仅保留为辅助导览页，不再承担完整实现记录的职责。

## 2. 系统搭建背景

本项目的实验主线已经完成了基于 `MMYOLO + RTMDet-tiny` 的 `VisDrone2019` 目标检测实验，并且已经得到可用于展示和论文撰写的增强版模型结果。系统层的目标不是重新训练模型，而是将当前增强版模型封装为一个可以实际演示的检测系统。

当前系统阶段属于“第一版演示系统”，重点是：

1. 能接入当前增强版检测模型完成图片推理。
2. 能在网页中完成单图、多图/文件夹和视频三种输入模式的推理展示。
3. 为后续继续扩展模型切换、历史记录和更完整的系统流程保留空间。

## 3. 技术路线选择

当前系统采用：

- 后端：`FastAPI`
- 前端：`Vue 3 + Vite`

选择理由如下：

- `FastAPI` 适合快速封装推理接口，接口定义清晰，便于后续继续扩成正式服务。
- 现有项目是 Python 生态，后端直接复用本地 `MMYOLO`、`mmdet`、`mmengine` 和现有权重更直接。
- `Vue 3 + Vite` 搭建速度快，开发反馈快，适合当前毕设阶段快速迭代界面和交互。
- 当前目标以“单图上传推理演示”为主，不需要一开始引入更重的前后端架构。

## 4. 当前目录结构

当前 `system/` 目录结构如下：

```text
system/
├── README.md
├── SYSTEM_BUILD_AND_IMPLEMENTATION.md
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   └── services/
│   ├── requirements.txt
│   ├── .env.example
│   └── runtime/
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   └── dist/
├── launcher_backup/
└── runtime/
```

说明：

- `backend/` 存放 FastAPI 后端代码与运行期上传/输出目录。
- `frontend/` 存放 Vue3 前端代码及前端构建产物。
- `launcher_backup/` 存放备选的一键启动/停止脚本。
- `runtime/` 用于保存备选启动脚本产生的日志等信息。

## 5. 后端搭建与实现过程

### 5.1 后端目标

后端的职责是：

- 加载当前增强版检测模型
- 提供基础健康检查接口
- 提供模型信息接口
- 提供单图、多图和视频推理接口
- 返回结构化检测结果和可视化图像/视频地址

### 5.2 后端依赖

后端额外补充了以下依赖：

- `fastapi`
- `uvicorn`
- `python-multipart`

依赖文件位置：

- `system/backend/requirements.txt`

环境安装方式：

```powershell
conda run -n mmyolo_env pip install -r system\backend\requirements.txt
```

说明：

- 这些包安装在 `mmyolo_env` 中。
- 这样做的目的是直接复用当前项目已经可用的 `MMYOLO` 推理环境，不再额外拆新的后端环境。

### 5.3 后端代码结构

后端入口与职责划分如下：

- `system/backend/app/main.py`
  - 创建 FastAPI 应用
  - 注册路由
  - 配置 CORS
  - 挂载静态文件目录

- `system/backend/app/core/config.py`
  - 统一管理系统配置
  - 解析仓库根目录
  - 指定模型配置、权重、默认阈值和运行目录

- `system/backend/app/api/routes.py`
  - 定义 API 路由
  - 当前包含健康检查、模型信息、图片预测接口

- `system/backend/app/schemas/detection.py`
  - 定义接口响应模型

- `system/backend/app/services/inference.py`
  - 负责模型加载
  - 负责执行 `init_detector` / `inference_detector`
  - 负责生成检测框可视化结果图

### 5.4 模型接入方式

后端默认接入当前增强版模型：

- 配置：`experiments/configs/rtmdet_tiny_visdrone_cbam_960.py`
- 权重：`work_dirs/rtmdet_tiny_visdrone_cbam_960/best_coco_bbox_mAP_epoch_39.pth`

模型信息可通过环境变量覆盖：

- `DRONEVISION_MODEL_NAME`
- `DRONEVISION_MODEL_CONFIG`
- `DRONEVISION_MODEL_CHECKPOINT`
- `DRONEVISION_DEVICE`
- `DRONEVISION_SCORE_THRESHOLD`

示例配置模板位于：

- `system/backend/.env.example`

### 5.5 当前后端接口

当前已经实现的接口如下：

#### `GET /api/health`

作用：

- 用于检查后端服务是否正常运行

返回示例：

```json
{
  "status": "ok"
}
```

#### `GET /api/model`

作用：

- 返回当前系统接入的模型信息

返回内容包括：

- 模型名
- 配置路径
- 权重路径
- 设备
- 类别列表
- 默认阈值

#### `POST /api/predict`

作用：

- 上传图片并执行检测推理

参数包括：

- `file`
- `score_thr`

返回内容包括：

- 原始文件名
- 检测结果列表
- 当前阈值
- 原图静态地址
- 检测结果图静态地址

#### `POST /api/predict/batch`

作用：

- 上传多张图片，或通过浏览器文件夹上传多个图片文件后执行批量推理

返回内容包括：

- 批量结果列表
- 当前阈值
- 总文件数

每个结果项包含：

- 文件名
- 检测结果列表
- 原图地址
- 检测结果图地址

#### `POST /api/predict/video`

作用：

- 上传视频并执行逐帧推理，输出带检测框的视频文件

返回内容包括：

- 文件名
- 当前阈值
- 输入视频地址
- 输出视频地址
- 帧数
- FPS
- 分辨率

### 5.6 后端运行时目录

后端运行时会将文件保存到：

- `system/backend/runtime/uploads/`
- `system/backend/runtime/outputs/`

说明：

- `uploads/` 保存上传原图
- `outputs/` 保存带检测框的结果图

## 6. 前端搭建与实现过程

### 6.1 前端目标

前端第一版目标是提供一个清晰、可演示的检测界面，完成：

- 查看当前接入模型信息
- 上传单张图片
- 上传多张图片
- 上传图片文件夹
- 上传视频
- 调整检测阈值
- 展示检测结果图或结果视频
- 展示检测摘要和目标列表
- 支持结果图下载
- 支持结果视频下载
- 支持原图/结果图放大联动查看

### 6.2 前端依赖与构建方式

前端基于：

- `Vue 3`
- `Vite`
- `TypeScript`

主要文件：

- `system/frontend/package.json`
- `system/frontend/vite.config.ts`
- `system/frontend/tsconfig.json`

安装方式：

```powershell
cd system\frontend
npm install
```

### 6.3 前端代码结构

前端当前核心文件如下：

- `system/frontend/src/main.ts`
  - 应用入口

- `system/frontend/src/App.vue`
  - 页面主结构
  - 上传、请求、展示、查看器交互

- `system/frontend/src/api.ts`
  - 封装前端对后端接口的请求

- `system/frontend/src/types.ts`
  - 定义模型信息与检测结果类型

- `system/frontend/src/styles.css`
  - 页面整体样式
  - 图片查看器样式

### 6.4 当前页面实现内容

当前页面主要分为以下区域：

#### 1. 顶部导航与概览区

页面顶部补充了更完整的系统结构，包括：

- 页面标题
- 页面导航锚点
- 系统概览卡片

概览卡片当前展示：

- 输入模式数量
- 检测类别数量
- 默认阈值
- 当前设备

#### 2. 模型信息区

展示内容包括：

- 当前模型名称
- 当前设备
- 配置文件路径
- 权重文件路径
- 类别列表

#### 3. 模式切换区

提供三种输入模式切换：

- 单图推理
- 多图 / 文件夹
- 视频推理

#### 4. 上传与参数区

提供：

- 单图上传
- 多图上传
- 图片文件夹上传
- 视频上传
- 阈值滑块调整
- 对应模式的检测触发按钮

#### 5. 原图预览区

在单图模式下展示用户上传的图片，并支持点击进入大图查看。

#### 6. 检测结果区

在单图模式下展示带检测框的结果图，并支持：

- 放大查看
- 下载结果图

#### 7. 批量结果区

在多图/文件夹模式下展示批量检测结果卡片，每张结果卡包含：

- 结果缩略图
- 文件名
- 检测目标数
- 联动查看按钮
- 结果下载按钮

#### 8. 视频结果区

在视频模式下展示：

- 原视频预览
- 检测后视频
- 结果视频下载按钮
- 视频摘要信息

#### 9. 检测摘要区

在单图模式下展示：

- 文件名
- 检测目标数
- 当前阈值

#### 10. 检测明细区

在单图模式下展示 `Top Detections` 表格，包括：

- 类别
- 置信度
- 边界框坐标

当前在批量模式下，也会展示“当前选中结果”的明细表。

#### 11. 系统能力区

页面底部增加了更完整的系统能力说明区，用于展示：

- 多输入模式
- 联动查看器
- 结果导出
- 高亮分析

### 6.5 已完成的交互增强

当前已经完成以下交互增强：

#### 1. 结果图下载

下载文件名规则调整为：

- `上传文件名_result.jpg`

这样更符合使用习惯，也方便后续归档。

#### 2. 检测结果明细导出

当前前端已支持直接导出检测结果明细，不需要额外后端生成导出文件。

当前支持：

- 单图结果导出 `JSON`
- 单图结果导出 `CSV`
- 批量模式当前选中结果导出 `JSON`
- 批量模式当前选中结果导出 `CSV`
- 批量模式全部结果导出 `JSON`
- 批量模式全部结果导出 `CSV`

导出内容主要包含：

- 源文件名
- 类别名
- 置信度
- 边界框坐标

#### 3. 大图查看器

原图和检测结果图都支持进入网页内查看器。

查看器支持：

- 鼠标滚轮缩放
- 按钮缩放
- 重置缩放
- 关闭查看器

#### 4. 拖拽平移

查看器支持通过鼠标拖拽平移图像，方便查看局部区域。

#### 5. 原图与结果图联动查看

当原图和结果图都存在时，查看器会以双窗方式展示：

- 左侧原图
- 右侧结果图

两边共享同一套：

- 缩放倍率
- 平移偏移

这样可以直接对比原图与检测结果对应关系，适合观察小目标框位置、漏检和误检情况。

#### 6. 多图 / 文件夹批量推理

当前前端支持两种批量输入方式：

- 选择多张图片
- 选择一个图片文件夹

它们最终都会统一调用批量推理接口，并以结果卡片形式返回。

#### 7. 视频推理

当前前端支持视频上传与检测结果视频展示。后端会逐帧执行检测，并输出带检测框的视频文件供页面播放与下载。

#### 8. 检测明细高亮联动

当前已经实现检测明细表与联动查看器之间的高亮联动：

- 点击单图明细表中的某一行，会打开查看器并高亮对应检测框
- 点击批量模式中当前选中结果的某一行，也会打开查看器并高亮对应检测框
- 查看器中原图与结果图会同步显示同一个高亮框

这样可以把“表格中的一条检测记录”直接映射到图像中的目标位置。

#### 9. 完整页面结构整理

相较于最初的单页工具式布局，当前页面已经整理为更完整的系统页面结构，包括：

- 顶部导航
- 概览区
- 工作区
- 能力说明区

这样更适合答辩展示，也更接近正式系统页面而不是单一实验工具页。

## 7. 当前推荐启动方式

当前开发阶段推荐继续使用手动启动方式，而不是一键启动脚本。

原因是：

- 日志直接显示在终端，调试更方便
- 端口和报错更容易排查
- 当前仍处于快速迭代阶段，手动启动更稳

推荐方式如下。

### 7.1 启动后端

```powershell
conda run -n mmyolo_env uvicorn app.main:app --app-dir system\backend --reload
```

### 7.2 启动前端

```powershell
cd system\frontend
npm run dev
```

补充说明：

- 如果关闭前端终端，前端开发服务会停止。
- 如果关闭后端终端，后端服务会停止。
- 如果 `8000` 端口被占用，需要先结束已有进程或换端口启动。

## 8. 备选一键启动脚本

虽然当前开发阶段不推荐作为主流程，但为了后续答辩演示或快速展示，仍保留了一套一键启动/停止脚本。

位置：

- `system/launcher_backup/start_system.bat`
- `system/launcher_backup/stop_system.bat`
- `system/launcher_backup/start_system.ps1`
- `system/launcher_backup/stop_system.ps1`

作用：

- 同时启动前端与后端
- 记录运行 PID
- 将日志写入 `system/runtime/logs/`

当前策略是：

- 开发阶段：优先手动启动
- 演示阶段：必要时再使用备选脚本

## 9. 当前实现状态总结

截至目前，系统第一版已经完成以下内容：

- 已确定系统技术路线：`FastAPI + Vue 3`
- 已完成后端基础骨架搭建
- 已完成增强版模型接入
- 已实现健康检查、模型信息、单图/多图/视频推理接口
- 已完成单图、多图/文件夹、视频三种前端输入模式
- 已实现单图结果展示与 Top Detections 列表
- 已实现批量结果卡片展示
- 已实现视频结果预览与下载
- 已实现结果图下载
- 已实现检测结果明细 `JSON / CSV` 导出
- 已实现检测明细与图像查看器的高亮联动
- 已完成更完整的系统页面结构整理
- 已实现原图/结果图联动查看器
- 已保留备选一键启动脚本

换句话说，系统已经从“空目录”推进到“可演示的多输入模式检测系统”。

## 10. 后续可继续推进的方向

后续系统部分可以继续沿以下方向推进：

1. 增加 `baseline / enhanced` 模型切换能力
2. 增加点击表格行后在结果图主视图中直接高亮，而不只是在查看器中高亮
4. 增加视频结果时间轴定位或逐帧截图能力
5. 增加历史记录和结果管理
6. 增加更完整的系统页面结构，而不仅是单页演示

## 11. 相关文件索引

系统搭建与实现相关的关键文件如下：

- `system/backend/app/main.py`
- `system/backend/app/api/routes.py`
- `system/backend/app/core/config.py`
- `system/backend/app/services/inference.py`
- `system/backend/requirements.txt`
- `system/backend/.env.example`
- `system/frontend/src/App.vue`
- `system/frontend/src/api.ts`
- `system/frontend/src/styles.css`
- `system/frontend/package.json`
- `system/launcher_backup/start_system.ps1`
- `system/launcher_backup/stop_system.ps1`
