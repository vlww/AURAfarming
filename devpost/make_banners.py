"""Render AURAfarming Devpost section banners as looping GIFs.

Each banner is an HTML page whose animation is driven by a CSS variable --t in [0, 1).
Playwright screenshots N frames, ffmpeg turns them into a palette-optimised GIF.
"""
import base64
import math
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
FRAMES = ROOT / "frames"
OUT = ROOT / "out"
N_FRAMES = 36
FPS = 12


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


LEAF = data_uri(ROOT / "leaf.png", "image/png")
FIELD = data_uri(ROOT / "field.jpg", "image/jpeg")

# Palette taken from the app's style.css and the project plan
DARK = "#24401F"
DARK2 = "#2F4A2C"
LIME = "#B5DB5C"
LIME_SOFT = "#C9E3A8"
SAGE = "#7FB073"
PALE = "#DCEFD3"
EARTH = "#DDB679"
RUST = "#E07A4F"

DIVIDER_SVG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='20' viewBox='0 0 120 20'%3E"
    "%3Cpath d='M0 10 H120' stroke='%234E7A45' stroke-width='1.5'/%3E"
    "%3Cpath d='M20 10 Q26 4 32 10 Q26 16 20 10Z' fill='%237FB073'/%3E"
    "%3Cpath d='M64 10 Q70 4 76 10 Q70 16 64 10Z' fill='%23B7DBA9'/%3E"
    "%3Cpath d='M100 10 Q106 5 111 10 Q106 15 100 10Z' fill='%23DDB679'/%3E%3C/svg%3E"
)

BASE_CSS = f"""
@font-face {{ font-family: P; src: local('Poppins Bold'), local('Poppins-Bold'); font-weight: 700; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: var(--w); height: var(--h); overflow: hidden; font-family: 'Poppins', sans-serif; }}
.divider {{
  position: absolute; left: 0; right: 0; bottom: 18px; height: 20px;
  background-image: url("{DIVIDER_SVG}"); background-repeat: repeat-x; background-size: 120px 20px;
  background-position-x: calc(var(--t) * -120px); opacity: .9;
}}
.brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 20px; color: #fff; }}
.brand img {{ width: 30px; height: 30px; }}
.brand .farm {{ color: {LIME}; }}
.pill {{
  margin-left: 14px; padding: 3px 12px; border: 1.5px solid rgba(181,219,92,.55); border-radius: 999px;
  color: {LIME}; font-size: 14px; font-weight: 500; letter-spacing: .08em;
}}
"""

SECTION_TMPL = """<!doctype html><html><head><meta charset="utf-8"><style>
{base}
body {{
  background:
    radial-gradient(ellipse 520px 300px at 82% 45%, rgba(127,176,115,.28), transparent 70%),
    radial-gradient(ellipse 600px 260px at 0% 0%, rgba(181,219,92,.10), transparent 70%),
    {dark};
}}
.left {{ position: absolute; left: 64px; top: 52px; width: 760px; }}
h1 {{ font-weight: 700; font-size: 66px; line-height: 1.05; color: #fff; margin-top: 22px; letter-spacing: -.01em; }}
h2 {{ font-weight: 400; font-size: 24px; color: {lime_soft}; margin-top: 12px; }}
.art {{ position: absolute; right: 70px; top: 30px; width: 300px; height: 220px; }}
.art svg {{ width: 100%; height: 100%; overflow: visible; }}
.scan {{
  position: absolute; left: -20px; right: -20px; height: 3px;
  top: calc(var(--t) * 220px);
  background: linear-gradient(90deg, transparent, {lime}, transparent);
  box-shadow: 0 0 18px 4px rgba(181,219,92,.55);
  opacity: var(--scanop);
}}
</style></head><body>
<div class="left">
  <div class="brand"><img src="{leaf}"><span>AURA<span class="farm">farming</span></span><span class="pill">{num}</span></div>
  <h1>{title}</h1>
  <h2>{subtitle}</h2>
</div>
<div class="art">{svg}<div class="scan"></div></div>
<div class="divider"></div>
</body></html>"""

S = f'fill="none" stroke="{LIME}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
S2 = f'fill="none" stroke="{SAGE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'

