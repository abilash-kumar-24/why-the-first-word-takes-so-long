"""Post 2: Why the first word takes so long.

Measures time to first token (TTFT, dominated by prefill) and decode speed
for the calendar assistant at growing prompt lengths, on any
OpenAI-compatible endpoint (Ollama, LM Studio, free hosted tiers).

The prompt grows the way it does in a real assistant: same system prompt and
tools, plus more conversation history each step. A random nonce at the very
start of every request defeats prefix caching, so each run pays full prefill
(caching is post 4's topic).

Usage:
  python run.py --base-url http://localhost:11434/v1 --model qwen2.5:7b --label local-7b
  python run.py --base-url https://api.example.com/v1 --model some-model --label hosted-a --key-env MY_API_KEY
"""
import argparse, csv, json, os, random, string, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SYSTEM = (HERE / "system_prompt.txt").read_text()
TURNS = [json.loads(l) for l in (HERE / "history.jsonl").read_text().splitlines() if l.strip()]
FINAL_USER = "What do I have on Thursday afternoon?"
HISTORY_STEPS = [0, 16, 64, 160, 320, 520]  # ~200 to ~8,000 prompt tokens
MAX_OUT = 64


def build_messages(n_history):
    nonce = "".join(random.choices(string.ascii_lowercase, k=12))
    hist = [TURNS[i % len(TURNS)] for i in range(n_history)]
    return ([{"role": "system", "content": f"[session {nonce}]\n{SYSTEM}"}]
            + hist + [{"role": "user", "content": FINAL_USER}])


def one_call(base_url, model, key, messages):
    body = json.dumps({"model": model, "messages": messages, "stream": True,
                       "max_tokens": MAX_OUT, "temperature": 0,
                       "stream_options": {"include_usage": True}}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json",
                                          **({"Authorization": f"Bearer {key}"} if key else {})})
    t0 = time.perf_counter(); t_first = None; chunks = 0; usage = {}
    with urllib.request.urlopen(req, timeout=300) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            ev = json.loads(line[5:])
            if ev.get("usage"):
                usage = ev["usage"]
            for ch in ev.get("choices", []):
                if (ch.get("delta") or {}).get("content"):
                    chunks += 1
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
            "decode_tok_per_s": round((out_tok - 1) / decode_s, 2) if decode_s > 0 and out_tok > 1 else ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True, help="generic name used in the post, e.g. local-7b")
    ap.add_argument("--key-env", default=None, help="env var holding the API key (never pass keys as args)")
    ap.add_argument("--repeats", type=int, default=10)
    ap.add_argument("--sleep", type=float, default=2.0, help="pause between calls for free-tier limits")
    a = ap.parse_args()
    key = os.environ.get(a.key_env) if a.key_env else None
    out = HERE / "results" / f"{a.label}.csv"; out.parent.mkdir(exist_ok=True)
    new = not out.exists()
    with out.open("a", newline="") as f:
        w = None
        for rep in range(a.repeats):
            steps = HISTORY_STEPS[:]; random.shuffle(steps)  # avoid order effects
            for n in steps:
                try:
                    row = one_call(a.base_url, a.model, key, build_messages(n))
                except Exception as e:
                    print(f"history={n} rep={rep} failed: {e}"); time.sleep(a.sleep * 3); continue
                row = {"label": a.label, "model": a.model, "history_msgs": n, "rep": rep, **row}
                if w is None:
                    w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader()
                w.writerow(row); f.flush()
                print(f"{a.label} hist={n:>3} prompt={row['prompt_tokens']:>6} ttft={row['ttft_s']:.3f}s decode={row['decode_tok_per_s']} tok/s")
                time.sleep(a.sleep)


if __name__ == "__main__":
    main()
