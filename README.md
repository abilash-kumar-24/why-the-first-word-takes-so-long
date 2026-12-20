# Why the first word takes so long

How much of a voice assistant's wait before its first word comes from the length of the conversation, rather than the size of the model? 120 timed runs on two local models, with the history growing from 215 to 10,710 tokens, then two follow-ups: trimming the history (17 to 19 times shorter wait) and the same test on a hosted model in the cloud. The experiment, code, raw timings and results are in [`02-prefill-decode/`](02-prefill-decode/).

**Interactive results:** [abilash-kumar-24.github.io/why-the-first-word-takes-so-long](https://abilash-kumar-24.github.io/why-the-first-word-takes-so-long/) (every run, model by model).

This is post 2 of **What Makes Applied AI Better**: small, reproducible experiments on what happens under the hood of AI systems, and how knowing it leads to better decisions when building with them.

Every experiment comes from building one side project: a small personal voice assistant for a calendar and reminders. The assistant is the test subject. What lives here is what I learned making it work: the mechanism behind each problem, the measurement, and the practice that fixes it.

Everything is vendor-neutral. The scripts talk to any OpenAI-compatible endpoint, so they run against local open models (Ollama, LM Studio, vLLM) and hosted APIs alike.

## Series 1: What makes applied AI better

Each post gets its own repository; links are added here as they are published.

| # | Experiment | Question |
|---|---|---|
| 01 | [Action stability](https://github.com/abilash-kumar-24/temperature-zero-maybe-not) | Does temperature 0 change what an assistant *does*, not just what it says? |
| 02 | [Prefill vs decode](02-prefill-decode/) (this repo) | Where does time to first word actually go? |
| 03 | KV cache | How much memory does a growing conversation hold? |
| 04 | Prompt caching | What silently breaks a prompt cache? |
| 05 | Tokenization | How do dates, times and numbers become tokens, and what breaks? |
| 06 | Constrained decoding | Does forcing strict JSON make tool calls worse? |
| 07 | Quantization | What breaks first when the model gets smaller? |
| 08 | Long context | Why does the assistant forget its instructions in long conversations? |
| 09 | Speech recognition | Why does speech-to-text get the words right and the dates wrong? |
| 10 | Evaluation statistics | Which of these changes actually helped? |

## Series 2: Getting agents into production

Coming after Series 1: compounding errors, evals as a release gate, trajectory evaluation, tool design, simulated users, handoffs, safe rollout, model upgrades, cost per task and failure analysis.

## Principles

- Every claim comes with the code and raw outputs to check it.
- Each experiment states its models, hardware, sample size, date and limits.
- Public data and open or free-tier models only.

## License

MIT. Copyright (c) 2026 Abilash Kumar. See [LICENSE](LICENSE).
