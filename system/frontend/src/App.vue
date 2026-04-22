<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { fetchModelInfo, predictImage, predictImages, predictVideo } from "./api";
import type {
  BatchPredictResult,
  Detection,
  ModelInfo,
  PredictResult,
  VideoPredictResult
} from "./types";

type InputMode = "single" | "batch" | "video";

interface ViewerItem {
  key: string;
  title: string;
  url: string;
}

interface DetectionRow extends Detection {
  originalIndex: number;
}

const modelInfo = ref<ModelInfo | null>(null);
const activeMode = ref<InputMode>("single");
const scoreThreshold = ref(0.3);
const loading = ref(false);
const errorMessage = ref("");

const singleSelectedFile = ref<File | null>(null);
const singlePreviewUrl = ref("");
const singleResult = ref<PredictResult | null>(null);

const batchSelectedFiles = ref<File[]>([]);
const batchResult = ref<BatchPredictResult | null>(null);
const batchSourceLabel = ref("");
const selectedBatchIndex = ref(0);

const videoSelectedFile = ref<File | null>(null);
const videoPreviewUrl = ref("");
const videoResult = ref<VideoPredictResult | null>(null);

const viewerOpen = ref(false);
const viewerTitle = ref("");
const viewerItems = ref<ViewerItem[]>([]);
const currentViewerDetections = ref<Detection[]>([]);
const highlightedDetectionIndex = ref<number | null>(null);
const viewerScale = ref(1);
const viewerOffsetX = ref(0);
const viewerOffsetY = ref(0);
const viewerDragging = ref(false);
const imageDimensions = ref<Record<string, { width: number; height: number }>>({});

let dragStartX = 0;
let dragStartY = 0;
let dragOriginX = 0;
let dragOriginY = 0;

const overviewCards = computed(() => [
  {
    title: "输入模式",
    value: "3",
    description: "单图、多图/文件夹、视频"
  },
  {
    title: "检测类别",
    value: String(modelInfo.value?.classes.length ?? 0),
    description: "当前接入 VisDrone 类别数"
  },
  {
    title: "默认阈值",
    value: scoreThreshold.value.toFixed(2),
    description: "当前统一推理口径"
  },
  {
    title: "当前设备",
    value: modelInfo.value?.device ?? "-",
    description: "后端推理运行环境"
  }
]);

const singleDetectionRows = computed<DetectionRow[]>(() =>
  (singleResult.value?.detections ?? [])
    .map((detection, index) => ({ ...detection, originalIndex: index }))
    .sort((left, right) => right.score - left.score)
    .slice(0, 12)
);

const viewerTransform = computed(
  () =>
    `translate(${viewerOffsetX.value}px, ${viewerOffsetY.value}px) scale(${viewerScale.value})`
);

const singleDownloadFilename = computed(() =>
  buildResultFilename(singleSelectedFile.value?.name ?? singleResult.value?.filename ?? "result.jpg")
);

const videoDownloadFilename = computed(() =>
  buildResultFilename(
    videoSelectedFile.value?.name ?? videoResult.value?.filename ?? "result.mp4",
    "mp4"
  )
);

const selectedBatchItem = computed(() => {
  if (!batchResult.value?.items.length) {
    return null;
  }
  return batchResult.value.items[selectedBatchIndex.value] ?? batchResult.value.items[0];
});

const selectedBatchDetectionRows = computed<DetectionRow[]>(() =>
  (selectedBatchItem.value?.detections ?? [])
    .map((detection, index) => ({ ...detection, originalIndex: index }))
    .sort((left, right) => right.score - left.score)
    .slice(0, 16)
);

const highlightedDetection = computed(() => {
  if (highlightedDetectionIndex.value === null) {
    return null;
  }
  return currentViewerDetections.value[highlightedDetectionIndex.value] ?? null;
});

onMounted(async () => {
  try {
    const info = await fetchModelInfo();
    modelInfo.value = info;
    scoreThreshold.value = info.default_score_threshold;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "模型信息加载失败。";
  }
});

onBeforeUnmount(() => {
  revokeObjectUrl(singlePreviewUrl.value);
  revokeObjectUrl(videoPreviewUrl.value);
});

