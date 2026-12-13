#!/usr/bin/env python3
"""Score the raw answers in results/raw/ against the gold answers and print a Markdown table.

    python3 eval.py                         # all runs in results/raw/
    python3 eval.py --raw results/raw --md results/2026-12.md --json results/2026-12.json

Every answer is scored again from its raw text, so the table always follows the current gold answers and parser.
Standard library only.
"""
import argparse, collections, glob, json, math, os

import dpqa


def load_runs(raw_dir, items):
    runs = {}
    for path in sorted(glob.glob(os.path.join(raw_dir, "*.jsonl"))):
        rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
        if not rows:
            continue
        key = (rows[0]["model"], rows[0]["lang"], bool(rows[0].get("web")))
        runs[key] = {r["id"]: r for r in rows if r["id"] in items}
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(dpqa.HERE, "results", "raw"))
    ap.add_argument("--md", default="")
    ap.add_argument("--json", default="")
    a = ap.parse_args()

    items = {i["id"]: i for i in dpqa.load()}
    runs = load_runs(a.raw, items)
    topics = sorted({i["topic"] for i in items.values()})
    summary, lines = [], []
    lines.append("| Model | Language | Web search | Answered | Correct | Score | Stale-rule traps | Cost, USD |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|")
    for (model, lang, web), rows in sorted(runs.items(), key=lambda kv: (kv[0][2], kv[0][1], kv[0][0])):
        ok = {i: dpqa.correct(items[i], r["response"]) for i, r in rows.items()}
        n, c = len(ok), sum(ok.values())
        traps = [i for i in ok if items[i]["stale_rule_trap"]]
        tc = sum(ok[i] for i in traps)
        cost = math.fsum(r.get("cost_usd") or 0 for r in rows.values())
        by_topic = {t: [sum(ok[i] for i in ok if items[i]["topic"] == t), sum(1 for i in ok if items[i]["topic"] == t)]
                    for t in topics}
        summary.append({"model": model, "lang": lang, "web": web, "answered": n, "correct": c,
                        "score": round(c / n, 4) if n else None, "traps_correct": tc, "traps": len(traps),
                        "cost_usd": round(cost, 4), "by_topic": by_topic,
                        "wrong": sorted(i for i in ok if not ok[i])})
        lines.append(f"| {model} | {lang.upper()} | {'yes' if web else 'no'} | {n} | {c} | "
                     f"{100 * c / n:.1f}% | {tc}/{len(traps)} | {cost:.3f} |")
    out = "\n".join(lines)

    # items every full no-web run got wrong
    full = [s for s in summary if not s["web"] and s["answered"] == len(items)]
    if full:
        miss = collections.Counter(i for s in full for i in s["wrong"])
        allwrong = sorted(i for i, k in miss.items() if k == len(full))
        out += f"\n\nItems every full run without web search got wrong ({len(full)} runs): " + \
               (", ".join(allwrong) if allwrong else "none")
        out += "\n\n| Topic | Items | " + " | ".join(f"{s['model'].split('/')[-1]} {s['lang'].upper()}" for s in full) + " |"
        out += "\n|---|---:|" + "---:|" * len(full)
        for t in topics:
            nt = sum(1 for i in items.values() if i["topic"] == t)
            out += f"\n| {t} | {nt} | " + " | ".join(f"{s['by_topic'][t][0]}" for s in full) + " |"
    print(out)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(out + "\n")
    if a.json:
        json.dump(summary, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
