"""Render the AURAfarming writeup banners in devpost/v2 as looping GIFs.

Each banner is an HTML page whose animation is driven by a CSS variable --t in [0, 1).
Playwright screenshots N frames, ffmpeg turns them into a palette-optimised GIF.
The title banner reuses the photo from ../00-aurafarming.gif.

Needs playwright, ffmpeg and the Poppins font. Set POPPINS_DIR to a folder of
@fontsource/poppins woff2 files if the font isn't installed.
"""
import base64
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
OUT = ROOT
HERO_GIF = ROOT.parent / "00-aurafarming.gif"
FRAMES = Path(tempfile.mkdtemp())
N_FRAMES = 36
FPS = 12


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


LEAF = "data:image/svg+xml;base64," + base64.b64encode(b"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>
<path d='M74 12 A46 46 0 1 0 82 84 A41 41 0 1 1 74 12Z' fill='#8DBB4A'/>
<path d='M52 88 C28 80 18 58 20 28 C42 36 58 56 56 88Z' fill='#A9D156'/>
<path d='M60 88 C56 62 70 44 94 36 C98 62 86 80 64 88Z' fill='#B5DB5C'/>
<path d='M54 86 C48 66 40 52 30 42 M63 86 C68 70 76 58 86 48' stroke='#2F4A2C' stroke-width='3' fill='none'/></svg>""").decode()

FONT_DIR = os.environ.get("POPPINS_DIR")
FONT_CSS = "".join(
    f"@font-face {{ font-family: Poppins; font-weight: {w}; src: url('{data_uri(f'{FONT_DIR}/poppins-latin-{w}-normal.woff2', 'font/woff2')}'); }}"
    for w in (400, 500, 700)
) if FONT_DIR else ""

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
{FONT_CSS}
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

def _net(points, links, colors):
    lines = "".join(f'<path d="M{points[a][0]} {points[a][1]} L{points[b][0]} {points[b][1]}" {S2}/>' for a, b in links)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for (x, y, r), c in zip(points, colors))
    return f'<svg viewBox="0 0 300 220">{lines}{dots}</svg>'


ICONS = {
    "graph": _net(
        [(150, 110, 24), (60, 46, 15), (52, 150, 13), (130, 24, 12), (238, 48, 16), (258, 140, 13), (178, 196, 15), (96, 200, 10)],
        [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (2, 7), (4, 5), (1, 3)],
        [RUST, EARTH, LIME, EARTH, LIME, SAGE, LIME, SAGE],
    ),
    "layers": f"""<svg viewBox="0 0 300 220">
      <path d="M150 16 L262 66 L150 116 L38 66 Z" {S}/>
      <path d="M38 110 L150 160 L262 110" {S2}/><path d="M38 154 L150 204 L262 154" {S2}/>
      <circle cx="150" cy="66" r="14" fill="{EARTH}"/>
    </svg>""",
    "cycle": f"""<svg viewBox="0 0 300 220">
      <path d="M232 84 A88 88 0 0 0 72 72 M68 136 A88 88 0 0 0 228 148" {S}/>
      <path d="M74 40 V74 H108 M226 180 V146 H192" {S}/>
      <path d="M150 156 V108 C150 84 172 68 196 68 C196 94 176 108 150 108 M150 124 C150 106 132 94 110 94 C110 114 128 124 150 124" {S2}/>
    </svg>""",
    "screen": f"""<svg viewBox="0 0 300 220">
      <rect x="20" y="26" width="196" height="138" rx="14" {S}/><path d="M84 196 H152 M118 164 V196" {S}/>
      <path d="M44 60 H112 M44 84 H92" {S2}/><rect x="126" y="54" width="64" height="44" rx="8" {S2}/>
      <path d="M44 132 L78 116 L112 126 L146 112 L190 122" stroke="{EARTH}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="210" y="70" width="72" height="130" rx="14" fill="{DARK}" stroke="{LIME}" stroke-width="5"/>
      <path d="M226 100 H266 M226 120 H256" {S2}/><circle cx="246" cy="180" r="5" fill="{LIME}"/>
    </svg>""",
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
    ("01-overview", "01", "Project Overview", "One system for pests, disease and soil.", "camera"),
    ("02-inspiration", "02", "Inspiration", "Three problems, confirmed in four countries.", "globe"),
    ("03-what-makes-it-different", "03", "Why It's Different", "It names the problem, then explains why.", "layers"),
    ("04-what-it-does", "04", "What It Does", "From a photo to one clear next step.", "detect"),
    ("05-plant-graph", "05", "The Plant Graph", "Why it's here, what to do, what's next at risk.", "graph"),
    ("06-how-it-was-built", "06", "How It Was Built", "Two vision models and a graph, live on the web.", "pipeline"),
    ("07-testing-and-results", "07", "Testing &amp; Results", "Checked on real photos and on the live site.", "target"),
    ("08-environmental-impact", "08", "Helping the Planet", "Fewer sprays. Less runoff. Less wasted harvest.", "leafdrop"),
    ("09-built-to-last", "09", "Built to Last", "Who it's for, what it costs and how it grows.", "cycle"),
    ("10-designed-for-the-field", "10", "Made for the Field", "Clear answers for busy people outdoors.", "screen"),
    ("11-challenges", "11", "Challenges", "Tuning until the models told the truth.", "sliders"),
    ("12-accomplishments", "12", "Accomplishments", "A live app that explains itself.", "trophy"),
    ("13-what-i-learned", "13", "What I Learned", "Validate the problem before building the fix.", "bulb"),
    ("14-limitations", "14", "Limitations", "What AURAfarming can't do yet.", "caution"),
    ("15-whats-next", "15", "What's Next", "From prototype to ~10 pilot farms.", "sprout"),
    ("16-run-it-yourself", "16", "Run It Yourself", "Use the live demo, or run it locally.", "terminal"),
]

# Drawn over the existing title banner, next to its last chip and under its text.
HERO_OVERLAY = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
body {{ background: transparent; }}
.chip {{ position: absolute; top: 313px; padding: 6px 16px; border-radius: 999px; font-size: 17px; font-weight: 500;
  background: rgba(181,219,92,.16); border: 1.5px solid rgba(181,219,92,.6); color: #EAF5D5; }}
.live {{ position: absolute; right: 48px; top: 306px; padding: 10px 20px; border-radius: 999px; background: {LIME}; color: {DARK};
  font-size: 18px; font-weight: 700; }}
</style></head><body><span class="chip" style="left:562px">Plant graph</span>
<span class="live">Live at aurafarming-demo.vercel.app</span></body></html>"""

STAT_CARDS = [
    ("3.7M t", "of pesticide active ingredients used on farms in 2022", "FAO"),
    ("~50%", "of fertilizer nitrogen is lost to the air and water, not the crop", "Lassaletta et al., 2014"),
    ("~70%", "of the world's freshwater withdrawals go to agriculture", "FAO"),
    ("20–40%", "of crops are lost to pests and plant disease every year", "FAO"),
]

APP_CARDS = [
    ("102", "pest classes the detector can label, plus 38 leaf classes", "YOLO11 + MobileNetV2"),
    ("110", "sourced links between crops, pests, diseases and next steps", "Plant graph"),
    ("41", "references behind those links, mostly university extensions", "Every link is cited"),
    ("~2 s", "for a leaf diagnosis on the live site, from upload to answer", "Measured on Vercel"),
]

PILLARS = [
    ("Explain", "Every diagnosis comes with causes, next steps and the crops at risk.", "Not just a label"),
    ("Run", "Two vision models and a knowledge graph, live on the web.", "Nothing to install"),
    ("Protect", "Treat only what a scan shows. Leave healthy plants alone.", "Less spray, less waste"),
    ("Guide", "One clear next step, in plain words, on a phone or a laptop.", "No training needed"),
]


def cards_html(title, cards):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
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
<div class="head"><div class="brand"><img src="{LEAF}"><span>AURA<span class="farm">farming</span></span></div><h3>{title}</h3></div>
<div class="cards">
{''.join(f'<div class="card"><div class="n">{n}</div><div class="d">{d}</div><div class="s">{s}</div></div>' for n, d, s in cards)}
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
    print(f"{gif.name}: {gif.stat().st_size // 1024} KB")


def _step(title, text, cls=""):
    return f'<div class="st {cls}"><b>{title}</b><span>{text}</span></div>'


def _lane(name, steps, join='<i>&rarr;</i>'):
    return f'<div class="lane"><div class="nm">{name}</div>' + join.join(steps) + "</div>"


ARCHITECTURE = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BASE_CSS}
body {{ background: #EEF5E8; padding: 34px 48px; color: {DARK}; }}
.brand {{ color: {DARK}; }} .brand .farm {{ color: #5E9A2E; }} .brand h3 {{ font-size: 28px; margin-left: 12px; }}
.lane {{ display: flex; align-items: stretch; gap: 10px; margin-top: 16px; }}
.lane i {{ align-self: center; font-style: normal; font-size: 24px; color: #5E9A2E; }}
.nm {{ width: 96px; align-self: center; font-weight: 700; font-size: 19px; }}
.st {{ flex: 1; background: #fff; border: 1.5px solid #C9DFBE; border-radius: 16px 5px 16px 5px; padding: 12px 14px; }}
.st b {{ display: block; font-size: 17px; line-height: 1.25; }} .st span {{ display: block; font-size: 14px; line-height: 1.35; margin-top: 4px; color: #47603F; }}
.st.k {{ background: {DARK}; border-color: {DARK}; }} .st.k b {{ color: {LIME}; }} .st.k span {{ color: #fff; }}
.st.sim {{ border-style: dashed; border-color: #C79345; }}
.down {{ text-align: center; font-size: 24px; color: #5E9A2E; margin: 10px 0 -6px; }}
</style></head><body>
<div class="brand"><img src="{LEAF}"><span>AURA<span class="farm">farming</span></span><h3>How a photo becomes a next step</h3></div>
{_lane("Pests", [_step("Crop photo", "Shrunk to 1600 px"), _step("Overlapping tiles", "512 px, 20% overlap"), _step("YOLO11", "ONNX Runtime on a CPU"), _step("Merge boxes", "Remove duplicates"), _step("Count and risk", "Low, Moderate, High")])}
{_lane("Disease", [_step("Leaf photo", "One leaf, close up"), _step("MobileNetV2", "Top 3 diagnoses"), _step("Leaf outline", "GrabCut on a small copy"), _step("Color mask", "Share of leaf affected"), _step("Severity", "Minor, Moderate, Severe")])}
{_lane("Soil", [_step("Soil readings", "Simulated for now", "sim"), _step("Five measures", "Moisture, salinity, pH, nitrogen, temperature"), _step("Soil score", "0 to 100")])}
<div class="down">&darr;</div>
{_lane("Graph", [_step("Plant graph, built with Graphify", "73 plant topics and 110 sourced links, joined to your scans and the soil reading", "k"), _step("Why, what to do, what's at risk", "Each fact links to its source. Estimates are marked as estimates.", "k")])}
{_lane("Output", [_step("Dashboard", "One view of the field"), _step("Interactive graph", "Trace any connection"), _step("PDF field report", "Ready to send to an agronomist")], join="")}
</body></html>"""


def render_architecture(browser):
    page = browser.new_page(viewport={"width": 1200, "height": 660}, device_scale_factor=2)
    page.set_content(ARCHITECTURE.replace("var(--w)", "1200px").replace("var(--h)", "660px"))
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / "06b-architecture.png"))
    page.close()


def render_hero(page):
    page.set_viewport_size({"width": 1200, "height": 420})
    page.set_content(HERO_OVERLAY.replace("var(--w)", "1200px").replace("var(--h)", "420px"))
    page.wait_for_timeout(300)
    overlay = FRAMES / "hero.png"
    page.screenshot(path=str(overlay), omit_background=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(HERO_GIF), "-i", str(overlay), "-filter_complex",
         "[0][1]overlay,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle",
         "-loop", "0", str(OUT / "00-aurafarming.gif")],
        check=True,
    )


def main(only=None):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))
        page = browser.new_page(device_scale_factor=1)
        jobs = [
            ("00b-four-ideas", cards_html("Four ideas behind it", PILLARS), 1200, 344),
            ("05b-under-the-hood", cards_html("Under the hood", APP_CARDS), 1200, 344),
            ("08b-by-the-numbers", cards_html("Why it matters", STAT_CARDS), 1200, 344),
        ]
        if not only or any(o in "00-aurafarming" for o in only):
            render_hero(page)
        if not only or any(o in "06b-architecture" for o in only):
            render_architecture(browser)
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
