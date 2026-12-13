"""Renders the share image and icons with a headless browser. Run: python3 tools/make_images.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
FAV = (ROOT / "static/favicon.svg").read_text()
OG = """<html><head><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,500&family=Manrope:wght@600;800&display=swap" rel="stylesheet"><style>
body{margin:0;width:1200px;height:630px;background:radial-gradient(60% 80% at 80% 20%,rgba(212,176,106,.28),transparent 70%),linear-gradient(135deg,#0c0a08,#1f1a14);color:#f5efe4;font-family:Manrope,sans-serif;display:flex;align-items:center;overflow:hidden}
.w{padding:0 90px;position:relative;z-index:2}.k{letter-spacing:.32em;text-transform:uppercase;color:#d4b06a;font-weight:800;font-size:22px;margin-bottom:26px}
h1{font-family:'Cormorant Garamond',serif;font-size:96px;line-height:.98;margin:0 0 26px;font-weight:700}h1 i{color:#d4b06a;font-weight:500}
p{font-size:28px;color:#c9bfae;margin:0 0 34px;max-width:720px}.c{display:flex;gap:16px;font-size:22px;font-weight:700}.c span{border:1px solid rgba(212,176,106,.45);border-radius:999px;padding:12px 22px}
.m{position:absolute;right:70px;top:50%;transform:translateY(-50%);width:330px;height:330px;opacity:.95}
.r{position:absolute;inset:18px;border:1px solid rgba(212,176,106,.3);border-radius:18px}</style></head>
<body><div class="r"></div><div class="w"><div class="k">Toronto &amp; GTA</div><h1>Crown Shisha<br><i>Catering</i></h1>
<p>Premium shisha lounges for weddings, corporate events and private parties.</p>
<div class="c"><span>crownshisha.ca</span><span>+1 (647) 906-9995</span></div></div>
<div class="m">__FAV__</div></body></html>""".replace("__FAV__", FAV)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(OG); pg.wait_for_timeout(1500)
    pg.screenshot(path=str(ROOT / "assets/img/og-default.png"))
    for size, name, pad in [(512, "assets/img/logo-512.png", 0), (512, "assets/img/icon-512.png", 0), (192, "assets/img/icon-192.png", 0),
                            (180, "static/apple-touch-icon.png", 0), (32, "static/favicon-32.png", 0), (512, "assets/img/icon-maskable-512.png", 60)]:
        pg.set_viewport_size({"width": size, "height": size})
        svg = FAV.replace('rx="14"', 'rx="0"') if pad else FAV
        pg.set_content(f'<html><body style="margin:0;background:#100d0a"><div style="width:{size}px;height:{size}px;padding:{pad * size // 512}px;box-sizing:border-box">{svg}</div></body></html>')
        pg.screenshot(path=str(ROOT / name), omit_background=False)
    b.close()
print("images done")