function revokeObjectUrl(url: string) {
  if (url) {
    URL.revokeObjectURL(url);
  }
}

function buildResultFilename(sourceName: string, preferredExt?: string): string {
  const dotIndex = sourceName.lastIndexOf(".");
  const stem = dotIndex > 0 ? sourceName.slice(0, dotIndex) : sourceName;
  const extFromSource = dotIndex > 0 ? sourceName.slice(dotIndex + 1) : "jpg";
  const ext = preferredExt ?? extFromSource;
  return `${stem}_result.${ext}`;
}

function buildDetailFilename(sourceName: string, suffix: string, ext: "json" | "csv"): string {
  const dotIndex = sourceName.lastIndexOf(".");
  const stem = dotIndex > 0 ? sourceName.slice(0, dotIndex) : sourceName;
  return `${stem}_${suffix}.${ext}`;
}

function setMode(mode: InputMode) {
  activeMode.value = mode;
  errorMessage.value = "";
}

function handleSingleFileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) {
    return;
  }

  revokeObjectUrl(singlePreviewUrl.value);
  singleSelectedFile.value = file;
  singlePreviewUrl.value = URL.createObjectURL(file);
  singleResult.value = null;
  errorMessage.value = "";
}

function setBatchFiles(fileList: FileList | null, sourceLabel: string) {
  if (!fileList || fileList.length === 0) {
    return;
  }

  batchSelectedFiles.value = Array.from(fileList);
  batchResult.value = null;
  batchSourceLabel.value = sourceLabel;
  selectedBatchIndex.value = 0;
  errorMessage.value = "";
}

function handleBatchImagesChange(event: Event) {
  const input = event.target as HTMLInputElement;
  setBatchFiles(input.files, "多图上传");
}

function handleBatchFolderChange(event: Event) {
  const input = event.target as HTMLInputElement;
  setBatchFiles(input.files, "文件夹上传");
}

function handleVideoFileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) {
    return;
  }

  revokeObjectUrl(videoPreviewUrl.value);
  videoSelectedFile.value = file;
  videoPreviewUrl.value = URL.createObjectURL(file);
  videoResult.value = null;
  errorMessage.value = "";
}

async function submitSingle() {
  if (!singleSelectedFile.value) {
    errorMessage.value = "请先选择一张图片。";
    return;
  }

  loading.value = true;
  errorMessage.value = "";
  try {
    singleResult.value = await predictImage(singleSelectedFile.value, scoreThreshold.value);
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "单图推理失败。";
  } finally {
    loading.value = false;
  }
}

async function submitBatch() {
  if (batchSelectedFiles.value.length === 0) {
    errorMessage.value = "请先选择多张图片或一个图片文件夹。";
    return;
  }

  loading.value = true;
  errorMessage.value = "";
  try {
    batchResult.value = await predictImages(batchSelectedFiles.value, scoreThreshold.value);
    selectedBatchIndex.value = 0;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "批量推理失败。";
  } finally {
    loading.value = false;
  }
}

async function submitVideo() {
  if (!videoSelectedFile.value) {
    errorMessage.value = "请先选择一个视频文件。";
    return;
  }

  loading.value = true;
  errorMessage.value = "";
  try {
    videoResult.value = await predictVideo(videoSelectedFile.value, scoreThreshold.value);
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "视频推理失败。";
  } finally {
    loading.value = false;
  }
}

function openViewer(
  items: ViewerItem[],
  title: string,
  detections: Detection[] = [],
  highlightIndex: number | null = null
) {
  viewerItems.value = items;
  viewerTitle.value = title;
  currentViewerDetections.value = detections;
  highlightedDetectionIndex.value = highlightIndex;
  resetViewer();
  viewerOpen.value = true;
}

function openSingleViewer(highlightIndex: number | null = null) {
  if (!singlePreviewUrl.value) {
    return;
  }

  const items: ViewerItem[] = [{ key: "single-input", title: "原图", url: singlePreviewUrl.value }];
  if (singleResult.value) {
    items.push({
      key: "single-output",
      title: "检测结果",
      url: singleResult.value.outputImageUrl
    });
  }

  openViewer(
    items,
    items.length > 1 ? "原图与结果联动查看" : "原图查看",
    singleResult.value?.detections ?? [],
    highlightIndex
  );
}

