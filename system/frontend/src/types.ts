export interface ModelInfo {
  model_name: string;
  config_path: string;
  checkpoint_path: string;
  device: string;
  classes: string[];
  default_score_threshold: number;
}

export interface Detection {
  label: string;
  score: number;
  bbox: number[];
}

export interface PredictResult {
  filename: string;
  detections: Detection[];
  score_threshold: number;
  input_image_url: string;
  output_image_url: string;
  inputImageUrl: string;
  outputImageUrl: string;
}

export interface BatchPredictResult {
  items: PredictResult[];
  score_threshold: number;
  total_files: number;
}

export interface VideoPredictResult {
  filename: string;
  score_threshold: number;
  input_video_url: string;
  output_video_url: string;
  frame_count: number;
  fps: number;
  width: number;
  height: number;
  inputVideoUrl: string;
  outputVideoUrl: string;
}
