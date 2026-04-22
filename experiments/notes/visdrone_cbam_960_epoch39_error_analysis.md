# VisDrone Enhanced Model Error Analysis

- score threshold: `0.3`
- IoU threshold: `0.5`
- analyzed images: `548`

## Per-Class Summary

| Class | GT | TP | FN | FP(as pred) |
| --- | --- | --- | --- | --- |
| pedestrian | 8844 | 4124 | 4720 | 3738 |
| people | 5125 | 1716 | 3409 | 1481 |
| bicycle | 1287 | 270 | 1017 | 525 |
| car | 14064 | 11439 | 2625 | 4769 |
| van | 1975 | 1100 | 875 | 1501 |
| truck | 750 | 360 | 390 | 565 |
| tricycle | 1045 | 431 | 614 | 744 |
| awning-tricycle | 532 | 176 | 356 | 553 |
| bus | 251 | 145 | 106 | 103 |
| motor | 4886 | 2559 | 2327 | 2464 |

## Top Class Confusions

| GT | Pred | Count |
| --- | --- | --- |
| van | car | 1194 |
| car | van | 1048 |
| people | pedestrian | 792 |
| pedestrian | people | 546 |
| people | motor | 272 |
| motor | people | 258 |
| bicycle | motor | 250 |
| tricycle | awning-tricycle | 233 |
| motor | bicycle | 232 |
| tricycle | motor | 179 |

## Top False Positive Images

| Rank | Image ID | FP | FN | Image Path |
| --- | --- | --- | --- | --- |
| 1 | 47 | 150 | 33 | 0000081_00000_d_0000001.jpg |
| 2 | 362 | 146 | 76 | 0000291_05201_d_0000893.jpg |
| 3 | 356 | 140 | 45 | 0000291_03601_d_0000886.jpg |
| 4 | 375 | 137 | 160 | 0000295_02400_d_0000033.jpg |
| 5 | 354 | 129 | 106 | 0000291_03201_d_0000884.jpg |
| 6 | 350 | 126 | 41 | 0000291_01801_d_0000877.jpg |
| 7 | 374 | 123 | 74 | 0000295_02200_d_0000032.jpg |
| 8 | 357 | 113 | 86 | 0000291_03801_d_0000887.jpg |
| 9 | 353 | 107 | 66 | 0000291_02601_d_0000881.jpg |
| 10 | 358 | 107 | 33 | 0000291_04001_d_0000888.jpg |

## Top False Negative Images

| Rank | Image ID | FN | FP | Image Path |
| --- | --- | --- | --- | --- |
| 1 | 368 | 183 | 43 | 0000295_01000_d_0000026.jpg |
| 2 | 372 | 179 | 54 | 0000295_01800_d_0000030.jpg |
| 3 | 373 | 176 | 63 | 0000295_02000_d_0000031.jpg |
| 4 | 375 | 160 | 137 | 0000295_02400_d_0000033.jpg |
| 5 | 369 | 128 | 70 | 0000295_01200_d_0000027.jpg |
| 6 | 342 | 120 | 70 | 0000291_00001_d_0000868.jpg |
| 7 | 347 | 113 | 103 | 0000291_01201_d_0000874.jpg |
| 8 | 128 | 111 | 59 | 0000215_00000_d_0000256.jpg |
| 9 | 366 | 111 | 43 | 0000295_00600_d_0000024.jpg |
| 10 | 354 | 106 | 129 | 0000291_03201_d_0000884.jpg |

## Artifact Paths

- false positive samples: `experiments/visualizations/visdrone_cbam_960_epoch39_curated/false_positives/`
- false negative samples: `experiments/visualizations/visdrone_cbam_960_epoch39_curated/false_negatives/`
- raw summary: `experiments/metrics/visdrone_cbam_960_epoch39/error_summary.json`
