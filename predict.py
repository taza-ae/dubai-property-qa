#!/usr/bin/env python3
"""Ask a model every question of dubai-property-qa and save its raw answers. Standard library only.

Works with any OpenAI-compatible chat endpoint (OpenAI, OpenRouter, vLLM, llama.cpp, Ollama ...).

    export OPENAI_API_KEY=...            # or pass --key-env
    python3 predict.py --model gpt-4o-mini --lang en
    python3 predict.py --base-url https://openrouter.ai/api/v1 --key-env OPENROUTER_API_KEY \
        --model anthropic/claude-sonnet-5.5 --lang ar
    python3 predict.py --base-url http://localhost:8000/v1 --model my-model --lang both --limit 10

Answers go to results/raw/<model>.<lang>[.web].jsonl, one line per item, and a run can be resumed: items already in
the file are skipped. Score them with eval.py.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

import dpqa


def ask(base, key, model, lang, text, args):
    body = {"model": model, "temperature": 0, "max_tokens": args.max_tokens,
            "messages": [{"role": "system", "content": dpqa.SYSTEM[lang]}, {"role": "user", "content": text}]}
    if "openrouter.ai" in base:
        body["usage"] = {"include": True}
        if args.reasoning:
            body["reasoning"] = {"effort": args.reasoning}
        if args.web:
            body["plugins"] = [{"id": "web", "max_results": 3}]
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=args.timeout) as r:
                return json.load(r)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    ap.add_argument("--key-env", default="OPENAI_API_KEY", help="name of the environment variable holding the key")
    ap.add_argument("--lang", choices=["en", "ar", "both"], default="en")
    ap.add_argument("--limit", type=int, default=0, help="only the first N items")
    ap.add_argument("--ids", default="", help="comma-separated item ids")
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--reasoning", default="", help="OpenRouter reasoning effort: low, medium or high")
    ap.add_argument("--web", action="store_true", help="OpenRouter web search plugin (3 results)")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--max-cost", type=float, default=0, help="stop when the run's reported cost passes this (USD)")
    ap.add_argument("--out", default=os.path.join(dpqa.HERE, "results", "raw"))
    args = ap.parse_args()

    key = os.environ.get(args.key_env, "")
    items = dpqa.load()
    if args.ids:
        want = set(args.ids.split(","))
        items = [i for i in items if i["id"] in want]
    if args.limit:
        items = items[: args.limit]
    os.makedirs(args.out, exist_ok=True)
    spent = 0.0
    for lang in (["en", "ar"] if args.lang == "both" else [args.lang]):
        path = os.path.join(args.out, f"{args.model.replace('/', '__')}.{lang}{'.web' if args.web else ''}.jsonl")
        done = set()
        if os.path.exists(path):
            done = {json.loads(l)["id"] for l in open(path, encoding="utf-8") if l.strip()}
        with open(path, "a", encoding="utf-8") as out:
            for it in items:
                if it["id"] in done:
                    continue
                t0 = time.time()
                try:
                    r = ask(args.base_url, key, args.model, lang, dpqa.prompt(it, lang), args)
                    msg = r["choices"][0]["message"]
                    text = msg.get("content") or ""
                    usage = r.get("usage") or {}
                    err = None
                except Exception as e:  # keep going; the item is scored as wrong and can be re-run
                    text, usage, err = "", {}, f"{type(e).__name__}: {e}"[:300]
                cost = float(usage.get("cost") or 0)
                spent += cost
                rec = {"id": it["id"], "lang": lang, "model": args.model, "web": args.web, "response": text,
                       "parsed": dpqa.parse(text, it["answer_type"]), "correct": dpqa.correct(it, text),
                       "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                       "cost_usd": cost or None, "seconds": round(time.time() - t0, 1), "error": err}
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"{lang} {it['id']:6} {'ok ' if rec['correct'] else 'BAD'} {str(rec['parsed'])[:24]:24} "
                      f"gold={it['answer']}  ${spent:.4f}", flush=True)
                if args.max_cost and spent > args.max_cost:
                    print(f"stopped: cost {spent:.4f} passed --max-cost", file=sys.stderr)
                    return


if __name__ == "__main__":
    main()
