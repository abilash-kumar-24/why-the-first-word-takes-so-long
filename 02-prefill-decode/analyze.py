"""Summarise results/*.csv: time to first token (TTFT) vs prompt length per model, the
slowest runs (p90), prefill and decode speed, and the share of the wait spent before
the first token. Writes results/summary.md and results/ttft_vs_prompt.png.

export_site_data.py imports load() and step_stats(), so the page and summary.md agree.
"""
import csv
import statistics as st
from pathlib import Path

R = Path(__file__).parent / "results"


def load():
    """{label: {history_msgs: [row, ...]}} from every results/*.csv, numbers as floats."""
    by = {}
    for p in sorted(R.glob("*.csv")):
        for r in csv.DictReader(p.open()):
            for k in ("prompt_tokens", "ttft_s", "total_s"):
                r[k] = float(r[k])
            r["decode_tok_per_s"] = float(r["decode_tok_per_s"]) if r["decode_tok_per_s"] else None
            by.setdefault(r["label"], {}).setdefault(int(r["history_msgs"]), []).append(r)
    return by


def p90(xs):
    return st.quantiles(xs, n=10)[8] if len(xs) > 1 else xs[0]


def step_stats(by):
    """One dict per model and prompt length, ordered by length."""
    out = {}
    for label, steps in by.items():
        rows, prev = [], None
        for n in sorted(steps):
            g = steps[n]
            ttft = [r["ttft_s"] for r in g]
            dec = [r["decode_tok_per_s"] for r in g if r["decode_tok_per_s"] is not None]
            s = {"history_msgs": n, "runs": len(g),
                 "prompt_tokens": st.median(r["prompt_tokens"] for r in g),
                 "ttft_median": st.median(ttft), "ttft_p90": p90(ttft), "ttft_min": min(ttft), "ttft_max": max(ttft),
                 "total_median": st.median(r["total_s"] for r in g),
                 "decode_tok_s": st.median(dec) if dec else None,
                 "share_before_first": st.median(r["ttft_s"] / r["total_s"] for r in g)}
            s["prefill_tok_s"] = s["prompt_tokens"] / s["ttft_median"]
            # seconds of TTFT added per 1,000 prompt tokens since the previous length
            s["added_per_1k_since_prev"] = (None if prev is None else
                                            1000 * (s["ttft_median"] - prev["ttft_median"]) / (s["prompt_tokens"] - prev["prompt_tokens"]))
            rows.append(s); prev = s
        xs, ys = [s["prompt_tokens"] for s in rows], [s["ttft_median"] for s in rows]
        slope = st.linear_regression(xs, ys).slope * 1000 if len(rows) > 1 else None
        out[label] = {"model": g[0]["model"], "steps": rows, "added_per_1k_fit": slope,
                      "tokens_estimated": any(r["prompt_tokens_estimated"] == "1" for g in steps.values() for r in g)}
    return out


def main():
    by = load()
    if not by:
        raise SystemExit("No results yet. Run run.py first.")
    stats = step_stats(by)

    f = lambda x, d=2: "" if x is None else f"{x:.{d}f}"
    lines = ["| Model | History msgs | Prompt tokens | Runs | Median TTFT (s) | p90 TTFT (s) | Added s per 1k tokens since previous length | Prefill tok/s | Median decode tok/s | Share of wait before first token |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for label, m in stats.items():
        for s in m["steps"]:
            lines.append(f"| {label} | {s['history_msgs']} | {s['prompt_tokens']:.0f} | {s['runs']} | {f(s['ttft_median'], 3)} | {f(s['ttft_p90'], 3)} "
                         f"| {f(s['added_per_1k_since_prev'])} | {s['prefill_tok_s']:.0f} | {f(s['decode_tok_s'], 1)} | {s['share_before_first']:.0%} |")
    lines += ["", "| Model | Added TTFT per 1,000 prompt tokens, straight-line fit (s) |", "|---|---|"]
    lines += [f"| {k} | {f(m['added_per_1k_fit'], 3)} |" for k, m in stats.items()]
    lines += ["", "The straight-line fit is an average. TTFT grows a little faster than linearly (prefill tok/s falls as the "
              "prompt grows), so the fit's intercept is below zero and is not reported."]
    if any(m["tokens_estimated"] for m in stats.values()):
        lines += ["", "Some endpoints returned no token usage; those prompt sizes are estimated as characters / 4."]
    (R / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for label, m in stats.items():
        xs = [s["prompt_tokens"] for s in m["steps"]]
        ax.plot(xs, [s["ttft_median"] for s in m["steps"]], marker="o", label=label)
        ax.fill_between(xs, [s["ttft_min"] for s in m["steps"]], [s["ttft_max"] for s in m["steps"]], alpha=0.15)
    ax.set_xlabel("Prompt tokens"); ax.set_ylabel("Time to first token (s): median, band = min to max")
    ax.set_title("Time to first token grows with prompt length"); ax.grid(alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(R / "ttft_vs_prompt.png", dpi=160)


if __name__ == "__main__":
    main()