function openBatchViewer(item: PredictResult, highlightIndex: number | null = null) {
  const items: ViewerItem[] = [
    { key: `batch-input-${item.filename}`, title: "原图", url: item.inputImageUrl },
    { key: `batch-output-${item.filename}`, title: "检测结果", url: item.outputImageUrl }
  ];
  openViewer(items, "批量结果联动查看", item.detections, highlightIndex);
}

function focusSingleDetection(row: DetectionRow) {
  openSingleViewer(row.originalIndex);
}

function focusBatchDetection(row: DetectionRow) {
  if (!selectedBatchItem.value) {
    return;
  }
  openBatchViewer(selectedBatchItem.value, row.originalIndex);
}

function setHighlightedDetection(index: number | null) {
  highlightedDetectionIndex.value = index;
}

function closeViewer() {
  viewerOpen.value = false;
  viewerDragging.value = false;
}

function zoomIn() {
  viewerScale.value = Math.min(4, Number((viewerScale.value + 0.25).toFixed(2)));
}

function zoomOut() {
  viewerScale.value = Math.max(0.5, Number((viewerScale.value - 0.25).toFixed(2)));
}

function resetViewer() {
  viewerScale.value = 1;
  viewerOffsetX.value = 0;
  viewerOffsetY.value = 0;
}

function handleViewerWheel(event: WheelEvent) {
  event.preventDefault();
  if (event.deltaY < 0) {
    zoomIn();
    return;
  }
  zoomOut();
}

function startDrag(event: PointerEvent) {
  viewerDragging.value = true;
  dragStartX = event.clientX;
  dragStartY = event.clientY;
  dragOriginX = viewerOffsetX.value;
  dragOriginY = viewerOffsetY.value;
  (event.currentTarget as HTMLElement | null)?.setPointerCapture?.(event.pointerId);
}

function updateDrag(event: PointerEvent) {
  if (!viewerDragging.value) {
    return;
  }

  viewerOffsetX.value = dragOriginX + (event.clientX - dragStartX);
  viewerOffsetY.value = dragOriginY + (event.clientY - dragStartY);
}

function stopDrag(event?: PointerEvent) {
  viewerDragging.value = false;
  if (event) {
    (event.currentTarget as HTMLElement | null)?.releasePointerCapture?.(event.pointerId);
  }
}

function rememberImageDimensions(url: string, event: Event) {
  const target = event.target as HTMLImageElement;
  imageDimensions.value = {
    ...imageDimensions.value,
    [url]: {
      width: target.naturalWidth || target.width || 1,
      height: target.naturalHeight || target.height || 1
    }
  };
}

function getViewerStageStyle(url: string) {
  const dimensions = imageDimensions.value[url];
  return {
    width: `${dimensions?.width ?? 1280}px`,
    height: `${dimensions?.height ?? 720}px`,
    transform: viewerTransform.value
  };
}

function getViewerBoxStyle(detection: Detection) {
  const [x1, y1, x2, y2] = detection.bbox;
  return {
    left: `${x1}px`,
    top: `${y1}px`,
    width: `${Math.max(0, x2 - x1)}px`,
    height: `${Math.max(0, y2 - y1)}px`
  };
}

function getBatchSourceFilename(index: number, fallback: string): string {
  return batchSelectedFiles.value[index]?.name ?? fallback;
}

function getBatchDownloadFilename(index: number, fallback: string): string {
  return buildResultFilename(getBatchSourceFilename(index, fallback));
}

function selectBatchItem(index: number) {
  selectedBatchIndex.value = index;
}

function triggerTextDownload(filename: string, content: string, mimeType: string) {
  const blob = new Blob([content], { type: mimeType });
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(objectUrl);
}

