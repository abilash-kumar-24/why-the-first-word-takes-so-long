| Model | History msgs | Prompt tokens | Runs | Median TTFT (s) | p90 TTFT (s) | Added s per 1k tokens since previous length | Prefill tok/s | Median decode tok/s | Share of wait before first token |
|---|---|---|---|---|---|---|---|---|---|
| local-1.5b | 0 | 215 | 10 | 0.361 | 0.424 |  | 595 | 68.3 | 47% |
| local-1.5b | 16 | 545 | 10 | 0.721 | 0.832 | 1.09 | 756 | 74.8 | 66% |
| local-1.5b | 64 | 1514 | 10 | 2.083 | 2.349 | 1.41 | 726 | 70.5 | 81% |
| local-1.5b | 160 | 3450 | 10 | 5.040 | 5.583 | 1.53 | 684 | 58.9 | 93% |
| local-1.5b | 320 | 6673 | 10 | 11.446 | 12.728 | 1.99 | 583 | 53.8 | 97% |
| local-1.5b | 520 | 10710 | 10 | 20.709 | 24.287 | 2.29 | 517 | 49.3 | 98% |
| local-7b | 0 | 215 | 10 | 1.383 | 1.518 |  | 155 | 21.1 | 76% |
| local-7b | 16 | 546 | 10 | 3.438 | 3.817 | 6.21 | 159 | 19.1 | 82% |
| local-7b | 64 | 1514 | 10 | 11.272 | 12.635 | 8.09 | 134 | 18.0 | 94% |
| local-7b | 160 | 3450 | 10 | 26.738 | 30.709 | 7.99 | 129 | 17.5 | 98% |
| local-7b | 320 | 6673 | 10 | 55.461 | 57.954 | 8.91 | 120 | 16.5 | 99% |
| local-7b | 520 | 10710 | 10 | 95.705 | 100.023 | 9.97 | 112 | 15.2 | 99% |

| Model | Added TTFT per 1,000 prompt tokens, straight-line fit (s) |
|---|---|
| local-1.5b | 1.931 |
| local-7b | 8.959 |

The straight-line fit is an average. TTFT grows a little faster than linearly (prefill tok/s falls as the prompt grows), so the fit's intercept is below zero and is not reported.