ICONS = {
    # CAMAURA-style field camera: solar top, lens, rod, two probes
    "camera": f"""<svg viewBox="0 0 300 220">
      <rect x="105" y="14" width="90" height="120" rx="26" {S}/>
      <path d="M112 40 H188" {S2}/><path d="M112 52 H188" {S2}/>
      <circle cx="150" cy="86" r="22" {S}/><circle cx="150" cy="86" r="8" fill="{LIME}"/>
      <circle cx="150" cy="120" r="4" fill="{SAGE}"/>
      <path d="M150 134 V168" {S}/>
      <path d="M135 168 V206 M165 168 V206" {S}/>
      <path d="M60 206 H240" {S2}/>
      <path d="M40 206 q12 -26 24 0 M236 206 q12 -26 24 0" {S2}/>
    </svg>""",
    "globe": f"""<svg viewBox="0 0 300 220">
      <circle cx="150" cy="112" r="88" {S}/>
      <ellipse cx="150" cy="112" rx="38" ry="88" {S2}/>
      <path d="M62 112 H238 M78 66 H222 M78 158 H222" {S2}/>
      <g fill="{EARTH}"><circle cx="112" cy="72" r="9"/><circle cx="128" cy="88" r="9"/>
      <circle cx="176" cy="70" r="9"/><circle cx="206" cy="118" r="9"/></g>
    </svg>""",
    "leafdrop": f"""<svg viewBox="0 0 300 220">
      <path d="M70 190 C70 90 140 30 240 28 C238 128 180 190 90 190 Z" {S}/>
      <path d="M78 182 C120 140 170 92 226 42" {S2}/>
      <path d="M118 150 l-12 -26 M150 118 l-8 -28 M150 118 l28 2 M118 150 l30 4" {S2}/>
      <path d="M60 60 c0 0 -22 26 -22 40 a22 22 0 0 0 44 0 c0 -14 -22 -40 -22 -40z" fill="none" stroke="{EARTH}" stroke-width="5"/>
    </svg>""",
    "detect": f"""<svg viewBox="0 0 300 220">
      <path d="M40 200 C40 100 120 30 260 24 C256 140 180 200 60 200 Z" {S2}/>
      <rect x="92" y="96" width="52" height="40" rx="4" fill="none" stroke="{RUST}" stroke-width="4"/>
      <rect x="170" y="60" width="44" height="34" rx="4" fill="none" stroke="{RUST}" stroke-width="4"/>
      <rect x="138" y="140" width="40" height="32" rx="4" fill="none" stroke="{RUST}" stroke-width="4"/>
      <g fill="{LIME}"><ellipse cx="118" cy="116" rx="11" ry="8"/><ellipse cx="192" cy="77" rx="9" ry="7"/><ellipse cx="158" cy="156" rx="8" ry="6"/></g>
    </svg>""",
    "pipeline": f"""<svg viewBox="0 0 300 220">
      <rect x="10" y="40" width="80" height="56" rx="14" {S}/>
      <rect x="110" y="40" width="80" height="56" rx="14" {S}/>
      <rect x="210" y="40" width="80" height="56" rx="14" {S}/>
      <path d="M90 68 H110 M190 68 H210" {S2}/>
      <path d="M150 96 V130" {S2}/>
      <rect x="60" y="130" width="180" height="62" rx="16" {S}/>
      <path d="M86 152 H214 M86 170 H170" {S2}/>
      <circle cx="50" cy="68" r="10" fill="{SAGE}"/><path d="M134 68 l10 10 l20 -20" {S2}/><path d="M232 58 h36 M232 78 h24" {S2}/>
    </svg>""",
    "target": f"""<svg viewBox="0 0 300 220">
      <circle cx="140" cy="112" r="88" {S}/><circle cx="140" cy="112" r="56" {S2}/><circle cx="140" cy="112" r="22" fill="{LIME}"/>
      <path d="M210 40 l46 -26 M222 64 l30 -12" stroke="{EARTH}" stroke-width="5" stroke-linecap="round"/>
      <path d="M140 112 L240 30" stroke="{EARTH}" stroke-width="5" stroke-linecap="round"/>
    </svg>""",
    "sliders": f"""<svg viewBox="0 0 300 220">
      <path d="M30 50 H270 M30 110 H270 M30 170 H270" {S2}/>
      <circle cx="100" cy="50" r="16" fill="{DARK}" stroke="{LIME}" stroke-width="5"/>
      <circle cx="210" cy="110" r="16" fill="{DARK}" stroke="{LIME}" stroke-width="5"/>
      <circle cx="140" cy="170" r="16" fill="{DARK}" stroke="{LIME}" stroke-width="5"/>
    </svg>""",
    "trophy": f"""<svg viewBox="0 0 300 220">
      <path d="M100 20 H200 V80 a50 50 0 0 1 -100 0 Z" {S}/>
      <path d="M100 40 H66 a30 30 0 0 0 40 46 M200 40 H234 a30 30 0 0 1 -40 46" {S2}/>
      <path d="M150 130 V170 M110 200 H190 M122 170 H178 V200 H122 Z" {S}/>
      <path d="M150 44 l9 18 l20 3 l-14 14 l3 20 l-18 -9 l-18 9 l3 -20 l-14 -14 l20 -3 z" fill="{EARTH}"/>
    </svg>""",
    "bulb": f"""<svg viewBox="0 0 300 220">
      <path d="M150 18 a70 70 0 0 1 42 126 V170 H108 V144 a70 70 0 0 1 42 -126 Z" {S}/>
      <path d="M116 190 H184 M128 210 H172" {S}/>
      <path d="M150 150 V100 C150 80 168 66 188 66 C188 88 172 100 150 100 M150 116 C150 100 134 90 116 90 C116 108 130 116 150 116" {S2}/>
    </svg>""",
    "caution": f"""<svg viewBox="0 0 300 220">
      <path d="M150 18 L270 204 H30 Z" {S}/>
      <path d="M150 80 V140" stroke="{EARTH}" stroke-width="10" stroke-linecap="round"/>
      <circle cx="150" cy="172" r="7" fill="{EARTH}"/>
    </svg>""",
    "sprout": f"""<svg viewBox="0 0 300 220">
      <path d="M20 200 H280" {S2}/>
      <g fill="{SAGE}"><circle cx="40" cy="200" r="8"/><circle cx="95" cy="200" r="8"/><circle cx="150" cy="200" r="8"/><circle cx="205" cy="200" r="8"/></g>
      <circle cx="260" cy="200" r="11" fill="{LIME}"/>
      <path d="M95 192 V170 M150 192 V140 M205 192 V100 M260 189 V50" {S}/>
      <path d="M150 150 c-20 0 -30 -14 -30 -24 c20 0 30 12 30 24" {S2}/>
      <path d="M205 120 c22 0 32 -16 32 -28 c-22 0 -32 14 -32 28 M205 128 c-20 0 -30 -14 -30 -24 c20 0 30 12 30 24" {S2}/>
      <path d="M260 80 c24 0 36 -18 36 -32 c-24 0 -36 16 -36 32 M260 92 c-24 0 -36 -18 -36 -32 c24 0 36 16 36 32" {S}/>
    </svg>""",
    "terminal": f"""<svg viewBox="0 0 300 220">
      <rect x="20" y="20" width="260" height="180" rx="18" {S}/>
      <path d="M20 56 H280" {S2}/>
      <g fill="{SAGE}"><circle cx="44" cy="38" r="6"/><circle cx="64" cy="38" r="6"/><circle cx="84" cy="38" r="6"/></g>
      <path d="M50 96 l30 24 l-30 24" {S}/><path d="M100 150 H170" stroke="{EARTH}" stroke-width="6" stroke-linecap="round"/>
    </svg>""",
    "people": f"""<svg viewBox="0 0 300 220">
      <circle cx="150" cy="62" r="30" {S}/><path d="M92 190 a58 58 0 0 1 116 0" {S}/>
      <circle cx="66" cy="86" r="22" {S2}/><path d="M24 190 a42 42 0 0 1 84 -14" {S2}/>
      <circle cx="234" cy="86" r="22" {S2}/><path d="M276 190 a42 42 0 0 0 -84 -14" {S2}/>
    </svg>""",
}

