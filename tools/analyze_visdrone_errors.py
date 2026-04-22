import argparse
import json
import os
from collections import Counter, defaultdict

import cv2
import numpy as np
from mmengine import Config
from mmengine.fileio import load


def parse_args():
    parser = argparse.ArgumentParser(
        description='Analyze false positives and false negatives from dumped predictions.')
    parser.add_argument('config', help='config file path')
    parser.add_argument('prediction_path', help='dumped prediction pkl path')
    parser.add_argument('output_dir', help='directory to save analysis artifacts')
    parser.add_argument('--score-thr', type=float, default=0.3)
    parser.add_argument('--tp-iou-thr', type=float, default=0.5)
    parser.add_argument('--top-k', type=int, default=10)
    return parser.parse_args()


def compute_iou_matrix(boxes1, boxes2):
    if len(boxes1) == 0 or len(boxes2) == 0:
        return np.zeros((len(boxes1), len(boxes2)), dtype=np.float32)
    boxes1 = boxes1.astype(np.float32)
    boxes2 = boxes2.astype(np.float32)
    area1 = (boxes1[:, 2] - boxes1[:, 0]) * (boxes1[:, 3] - boxes1[:, 1])
    area2 = (boxes2[:, 2] - boxes2[:, 0]) * (boxes2[:, 3] - boxes2[:, 1])
    lt = np.maximum(boxes1[:, None, :2], boxes2[None, :, :2])
    rb = np.minimum(boxes1[:, None, 2:], boxes2[None, :, 2:])
    wh = np.clip(rb - lt, a_min=0, a_max=None)
    inter = wh[:, :, 0] * wh[:, :, 1]
    union = area1[:, None] + area2[None, :] - inter
    return np.divide(inter, union, out=np.zeros_like(inter), where=union > 0)


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def draw_box(img, box, text, color, thickness=2):
    x1, y1, x2, y2 = [int(v) for v in box]
    cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)
    cv2.putText(img, text, (x1, max(12, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                color, 1, cv2.LINE_AA)


def save_case_image(case, output_path, class_names):
    img = cv2.imread(case['img_path'])
    if img is None:
        return
    for item in case['fps']:
        label = class_names[item['pred_label']]
        draw_box(img, item['bbox'], f'FP:{label} {item["score"]:.2f}', (0, 0, 255))
    for item in case['fns']:
        label = class_names[item['gt_label']]
        reason = item['reason']
        draw_box(img, item['bbox'], f'FN:{label} {reason}', (0, 215, 255))
    cv2.imwrite(output_path, img)


def main():
    args = parse_args()
    cfg = Config.fromfile(args.config)
    class_names = list(cfg.metainfo['classes'])
    predictions = load(args.prediction_path)

    ensure_dir(args.output_dir)
    fp_dir = os.path.join(args.output_dir, 'false_positives')
    fn_dir = os.path.join(args.output_dir, 'false_negatives')
    ensure_dir(fp_dir)
    ensure_dir(fn_dir)

    per_class = {
        name: {'gt': 0, 'tp': 0, 'fn': 0, 'fp_as_pred': 0}
        for name in class_names
    }
    confusion_pairs = Counter()
    image_cases = []

    for item in predictions:
        gt_instances = item['gt_instances']
        pred_instances = item['pred_instances']
        img_path = item['img_path']
        img_id = item['img_id']

        gt_boxes = gt_instances['bboxes'].numpy().astype(np.float32)
        gt_labels = gt_instances['labels'].numpy().astype(np.int64)
        for gt_label in gt_labels:
            per_class[class_names[int(gt_label)]]['gt'] += 1

        pred_scores = pred_instances['scores'].numpy()
        keep = pred_scores >= args.score_thr
        pred_boxes = pred_instances['bboxes'][keep].numpy()
        pred_labels = pred_instances['labels'][keep].numpy()
        pred_scores = pred_scores[keep]

        order = np.argsort(-pred_scores)
        pred_boxes = pred_boxes[order]
        pred_labels = pred_labels[order]
        pred_scores = pred_scores[order]

        ious = compute_iou_matrix(pred_boxes, gt_boxes)
        matched_gt = set()
        fps = []

        for pred_idx, (pred_box, pred_label, pred_score) in enumerate(
                zip(pred_boxes, pred_labels, pred_scores)):
            same_class_candidates = [
                gt_idx for gt_idx, gt_label in enumerate(gt_labels)
                if gt_label == pred_label and gt_idx not in matched_gt
            ]
            best_same_iou = -1.0
            best_same_gt = None
            for gt_idx in same_class_candidates:
                if ious[pred_idx, gt_idx] > best_same_iou:
                    best_same_iou = float(ious[pred_idx, gt_idx])
                    best_same_gt = gt_idx

            if best_same_gt is not None and best_same_iou >= args.tp_iou_thr:
                matched_gt.add(best_same_gt)
                per_class[class_names[int(pred_label)]]['tp'] += 1
                continue

            best_gt = None
            best_iou = -1.0
            for gt_idx in range(len(gt_labels)):
                if ious[pred_idx, gt_idx] > best_iou:
                    best_iou = float(ious[pred_idx, gt_idx])
                    best_gt = gt_idx

            per_class[class_names[int(pred_label)]]['fp_as_pred'] += 1
            fp_record = {
                'bbox': pred_box.tolist(),
                'pred_label': int(pred_label),
                'score': float(pred_score),
                'kind': 'background',
            }
            if best_gt is not None and best_iou >= args.tp_iou_thr:
                fp_record['gt_label'] = int(gt_labels[best_gt])
                fp_record['iou'] = best_iou
                if int(gt_labels[best_gt]) == int(pred_label):
                    fp_record['kind'] = 'duplicate'
                else:
                    fp_record['kind'] = 'misclass'
                    confusion_pairs[(class_names[int(gt_labels[best_gt])],
                                     class_names[int(pred_label)])] += 1
            fps.append(fp_record)

        fns = []
        for gt_idx, (gt_box, gt_label) in enumerate(zip(gt_boxes, gt_labels)):
            if gt_idx in matched_gt:
                continue
            reason = 'missed'
            overlapping_preds = []
            for pred_idx, pred_label in enumerate(pred_labels):
                if ious[pred_idx, gt_idx] >= args.tp_iou_thr:
                    overlapping_preds.append((pred_idx, int(pred_label), float(ious[pred_idx, gt_idx])))
            if any(pred_label != int(gt_label) for _, pred_label, _ in overlapping_preds):
                reason = 'misclassified'
            per_class[class_names[int(gt_label)]]['fn'] += 1
            fns.append({
                'bbox': gt_box.tolist(),
                'gt_label': int(gt_label),
                'reason': reason,
                'overlaps': overlapping_preds,
            })

        image_cases.append({
            'img_id': int(img_id),
            'img_path': img_path,
            'fp_count': len(fps),
            'fn_count': len(fns),
            'fps': fps,
            'fns': fns,
        })

    top_fp_cases = sorted(image_cases, key=lambda x: (x['fp_count'], x['fn_count']), reverse=True)[:args.top_k]
    top_fn_cases = sorted(image_cases, key=lambda x: (x['fn_count'], x['fp_count']), reverse=True)[:args.top_k]

    for idx, case in enumerate(top_fp_cases, start=1):
        filename = f'{idx:02d}_fp_img{case["img_id"]}_fp{case["fp_count"]}_fn{case["fn_count"]}.jpg'
        save_case_image(case, os.path.join(fp_dir, filename), class_names)
    for idx, case in enumerate(top_fn_cases, start=1):
        filename = f'{idx:02d}_fn_img{case["img_id"]}_fn{case["fn_count"]}_fp{case["fp_count"]}.jpg'
        save_case_image(case, os.path.join(fn_dir, filename), class_names)

    summary = {
        'score_thr': args.score_thr,
        'tp_iou_thr': args.tp_iou_thr,
        'num_images': len(predictions),
        'top_fp_cases': top_fp_cases,
        'top_fn_cases': top_fn_cases,
        'per_class': per_class,
        'top_confusions': [
            {'gt': gt, 'pred': pred, 'count': count}
            for (gt, pred), count in confusion_pairs.most_common(20)
        ]
    }

    with open(os.path.join(args.output_dir, 'error_summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    lines = []
    lines.append('# VisDrone Baseline Error Analysis')
    lines.append('')
    lines.append(f'- score threshold: `{args.score_thr}`')
    lines.append(f'- IoU threshold: `{args.tp_iou_thr}`')
    lines.append(f'- analyzed images: `{len(predictions)}`')
    lines.append('')
    lines.append('## Per-Class Summary')
    lines.append('')
    lines.append('| Class | GT | TP | FN | FP(as pred) |')
    lines.append('| --- | --- | --- | --- | --- |')
    for class_name in class_names:
        stats = per_class[class_name]
        lines.append(
            f'| {class_name} | {stats["gt"]} | {stats["tp"]} | {stats["fn"]} | {stats["fp_as_pred"]} |')
    lines.append('')
    lines.append('## Top Class Confusions')
    lines.append('')
    lines.append('| GT | Pred | Count |')
    lines.append('| --- | --- | --- |')
    for row in summary['top_confusions'][:10]:
        lines.append(f'| {row["gt"]} | {row["pred"]} | {row["count"]} |')
    lines.append('')
    lines.append('## Top False Positive Images')
    lines.append('')
    lines.append('| Rank | Image ID | FP | FN | Image Path |')
    lines.append('| --- | --- | --- | --- | --- |')
    for idx, case in enumerate(top_fp_cases, start=1):
        lines.append(
            f'| {idx} | {case["img_id"]} | {case["fp_count"]} | {case["fn_count"]} | {os.path.basename(case["img_path"])} |')
    lines.append('')
    lines.append('## Top False Negative Images')
    lines.append('')
    lines.append('| Rank | Image ID | FN | FP | Image Path |')
    lines.append('| --- | --- | --- | --- | --- |')
    for idx, case in enumerate(top_fn_cases, start=1):
        lines.append(
            f'| {idx} | {case["img_id"]} | {case["fn_count"]} | {case["fp_count"]} | {os.path.basename(case["img_path"])} |')
    lines.append('')
    lines.append('## Artifact Paths')
    lines.append('')
    lines.append(f'- confusion matrix: `experiments/visualizations/visdrone_baseline_epoch40/confusion_matrix.png`')
    lines.append(f'- false positive samples: `experiments/visualizations/visdrone_baseline_epoch40/false_positives/`')
    lines.append(f'- false negative samples: `experiments/visualizations/visdrone_baseline_epoch40/false_negatives/`')
    lines.append(f'- raw summary: `experiments/metrics/visdrone_baseline_epoch40/error_summary.json`')

    with open(os.path.join(args.output_dir, 'error_analysis.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