function detectionsToCsvRows(
  items: Array<{ source: string; detections: PredictResult["detections"] }>
): string {
  const header = [
    "source_filename",
    "label",
    "score",
    "bbox_x1",
    "bbox_y1",
    "bbox_x2",
    "bbox_y2"
  ];
  const rows = items.flatMap((item) => {
    if (!item.detections.length) {
      return [[item.source, "", "", "", "", "", ""]];
    }
    return item.detections.map((detection) => [
      item.source,
      detection.label,
      detection.score.toFixed(4),
      detection.bbox[0]?.toFixed(2) ?? "",
      detection.bbox[1]?.toFixed(2) ?? "",
      detection.bbox[2]?.toFixed(2) ?? "",
      detection.bbox[3]?.toFixed(2) ?? ""
    ]);
  });

  return [header, ...rows]
    .map((columns) =>
      columns
        .map((column) => `"${String(column).replace(/"/g, '""')}"`)
        .join(",")
    )
    .join("\n");
}

function exportSingleDetailsJson() {
  if (!singleResult.value) {
    return;
  }

  const sourceName = singleSelectedFile.value?.name ?? singleResult.value.filename;
  const payload = {
    source_filename: sourceName,
    score_threshold: singleResult.value.score_threshold,
    detection_count: singleResult.value.detections.length,
    detections: singleResult.value.detections
  };
  triggerTextDownload(
    buildDetailFilename(sourceName, "result_details", "json"),
    JSON.stringify(payload, null, 2),
    "application/json;charset=utf-8"
  );
}

function exportSingleDetailsCsv() {
  if (!singleResult.value) {
    return;
  }

  const sourceName = singleSelectedFile.value?.name ?? singleResult.value.filename;
  const csv = detectionsToCsvRows([
    { source: sourceName, detections: singleResult.value.detections }
  ]);
  triggerTextDownload(
    buildDetailFilename(sourceName, "result_details", "csv"),
    csv,
    "text/csv;charset=utf-8"
  );
}

function exportSelectedBatchDetailsJson() {
  if (!selectedBatchItem.value) {
    return;
  }

  const sourceName = getBatchSourceFilename(selectedBatchIndex.value, selectedBatchItem.value.filename);
  const payload = {
    source_filename: sourceName,
    score_threshold: batchResult.value?.score_threshold ?? scoreThreshold.value,
    detection_count: selectedBatchItem.value.detections.length,
    detections: selectedBatchItem.value.detections
  };
  triggerTextDownload(
    buildDetailFilename(sourceName, "result_details", "json"),
    JSON.stringify(payload, null, 2),
    "application/json;charset=utf-8"
  );
}

function exportSelectedBatchDetailsCsv() {
  if (!selectedBatchItem.value) {
    return;
  }

  const sourceName = getBatchSourceFilename(selectedBatchIndex.value, selectedBatchItem.value.filename);
  const csv = detectionsToCsvRows([
    { source: sourceName, detections: selectedBatchItem.value.detections }
  ]);
  triggerTextDownload(
    buildDetailFilename(sourceName, "result_details", "csv"),
    csv,
    "text/csv;charset=utf-8"
  );
}

function exportBatchAllDetailsJson() {
  if (!batchResult.value) {
    return;
  }

  const payload = {
    score_threshold: batchResult.value.score_threshold,
    total_files: batchResult.value.total_files,
    items: batchResult.value.items.map((item, index) => ({
      source_filename: getBatchSourceFilename(index, item.filename),
      detection_count: item.detections.length,
      detections: item.detections
    }))
  };
  triggerTextDownload(
    "batch_result_details.json",
    JSON.stringify(payload, null, 2),
    "application/json;charset=utf-8"
  );
}

function exportBatchAllDetailsCsv() {
  if (!batchResult.value) {
    return;
  }

  const csv = detectionsToCsvRows(
    batchResult.value.items.map((item, index) => ({
      source: getBatchSourceFilename(index, item.filename),
      detections: item.detections
    }))
  );
  triggerTextDownload(
    "batch_result_details.csv",
    csv,
    "text/csv;charset=utf-8"
  );
}
</script>

