# Why the first word takes so long

A voice-enabled conversational agent feels slow when it is silent before its first word. This repo measures where that silence comes from: the length of the conversation the agent has to re-read on every turn, or the size of the model.

**Interactive results:** [abilash-kumar-24.github.io/why-the-first-word-takes-so-long](https://abilash-kumar-24.github.io/why-the-first-word-takes-so-long/) (every run, model by model).

## What was measured

A voice-enabled conversational agent for a calendar got the same question every time, "What do I have on Thursday afternoon?", while the conversation history before it grew from 0 to 520 messages (215 to 10,710 tokens).

- **Laptop:** Qwen 2.5 1.5B and 7B through Ollama on a MacBook Air (Apple M4, 16 GB). 6 lengths x 10 runs x 2 models = 120 runs.
- **Trimming:** the longest history sent in full, or cut to the last 20 messages plus a five-sentence summary. 40 runs.
- **Cloud:** Qwen 3.8 27B on Groq's free tier, the same harness. 40 runs.

Caching was defeated in every run, so each number is the worst case: the model reads the whole prompt from scratch.

## How to read the numbers

- **Token:** the unit a model reads and writes, a word or a piece of one. 10,710 tokens here is a long chat session.
- **Time to first token (TTFT):** seconds from sending the request to the first word of the reply. In a voice-enabled agent, this is the silence the user hears.
- **Prefill:** the model reading the whole prompt before it can write anything. It grows with prompt length and makes up most of TTFT.
- **Decode:** writing the reply, one token at a time, after the first one.
- **Median:** the typical run. **p90:** the slowest 10% of runs start above this.
- **Added wait per 1,000 tokens:** how many seconds each extra 1,000 prompt tokens adds (straight-line fit). Multiplied by your longest realistic conversation, it gives an uncached, single-request estimate of the wait. Queueing under load adds to it; prefix caching takes the cached part off.

## Key results

| | Qwen 2.5 1.5B, laptop | Qwen 2.5 7B, laptop | Qwen 3.8 27B, cloud |
|---|---|---|---|
| Added wait per 1,000 prompt tokens | 1.9 s | 9.0 s | 0.09 s |
| Wait with no history (about 220 tokens) | 0.36 s | 1.38 s | 0.08 s |
| Wait at 160 history messages (3,450 tokens; 3,783 on the cloud model) | 5.0 s | 26.7 s | 0.38 s |
| Wait at 520 history messages (10,710 tokens) | 20.7 s | 95.7 s | not run: over the free-tier limit |
| 520 messages trimmed to the last 20 + summary | 16.8 s to 0.96 s | 93.4 s to 4.89 s | not run |

All waits are median time to first token over 10 runs.

1. **Prompt length mattered more than model size.** The small model with a long history (20.7 s) started later than the big model with a short one (11.3 s at 1,514 tokens).
2. **Trimming the history cut the wait 17 to 19 times.** The 7B model's answer did not suffer: trimmed, it correctly said nothing was booked in 10 of 10 runs.
3. **For a short spoken reply, almost all the wait comes before the first word:** 98% to 99% of the total time at the longest prompt.
4. **The cloud made each token 20 to 100 times cheaper, but the wait still grew with the prompt:** about five times across the range tested.
5. **Fast is not the same as right.** Every model invented calendar events when given a long history. Check the replies as well as the timings.

The full method, every table, the limits and how to re-run are in [`prefill-decode/README.md`](prefill-decode/README.md).

## Run it yourself

`run.py` uses only the Python standard library and talks to any OpenAI-compatible endpoint, local or hosted:

```bash
cd prefill-decode
python run.py --base-url http://localhost:11434/v1 --model <your-model> --label my-model
pip install -r ../requirements.txt && python analyze.py   # tables and chart
```

For a hosted API (key, rate limits, turning thinking off), see "Run it on your cloud provider" in the [experiment README](prefill-decode/README.md#run-it-on-your-cloud-provider).

## Principles

- Every claim comes with the code and raw outputs to check it.
- The experiment states its models, hardware, sample size, date and limits.
- Public data and open or free-tier models only.

## License

MIT. Copyright (c) 2026 Abilash Kumar. See [LICENSE](LICENSE).
