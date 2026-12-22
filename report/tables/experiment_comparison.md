# Bảng so sánh kết quả thực nghiệm — DT069

> Nguồn: experiments/results/aggregated/summary.csv — real API data

| Variant | n | BOLA mean±std | Recall | F1 | FPR | Elapsed(s) | Requests | CPU% | RAM(MB) |
|---|---|---|---|---|---|---|---|---|---|
| v0_baseline | 5 | 0.00±0.00 | 0.00±0.00 | 0.00±0.00 | 0.00±0.00 | 1.51±0.01 | 8.00±0.00 | 2.18±1.38 | 34.58±0.04 |
| v1_stateful_single | 5 | 1.00±0.00 | 0.20±0.00 | 0.33±0.00 | 0.00±0.00 | 1.50±0.00 | 7.00±0.00 | 0.94±1.39 | 34.60±0.00 |
| v2_stateful_multi | 5 | 1.00±0.00 | 0.20±0.00 | 0.33±0.00 | 0.00±0.00 | 2.70±0.67 | 14.00±0.00 | 1.73±1.29 | 22.74±1.56 |
| v3_minimize | 5 | 1.00±0.00 | 0.20±0.00 | 0.33±0.00 | 0.00±0.00 | 1.80±0.67 | 14.00±0.00 | 1.74±0.84 | 21.84±0.09 |

> Dữ liệu thật từ real API. source='real_api'.