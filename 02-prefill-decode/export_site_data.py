"""Export results/*.csv to ../docs/data.json for the interactive results page (GitHub Pages).

  python export_site_data.py

Uses analyze.py's load() and step_stats(), so the page and summary.md always agree.
"""
import json
from pathlib import Path

from analyze import load, step_stats

HERE = Path(__file__).parent
OUT = HERE.parent / "docs" / "data.json"
NAMES = {"local-1.5b": "Qwen 2.5 1.5B", "local-7b": "Qwen 2.5 7B"}  # display names; labels stay as in the CSVs


def main():
    by = load()
    stats = step_stats(by)
    r4 = lambda x: None if x is None else round(x, 4)
    data = {
        "models": [{"label": k, "name": NAMES.get(k, k), "model": m["model"], "added_per_1k_fit": r4(m["added_per_1k_fit"]),
                    "steps": [{k2: r4(v) for k2, v in s.items()} for s in m["steps"]]} for k, m in stats.items()],
        "runs": [{"label": r["label"], "history_msgs": int(r["history_msgs"]), "rep": int(r["rep"]),
                  "prompt_tokens": int(r["prompt_tokens"]), "ttft_s": r["ttft_s"], "total_s": r["total_s"],
                  "decode_tok_per_s": r["decode_tok_per_s"]}
                 for steps in by.values() for g in steps.values() for r in g],
    }
    assert len(data["runs"]) == sum(s["runs"] for m in stats.values() for s in m["steps"])
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"Saved {OUT} ({OUT.stat().st_size // 1024} KB): {len(data['runs'])} runs, {len(data['models'])} models")


if __name__ == "__main__":
    main()
