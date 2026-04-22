import type {
  BatchPredictResult,
  ModelInfo,
  PredictResult,
  VideoPredictResult
} from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export async function fetchModelInfo(): Promise<ModelInfo> {
  const response = await fetch(`${API_BASE}/api/model`);
  if (!response.ok) {
    throw new Error("Failed to load model info.");
  }
  return response.json();
}

export async function predictImage(
  file: File,
  scoreThreshold: number
): Promise<PredictResult> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("score_thr", String(scoreThreshold));

  const response = await fetch(`${API_BASE}/api/predict`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail ?? "Prediction failed.");
  }

  const result = (await response.json()) as PredictResult;
  return {
    ...result,
    inputImageUrl: `${API_BASE}${result.input_image_url}`,
    outputImageUrl: `${API_BASE}${result.output_image_url}`
  };
}

export async function predictImages(
  files: File[],
  scoreThreshold: number
): Promise<BatchPredictResult> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("score_thr", String(scoreThreshold));

  const response = await fetch(`${API_BASE}/api/predict/batch`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail ?? "Batch prediction failed.");
  }

  const result = (await response.json()) as BatchPredictResult;
  return {
    ...result,
    items: result.items.map((item) => ({
      ...item,
      inputImageUrl: `${API_BASE}${item.input_image_url}`,
      outputImageUrl: `${API_BASE}${item.output_image_url}`
    }))
  };
}

export async function predictVideo(
  file: File,
  scoreThreshold: number
): Promise<VideoPredictResult> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("score_thr", String(scoreThreshold));

  const response = await fetch(`${API_BASE}/api/predict/video`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail ?? "Video prediction failed.");
  }

  const result = (await response.json()) as VideoPredictResult;
  return {
    ...result,
    inputVideoUrl: `${API_BASE}${result.input_video_url}`,
    outputVideoUrl: `${API_BASE}${result.output_video_url}`
  };
}
