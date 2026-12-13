#!/usr/bin/env python3
"""img/scores.webp: share of items each model answered right, English and Arabic side by side, from results/<run>.json.
Drawn as HTML by headless Chrome (Arabic shaped correctly), in the palette of the cover."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
run = sys.argv[1] if len(sys.argv) > 1 else "2026-12"
S = [s for s in json.load(open(os.path.join(HERE, "results", run + ".json"))) if not s["web"]]
models = sorted({s["model"] for s in S}, key=lambda m: -max(x["score"] for x in S if x["model"] == m))
N = max(s["answered"] for s in S)
NAMES = {"anthropic/claude-sonnet-5.5": "Claude Sonnet 5.5", "openai/gpt-6.2-sol": "GPT-6.2 Sol",
         "google/gemini-4-hydrogen": "Gemini 4 Hydrogen", "deepseek/deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
         "qwen/qwen4-max": "Qwen4 Max"}
rows = ""
for m in models:
    bars = ""
    for lang, col, lab in (("en", "#7fd6c2", "EN"), ("ar", "#f2a65a", "عربي")):
        s = next((x for x in S if x["model"] == m and x["lang"] == lang), None)
        if not s:
            continue
        pct = 100 * s["correct"] / s["answered"]
        bars += (f'<div class="bar"><span class="l">{lab}</span><div class="track"><div class="fill" '
                 f'style="width:{pct:.1f}%;background:{col}"></div></div><span class="v">{s["correct"]} of '
                 f'{s["answered"]}</span></div>')
    rows += f'<div class="row"><div class="m">{NAMES.get(m, m)}</div><div class="bars">{bars}</div></div>'
W, H = 1600, 190 + 124 * len(models)
html = f"""<!doctype html><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{background:linear-gradient(180deg,#102a52,#094a68);font-family:'Helvetica Neue',Helvetica,sans-serif;padding:48px 64px;color:#fff}}
h2{{font-size:40px}}.sub{{color:#cfe8ee;font-size:24px;margin:10px 0 34px}}
.row{{display:flex;align-items:center;margin-bottom:26px}}.m{{width:330px;font-size:27px;font-weight:700}}
.bars{{flex:1}}.bar{{display:flex;align-items:center;margin:6px 0}}
.l{{width:70px;color:#cfe8ee;font-size:20px;font-weight:700;font-family:'Helvetica Neue','Geeza Pro',sans-serif}}
.track{{flex:1;height:30px;background:rgba(255,255,255,.08);border-radius:6px;overflow:hidden}}.fill{{height:100%}}
.v{{width:150px;text-align:right;font-size:22px;color:#fff;font-variant-numeric:tabular-nums}}
.foot{{position:absolute;left:64px;bottom:30px;color:#cfe8ee;font-size:19px}}.mark{{position:absolute;right:64px;bottom:24px;font-size:34px;font-weight:700}}
</style><h2>How many Dubai property rule questions each model gets right</h2>
<div class="sub">{N} questions, asked in English and in Arabic, no web search. Gold answers tied to official sources.</div>
{rows}<div class="foot">dubai-property-qa · github.com/taza-ae/dubai-property-qa · CC BY 4.0</div><div class="mark">taza.ae</div>"""
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "c.html"); open(p, "w", encoding="utf-8").write(html)
    shot = os.path.join(d, "s.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--user-data-dir=" + os.path.join(d, "prof"), f"--window-size={W},{H}", f"--screenshot={shot}",
                    "file://" + p], capture_output=True, timeout=90)
    b = open(shot, "rb").read()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
import io  # noqa: E402
out = os.path.join(HERE, "img", "scores.webp")
buf = io.BytesIO(); Image.open(io.BytesIO(b)).convert("RGB").save(buf, "WEBP", quality=88, method=6); b = buf.getvalue()
if not os.path.exists(out) or open(out, "rb").read() != b:
    open(out, "wb").write(b)
print(out, len(b) // 1024, "KB")