SECTIONS = [
    ("01-project-overview", "01", "Project Overview", "One field camera for pests, disease and soil.", "camera"),
    ("02-inspiration", "02", "Inspiration", "Three problems, confirmed in four countries.", "globe"),
    ("03-environmental-impact", "03", "Environmental Impact", "Fewer sprays. Less runoff. Less wasted harvest.", "leafdrop"),
    ("04-who-its-for", "04", "Who It's For", "Farmers, co-ops and public farm programs.", "people"),
    ("05-what-it-does", "05", "What It Does", "From a photo to one clear next step.", "detect"),
    ("06-how-it-was-built", "06", "How It Was Built", "Two vision models in one lightweight local app.", "pipeline"),
    ("07-testing-and-results", "07", "Testing &amp; Results", "17 of 18 pests found in a single photo.", "target"),
    ("08-challenges", "08", "Challenges", "Tuning until the models told the truth.", "sliders"),
    ("09-accomplishments", "09", "Accomplishments", "Accurate counts and a one-click field report.", "trophy"),
    ("10-what-i-learned", "10", "What I Learned", "Validate the problem before building the fix.", "bulb"),
    ("11-limitations", "11", "Limitations", "What AURAfarming can't do yet.", "caution"),
    ("12-whats-next", "12", "What's Next", "From prototype to ~10 pilot farms.", "sprout"),
    ("13-run-it-yourself", "13", "Run It Yourself", "Runs locally in a few commands.", "terminal"),
]

