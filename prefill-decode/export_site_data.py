"""Export results/*.csv and results/trim/*.csv to ../docs/data.json for the interactive results page (GitHub Pages).

  python export_site_data.py

Uses analyze.py's load(), step_stats() and trim_stats(), so the page and summary.md always agree.
"""
import json
from pathlib import Path

from analyze import load, step_stats, trim_stats

HERE = Path(__file__).parent
OUT = HERE.parent / "docs" / "data.json"
# display names; labels stay as in the CSVs
NAMES = {"local-1.5b": "Qwen 2.5 1.5B", "local-7b": "Qwen 2.5 7B", "hosted-qwen3.8-27b": "Qwen 3.8 27B (Groq)"}


def r4(x):
    return round(x, 4) if isinstance(x, float) else x


def main():
    by = load()
    stats = step_stats(by)
    trims = trim_stats()
    data = {
        "models": [{"label": k, "name": NAMES.get(k, k), "model": m["model"], "where": "cloud" if k.startswith("hosted") else "laptop",
                    "added_per_1k_fit": r4(m["added_per_1k_fit"]),
                    "steps": [{k2: r4(v) for k2, v in s.items()} for s in m["steps"]]} for k, m in stats.items()],
        "runs": [{"label": r["label"], "history_msgs": int(r["history_msgs"]), "rep": int(r["rep"]),
                  "prompt_tokens": int(r["prompt_tokens"]), "ttft_s": r["ttft_s"], "total_s": r["total_s"],
                  "decode_tok_per_s": r["decode_tok_per_s"]}
                 for steps in by.values() for g in steps.values() for r in g],
        "trim": [{"label": k, "name": NAMES.get(k, k), "trimmed_to": max(c),
                  "full": {k2: r4(v) for k2, v in c[0].items()}, "trimmed": {k2: r4(v) for k2, v in c[max(c)].items()}}
                 for k, c in trims.items() if 0 in c and len(c) == 2],
    }
    assert len(data["runs"]) == sum(s["runs"] for m in stats.values() for s in m["steps"])
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Saved {OUT} ({OUT.stat().st_size // 1024} KB): {len(data['runs'])} runs, {len(data['models'])} models, {len(data['trim'])} trim comparisons")


if __name__ == "__main__":
    main()
