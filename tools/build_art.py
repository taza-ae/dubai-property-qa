#!/usr/bin/env python3
"""Cover (img/cover.webp, 1600x640) and social preview (.github/social-preview.jpg, 1280x640). Needs Pillow.
The octopus is a Higgsfield picture (GPT Image 2.6, transparent background) kept beside the repo in art/;
all lettering is laid out in HTML and drawn by headless Chrome, so the Arabic is shaped and runs right to left.
No figures and no dates in the lettering."""
import base64, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OCT = os.environ.get("OCTO", os.path.join(HERE, "..", "art", "octo_crop.png"))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PAGE = """<!doctype html><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(W)dpx;height:%(H)dpx;overflow:hidden}
body{background:linear-gradient(180deg,#102a52 0%%,#094a68 100%%);font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;position:relative}
.glow{position:absolute;right:%(gr)dpx;bottom:-80px;width:%(gw)dpx;height:%(gh)dpx;border-radius:50%%;background:rgba(77,187,157,.30);filter:blur(70px)}
.oct{position:absolute;right:%(or)dpx;bottom:%(ob)dpx;height:%(oh)dpx}
.txt{position:absolute;left:%(x)dpx;top:%(y)dpx;width:%(tw)dpx}
.k{color:#7fd6c2;font-weight:700;font-size:%(k)dpx;letter-spacing:.14em}
h1{color:#fff;font-weight:700;font-size:%(t)dpx;line-height:1.05;margin-top:%(g1)dpx}
.ar{direction:rtl;text-align:left;unicode-bidi:plaintext;color:#7fd6c2;font-family:'Geeza Pro','Al Bayan',sans-serif;font-weight:700;font-size:%(a)dpx;margin-top:%(g2)dpx}
p{color:#cfe8ee;font-size:%(s)dpx;line-height:1.3;margin-top:%(g2)dpx}
.pills{margin-top:%(g3)dpx;display:flex;flex-wrap:wrap;gap:%(pg)dpx}
.pill{border:2px solid rgba(127,214,194,.6);background:rgba(127,214,194,.11);color:#cfe8ee;font-weight:700;font-size:%(p)dpx;border-radius:999px;padding:%(pp)s}
.pill .a{font-family:'Geeza Pro',sans-serif}
.mark{position:absolute;left:%(x)dpx;bottom:%(mb)dpx;color:#fff;font-weight:700;font-size:%(m)dpx}
.chip{position:absolute;right:%(cr)dpx;top:%(ct)dpx;border:2px solid rgba(127,214,194,.67);background:rgba(10,30,60,.6);border-radius:16px;padding:14px 22px}
.chip b{display:block;color:#7fd6c2;font-size:19px;letter-spacing:.06em}.chip span{display:block;color:#fff;font-weight:700;font-size:21px;margin-top:6px}
</style>
<div class="glow"></div><img class="oct" src="data:image/png;base64,%(img)s">
<div class="txt"><div class="k">TAZA &nbsp;·&nbsp; OPEN EVALUATION SET</div>
<h1>Dubai property QA</h1>
<div class="ar">ما الذي تعرفه نماذج الذكاء الاصطناعي عن قواعد العقار في دبي؟</div>
<p>Property and tenancy rule questions for language models, in English and Arabic, each answer tied to an official source</p>
<div class="pills"><span class="pill">DLD fees</span><span class="pill">Mortgage caps</span><span class="pill">Rent increases</span><span class="pill">Ejari</span><span class="pill">Golden Visa</span><span class="pill" dir="ltr">EN + <bdi class="a" dir="rtl">عربي</bdi></span></div></div>
<div class="mark">taza.ae</div>%(chip)s
"""
CHIP = '<div class="chip"><b>EVAL · EN + AR · CC BY 4.0</b><span>github.com/taza-ae/dubai-property-qa</span></div>'


def render(out, W, H, **v):
    img = base64.b64encode(open(OCT, "rb").read()).decode()
    html = PAGE % dict(W=W, H=H, img=img, **v)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.html"); open(p, "w", encoding="utf-8").write(html)
        shot = os.path.join(d, "s.png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--user-data-dir=" + os.path.join(d, "prof"), f"--window-size={W},{H}", f"--screenshot={shot}", "file://" + p],
                       capture_output=True, timeout=90)  # Chrome may exit non-zero at teardown after writing
        b = open(shot, "rb").read()
    to_small(b, out, "WEBP" if out.endswith(".webp") else "JPEG", 82 if out.endswith(".webp") else 88)


def to_small(png_bytes, out, fmt, quality):
    """Save the shot as WebP or JPEG (Pillow) to keep the repository light."""
    import io
    from PIL import Image
    buf = io.BytesIO()
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    im.save(buf, fmt, quality=quality, **({"method": 6} if fmt == "WEBP" else {"optimize": True, "progressive": True}))
    b = buf.getvalue()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out) or open(out, "rb").read() != b:
        open(out, "wb").write(b)
    print(out, len(b) // 1024, "KB")


render(os.path.join(HERE, "img", "cover.webp"), 1600, 640, x=64, y=58, tw=800, k=22, t=78, a=30, s=31, p=20, pp="7px 15px",
       pg=11, g1=22, g2=14, g3=24, m=58, mb=40, or_=0, **{"or": 20, "ob": 6, "oh": 490, "gr": 40, "gw": 760, "gh": 420,
       "cr": 40, "ct": 34, "chip": CHIP})
render(os.path.join(HERE, ".github", "social-preview.jpg"), 1280, 640, x=52, y=54, tw=700, k=18, t=66, a=25, s=26, p=17,
       pp="6px 13px", pg=9, g1=18, g2=12, g3=20, m=50, mb=36, or_=0, **{"or": 6, "ob": 10, "oh": 400, "gr": 0, "gw": 620,
       "gh": 380, "cr": 0, "ct": 0, "chip": ""})