HERO = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
body {{ background: url('{FIELD}') center/cover; }}
.shade {{ position: absolute; inset: 0;
  background: linear-gradient(90deg, rgba(20,38,18,.88) 0%, rgba(20,38,18,.62) 48%, rgba(20,38,18,.08) 100%); }}
.left {{ position: absolute; left: 64px; top: 70px; }}
.logo {{ font-weight: 700; font-size: 110px; line-height: 1; letter-spacing: -.02em; display: flex; align-items: center; gap: 18px; }}
.logo img {{ width: 92px; height: 92px; }}
.logo .a {{ color: #C3E85A; }} .logo .f {{ color: #E1F06E; }}
.tag {{ color: #fff; font-weight: 700; font-size: 34px; margin-top: 18px; }}
.sub {{ color: {LIME_SOFT}; font-weight: 400; font-size: 22px; margin-top: 8px; }}
.chips {{ display: flex; gap: 10px; margin-top: 22px; }}
.chip {{ padding: 6px 16px; border-radius: 999px; background: rgba(181,219,92,.16); border: 1.5px solid rgba(181,219,92,.6);
  color: #EAF5D5; font-size: 17px; font-weight: 500; }}
.scanv {{ position: absolute; top: 0; bottom: 0; width: 3px; left: calc(var(--t) * 1300px - 50px);
  background: linear-gradient(180deg, transparent, {LIME}, transparent); box-shadow: 0 0 22px 6px rgba(181,219,92,.5); }}
.box {{ position: absolute; border: 3px solid {RUST}; border-radius: 4px; }}
.box span {{ position: absolute; top: -24px; left: -3px; background: {RUST}; color: #1b1b1b; font-size: 13px; font-weight: 700; padding: 1px 6px; border-radius: 3px; white-space: nowrap; }}
.divider {{ bottom: 14px; }}
</style></head><body>
<div class="shade"></div>
<div class="scanv"></div>
<div class="left">
  <div class="logo"><img src="{LEAF}"><span><span class="a">AURA</span><span class="f">farming</span></span></div>
  <div class="tag">Bringing computer vision to the farm.</div>
  <div class="sub">Spray only where the pests are. Feed only what the soil needs.</div>
  <div class="chips"><span class="chip">Pest detection</span><span class="chip">Disease detection</span><span class="chip">Soil health</span></div>
</div>
<div class="divider"></div>
<script>
  // boxes light up once the scan line has passed them, then fade before the loop restarts
  window.setT = (t) => {{
    document.documentElement.style.setProperty('--t', t);
    const x = t * 1300 - 50;
    for (const b of document.querySelectorAll('.box')) {{
      const bx = parseFloat(b.style.left);
      const on = x > bx ? Math.min(1, (x - bx) / 60) : 0;
      const fade = t > 0.86 ? Math.max(0, 1 - (t - 0.86) / 0.12) : 1;
      b.style.opacity = on * fade;
    }}
  }};
</script>
</body></html>"""

STAT_CARDS = [
    ("3.7M t", "of pesticide active ingredients used on farms in 2022", "FAO"),
    ("~50%", "of fertilizer nitrogen is lost to the air and water, not the crop", "Lassaletta et al., 2014"),
    ("~70%", "of the world's freshwater withdrawals go to agriculture", "FAO"),
    ("20–40%", "of crops are lost to pests and plant disease every year", "FAO"),
]

STATS = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
body {{ background: radial-gradient(ellipse 700px 300px at 10% 0%, rgba(183,219,169,.55), transparent 70%), #EEF5E8; }}
.head {{ position: absolute; left: 56px; top: 34px; display: flex; align-items: center; gap: 14px; }}
.head .brand {{ color: {DARK}; }}
.head .brand .farm {{ color: #5E9A2E; }}
.head h3 {{ font-weight: 700; font-size: 30px; color: {DARK}; margin-left: 10px; }}
.cards {{ position: absolute; left: 56px; right: 56px; top: 96px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }}
.card {{ background: {DARK}; border-radius: 22px 6px 22px 6px; padding: 22px 22px 18px; height: 200px; position: relative; overflow: hidden; }}
.card .n {{ font-weight: 700; font-size: 50px; color: {LIME}; line-height: 1; }}
.card .d {{ color: #fff; font-size: 17px; line-height: 1.32; margin-top: 12px; }}
.card .s {{ position: absolute; bottom: 12px; left: 22px; color: {SAGE}; font-size: 12px; letter-spacing: .06em; text-transform: uppercase; }}
.card::after {{ content: ''; position: absolute; top: 0; bottom: 0; width: 80px;
  left: calc(var(--t) * 520px - 140px);
  background: linear-gradient(90deg, transparent, rgba(181,219,92,.13), transparent); }}
.divider {{ bottom: 12px; }}
</style></head><body>
<div class="head"><div class="brand"><img src="{LEAF}"><span>AURA<span class="farm">farming</span></span></div><h3>By the numbers</h3></div>
<div class="cards">
{''.join(f'<div class="card"><div class="n">{n}</div><div class="d">{d}</div><div class="s">{s}</div></div>' for n, d, s in STAT_CARDS)}
</div>
<div class="divider"></div>
</body></html>"""


def render(page, html, name, w, h, scan=True):
    page.set_viewport_size({"width": w, "height": h})
    page.set_content(html.replace("var(--w)", f"{w}px").replace("var(--h)", f"{h}px"))
    page.wait_for_timeout(300)
    fdir = FRAMES / name
    fdir.mkdir(parents=True, exist_ok=True)
    for i in range(N_FRAMES):
        t = i / N_FRAMES
        scanop = math.sin(math.pi * t) ** 0.6 if scan else 0
        page.evaluate(
            "([t, s]) => { if (window.setT) window.setT(t); else document.documentElement.style.setProperty('--t', t);"
            " document.documentElement.style.setProperty('--scanop', s); }",
            [t, scanop],
        )
        page.screenshot(path=str(fdir / f"f{i:03d}.png"))
    gif = OUT / f"{name}.gif"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fdir / "f%03d.png"),
         "-vf", "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle",
         "-loop", "0", str(gif)],
        check=True,
    )
    # a still PNG of the first frame, for previews
    print(f"{gif.name}: {gif.stat().st_size // 1024} KB")


def main(only=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        page = browser.new_page(device_scale_factor=1)
        jobs = [("00-aurafarming", HERO, 1200, 420), ("02b-by-the-numbers", STATS, 1200, 344)]
        for name, num, title, sub, icon in SECTIONS:
            html = SECTION_TMPL.format(base=BASE_CSS, dark=DARK, lime=LIME, lime_soft=LIME_SOFT, leaf=LEAF,
                                       num=num, title=title, subtitle=sub, svg=ICONS[icon])
            jobs.append((name, html, 1200, 300))
        for name, html, w, h in jobs:
            if only and not any(o in name for o in only):
                continue
            render(page, html, name, w, h)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:] or None)
