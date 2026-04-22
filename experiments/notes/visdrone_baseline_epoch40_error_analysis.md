# VisDrone Baseline Error Analysis

- score threshold: `0.3`
- IoU threshold: `0.5`
- analyzed images: `548`

## Per-Class Summary

| Class | GT | TP | FN | FP(as pred) |
| --- | --- | --- | --- | --- |
| pedestrian | 8844 | 2558 | 6286 | 2633 |
| people | 5125 | 627 | 4498 | 454 |
| bicycle | 1287 | 59 | 1228 | 152 |
| car | 14064 | 10058 | 4006 | 5242 |
| van | 1975 | 825 | 1150 | 1134 |
| truck | 750 | 244 | 506 | 342 |
| tricycle | 1045 | 248 | 797 | 454 |
| awning-tricycle | 532 | 88 | 444 | 325 |
| bus | 251 | 122 | 129 | 141 |
| motor | 4886 | 1585 | 3301 | 1559 |

## Top Class Confusions

| GT | Pred | Count |
| --- | --- | --- |
| van | car | 1190 |
| car | van | 718 |
| people | pedestrian | 570 |
| truck | car | 199 |
| motor | pedestrian | 197 |
| people | motor | 196 |
| pedestrian | people | 183 |
| bicycle | motor | 161 |
| tricycle | car | 140 |
| awning-tricycle | car | 139 |

## Top False Positive Images

| Rank | Image ID | FP | FN | Image Path |
| --- | --- | --- | --- | --- |
| 1 | 347 | 99 | 147 | 0000291_01201_d_0000874.jpg |
| 2 | 359 | 90 | 54 | 0000291_04201_d_0000889.jpg |
| 3 | 350 | 88 | 53 | 0000291_01801_d_0000877.jpg |
| 4 | 351 | 86 | 100 | 0000291_02001_d_0000878.jpg |
| 5 | 374 | 82 | 116 | 0000295_02200_d_0000032.jpg |
| 6 | 358 | 82 | 57 | 0000291_04001_d_0000888.jpg |
| 7 | 47 | 81 | 41 | 0000081_00000_d_0000001.jpg |
| 8 | 362 | 80 | 121 | 0000291_05201_d_0000893.jpg |
| 9 | 354 | 78 | 145 | 0000291_03201_d_0000884.jpg |
| 10 | 167 | 74 | 31 | 0000244_04000_d_0000009.jpg |

## Top False Negative Images

| Rank | Image ID | FN | FP | Image Path |
| --- | --- | --- | --- | --- |
| 1 | 372 | 227 | 48 | 0000295_01800_d_0000030.jpg |
| 2 | 375 | 223 | 69 | 0000295_02400_d_0000033.jpg |
| 3 | 373 | 212 | 39 | 0000295_02000_d_0000031.jpg |
| 4 | 368 | 202 | 19 | 0000295_01000_d_0000026.jpg |
| 5 | 357 | 155 | 69 | 0000291_03801_d_0000887.jpg |
| 6 | 342 | 154 | 43 | 0000291_00001_d_0000868.jpg |
| 7 | 347 | 147 | 99 | 0000291_01201_d_0000874.jpg |
| 8 | 369 | 147 | 30 | 0000295_01200_d_0000027.jpg |
| 9 | 354 | 145 | 78 | 0000291_03201_d_0000884.jpg |
| 10 | 366 | 137 | 23 | 0000295_00600_d_0000024.jpg |

## Artifact Paths

- confusion matrix: `experiments/visualizations/visdrone_baseline_epoch40/confusion_matrix.png`
- false positive samples: `experiments/visualizations/visdrone_baseline_epoch40/false_positives/`
- false negative samples: `experiments/visualizations/visdrone_baseline_epoch40/false_negatives/`
- raw summary: `experiments/metrics/visdrone_baseline_epoch40/error_summary.json`
