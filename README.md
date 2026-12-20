# Why the first word takes so long

How much of a voice assistant's wait before its first word comes from the length of the conversation, rather than the size of the model? 120 timed runs on two local models, with the history growing from 215 to 10,710 tokens, then two follow-ups: trimming the history (17 to 19 times shorter wait) and the same test on a hosted model in the cloud. The experiment, code, raw timings and results are in [`prefill-decode/`](prefill-decode/).

**Interactive results:** [abilash-kumar-24.github.io/why-the-first-word-takes-so-long](https://abilash-kumar-24.github.io/why-the-first-word-takes-so-long/) (every run, model by model).

The test subject is a small personal voice assistant for a calendar and reminders. What lives here is the mechanism behind its slow first word, the measurement, and the practice that fixes it.

Everything is vendor-neutral. The scripts talk to any OpenAI-compatible endpoint, so they run against local open models (Ollama, LM Studio, vLLM) and hosted APIs alike.

## Principles

- Every claim comes with the code and raw outputs to check it.
- The experiment states its models, hardware, sample size, date and limits.
- Public data and open or free-tier models only.

## License

MIT. Copyright (c) 2026 Abilash Kumar. See [LICENSE](LICENSE).
