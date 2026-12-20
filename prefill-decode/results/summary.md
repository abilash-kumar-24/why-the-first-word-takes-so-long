| Model | History msgs | Prompt tokens | Runs | Median TTFT (s) | p90 TTFT (s) | Added s per 1k tokens since previous length | Prefill tok/s | Median decode tok/s | Share of wait before first token |
|---|---|---|---|---|---|---|---|---|---|
| hosted-qwen3.8-27b | 0 | 228 | 10 | 0.076 | 0.201 |  | 3012 | 250.6 | 45% |
| hosted-qwen3.8-27b | 16 | 592 | 10 | 0.114 | 0.196 | 0.10 | 5214 | 472.7 | 65% |
| hosted-qwen3.8-27b | 64 | 1656 | 10 | 0.283 | 0.350 | 0.16 | 5855 | 429.9 | 82% |
| hosted-qwen3.8-27b | 160 | 3783 | 10 | 0.383 | 0.571 | 0.05 | 9866 | 517.8 | 89% |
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
| hosted-qwen3.8-27b | 0.087 |
| local-1.5b | 1.931 |
| local-7b | 8.959 |

The straight-line fit is an average. TTFT grows a little faster than linearly (prefill tok/s falls as the prompt grows), so the fit's intercept is below zero and is not reported.

## Trimming the history (results/trim)

Full history vs the last N messages plus a summary of the earlier ones, run alternately in random order.

| Model | History | Prompt tokens | Runs | Median TTFT (s) | p90 TTFT (s) |
|---|---|---|---|---|---|
| local-1.5b | full (520 messages) | 10710 | 10 | 16.818 | 18.440 |
| local-1.5b | last 20 messages + summary | 724 | 10 | 0.964 | 1.062 |
| local-7b | full (520 messages) | 10710 | 10 | 93.390 | 120.110 |
| local-7b | last 20 messages + summary | 724 | 10 | 4.894 | 6.884 |

Most common replies (every reply is in the CSV):

- local-1.5b, full: 4x "On Thursday, you have a meeting at 11 and a dinner with John at 6 pm."; 3x "On Thursday, you have a meeting at 11 and a lunch with Priya from 12:30 to 1:30 pm."
- local-1.5b, trimmed: 9x "On Thursday you have a team stand-up at 10 am."; 1x "On Thursday you have a team meeting at 11 am."
- local-7b, full: 7x "You have a project catch-up with Sam at 3 pm on Thursday."; 2x "You have a team stand-up at 10 am on Thursday."
- local-7b, trimmed: 10x "You have no events scheduled for Thursday afternoon."