<template>
  <main class="page-shell">
    <header class="site-header">
      <div class="brand-block">
        <p class="eyebrow">DroneVision System</p>
        <h1>低空遥感图像检测系统</h1>
      </div>
      <nav class="site-nav">
        <a href="#overview">概览</a>
        <a href="#workspace">工作区</a>
        <a href="#capabilities">能力</a>
      </nav>
    </header>

    <section class="hero" id="overview">
      <div class="hero-copy">
        <p class="eyebrow">Inference Workspace</p>
        <h2>从实验模型走向可演示系统</h2>
        <p class="hero-text">
          当前系统支持三种输入模式：单图、多图/图片文件夹、视频。后端默认接入增强版
          RTMDet-tiny VisDrone 模型。
        </p>
        <div class="hero-actions">
          <a class="secondary-btn" href="#workspace">进入工作区</a>
          <a class="secondary-btn" href="#capabilities">查看系统能力</a>
        </div>
      </div>

      <div class="model-card" v-if="modelInfo">
        <div class="card-title-row">
          <h3>{{ modelInfo.model_name }}</h3>
          <span class="device-pill">{{ modelInfo.device }}</span>
        </div>
        <p class="mono">{{ modelInfo.config_path }}</p>
        <p class="mono">{{ modelInfo.checkpoint_path }}</p>
        <div class="class-list">
          <span v-for="className in modelInfo.classes" :key="className">
            {{ className }}
          </span>
        </div>
      </div>
    </section>

    <section class="overview-grid">
      <article v-for="card in overviewCards" :key="card.title" class="overview-card">
        <p>{{ card.title }}</p>
        <strong>{{ card.value }}</strong>
        <span>{{ card.description }}</span>
      </article>
    </section>

    <section class="workspace-section" id="workspace">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Workspace</p>
          <h2>系统工作区</h2>
        </div>
        <p>在同一页面中完成输入选择、推理、结果查看、明细分析和导出。</p>
      </div>

    <section class="mode-tabs">
      <button
        class="mode-tab"
        :class="{ active: activeMode === 'single' }"
        @click="setMode('single')"
      >
        单图推理
      </button>
      <button
        class="mode-tab"
        :class="{ active: activeMode === 'batch' }"
        @click="setMode('batch')"
      >
        多图 / 文件夹
      </button>
      <button
        class="mode-tab"
        :class="{ active: activeMode === 'video' }"
        @click="setMode('video')"
      >
        视频推理
      </button>
    </section>

    <section class="workspace mode-shell">
      <div class="panel upload-panel">
        <h3>输入与参数</h3>

        <template v-if="activeMode === 'single'">
          <label class="upload-box">
            <input accept="image/*" type="file" @change="handleSingleFileChange" />
            <span>{{ singleSelectedFile ? singleSelectedFile.name : "选择一张待检测图片" }}</span>
          </label>
        </template>

        <template v-else-if="activeMode === 'batch'">
          <div class="stacked-actions">
            <label class="upload-box compact">
              <input accept="image/*" multiple type="file" @change="handleBatchImagesChange" />
              <span>选择多张图片</span>
            </label>
            <label class="upload-box compact">
              <input
                accept="image/*"
                multiple
                type="file"
                webkitdirectory
                directory
                @change="handleBatchFolderChange"
              />
              <span>选择图片文件夹</span>
            </label>
          </div>
          <p v-if="batchSelectedFiles.length" class="helper-text">
            已选 {{ batchSelectedFiles.length }} 个文件
            <span v-if="batchSourceLabel">· 来源 {{ batchSourceLabel }}</span>
          </p>
        </template>

        <template v-else>
          <label class="upload-box">
            <input
              accept="video/mp4,video/avi,video/quicktime,video/x-matroska,video/webm"
              type="file"
              @change="handleVideoFileChange"
            />
            <span>{{ videoSelectedFile ? videoSelectedFile.name : "选择一个待检测视频" }}</span>
          </label>
        </template>

        <label class="threshold-field">
          <span>Score Threshold</span>
          <input v-model.number="scoreThreshold" type="range" min="0.1" max="0.9" step="0.05" />
          <strong>{{ scoreThreshold.toFixed(2) }}</strong>
        </label>

        <button
          v-if="activeMode === 'single'"
          class="primary-btn"
          :disabled="loading"
          @click="submitSingle"
        >
          {{ loading ? "检测中..." : "开始单图检测" }}
        </button>

        <button
          v-else-if="activeMode === 'batch'"
          class="primary-btn"
          :disabled="loading"
          @click="submitBatch"
        >
          {{ loading ? "检测中..." : "开始批量检测" }}
        </button>

        <button
          v-else
          class="primary-btn"
          :disabled="loading"
          @click="submitVideo"
        >
          {{ loading ? "处理中..." : "开始视频检测" }}
        </button>

        <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
      </div>

      <template v-if="activeMode === 'single'">
        <div class="panel image-panel">
          <h3>原图预览</h3>
          <div class="image-frame">
            <img
              v-if="singlePreviewUrl"
              :src="singlePreviewUrl"
              alt="预览图片"
              class="clickable-image"
              @load="rememberImageDimensions(singlePreviewUrl, $event)"
              @click="openSingleViewer()"
            />
            <p v-else>选择图片后在这里预览。</p>
          </div>
          <div v-if="singlePreviewUrl" class="image-actions">
            <button class="secondary-btn" @click="openSingleViewer()">放大查看</button>
          </div>
        </div>

        <div class="panel image-panel">
          <h3>检测结果</h3>
          <div class="image-frame">
            <img
              v-if="singleResult"
              :src="singleResult.outputImageUrl"
              alt="检测结果图"
              class="clickable-image"
              @load="rememberImageDimensions(singleResult.outputImageUrl, $event)"
              @click="openSingleViewer()"
            />
            <p v-else>完成推理后在这里显示标注结果。</p>
          </div>
          <div v-if="singleResult" class="image-actions">
            <button class="secondary-btn" @click="openSingleViewer()">联动查看</button>
            <a
              class="secondary-btn download-btn"
              :href="singleResult.outputImageUrl"
              :download="singleDownloadFilename"
            >
              下载结果图
            </a>
            <button class="secondary-btn" @click="exportSingleDetailsJson">
              导出 JSON
            </button>
            <button class="secondary-btn" @click="exportSingleDetailsCsv">
              导出 CSV
            </button>
          </div>
        </div>
      </template>

      <template v-else-if="activeMode === 'batch'">
        <div class="panel batch-panel full-span">
          <h3>批量结果</h3>
          <div v-if="batchResult" class="batch-summary">
            <p class="summary-line">文件数：{{ batchResult.total_files }}</p>
            <p class="summary-line">阈值：{{ batchResult.score_threshold.toFixed(2) }}</p>
            <div class="image-actions">
              <button class="secondary-btn" @click="exportBatchAllDetailsJson">
                导出全部 JSON
              </button>
              <button class="secondary-btn" @click="exportBatchAllDetailsCsv">
                导出全部 CSV
              </button>
            </div>
          </div>
          <div v-if="batchResult?.items.length" class="batch-grid">
            <article
              v-for="(item, index) in batchResult.items"
              :key="item.outputImageUrl"
              class="batch-card"
              :class="{ active: index === selectedBatchIndex }"
              @click="selectBatchItem(index)"
            >
              <div class="batch-card-media">
                <img
                  :src="item.outputImageUrl"
                  :alt="getBatchSourceFilename(index, item.filename)"
                  class="clickable-image"
                  @load="rememberImageDimensions(item.outputImageUrl, $event)"
                  @click.stop="openBatchViewer(item)"
                />
              </div>
              <div class="batch-card-body">
                <h4>{{ getBatchSourceFilename(index, item.filename) }}</h4>
                <p>{{ item.detections.length }} 个目标</p>
                <div class="image-actions">
                  <button class="secondary-btn" @click.stop="openBatchViewer(item)">
                    联动查看
                  </button>
                  <a
                    class="secondary-btn download-btn"
                    :href="item.outputImageUrl"
                    :download="getBatchDownloadFilename(index, item.filename)"
                    @click.stop
                  >
                    下载结果
                  </a>
                </div>
              </div>
            </article>
          </div>
          <p v-else class="placeholder-text">完成批量推理后，结果会以卡片方式展示在这里。</p>
        </div>
      </template>

      <template v-else>
        <div class="panel video-panel">
          <h3>原视频预览</h3>
          <div class="video-frame">
            <video v-if="videoPreviewUrl" :src="videoPreviewUrl" controls />
            <p v-else>选择视频后在这里预览。</p>
          </div>
        </div>

        <div class="panel video-panel">
          <h3>检测结果视频</h3>
          <div class="video-frame">
            <video v-if="videoResult" :src="videoResult.outputVideoUrl" controls />
            <p v-else>完成视频推理后在这里显示结果视频。</p>
          </div>
          <div v-if="videoResult" class="image-actions">
            <a
              class="secondary-btn download-btn"
              :href="videoResult.outputVideoUrl"
              :download="videoDownloadFilename"
            >
              下载结果视频
            </a>
          </div>
        </div>
      </template>
    </section>

    <section v-if="activeMode === 'single' && singleResult" class="workspace result-grid">
      <div class="panel">
        <h3>检测摘要</h3>
        <p class="summary-line">文件：{{ singleSelectedFile?.name ?? singleResult.filename }}</p>
        <p class="summary-line">目标数：{{ singleResult.detections.length }}</p>
        <p class="summary-line">阈值：{{ singleResult.score_threshold.toFixed(2) }}</p>
        <p class="summary-line">
          高亮状态：
          {{
            highlightedDetection
              ? `${highlightedDetection.label} (${highlightedDetection.score.toFixed(3)})`
              : "未选中"
          }}
        </p>
      </div>

      <div class="panel">
        <h3>Detection Details</h3>
        <table class="result-table">
          <thead>
            <tr>
              <th>Class</th>
              <th>Score</th>
              <th>BBox</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="row in singleDetectionRows"
              :key="`${row.label}-${row.originalIndex}-${row.bbox.join('-')}`"
              class="interactive-row"
              :class="{ active: row.originalIndex === highlightedDetectionIndex }"
              @click="focusSingleDetection(row)"
            >
              <td>{{ row.label }}</td>
              <td>{{ row.score.toFixed(3) }}</td>
              <td>{{ row.bbox.map((value) => value.toFixed(1)).join(', ') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section v-if="activeMode === 'video' && videoResult" class="workspace result-grid">
      <div class="panel">
        <h3>视频摘要</h3>
        <p class="summary-line">文件：{{ videoSelectedFile?.name ?? videoResult.filename }}</p>
        <p class="summary-line">帧数：{{ videoResult.frame_count }}</p>
        <p class="summary-line">FPS：{{ videoResult.fps }}</p>
      </div>
      <div class="panel">
        <h3>视频信息</h3>
        <p class="summary-line">分辨率：{{ videoResult.width }} × {{ videoResult.height }}</p>
        <p class="summary-line">阈值：{{ videoResult.score_threshold.toFixed(2) }}</p>
        <p class="summary-line">输出：已生成带检测框的视频文件</p>
      </div>
    </section>

    <section v-if="activeMode === 'batch' && selectedBatchItem" class="workspace result-grid">
      <div class="panel">
        <h3>当前选中结果</h3>
        <p class="summary-line">
          文件：{{ getBatchSourceFilename(selectedBatchIndex, selectedBatchItem.filename) }}
        </p>
        <p class="summary-line">目标数：{{ selectedBatchItem.detections.length }}</p>
        <p class="summary-line">阈值：{{ batchResult?.score_threshold.toFixed(2) }}</p>
        <p class="summary-line">
          高亮状态：
          {{
            highlightedDetection
              ? `${highlightedDetection.label} (${highlightedDetection.score.toFixed(3)})`
              : "未选中"
          }}
        </p>
        <div class="image-actions">
          <button class="secondary-btn" @click="openBatchViewer(selectedBatchItem)">
            联动查看
          </button>
          <a
            class="secondary-btn download-btn"
            :href="selectedBatchItem.outputImageUrl"
            :download="getBatchDownloadFilename(selectedBatchIndex, selectedBatchItem.filename)"
          >
            下载结果
          </a>
          <button class="secondary-btn" @click="exportSelectedBatchDetailsJson">
            导出 JSON
          </button>
          <button class="secondary-btn" @click="exportSelectedBatchDetailsCsv">
            导出 CSV
          </button>
        </div>
      </div>

      <div class="panel">
        <h3>Detection Details</h3>
        <table class="result-table">
          <thead>
            <tr>
              <th>Class</th>
              <th>Score</th>
              <th>BBox</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="row in selectedBatchDetectionRows"
              :key="`${row.label}-${row.originalIndex}-${row.bbox.join('-')}`"
              class="interactive-row"
              :class="{ active: row.originalIndex === highlightedDetectionIndex }"
              @click="focusBatchDetection(row)"
            >
              <td>{{ row.label }}</td>
              <td>{{ row.score.toFixed(3) }}</td>
              <td>{{ row.bbox.map((value) => value.toFixed(1)).join(', ') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    </section>

    <section class="capabilities-section" id="capabilities">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Capabilities</p>
          <h2>当前系统能力</h2>
        </div>
        <p>这一版已经从实验展示页推进成带推理、查看、导出和分析闭环的系统原型。</p>
      </div>

      <div class="capability-grid">
        <article class="capability-card">
          <h3>多输入模式</h3>
          <p>支持单图、多图/文件夹、视频三种模式，覆盖当前系统演示所需的主要输入场景。</p>
        </article>
        <article class="capability-card">
          <h3>联动查看器</h3>
          <p>原图与结果图可同步缩放和平移，适合观察密集小目标框位置与误检漏检情况。</p>
        </article>
        <article class="capability-card">
          <h3>结果导出</h3>
          <p>支持结果图、结果视频以及检测明细 JSON/CSV 导出，便于整理实验资料。</p>
        </article>
        <article class="capability-card">
          <h3>高亮分析</h3>
          <p>点击检测明细表即可直接打开并高亮对应框，把表格分析和图像查看连接起来。</p>
        </article>
      </div>
    </section>

    <div
      v-if="viewerOpen"
      class="viewer-overlay"
      @click.self="closeViewer"
      @wheel="handleViewerWheel"
    >
      <div class="viewer-shell">
        <div class="viewer-header">
          <div>
            <h3>{{ viewerTitle }}</h3>
            <p>滚轮缩放，拖拽平移，点击框或表格可切换高亮</p>
          </div>
          <div class="viewer-toolbar">
            <button class="secondary-btn" @click="zoomOut">-</button>
            <button class="secondary-btn" @click="resetViewer">重置</button>
            <button class="secondary-btn" @click="zoomIn">+</button>
            <button class="secondary-btn" @click="closeViewer">关闭</button>
          </div>
        </div>

        <div v-if="highlightedDetection" class="viewer-highlight-bar">
          <span>当前高亮：{{ highlightedDetection.label }}</span>
          <span>Score {{ highlightedDetection.score.toFixed(3) }}</span>
          <span>
            BBox {{ highlightedDetection.bbox.map((value) => value.toFixed(1)).join(", ") }}
          </span>
        </div>

        <div
          class="viewer-grid"
          :class="{ 'viewer-grid-single': viewerItems.length === 1 }"
        >
          <section
            v-for="image in viewerItems"
            :key="image.key"
            class="viewer-pane"
          >
            <div class="viewer-pane-header">
              <span>{{ image.title }}</span>
            </div>
            <div
              class="viewer-canvas"
              :class="{ dragging: viewerDragging }"
              @pointerdown="startDrag"
              @pointermove="updateDrag"
              @pointerup="stopDrag"
              @pointerleave="stopDrag"
            >
              <div class="viewer-stage" :style="getViewerStageStyle(image.url)">
                <img
                  :src="image.url"
                  :alt="image.title"
                  class="viewer-image"
                  draggable="false"
                  @load="rememberImageDimensions(image.url, $event)"
                />
                <div v-if="currentViewerDetections.length" class="viewer-box-layer">
                  <button
                    v-for="(detection, index) in currentViewerDetections"
                    :key="`${image.key}-${index}-${detection.bbox.join('-')}`"
                    class="viewer-box"
                    :class="{ active: index === highlightedDetectionIndex }"
                    :style="getViewerBoxStyle(detection)"
                    @click.stop="setHighlightedDetection(index)"
                  >
                    <span v-if="index === highlightedDetectionIndex" class="viewer-box-label">
                      {{ detection.label }}
                    </span>
                  </button>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  </main>
</template>
