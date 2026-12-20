"""Post 2: Why the first word takes so long.

Measures time to first token (TTFT, dominated by prefill) and decode speed
for the calendar assistant at growing prompt lengths, on any
OpenAI-compatible endpoint (Ollama, LM Studio, hosted APIs).

The prompt grows the way it does in a real assistant: same system prompt and
tools, plus more conversation history each step. A random nonce at the very
start of every request defeats prefix caching, so each run pays full prefill
(caching is post 4's topic).

With --trim N, each length runs twice per repeat, in random order: with the
full history, and with only the last N messages plus a short summary of the
earlier ones (history_summary.txt). Results go to results/trim/<label>.csv.

Usage:
  python run.py --base-url http://localhost:11434/v1 --model qwen2.5:7b-16k --label local-7b
  python run.py --base-url http://localhost:11434/v1 --model qwen2.5:7b-16k --label local-7b --steps 520 --trim 20
  python run.py --base-url https://api.groq.com/openai/v1 --model qwen/qwen3.8-27b --label hosted-qwen3.8-27b \
      --key-env GROQ_API_KEY --reasoning-effort none --steps 0 16 64 160 320 --tpm 8000
"""
import argparse, csv, json, os, random, string, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SYSTEM = (HERE / "system_prompt.txt").read_text()
SUMMARY = (HERE / "history_summary.txt").read_text().strip()
TURNS = [json.loads(l) for l in (HERE / "history.jsonl").read_text().splitlines() if l.strip()]
FINAL_USER = "What do I have on Thursday afternoon?"
HISTORY_STEPS = [0, 16, 64, 160, 320, 520]  # 215 to 10,710 prompt tokens on Qwen 2.5
MAX_OUT = 64
USER_AGENT = "prefill-decode-experiment/0.2"  # some hosts (Groq) reject Python's default User-Agent


def build_messages(n_history, trim=0):
    nonce = "".join(random.choices(string.ascii_lowercase, k=12))
    hist = [TURNS[i % len(TURNS)] for i in range(n_history)]
    system = f"[session {nonce}]\n{SYSTEM}"
    if trim and n_history > trim:
        hist = hist[-trim:]
        system += f"\n\n{SUMMARY}"
    return [{"role": "system", "content": system}] + hist + [{"role": "user", "content": FINAL_USER}]


def one_call(base_url, model, key, messages, reasoning_effort=None):
    body = {"model": model, "messages": messages, "stream": True, "max_tokens": MAX_OUT, "temperature": 0,
            "stream_options": {"include_usage": True}}
    if reasoning_effort:
        body["reasoning_effort"] = reasoning_effort
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": USER_AGENT,
                                          **({"Authorization": f"Bearer {key}"} if key else {})})
    t0 = time.perf_counter(); t_first = None; chunks = 0; usage = {}; reply = []
    with urllib.request.urlopen(req, timeout=300) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            ev = json.loads(line[5:])
            if ev.get("usage"):
                usage = ev["usage"]
            for ch in ev.get("choices", []):
                text = (ch.get("delta") or {}).get("content")
                if text:
                    chunks += 1; reply.append(text)
                    if t_first is None:
                        t_first = time.perf_counter()
    t_end = time.perf_counter()
    prompt_chars = sum(len(m["content"]) for m in messages)
    out_tok = usage.get("completion_tokens") or chunks
    ttft = (t_first or t_end) - t0
    decode_s = t_end - (t_first or t_end)
    return {"prompt_tokens": usage.get("prompt_tokens") or round(prompt_chars / 4),
            "prompt_tokens_estimated": int(not usage.get("prompt_tokens")),
            "output_tokens": out_tok, "ttft_s": round(ttft, 4), "total_s": round(t_end - t0, 4),
            "decode_tok_per_s": round((out_tok - 1) / decode_s, 2) if decode_s > 0 and out_tok > 1 else "",
            "reply": "".join(reply).strip()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True, help="generic name used in the post, e.g. local-7b")
    ap.add_argument("--key-env", default=None, help="env var holding the API key (never pass keys as args)")
    ap.add_argument("--repeats", type=int, default=10)
    ap.add_argument("--steps", type=int, nargs="+", default=HISTORY_STEPS, help="history lengths to run")
    ap.add_argument("--trim", type=int, default=0, help="also run each length trimmed to the last N messages plus a summary")
    ap.add_argument("--reasoning-effort", default=None, help='e.g. "none" to turn off thinking on hosted reasoning models')
    ap.add_argument("--sleep", type=float, default=2.0, help="minimum pause between calls")
    ap.add_argument("--tpm", type=float, default=0, help="stay under this many prompt tokens per minute (free tiers)")
    a = ap.parse_args()
    key = os.environ.get(a.key_env) if a.key_env else None
    if a.key_env and not key:
        raise SystemExit(f"{a.key_env} is not set")
    out = HERE / "results" / ("trim" if a.trim else "") / f"{a.label}.csv"; out.parent.mkdir(parents=True, exist_ok=True)
    header = out.read_text().splitlines()[0].split(",") if out.exists() and out.stat().st_size else None
    conditions = [0, a.trim] if a.trim else [0]
    with out.open("a", newline="") as f:
        w = None
        for rep in range(a.repeats):
            runs = [(n, t) for n in a.steps for t in conditions]; random.shuffle(runs)  # avoid order effects
            for n, t in runs:
                try:
                    row = one_call(a.base_url, a.model, key, build_messages(n, t), a.reasoning_effort)
                except Exception as e:
                    print(f"history={n} trim={t} rep={rep} failed: {e}"); time.sleep(max(a.sleep * 3, 60 if a.tpm else 0)); continue
                row = {"label": a.label, "model": a.model, "history_msgs": n, "rep": rep, **row}
                if a.trim:
                    row["trimmed_to"] = t
                if w is None:  # appending to an older file keeps its columns
                    w = csv.DictWriter(f, fieldnames=header or list(row), extrasaction="ignore")
                    header or w.writeheader()
                w.writerow(row); f.flush()
                print(f"{a.label} hist={n:>3} trim={t} prompt={row['prompt_tokens']:>6} ttft={row['ttft_s']:.3f}s "
                      f"decode={row['decode_tok_per_s']} tok/s", flush=True)
                time.sleep(max(a.sleep, row["prompt_tokens"] / a.tpm * 60 if a.tpm else 0))


if __name__ == "__main__":
    main()
