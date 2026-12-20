# 02 · Why the first word takes so long

## Question

In a voice assistant, the first spoken word is what people notice. How much of the wait before it comes from prompt length rather than model size? And once the reply starts, does the prompt slow that down too?

## Why it matters

A reply has two phases. **Prefill** reads the whole prompt in one parallel pass, and its cost grows with prompt length. **Decode** then writes one token at a time. Time to first token (TTFT) is mostly prefill. In an assistant the prompt grows with every turn, because the conversation history is sent again each time. See DistServe ([arXiv:2401.09670](https://arxiv.org/abs/2401.09670)) and Splitwise ([arXiv:2311.18677](https://arxiv.org/abs/2311.18677)) on why the two phases behave so differently.

## Setup

The same calendar voice assistant (`system_prompt.txt`) gets the same final question every time: "What do I have on Thursday afternoon?" Only the conversation history before it grows, the way it does in a real session.

| | |
|---|---|
| Prompt lengths | 0, 16, 64, 160, 320 and 520 history messages (`history.jsonl`, repeated): 215 to 10,710 prompt tokens |
| Runs | 10 per length, lengths shuffled each repeat; 120 in total (2 models x 6 lengths x 10) |
| Settings | streaming, temperature 0, max 64 output tokens, 2 s pause between calls |
| Caching | defeated: a random nonce at the start of every request, so every run pays full prefill (caching is post 4) |
| Models | `qwen2.5:1.5b` (build `65ec06548149`) and `qwen2.5:7b` (build `845dbda0ea48`), both Q4_K_M, each wrapped with a 16,384-token context (`qwen2.5:1.5b-16k`, `qwen2.5:7b-16k`; see Known gotchas) |
| Server | Ollama 0.40.16, `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, one request at a time; one unrecorded warm-up call per model |
| Hardware | MacBook Air, Apple M4 (10-core CPU, 8-core GPU), 16 GB RAM, macOS 15.2, fanless, plugged in |
| Date run | 20 December 2026 |

**Definitions** (see `run.py` and `analyze.py`)

- **TTFT:** from sending the request to the first streamed text token.
- **Decode speed:** output tokens after the first, divided by the time from first token to the end.
- **Share of the wait before the first token:** TTFT divided by total time, per run, then the median.
- **Prefill speed:** prompt tokens divided by median TTFT. It includes the small fixed cost of each request.
- **p90:** the slowest 10% of runs start above this value.

## Reproduce

**1. Verify (no model calls).** The raw timings of every run are committed in `results/*.csv`. Rebuild the tables, the chart and the page data from them:

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt   # from the repo root
cd 02-prefill-decode && python analyze.py
python export_site_data.py   # rebuilds docs/data.json for the interactive page
```

**2. Re-run.** Expect the same shape on any Apple chip and different seconds: prefill speed depends on the chip, the memory bandwidth and the server settings above.

```bash
ollama pull qwen2.5:1.5b && ollama pull qwen2.5:7b
printf 'FROM qwen2.5:1.5b\nPARAMETER num_ctx 16384\n' > Modelfile-1.5b && ollama create qwen2.5:1.5b-16k -f Modelfile-1.5b
printf 'FROM qwen2.5:7b\nPARAMETER num_ctx 16384\n' > Modelfile-7b && ollama create qwen2.5:7b-16k -f Modelfile-7b
caffeinate -i python run.py --base-url http://localhost:11434/v1 --model qwen2.5:1.5b-16k --label local-1.5b
caffeinate -i python run.py --base-url http://localhost:11434/v1 --model qwen2.5:7b-16k --label local-7b
python analyze.py
```

`run.py` appends to `results/<label>.csv`, so move the published files aside first if you want only your own runs. Send one short request to each model before running it, so the time to load the model is not counted.

**3. Adapt it.**

- **Another model or a hosted endpoint.** Any OpenAI-compatible server works. Put the key in an environment variable and pass its name, never the key itself: `python run.py --base-url https://<provider>/v1 --model <model> --label hosted-a --key-env HOSTED_KEY --sleep 3`. Hosted timings include network and queueing time, which this script cannot separate from prefill.
- **Your own assistant.** Replace `system_prompt.txt` and `history.jsonl` (one `{"role": ..., "content": ...}` message per line, cycled to the lengths in `HISTORY_STEPS`), and `FINAL_USER` in `run.py`. Check that the longest prompt fits the model's context window.

## Known gotchas

- **Ollama silently cuts long prompts.** Its default context here was 4,096 tokens. A 10,710-token prompt came back as 4,087 prompt tokens, and its TTFT looked far too fast. Nothing errors. Check the `prompt_tokens` column against the length you meant to send, and raise the context (`PARAMETER num_ctx` in a Modelfile, as above, or `OLLAMA_CONTEXT_LENGTH` for the whole server).
- **Characters / 4 underestimates tokens.** For this prompt it gave 7,562 tokens where the server counted 10,710. `run.py` falls back to that estimate only when the server reports no usage, and flags those rows.
- **The first call to a model includes loading it.** The first short request took 1.9 s and the next one 0.3 s on the 1.5B model. Warm each model up first.
- **A Mac sleeps during long runs,** which pauses them. Run with `caffeinate -i`, plugged in with the lid open. This MacBook Air has no fan: the first and last repeats at each length were within normal run-to-run spread, so no slowdown from heat showed up here.

## Result

Explore every run interactively: [abilash-kumar-24.github.io/why-the-first-word-takes-so-long](https://abilash-kumar-24.github.io/why-the-first-word-takes-so-long/).

The full table is in [`results/summary.md`](results/summary.md). Raw timings are in `results/*.csv`.

### 1. The wait before the first token grows with the prompt

| Prompt tokens | 1.5B median TTFT | 1.5B p90 | 7B median TTFT | 7B p90 |
|---|---|---|---|---|
| 215 | 0.36 s | 0.42 s | 1.38 s | 1.52 s |
| 545 | 0.72 s | 0.83 s | 3.44 s | 3.82 s |
| 1,514 | 2.08 s | 2.35 s | 11.27 s | 12.64 s |
| 3,450 | 5.04 s | 5.58 s | 26.74 s | 30.71 s |
| 6,673 | 11.45 s | 12.73 s | 55.46 s | 57.95 s |
| 10,710 | 20.71 s | 24.29 s | 95.71 s | 100.02 s |

![Median time to first token against prompt length, with the min-to-max band, for both models](results/ttft_vs_prompt.png)

- **Each extra 1,000 prompt tokens added 1.9 s on the 1.5B model and 9.0 s on the 7B model** (straight-line fit over all six lengths).
- **The cost per token rises as the prompt grows.** Between the two longest lengths, each 1,000 tokens added 2.3 s (1.5B) and 10.0 s (7B); between the two shortest, 1.1 s and 6.2 s. Prefill speed fell from 756 tokens/s at 545 tokens to 517 at 10,710 (1.5B), and from 159 to 112 (7B). Because of this curve, a straight line fitted through the points has a negative intercept (−0.7 s and −2.2 s), so it is not reported as a fixed overhead.
- **Runs were consistent.** At every length the slowest 10% of runs started less than 18% later than the median.

### 2. Prompt length mattered more than model size

- **The small model with a long history was slower than the big model with a short one:** 1.5B at 10,710 tokens waited 20.7 s, the 7B model at 1,514 tokens 11.3 s. Likewise 1.5B at 3,450 tokens (5.0 s) against 7B at 546 tokens (3.4 s).
- **Switching from 7B to 1.5B** cut the longest wait from 95.7 s to 20.7 s, 4.6 times shorter. Cutting the 7B prompt from 10,710 to 1,514 tokens cut it from 95.7 s to 11.3 s, 8.5 times shorter.

### 3. For a short spoken reply, almost all the wait is before the first word

| Prompt tokens | 1.5B: share of wait before first token | 7B: share of wait before first token |
|---|---|---|
| 215 | 47% | 76% |
| 1,514 | 81% | 94% |
| 10,710 | 98% | 99% |

### 4. The reply itself also slows down as the prompt grows

Decode speed fell by 28% on both models across the range: from 68.3 to 49.3 tokens/s (1.5B) and from 21.1 to 15.2 tokens/s (7B). Each new token attends over a longer context (the KV cache, post 3). It matters far less than prefill here, because the replies are short.

Key finding: on this laptop, the length of the conversation set the wait before the first word more than the choice of model did. A 1.5B model with a long history started later than a 7B model with a short one.

## Limits

- Two models from one family, on one fanless laptop: evidence of the pattern, not a benchmark. Hosted servers prefill far faster, so the seconds will not carry over; the shape should.
- One prompt shape, one language, short replies (at most 64 tokens), 10 runs per length.
- History was a 12-message conversation repeated, not 520 distinct messages. Prefill cost depends on token count, not content, so this should not change the timings, but it is not a real long conversation.
- Not measured yet: how much trimming or summarising history saves, time to the first spoken sentence rather than the first token, and caching left on.

## What I do differently

- Budget latency per prompt token, not per model.
- Test time to first token at the longest realistic conversation, not on the first turn.
- Cap the history the assistant resends, and summarise older turns.
