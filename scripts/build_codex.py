#!/usr/bin/env python3
"""Generate the Illuminated Scientific Codex animated SVG suite (Dark & Light pairs).

Reads live statistics from data/stats.json and approved de-identified cardiac
MRI slices from assets/slices/ (zero PHI, zero local paths). Validates every
generated SVG with ElementTree XML parsing and updates the auto-refreshed
"Recently Updated Work" block in README.md when markers are present.
"""

from __future__ import annotations

import base64
import html
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "stats.json"
ASSETS = ROOT / "assets"
SLICES = ASSETS / "slices"
README = ROOT / "README.md"

SERIF = "'Palatino Linotype', 'Book Antiqua', Georgia, 'Times New Roman', serif"
MONO = "'Cascadia Code', Consolas, 'Courier New', monospace"

PALETTES = {
    "dark": dict(
        bg="#14110E",
        bg2="#1A1612",
        ink="#EFE5D4",
        muted="#AC9C85",
        subtle="#82745F",
        rule="rgba(212,162,76,0.30)",
        hair="rgba(239,229,212,0.14)",
        verm="#E05A47",
        gold="#D4A24C",
        verd="#5BB39F",
        ind="#7B9AC7",
        seal_text="#FBE9E4",
        glow1="rgba(212,162,76,0.09)",
        glow2="rgba(91,179,159,0.07)",
        disc="#181410",
        sheen="#FFE8B5",
    ),
    "light": dict(
        bg="#F6EFE2",
        bg2="#EFE6D6",
        ink="#1D1813",
        muted="#5F5446",
        subtle="#7C6E5D",
        rule="rgba(154,107,22,0.32)",
        hair="rgba(29,24,19,0.14)",
        verm="#B23024",
        gold="#946615",
        verd="#1E6B5C",
        ind="#2C4E7A",
        seal_text="#FFF7F3",
        glow1="rgba(154,107,22,0.09)",
        glow2="rgba(178,48,36,0.05)",
        disc="#F8F2E6",
        sheen="#FFFFFF",
    ),
}

STACK_ITEMS = [
    "Python", "PyTorch", "TensorFlow", "TFLite", "TypeScript", "Next.js",
    "FastAPI", "LangGraph", "RAG", "ESP32", "LoRa", "MQTT", "DICOM", "Typst",
]


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def b64_slice(filename: str) -> str:
    p = SLICES / filename
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def load_stats() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def svg_wrap(w: int, h: int, title: str, desc: str, styles: str, defs: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  <style>
    text {{ font-kerning: normal; }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.48; }}
      50% {{ opacity: 1.0; }}
    }}
    @keyframes flowDash {{
      from {{ stroke-dashoffset: 48; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes flowDashRev {{
      from {{ stroke-dashoffset: 0; }}
      to {{ stroke-dashoffset: 48; }}
    }}
    {styles}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
    }}
  </style>
  <defs>
    {defs}
  </defs>
  {body}
</svg>
"""


def folio_frame(w: int, h: int, p: dict, uid: str, radial: bool = True) -> tuple[str, str]:
    defs = f"""
    <radialGradient id="g1-{uid}" cx="78%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{p['glow1']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2-{uid}" cx="16%" cy="84%" r="48%">
      <stop offset="0%" stop-color="{p['glow2']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="0"/>
    </radialGradient>"""
    bg_layers = f'<rect x="0" y="0" width="{w}" height="{h}" fill="{p["bg"]}"/>'
    if radial:
        bg_layers += (
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#g1-{uid})"/>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#g2-{uid})"/>'
        )
    # Double-ruled manuscript folio margin + subtle corner registration ticks
    bg_layers += f"""
    <rect x="8" y="8" width="{w - 16}" height="{h - 16}" fill="none" stroke="{p['rule']}" stroke-width="1"/>
    <rect x="14" y="14" width="{w - 28}" height="{h - 28}" fill="none" stroke="{p['hair']}" stroke-width="0.7"/>
    <path d="M 8 24 L 8 8 L 24 8 M {w - 24} 8 L {w - 8} 8 L {w - 8} 24 M 8 {h - 24} L 8 {h - 8} L 24 {h - 8} M {w - 24} {h - 8} L {w - 8} {h - 8} L {w - 8} {h - 24}"
          fill="none" stroke="{p['gold']}" stroke-width="1.35" stroke-opacity="0.75"/>"""
    return defs, bg_layers


def wax_seal(cx: float, cy: float, roman: str, p: dict, r: float = 20.0) -> str:
    s = r / 20.0
    return f"""<g transform="translate({cx - 20 * s:.1f},{cy - 20 * s:.1f}) scale({s:.3f})">
      <path d="M20,2 C25,1 28,5 32,7 C36,9 39,14 38,20 C39,26 35,31 30,34 C26,37 22,39 17,37 C11,38 7,34 4,29 C1,24 2,18 3,13 C5,7 10,4 15,3 Z" fill="{p['verm']}" fill-opacity="0.93"/>
      <circle cx="20" cy="20" r="13.5" fill="none" stroke="{p['seal_text']}" stroke-opacity="0.58" stroke-width="0.95"/>
      <text x="20" y="24.2" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="12" font-weight="700" fill="{p['seal_text']}">{esc(roman)}</text>
    </g>"""


def homogeneity_curve(x0: float, y_base: float, w: float, h: float) -> str:
    pts = []
    steps = 80
    for i in range(steps + 1):
        t = i / steps
        u = (t - 0.5) * 2.0
        val = math.exp(-u * u * 5.2) * 0.92 + 0.14 * (math.cos(u * math.pi * 2.6) ** 2) * (1 - abs(u) * 0.5)
        val = max(0.06, min(1.0, val))
        pts.append((x0 + t * w, y_base - val * h))
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


# ---------------------------------------------------------------------------
# 1. HERO — Folio Masthead + Meaningful Software Engineer's Astrolabe + Marquee
# ---------------------------------------------------------------------------

def build_hero(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    uid = f"hero-{mode}"
    w, h = 920, 345
    defs_base, frame = folio_frame(w, h, p, uid)

    # Ring text placed mathematically inside a rotating <g> (zero <textPath> quirks across browsers!)
    ring_phrase = "SOFTWARE ENGINEER  ✦  AI RESEARCHER  ✦  SEECS, NUST  ✦  TUKL R&D LAB  ✦  "
    ring_r = 99
    ring_chars = []
    n_ch = len(ring_phrase)
    for i, ch in enumerate(ring_phrase):
        if ch == " ":
            continue
        ang_deg = (i / n_ch) * 360.0 - 90.0
        rad = math.radians(ang_deg)
        tx = ring_r * math.cos(rad)
        ty = ring_r * math.sin(rad)
        col = p["gold"] if ch == "✦" else p["muted"]
        sz = "9.2" if ch == "✦" else "8.2"
        ring_chars.append(
            f'<text x="{tx:.2f}" y="{ty:.2f}" text-anchor="middle" dominant-baseline="central" '
            f'transform="rotate({ang_deg + 90:.1f} {tx:.2f} {ty:.2f})" '
            f'font-family="{MONO}" font-size="{sz}" font-weight="600" fill="{col}">{esc(ch)}</text>'
        )

    # Counter-rotating compass degree ticks around r=86
    ticks = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r1 = 83
        r2 = 88 if deg % 45 == 0 else 86
        sw = "1.2" if deg % 45 == 0 else "0.7"
        col = p["gold"] if deg % 90 == 0 else p["subtle"]
        ticks.append(
            f'<line x1="{r1*math.cos(rad):.1f}" y1="{r1*math.sin(rad):.1f}" '
            f'x2="{r2*math.cos(rad):.1f}" y2="{r2*math.sin(rad):.1f}" '
            f'stroke="{col}" stroke-width="{sw}" stroke-opacity="0.72"/>'
        )

    # Elliptical orbits for Software Engineer's 3 research domains (SMIL animateMotion nodes)
    # Defined centered at (0, 0) for clean rotation transforms
    orbit1 = "M -74,0 A 74,27 0 1,0 74,0 A 74,27 0 1,0 -74,0 Z"
    orbit2 = "M -74,0 A 74,27 0 1,0 74,0 A 74,27 0 1,0 -74,0 Z"
    orbit3 = "M -28,0 A 28,74 0 1,0 28,0 A 28,74 0 1,0 -28,0 Z"

    # Infinite scrolling stack ribbon — compute exact pixel track width
    sep = f"   ✦   "
    ribbon_text = sep.join(STACK_ITEMS) + sep
    # Approximate advance per character in serif 11.2px
    approx_px = 0.0
    for ch in ribbon_text:
        if ch == "✦":
            approx_px += 12.0
        elif ch == " ":
            approx_px += 4.0
        elif ch.isupper():
            approx_px += 8.6
        else:
            approx_px += 6.2
    track_w = math.ceil(approx_px)

    def make_ribbon_group(x_off: float) -> str:
        # Render with clean tspans so gold stars glow separately
        spans = []
        for idx, item in enumerate(STACK_ITEMS):
            spans.append(f'<tspan fill="{p["muted"]}">{esc(item)}</tspan>')
            spans.append(f'<tspan fill="{p["gold"]}">  ✦  </tspan>')
        return (
            f'<text x="{x_off}" y="309" font-family="{SERIF}" font-size="11.6" letter-spacing="0.4">'
            + "".join(spans)
            + "</text>"
        )

    # Make marquee perfectly seamless via exact width <g> spacing
    track_w = 1180
    # Space items evenly across 1180px so long names like TensorFlow/TypeScript breathe evenly!
    step_x = track_w / len(STACK_ITEMS)
    def make_even_track(x0: float) -> str:
        els = []
        for i, item in enumerate(STACK_ITEMS):
            cx = x0 + i * step_x + step_x * 0.5
            els.append(
                f'<text x="{cx:.1f}" y="310" text-anchor="middle" font-family="{SERIF}" font-size="11.6" fill="{p["muted"]}">{esc(item)}</text>'
                f'<text x="{x0 + (i + 1) * step_x:.1f}" y="310" text-anchor="middle" font-family="{SERIF}" font-size="10" fill="{p["gold"]}">✦</text>'
            )
        return "".join(els)

    defs = defs_base + f"""
    <clipPath id="marq-clip-{mode}">
      <rect x="34" y="292" width="{w - 68}" height="28"/>
    </clipPath>
    <linearGradient id="fadeL-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p['bg']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeR-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p['bg']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{p['bg']}" stop-opacity="1"/>
    </linearGradient>
    <radialGradient id="crest-{mode}" cx="35%" cy="30%" r="70%">
      <stop offset="0%" stop-color="{p['bg2']}"/>
      <stop offset="100%" stop-color="{p['disc']}"/>
    </radialGradient>"""

    styles = f"""
    @keyframes marqScroll-{mode} {{
      from {{ transform: translateX(0px); }}
      to {{ transform: translateX(-{track_w}px); }}
    }}
    .marq-{mode} {{
      animation: marqScroll-{mode} 30s linear infinite;
    }}
    .breathe-{mode} {{
      animation: pulse 4.5s ease-in-out infinite;
    }}"""

    body = f"""{frame}
    <!-- Folio Header Line -->
    <text x="38" y="40" font-family="{MONO}" font-size="8.6" letter-spacing="1.7" fill="{p['subtle']}">FOLIO IV · SCIENTIFIC CODEX</text>
    <text x="460" y="40" text-anchor="middle" font-family="{MONO}" font-size="8.6" letter-spacing="1.7" fill="{p['subtle']}">SEECS, NUST · TUKL R&amp;D LAB</text>
    <text x="{w - 38}" y="40" text-anchor="end" font-family="{MONO}" font-size="8.6" letter-spacing="1.7" fill="{p['subtle']}">UPDATED {esc(stats.get('updated_at', '2026-12-29'))}</text>
    <line x1="38" y1="50" x2="{w - 38}" y2="50" stroke="{p['rule']}" stroke-width="0.9"/>

    <!-- Left Nameplate & Thesis -->
    <text x="38" y="88" font-family="{SERIF}" font-style="italic" font-size="14.5" fill="{p['verm']}">A Portfolio &amp; Field Notebook of</text>
    <text x="38" y="138" font-family="{SERIF}" font-size="47" font-weight="700" letter-spacing="-0.6" fill="{p['ink']}">Mohammad</text>
    <text x="38" y="186" font-family="{SERIF}" font-size="47" font-weight="700" letter-spacing="-0.6" fill="{p['ink']}">Taimoor Asad</text>
    <rect x="38" y="203" width="84" height="2" fill="{p['verm']}"/>
    <text x="38" y="226" font-family="{SERIF}" font-style="italic" font-size="13.8" fill="{p['muted']}">“I build checkable, provenance-aware AI prototypes — where evidence,</text>
    <text x="38" y="245" font-family="{SERIF}" font-style="italic" font-size="13.8" fill="{p['muted']}">uncertainty, and known limits remain visible beside every prediction.”</text>
    <text x="38" y="270" font-family="{MONO}" font-size="9.2" fill="{p['subtle']}">B.S. Software Engineering (exp. Jun 2027) · Preparing M.Sc. Data Eng. &amp; AI</text>

    <!-- Right: THE SOFTWARE ENGINEER'S ASTROLABE -->
    <g transform="translate(744, 165)">
      <!-- Subtle ambient brass halo -->
      <circle cx="0" cy="0" r="108" fill="none" stroke="{p['gold']}" stroke-opacity="0.22" stroke-width="0.9"/>
      <circle cx="0" cy="0" r="90" fill="none" stroke="{p['hair']}" stroke-width="0.8"/>

      <!-- Slowly rotating outer role ring (SOFTWARE ENGINEER · AI RESEARCHER · SEECS · TUKL) -->
      <g>
        {''.join(ring_chars)}
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="44s" repeatCount="indefinite"/>
      </g>

      <!-- Counter-rotating dashed degree bezel -->
      <g>
        <circle cx="0" cy="0" r="82" fill="none" stroke="{p['gold']}" stroke-opacity="0.40" stroke-dasharray="3 6" stroke-width="0.9"/>
        {''.join(ticks)}
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="34s" repeatCount="indefinite"/>
      </g>

      <!-- Brass draftsman caliper legs (gently oscillating around top hinge jewel) -->
      <g transform="translate(0, -76)">
        <g>
          <line x1="0" y1="0" x2="-34" y2="148" stroke="{p['ink']}" stroke-opacity="0.40" stroke-width="1.2"/>
          <animateTransform attributeName="transform" type="rotate" values="-4;4;-4" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"/>
        </g>
        <g>
          <line x1="0" y1="0" x2="34" y2="148" stroke="{p['ink']}" stroke-opacity="0.40" stroke-width="1.2"/>
          <animateTransform attributeName="transform" type="rotate" values="4;-4;4" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"/>
        </g>
        <circle cx="0" cy="0" r="5" fill="{p['bg']}" stroke="{p['gold']}" stroke-width="1.6"/>
        <circle cx="0" cy="0" r="2" fill="{p['verm']}" class="breathe-{mode}"/>
      </g>

      <!-- 3 Tilted Domain Orbits with SMIL animateMotion glowing beads -->
      <g transform="rotate(-24)">
        <path id="orbA-{mode}" d="{orbit1}" fill="none" stroke="{p['ind']}" stroke-opacity="0.58" stroke-width="1.15"/>
        <circle r="3.4" fill="{p['ind']}">
          <animateMotion dur="9s" repeatCount="indefinite"><mpath href="#orbA-{mode}"/></animateMotion>
        </circle>
        <circle r="6.8" fill="{p['ind']}" fill-opacity="0.22">
          <animateMotion dur="9s" repeatCount="indefinite"><mpath href="#orbA-{mode}"/></animateMotion>
        </circle>
      </g>
      <g transform="rotate(32)">
        <path id="orbB-{mode}" d="{orbit2}" fill="none" stroke="{p['verd']}" stroke-opacity="0.58" stroke-width="1.15"/>
        <circle r="3.4" fill="{p['verd']}">
          <animateMotion dur="11.5s" repeatCount="indefinite" begin="-3s"><mpath href="#orbB-{mode}"/></animateMotion>
        </circle>
      </g>
      <g transform="rotate(-12)">
        <path id="orbC-{mode}" d="{orbit3}" fill="none" stroke="{p['verm']}" stroke-opacity="0.52" stroke-width="1.05"/>
        <circle r="3.1" fill="{p['verm']}">
          <animateMotion dur="13s" repeatCount="indefinite" begin="-6s"><mpath href="#orbC-{mode}"/></animateMotion>
        </circle>
      </g>

      <!-- Central Static Engraved Medallion: SOFTWARE ENGINEER -->
      <circle cx="0" cy="0" r="51" fill="url(#crest-{mode})" stroke="{p['gold']}" stroke-width="1.5"/>
      <circle cx="0" cy="0" r="46" fill="none" stroke="{p['rule']}" stroke-dasharray="2 3" stroke-width="0.9"/>
      <circle cx="0" cy="-29" r="2.2" fill="{p['verm']}" class="breathe-{mode}"/>
      <text x="0" y="-7" text-anchor="middle" font-family="{SERIF}" font-size="11.4" font-weight="700" letter-spacing="1.2" fill="{p['ink']}">SOFTWARE</text>
      <text x="0" y="9" text-anchor="middle" font-family="{SERIF}" font-size="11.8" font-weight="700" letter-spacing="1.1" fill="{p['verm']}">ENGINEER</text>
      <line x1="-24" y1="16" x2="24" y2="16" stroke="{p['gold']}" stroke-opacity="0.6" stroke-width="0.8"/>
      <text x="0" y="27" text-anchor="middle" font-family="{MONO}" font-size="6.4" letter-spacing="0.2" fill="{p['muted']}">&amp; AI · B.S. SE '27</text>

      <!-- Caption -->
      <text x="0" y="120" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="9.2" fill="{p['subtle']}">Fig. 0 — Software Engineer's Astrolabe</text>
    </g>

    <!-- Bottom Infinite Scrolling Calligraphic Stack Ribbon -->
    <line x1="38" y1="291" x2="{w - 38}" y2="291" stroke="{p['rule']}" stroke-width="0.9"/>
    <g clip-path="url(#marq-clip-{mode})">
      <g class="marq-{mode}">
        {make_even_track(0)}
        {make_even_track(track_w)}
      </g>
    </g>
    <rect x="34" y="292" width="60" height="28" fill="url(#fadeL-{mode})"/>
    <rect x="{w - 94}" y="292" width="60" height="28" fill="url(#fadeR-{mode})"/>
    <line x1="38" y1="321" x2="{w - 38}" y2="321" stroke="{p['rule']}" stroke-width="0.9"/>
    """
    return svg_wrap(
        w, h,
        "Mohammad Taimoor Asad — Illuminated Scientific Codex",
        "Animated folio masthead with Software Engineer's Astrolabe and scrolling technical stack ribbon.",
        styles, defs, body,
    )


# ---------------------------------------------------------------------------
# 2. AT A GLANCE — Astrolabe Stats Dial + Botanical Research Tree
# ---------------------------------------------------------------------------

def build_glance(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    uid = f"glance-{mode}"
    w, h = 920, 266
    defs_base, frame = folio_frame(w, h, p, uid)

    repos = stats.get("public_repos", 20)
    contribs = stats.get("contributions_total", 200)
    collab = stats.get("collab_repos", 6)
    joined = stats.get("joined", "Jun '23")
    langs = stats.get("languages") or [
        {"name": "TypeScript", "pct": 57.2},
        {"name": "JavaScript", "pct": 21.0},
        {"name": "Python", "pct": 10.9},
        {"name": "Java", "pct": 9.7},
        {"name": "C/C++", "pct": 1.2},
    ]
    lcols = [p["ind"], p["gold"], p["verd"], p["verm"], p["ink"]]

    # Vernier scale bar (x=46..450, total=404px)
    v_rects = []
    vx = 46.0
    for i, lg in enumerate(langs[:5]):
        seg_w = max(4.0, 404.0 * lg["pct"] / 100.0 - 1.5)
        v_rects.append(f'<rect x="{vx:.1f}" y="216" width="{seg_w:.1f}" height="5.5" rx="1" fill="{lcols[i % 5]}"/>')
        vx += seg_w + 1.5
    lang_summary = " · ".join(f"{lg['name']} {lg['pct']}%" for lg in langs[:5])

    # Botanical research tree branches (right side, shifted down +22px, labels cleanly spaced)
    branches = [
        ("M 532 212 Q 540 156 566 128 Q 590 100 620 80 Q 650 64 686 62", p["ind"], "FreqScout Studio", "in progress", 0.0),
        ("M 532 212 Q 540 156 566 128 Q 590 100 620 80 Q 650 92 686 98", p["ind"], "ADRE-CXR", "collab", 1.1),
        ("M 532 212 Q 550 162 604 138 Q 648 128 686 134", p["verm"], "Cure or Cause?", "ms. in prep", 2.2),
        ("M 532 212 Q 564 186 628 174 Q 658 166 686 170", p["verd"], "Smart Irrigation", "completed", 3.3),
        ("M 532 212 Q 566 196 628 200 Q 658 202 686 206", p["gold"], "Solar PV Faults", "completed", 4.4),
    ]
    br_svg = []
    for idx, (d, col, label, st, delay) in enumerate(branches):
        y_end = [62, 98, 134, 170, 206][idx]
        br_svg.append(
            f'<path id="br-{mode}-{idx}" d="{d}" fill="none" stroke="{col}" stroke-opacity="0.72" stroke-width="{2.0 if idx in (0,2,3) else 1.4}" stroke-linecap="round"/>'
            f'<ellipse cx="692" cy="{y_end}" rx="6.5" ry="3.2" transform="rotate({-10 if idx%2==0 else 8} 692 {y_end})" fill="{col}"/>'
            f'<circle r="3.1" fill="{col}">'
            f'  <animateMotion dur="5.8s" begin="{delay}s" repeatCount="indefinite"><mpath href="#br-{mode}-{idx}"/></animateMotion>'
            f'  <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="5.8s" begin="{delay}s" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="706" y="{y_end + 4}" font-family="{SERIF}" font-size="12.2" font-weight="{700 if idx in (0,2,3) else 400}" font-style="{ "italic" if idx in (1,4) else "normal" }" fill="{p["ink"] if idx in (0,2,3) else p["muted"]}">{esc(label)}</text>'
            f'<text x="884" y="{y_end + 3.5}" text-anchor="end" font-family="{MONO}" font-size="7.6" fill="{col}">{esc(st)}</text>'
        )

    styles = f"""
    @keyframes nodeGlow-{mode} {{
      0%, 100% {{ r: 4.6; opacity: 0.78; }}
      50% {{ r: 6.4; opacity: 1.0; }}
    }}
    .nd-{mode} {{ animation: nodeGlow-{mode} 3.6s ease-in-out infinite; }}"""

    body = f"""{frame}
    <!-- Section Title (cleanly above astrolabe dial labels!) -->
    <text x="42" y="34" font-family="{MONO}" font-size="8.2" letter-spacing="1.6" fill="{p['gold']}">AT A GLANCE · ASTROLABE LEDGER</text>
    <text x="514" y="34" font-family="{MONO}" font-size="8.2" letter-spacing="1.6" fill="{p['gold']}">BOTANICAL RESEARCH TREE</text>
    <line x1="42" y1="43" x2="466" y2="43" stroke="{p['hair']}" stroke-width="0.7"/>
    <line x1="514" y1="43" x2="884" y2="43" stroke="{p['hair']}" stroke-width="0.7"/>

    <!-- Left: Semicircular Astrolabe Stats Dial (all labels cleanly below header & outside arc) -->
    <path d="M 52 198 A 196 104 0 0 1 444 198" fill="none" stroke="{p['gold']}" stroke-width="1.5"/>
    <path d="M 76 198 A 172 84 0 0 1 420 198" fill="none" stroke="{p['hair']}" stroke-dasharray="3 5" stroke-width="1"/>
    <line x1="38" y1="198" x2="458" y2="198" stroke="{p['ink']}" stroke-opacity="0.45" stroke-width="1"/>

    <!-- Gently sweeping brass astrolabe needle -->
    <g transform="translate(248, 198)">
      <g>
        <line x1="0" y1="0" x2="0" y2="-90" stroke="{p['gold']}" stroke-opacity="0.55" stroke-width="1.3" stroke-dasharray="3 3"/>
        <circle cx="0" cy="-90" r="2.8" fill="{p['gold']}"/>
        <animateTransform attributeName="transform" type="rotate" values="-62;62;-62" dur="12s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
      </g>
    </g>

    <!-- 4 Celestial Stat Needles -->
    <line x1="248" y1="198" x2="108" y2="130" stroke="{p['verd']}" stroke-width="1.3" stroke-dasharray="2 3"/>
    <circle cx="108" cy="130" r="5" fill="{p['verd']}" class="nd-{mode}"/>
    <text x="80" y="114" text-anchor="middle" font-family="{SERIF}" font-size="25" font-weight="700" fill="{p['ink']}">{esc(repos)}</text>
    <text x="80" y="90" text-anchor="middle" font-family="{MONO}" font-size="7.8" letter-spacing="0.8" fill="{p['subtle']}">PUBLIC REPOS</text>

    <line x1="248" y1="198" x2="196" y2="100" stroke="{p['verm']}" stroke-width="1.5"/>
    <circle cx="196" cy="100" r="5.4" fill="{p['verm']}" class="nd-{mode}" style="animation-delay:-1s;"/>
    <text x="192" y="83" text-anchor="middle" font-family="{SERIF}" font-size="24" font-weight="700" fill="{p['verm']}">{esc(contribs)}</text>
    <text x="192" y="61" text-anchor="middle" font-family="{MONO}" font-size="7.8" letter-spacing="0.8" fill="{p['subtle']}">CONTRIBS/YR</text>

    <line x1="248" y1="198" x2="314" y2="105" stroke="{p['ind']}" stroke-width="1.3" stroke-dasharray="2 3"/>
    <circle cx="314" cy="105" r="5" fill="{p['ind']}" class="nd-{mode}" style="animation-delay:-2s;"/>
    <text x="328" y="85" text-anchor="middle" font-family="{SERIF}" font-size="24" font-weight="700" fill="{p['ink']}">{esc(collab)}</text>
    <text x="328" y="63" text-anchor="middle" font-family="{MONO}" font-size="7.8" letter-spacing="0.8" fill="{p['subtle']}">COLLAB REPOS</text>

    <line x1="248" y1="198" x2="394" y2="136" stroke="{p['gold']}" stroke-width="1.3"/>
    <circle cx="394" cy="136" r="5" fill="{p['gold']}" class="nd-{mode}" style="animation-delay:-2.7s;"/>
    <text x="424" y="120" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="16" font-weight="700" fill="{p['gold']}">{esc(joined)}</text>
    <text x="424" y="99" text-anchor="middle" font-family="{MONO}" font-size="7.6" letter-spacing="0.8" fill="{p['subtle']}">JOINED</text>

    <circle cx="248" cy="198" r="7.5" fill="{p['bg']}" stroke="{p['gold']}" stroke-width="1.6"/>
    <circle cx="248" cy="198" r="2.5" fill="{p['verm']}"/>

    <!-- Vernier Language Scale + Sliding Cursor -->
    {''.join(v_rects)}
    <rect x="46" y="213" width="2" height="11.5" fill="{p['ink']}">
      <animate attributeName="x" values="46;448;46" dur="14s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
    </rect>
    <text x="248" y="241" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{p['muted']}">{esc(lang_summary)}</text>

    <!-- Center vertical folio rule -->
    <line x1="486" y1="28" x2="486" y2="242" stroke="{p['rule']}" stroke-width="0.9"/>

    <!-- Right: Botanical Research Tree with animated sap pulses -->
    <path d="M 532 216 Q 538 160 566 128" fill="none" stroke="{p['ink']}" stroke-width="3.6" stroke-linecap="round"/>
    {''.join(br_svg)}
    <circle cx="532" cy="216" r="5" fill="{p['bg']}" stroke="{p['gold']}" stroke-width="1.6"/>
    <circle cx="532" cy="216" r="2.1" fill="{p['verm']}"/>
    <text x="514" y="241" font-family="{SERIF}" font-style="italic" font-size="10.2" fill="{p['subtle']}">Radix: Checkable, Provenance-Aware AI</text>
    """
    return svg_wrap(
        w, h,
        "At a glance — GitHub stats dial and research tree",
        f"{repos} public repos, {contribs} contributions in the last year, {collab} collaborative repos, joined {joined}.",
        styles, defs_base, body,
    )


# ---------------------------------------------------------------------------
# 3. PLATE I — FreqScout Studio (Real De-Identified MRI in Brass Loupes)
# ---------------------------------------------------------------------------

def build_plate_1(mode: str, mri_neg: str, mri_zero: str, mri_pos: str) -> str:
    p = PALETTES[mode]
    uid = f"p1-{mode}"
    w, h = 920, 345
    defs_base, frame = folio_frame(w, h, p, uid)

    defs = defs_base + f"""
    <clipPath id="loupeL-{mode}"><circle cx="96" cy="160" r="46"/></clipPath>
    <clipPath id="loupeC-{mode}"><circle cx="256" cy="154" r="64"/></clipPath>
    <clipPath id="loupeR-{mode}"><circle cx="416" cy="160" r="46"/></clipPath>"""

    hc_d = homogeneity_curve(526, 212, 350, 56)

    # 7 weighted SSE stages (exact from FreqScout code!)
    stages = [
        ("01 DICOM", "5%", p["ind"], 54),
        ("02 LV/MYO/RV", "82%", p["verm"], 186),
        ("03 BFM", "5%", p["gold"], 74),
        ("04 Neural", "2%", p["ind"], 76),
        ("05 Vote", "1%", p["verd"], 66),
        ("06 LLM", "3%", p["verm"], 72),
        ("07 Report", "2%", p["verd"], 88),
    ]
    st_svg = []
    sx = 44.0
    gap = 34.0
    for i, (name, pct, col, sw) in enumerate(stages):
        st_svg.append(
            f'<rect x="{sx:.1f}" y="276" width="{sw}" height="28" rx="3" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.72" stroke-width="1"/>'
            f'<text x="{sx + sw/2:.1f}" y="289" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="700" fill="{col}">{esc(pct)}</text>'
            f'<text x="{sx + sw/2:.1f}" y="300" text-anchor="middle" font-family="{MONO}" font-size="7.1" fill="{p["muted"]}">{esc(name)}</text>'
        )
        if i < len(stages) - 1:
            nx = sx + sw + gap
            st_svg.append(
                f'<line x1="{sx + sw + 3:.1f}" y1="290" x2="{nx - 3:.1f}" y2="290" stroke="{col}" stroke-width="1.2" stroke-dasharray="3 3" style="animation: flowDash 1.6s linear infinite;"/>'
            )
        sx += sw + gap

    styles = f"""
    @keyframes scanLock-{mode} {{
      0%, 100% {{ transform: scale(1); opacity: 0.45; }}
      50% {{ transform: scale(1.06); opacity: 0.95; }}
    }}
    @keyframes progressSweep-{mode} {{
      0% {{ width: 0px; }}
      88% {{ width: 840px; }}
      100% {{ width: 840px; }}
    }}
    .prog-{mode} {{ animation: progressSweep-{mode} 9s ease-in-out infinite; }}"""

    body = f"""{frame}
    <!-- Header with Vermilion Wax Seal I -->
    {wax_seal(60, 48, "I", p, r=21)}
    <text x="92" y="40" font-family="{MONO}" font-size="8.4" letter-spacing="1.6" fill="{p['verm']}">PLATE I · IN PROGRESS · 3.0T bSSFP · LOCAL ZERO-PHI STUDIO</text>
    <text x="92" y="62" font-family="{SERIF}" font-size="24" font-weight="700" fill="{p['ink']}">FreqScout Studio <tspan font-style="italic" font-weight="400" font-size="15.5" fill="{p['muted']}">— auditable cardiac MRI RF offset selection</tspan></text>
    <line x1="38" y1="78" x2="{w - 38}" y2="78" stroke="{p['hair']}" stroke-width="0.9"/>

    <!-- Brass Loupe Handles -->
    <line x1="63" y1="193" x2="36" y2="226" stroke="{p['gold']}" stroke-width="6.5" stroke-linecap="round"/>
    <line x1="302" y1="201" x2="332" y2="236" stroke="{p['gold']}" stroke-width="8" stroke-linecap="round"/>
    <line x1="449" y1="193" x2="476" y2="226" stroke="{p['gold']}" stroke-width="6.5" stroke-linecap="round"/>

    <!-- REAL DE-IDENTIFIED MRI SLICES INSIDE BRASS LOUPES -->
    <image href="{mri_neg}" x="50" y="114" width="92" height="92" clip-path="url(#loupeL-{mode})" preserveAspectRatio="xMidYMid slice"/>
    <circle cx="96" cy="160" r="47" fill="none" stroke="{p['gold']}" stroke-width="3.6"/>

    <image href="{mri_zero}" x="192" y="90" width="128" height="128" clip-path="url(#loupeC-{mode})" preserveAspectRatio="xMidYMid slice"/>
    <circle cx="256" cy="154" r="65.5" fill="none" stroke="{p['verm']}" stroke-width="4.2"/>
    <!-- Rotating optical reticle around 0 Hz optimal loupe -->
    <g transform="translate(256, 154)">
      <circle cx="0" cy="0" r="73" fill="none" stroke="{p['gold']}" stroke-dasharray="5 9" stroke-width="1.3">
        <animate attributeName="stroke-opacity" values="0.35;0.95;0.35" dur="3.8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="73" fill="none" stroke="{p['verm']}" stroke-opacity="0.45" stroke-dasharray="18 110" stroke-width="2.4">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="10s" repeatCount="indefinite"/>
      </circle>
    </g>

    <image href="{mri_pos}" x="370" y="114" width="92" height="92" clip-path="url(#loupeR-{mode})" preserveAspectRatio="xMidYMid slice"/>
    <circle cx="416" cy="160" r="47" fill="none" stroke="{p['gold']}" stroke-width="3.6"/>

    <!-- Draftsman loupe scan beacon gliding across -100 -> 0 -> +100 -> 0 -->
    <circle cx="96" cy="160" r="4.5" fill="{p['gold']}" stroke="{p['bg']}" stroke-width="1.2">
      <animate attributeName="cx" values="96;256;416;256" dur="9s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1"/>
      <animate attributeName="cy" values="105;79;105;79" dur="9s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1"/>
    </circle>

    <!-- Loupe Marginalia -->
    <text x="96" y="229" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11" fill="{p['muted']}">−100 Hz band</text>
    <text x="256" y="246" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="12.5" font-weight="700" fill="{p['verm']}">0 Hz · optimal consensus lumen</text>
    <text x="416" y="229" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11" fill="{p['muted']}">+100 Hz band</text>
    <text x="256" y="261" text-anchor="middle" font-family="{MONO}" font-size="7.4" fill="{p['subtle']}">Real de-identified cardiac slices · zero PHI leaves machine</text>

    <!-- Right Editorial Synopsis + Animated Homogeneity Curve -->
    <text x="526" y="106" font-family="{SERIF}" font-size="12.6" fill="{p['muted']}">Next.js 15 streams seven weighted stages via</text>
    <text x="526" y="123" font-family="{MONO}" font-size="10.2" fill="{p['ink']}">/api/studio/stream <tspan font-family="{SERIF}" font-size="12.2" fill="{p['muted']}">into a 7-block faithfulness</tspan></text>
    <text x="526" y="140" font-family="{SERIF}" font-size="12.6" fill="{p['muted']}">report with visible uncertainty &amp; limits (.md/.pdf).</text>

    <line x1="526" y1="212" x2="876" y2="212" stroke="{p['rule']}" stroke-width="1"/>
    <path d="{hc_d}" id="hc-{mode}" fill="none" stroke="{p['verm']}" stroke-width="2"/>
    <line x1="701" y1="156" x2="701" y2="212" stroke="{p['gold']}" stroke-dasharray="2 3" stroke-width="1"/>
    <circle r="4.5" fill="{p['verm']}" stroke="{p['bg']}" stroke-width="1.4">
      <animateMotion dur="6.5s" repeatCount="indefinite" keyPoints="0;0.5;1;0.5;0" keyTimes="0;0.28;0.5;0.78;1" calcMode="linear">
        <mpath href="#hc-{mode}"/>
      </animateMotion>
    </circle>
    <text x="526" y="226" font-family="{MONO}" font-size="7.8" fill="{p['subtle']}">−150 Hz</text>
    <text x="701" y="226" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="9.6" fill="{p['verm']}">0 Hz peak (schematic curve)</text>
    <text x="876" y="226" text-anchor="end" font-family="{MONO}" font-size="7.8" fill="{p['subtle']}">+150 Hz</text>

    <!-- 7-Stage Weighted SSE Pipeline Bar -->
    {''.join(st_svg)}

    <!-- Calm Bottom Progress Sweep -->
    <rect x="40" y="320" width="840" height="2.4" fill="{p['hair']}"/>
    <rect x="40" y="320" width="0" height="2.4" fill="{p['verm']}" class="prog-{mode}"/>
    """
    return svg_wrap(
        w, h,
        "Plate I — FreqScout Studio animated MRI explainer",
        "Three real de-identified cardiac MRI slices in brass loupes with rotating 0 Hz reticle, homogeneity curve scanner, and 7-stage SSE pipeline.",
        styles, defs, body,
    )


# ---------------------------------------------------------------------------
# 4. PLATE II — Cure or Cause? (Animated Apothecary Balance Scale)
# ---------------------------------------------------------------------------

def build_plate_2(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"p2-{mode}"
    w, h = 920, 310
    defs_base, frame = folio_frame(w, h, p, uid)

    styles = f"""
    .auditDash-{mode} {{ animation: flowDash 2.2s linear infinite; }}"""

    # Physics-true rocking balance: pivot at (460, 108), beam half-length=255
    # Tilt left down by ~4deg..7.5deg..4deg (benefit outweighs harm visually, yet polarity-blind models conflate!)
    body = f"""{frame}
    {wax_seal(60, 48, "II", p, r=21)}
    <text x="92" y="40" font-family="{MONO}" font-size="8.4" letter-spacing="1.6" fill="{p['verm']}">PLATE II · COLLABORATIVE · MS. IN PREP · dmunish/deep-learning · 5 COMMITS</text>
    <text x="92" y="62" font-family="{SERIF}" font-size="24" font-weight="700" fill="{p['ink']}">Cure or Cause? <tspan font-style="italic" font-weight="400" font-size="15.5" fill="{p['muted']}">— weighing polarity blindness in drug repurposing</tspan></text>
    <line x1="38" y1="78" x2="{w - 38}" y2="78" stroke="{p['hair']}" stroke-width="0.9"/>

    <text x="460" y="96" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="11.2" fill="{p['muted']}">Polarity-blind KG models risk ranking contraindications beside true treatments</text>

    <!-- Static Brass Pedestal -->
    <path d="M 412 246 L 508 246 M 430 246 L 460 112 L 490 246" fill="none" stroke="{p['ink']}" stroke-width="1.9"/>
    <circle cx="460" cy="112" r="7" fill="{p['bg']}" stroke="{p['gold']}" stroke-width="1.8"/>
    <circle cx="460" cy="112" r="2.6" fill="{p['verm']}"/>

    <!-- Gently Rocking Beam + Counter-Rotating Vertical Hanging Pans -->
    <g transform="translate(460, 112)">
      <g>
        <animateTransform attributeName="transform" type="rotate" values="-3.8;-7.2;-3.8" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
        <line x1="-255" y1="0" x2="255" y2="0" stroke="{p['gold']}" stroke-width="2.9" stroke-linecap="round"/>
        <circle cx="-255" cy="0" r="3.6" fill="{p['gold']}"/>
        <circle cx="255" cy="0" r="3.6" fill="{p['gold']}"/>

        <!-- LEFT PAN (Benefit Pairs: counter-rotate to stay perfectly vertical!) -->
        <g transform="translate(-255, 0)">
          <g>
            <animateTransform attributeName="transform" type="rotate" values="3.8;7.2;3.8" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
            <line x1="0" y1="0" x2="-54" y2="62" stroke="{p['ink']}" stroke-opacity="0.58" stroke-width="1.1"/>
            <line x1="0" y1="0" x2="54" y2="62" stroke="{p['ink']}" stroke-opacity="0.58" stroke-width="1.1"/>
            <path d="M -64 62 Q 0 84 64 62" fill="{p['verd']}" fill-opacity="0.18" stroke="{p['verd']}" stroke-width="2"/>
            <circle cx="-24" cy="54" r="11" fill="{p['verd']}" fill-opacity="0.72"/>
            <circle cx="0" cy="50" r="14" fill="{p['verd']}">
              <animate attributeName="opacity" values="0.82;1;0.82" dur="4s" repeatCount="indefinite"/>
            </circle>
            <circle cx="26" cy="55" r="9.5" fill="{p['verd']}" fill-opacity="0.58"/>
            <text x="0" y="96" text-anchor="middle" font-family="{SERIF}" font-size="16" font-weight="700" fill="{p['verd']}">57,835 Benefit</text>
            <text x="0" y="110" text-anchor="middle" font-family="{MONO}" font-size="7.8" fill="{p['subtle']}">OptimusKG v3.2 positives</text>
          </g>
        </g>

        <!-- RIGHT PAN (3-Tier Harm: counter-rotate to stay perfectly vertical!) -->
        <g transform="translate(255, 0)">
          <g>
            <animateTransform attributeName="transform" type="rotate" values="3.8;7.2;3.8" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
            <line x1="0" y1="0" x2="-58" y2="62" stroke="{p['ink']}" stroke-opacity="0.58" stroke-width="1.1"/>
            <line x1="0" y1="0" x2="58" y2="62" stroke="{p['ink']}" stroke-opacity="0.58" stroke-width="1.1"/>
            <path d="M -68 62 Q 0 84 68 62" fill="{p['verm']}" fill-opacity="0.16" stroke="{p['verm']}" stroke-width="2"/>
            <circle cx="-30" cy="53" r="11.5" fill="{p['verm']}">
              <animate attributeName="opacity" values="0.75;1;0.75" dur="3.4s" repeatCount="indefinite"/>
            </circle>
            <circle cx="0" cy="49" r="14.5" fill="{p['gold']}" fill-opacity="0.88"/>
            <circle cx="30" cy="55" r="7.5" fill="{p['ind']}"/>
            <text x="0" y="96" text-anchor="middle" font-family="{SERIF}" font-size="14" font-weight="700" fill="{p['verm']}">11,379 T1 · 35,283 T2 · 936 T3</text>
            <text x="0" y="110" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="10.8" fill="{p['muted']}">Contraindications · safety flags · phenocopies</text>
          </g>
        </g>
      </g>
    </g>

    <!-- Bottom Draftsman Audit Flow -->
    <line x1="58" y1="274" x2="862" y2="274" stroke="{p['gold']}" stroke-opacity="0.5" stroke-dasharray="5 5" stroke-width="1.1" class="auditDash-{mode}"/>
    <circle cx="58" cy="274" r="3.4" fill="{p['verm']}">
      <animate attributeName="cx" values="58;862" dur="9s" repeatCount="indefinite"/>
    </circle>
    <text x="135" y="290" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{p['muted']}">Morgan r2 Tanimoto ≥ 0.60</text>
    <text x="355" y="290" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{p['verd']}">6/6 leakage checks passed</text>
    <text x="570" y="290" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{p['muted']}">1,556 degree-matched pairs</text>
    <text x="778" y="290" text-anchor="middle" font-family="{MONO}" font-size="8.2" fill="{p['ind']}">S1–S5 · TxGNN · RotatE · Qwen3-8B</text>
    """
    return svg_wrap(
        w, h,
        "Plate II — Cure or Cause? animated apothecary balance scale",
        "Animated apothecary balance scale weighing 57,835 OptimusKG benefit pairs against 11,379 T1 contraindications, 35,283 T2 safety-flagged targets, and 936 T3 phenocopies.",
        styles, defs_base, body,
    )


# ---------------------------------------------------------------------------
# 5. PLATE III — Smart Irrigation Edge AI (LoRa Waves & Soil Cross-Section)
# ---------------------------------------------------------------------------

def build_plate_3(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"p3-{mode}"
    w, h = 920, 275
    defs_base, frame = folio_frame(w, h, p, uid)

    styles = f"""
    @keyframes loraPulse-{mode} {{
      0% {{ opacity: 0.92; stroke-width: 1.8; }}
      100% {{ opacity: 0.0; stroke-width: 0.6; }}
    }}
    @keyframes tier1-{mode} {{
      0%, 28% {{ opacity: 1; }} 34%, 100% {{ opacity: 0.42; }}
    }}
    @keyframes tier2-{mode} {{
      0%, 32% {{ opacity: 0.42; }} 36%, 62% {{ opacity: 1; }} 68%, 100% {{ opacity: 0.42; }}
    }}
    @keyframes tier3-{mode} {{
      0%, 66% {{ opacity: 0.42; }} 70%, 96% {{ opacity: 1; }} 100% {{ opacity: 0.42; }}
    }}
    @keyframes int8Shrink-{mode} {{
      0%, 20% {{ width: 252px; fill: {p['gold']}; }}
      55%, 88% {{ width: 65px; fill: {p['verd']}; }}
      100% {{ width: 252px; fill: {p['gold']}; }}
    }}
    .lp1-{mode} {{ animation: loraPulse-{mode} 3.6s ease-out infinite; }}
    .lp2-{mode} {{ animation: loraPulse-{mode} 3.6s ease-out infinite 1.2s; }}
    .lp3-{mode} {{ animation: loraPulse-{mode} 3.6s ease-out infinite 2.4s; }}
    .t1-{mode} {{ animation: tier1-{mode} 9s ease-in-out infinite; }}
    .t2-{mode} {{ animation: tier2-{mode} 9s ease-in-out infinite; }}
    .t3-{mode} {{ animation: tier3-{mode} 9s ease-in-out infinite; }}
    .qbar-{mode} {{ animation: int8Shrink-{mode} 7.5s ease-in-out infinite; }}"""

    pkt_path = "M 92 122 Q 218 76 346 116"

    body = f"""{frame}
    {wax_seal(60, 48, "III", p, r=21)}
    <text x="92" y="40" font-family="{MONO}" font-size="8.4" letter-spacing="1.6" fill="{p['verm']}">PLATE III · COMPLETED · TEAM · ESP32 · LoRa SX1278</text>
    <text x="92" y="62" font-family="{SERIF}" font-size="24" font-weight="700" fill="{p['ink']}">Smart Irrigation Edge AI <tspan font-style="italic" font-weight="400" font-size="15.5" fill="{p['muted']}">— INT8 soil-moisture forecasting &amp; fallback safety</tspan></text>
    <line x1="38" y1="78" x2="{w - 38}" y2="78" stroke="{p['hair']}" stroke-width="0.9"/>

    <!-- Left: Botanical Soil Cross-Section + LoRa Radio Arcs -->
    <line x1="92" y1="184" x2="92" y2="122" stroke="{p['ink']}" stroke-width="2"/>
    <circle cx="92" cy="122" r="4" fill="{p['verm']}"/>
    <!-- Staggered expanding 433 MHz LoRa wave arcs -->
    <path d="M 92 106 A 16 16 0 0 1 108 122" fill="none" stroke="{p['verm']}" class="lp1-{mode}"/>
    <path d="M 92 94 A 28 28 0 0 1 120 122" fill="none" stroke="{p['verm']}" class="lp2-{mode}"/>
    <path d="M 92 82 A 40 40 0 0 1 132 122" fill="none" stroke="{p['verm']}" class="lp3-{mode}"/>

    <!-- Packet arc to MQTT -> Node-RED -->
    <path id="pkt-{mode}" d="{pkt_path}" fill="none" stroke="{p['hair']}" stroke-dasharray="3 4" stroke-width="1.2"/>
    <circle r="3.8" fill="{p['verm']}">
      <animateMotion dur="3.4s" repeatCount="indefinite"><mpath href="#pkt-{mode}"/></animateMotion>
    </circle>
    <circle cx="352" cy="117" r="7" fill="{p['ind']}" fill-opacity="0.22" stroke="{p['ind']}" stroke-width="1.3"/>
    <text x="366" y="116" font-family="{SERIF}" font-style="italic" font-size="12" fill="{p['ink']}">MQTT → Node-RED</text>
    <text x="366" y="130" font-family="{MONO}" font-size="7.6" fill="{p['subtle']}">433 MHz · SF7–SF12 · 32-slot ring buf</text>

    <!-- Horizon & Subterranean Strata -->
    <path d="M 38 184 Q 160 169 282 184 T 526 178" fill="none" stroke="{p['ink']}" stroke-width="1.9"/>
    <path d="M 38 214 Q 168 204 300 216 T 526 208" fill="none" stroke="{p['gold']}" stroke-opacity="0.45" stroke-dasharray="4 4" stroke-width="1"/>
    <path d="M 38 184 Q 160 169 282 184 T 526 178 L 526 250 L 38 250 Z" fill="{p['verd']}" fill-opacity="0.06"/>

    <!-- Inked botanical plant & taproots with moisture droplets -->
    <path d="M 226 178 C 219 152 204 140 190 132 M 226 178 C 236 152 250 140 264 134 M 226 178 L 226 138" fill="none" stroke="{p['verd']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 226 178 Q 222 212 216 238 M 226 196 Q 204 212 190 228 M 226 198 Q 252 214 266 230" fill="none" stroke="{p['ink']}" stroke-opacity="0.65" stroke-width="1.2"/>
    <circle cx="190" cy="228" r="3" fill="{p['ind']}"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" repeatCount="indefinite"/></circle>
    <circle cx="266" cy="230" r="3" fill="{p['ind']}"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" begin="-1s" repeatCount="indefinite"/></circle>
    <circle cx="216" cy="238" r="3.2" fill="{p['verd']}"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" begin="-1.8s" repeatCount="indefinite"/></circle>

    <!-- Sequential 3-tier fallback highlight below horizon -->
    <text x="304" y="201" font-family="{MONO}" font-size="8.0" font-weight="700" fill="{p['verd']}" class="t1-{mode}">● ONLINE_FORECAST_AI</text>
    <text x="304" y="220" font-family="{MONO}" font-size="8.0" font-weight="700" fill="{p['ind']}" class="t2-{mode}">● OFFLINE_EDGE_AI (32-slot buf)</text>
    <text x="304" y="239" font-family="{MONO}" font-size="8.0" font-weight="700" fill="{p['gold']}" class="t3-{mode}">● SAFE_THRESHOLD_FALLBACK</text>
    <text x="46" y="242" font-family="{MONO}" font-size="7.2" fill="{p['subtle']}">Stratum II · moisture telemetry</text>

    <!-- Divider -->
    <line x1="556" y1="96" x2="556" y2="246" stroke="{p['rule']}" stroke-width="0.9"/>

    <!-- Right: Metrics + Animated INT8 Quantization Bar -->
    <text x="582" y="122" font-family="{SERIF}" font-size="34" font-weight="700" fill="{p['verd']}">RMSE 0.853%</text>
    <text x="582" y="140" font-family="{MONO}" font-size="8.6" fill="{p['subtle']}">R² = 0.9822 · TARGET &lt; 3.0% · 2,160 HOURLY ROWS</text>
    <text x="582" y="166" font-family="{SERIF}" font-size="12.6" fill="{p['muted']}">8→24→16→6 quantized MLP evaluated on a</text>
    <text x="582" y="183" font-family="{SERIF}" font-size="12.6" fill="{p['muted']}">chronological 80/20 test split.</text>

    <!-- Footprint compression animation (2.80 KB FP32 -> 0.72 KB INT8) -->
    <text x="582" y="209" font-family="{MONO}" font-size="8" fill="{p['muted']}">FOOTPRINT: 2.80 KB FP32  →  <tspan fill="{p['verd']}" font-weight="700">0.72 KB INT8 (−74%)</tspan></text>
    <rect x="582" y="218" width="252" height="10" rx="2" fill="{p['hair']}" stroke="{p['rule']}" stroke-width="0.7"/>
    <rect x="582" y="218" width="65" height="10" rx="2" fill="{p['verd']}" class="qbar-{mode}"/>
    <text x="582" y="242" font-family="{MONO}" font-size="7.4" fill="{p['subtle']}">0 KB</text>
    <text x="647" y="242" text-anchor="middle" font-family="{MONO}" font-size="7.4" fill="{p['verd']}">0.72 KB</text>
    <text x="834" y="242" text-anchor="end" font-family="{MONO}" font-size="7.4" fill="{p['gold']}">2.80 KB FP32</text>
    """
    return svg_wrap(
        w, h,
        "Plate III — Smart Irrigation Edge AI animated cross-section",
        "ESP32 and LoRa 433 MHz sensor node sending telemetry to MQTT/Node-RED, with animated INT8 MLP compression and 3-tier fallback states.",
        styles, defs_base, body,
    )


# ---------------------------------------------------------------------------
# 6. PLATE IV — ADRE-CXR & Solar PV Faults (Asymmetric Specimen Diptych)
# ---------------------------------------------------------------------------

def build_plate_4(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"p4-{mode}"
    w, h = 920, 244
    defs_base, frame = folio_frame(w, h, p, uid)

    defs = defs_base + f"""
    <clipPath id="pv-clip-{mode}">
      <polygon points="586,96 668,96 654,186 572,186"/>
    </clipPath>
    <linearGradient id="sheen-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p['sheen']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{p['sheen']}" stop-opacity="0"/>
    </linearGradient>"""

    styles = f"""
    .ray-{mode} {{ animation: flowDash 1.9s linear infinite; }}
    @keyframes sheenMove-{mode} {{
      0% {{ transform: translateX(-140px) skewX(-18deg); }}
      65%, 100% {{ transform: translateX(180px) skewX(-18deg); }}
    }}
    .sheen-{mode} {{ animation: sheenMove-{mode} 5.2s ease-in-out infinite; }}
    @keyframes gapPing-{mode} {{
      0%, 100% {{ r: 6; opacity: 0.9; }}
      50% {{ r: 15; opacity: 0; }}
    }}
    .gping-{mode} {{ animation: gapPing-{mode} 2.6s ease-out infinite; }}"""

    body = f"""{frame}
    {wax_seal(60, 48, "IV", p, r=21)}
    <text x="92" y="40" font-family="{MONO}" font-size="8.4" letter-spacing="1.6" fill="{p['verm']}">PLATE IV · COLLABORATIVE · ACTIVE &amp; COMPLETED SPECIMEN</text>
    <text x="92" y="62" font-family="{SERIF}" font-size="23" font-weight="700" fill="{p['ink']}">ADRE-CXR <tspan font-style="italic" font-weight="400" font-size="14.5" fill="{p['muted']}">&amp; Solar PV Fault Classification</tspan></text>
    <line x1="38" y1="78" x2="{w - 38}" y2="78" stroke="{p['hair']}" stroke-width="0.9"/>

    <!-- LEFT: Annotated Thoracic Ribcage Sketch with Animated Evidence Rays -->
    <g transform="translate(52, 92)">
      <ellipse cx="52" cy="56" rx="48" ry="50" fill="{p['ind']}" fill-opacity="0.06" stroke="{p['rule']}" stroke-dasharray="3 4" stroke-width="0.9"/>
      <line x1="52" y1="16" x2="52" y2="96" stroke="{p['ink']}" stroke-opacity="0.58" stroke-width="2.4"/>
      <path d="M 52 26 C 28 26 22 38 26 46 M 52 26 C 76 26 82 38 78 46" fill="none" stroke="{p['ink']}" stroke-opacity="0.5" stroke-width="1.7"/>
      <path d="M 52 42 C 24 42 18 56 24 66 M 52 42 C 80 42 86 56 80 66" fill="none" stroke="{p['ink']}" stroke-opacity="0.46" stroke-width="1.7"/>
      <path d="M 52 58 C 26 58 20 72 28 82 M 52 58 C 78 58 84 72 76 82" fill="none" stroke="{p['ink']}" stroke-opacity="0.4" stroke-width="1.6"/>
      <path d="M 52 74 C 32 74 26 84 34 92 M 52 74 C 72 74 78 84 70 92" fill="none" stroke="{p['ink']}" stroke-opacity="0.35" stroke-width="1.4"/>
      <!-- Pulsing evidence-gap beacon -->
      <circle cx="68" cy="54" r="6" fill="none" stroke="{p['verm']}" stroke-width="1.5" class="gping-{mode}"/>
      <circle cx="68" cy="54" r="5" fill="{p['verm']}" fill-opacity="0.28" stroke="{p['verm']}" stroke-width="1.4"/>
      <!-- Flowing citation rays -->
      <line x1="74" y1="52" x2="128" y2="24" stroke="{p['verm']}" stroke-width="1.3" stroke-dasharray="4 4" class="ray-{mode}"/>
      <line x1="74" y1="54" x2="128" y2="54" stroke="{p['ind']}" stroke-width="1.3" stroke-dasharray="4 4" class="ray-{mode}"/>
      <line x1="72" y1="58" x2="128" y2="86" stroke="{p['verd']}" stroke-width="1.3" stroke-dasharray="4 4" class="ray-{mode}"/>
      <text x="136" y="27" font-family="{MONO}" font-size="8.6" font-weight="700" fill="{p['verm']}">1. FLAG MISSING EVIDENCE</text>
      <text x="136" y="57" font-family="{MONO}" font-size="8.6" font-weight="700" fill="{p['ind']}">2. RETRIEVE MEDICAL REFS</text>
      <text x="136" y="89" font-family="{MONO}" font-size="8.6" font-weight="700" fill="{p['verd']}">3. GROUNDED CXR DRAFT</text>
      <text x="136" y="109" font-family="{SERIF}" font-style="italic" font-size="11.4" fill="{p['muted']}">Adapted ADRE LLM agent seeking missing evidence</text>
      <text x="136" y="123" font-family="{SERIF}" font-style="italic" font-size="11.4" fill="{p['muted']}">before drafting chest X-ray reports.</text>
    </g>

    <!-- Center Divider -->
    <line x1="538" y1="94" x2="538" y2="206" stroke="{p['rule']}" stroke-width="0.9"/>

    <!-- RIGHT: Solar PV Wafer Plate with Diagonal Sunlight Sheen Sweep -->
    <polygon points="586,96 668,96 654,186 572,186" fill="{p['gold']}" fill-opacity="0.16" stroke="{p['gold']}" stroke-width="1.6"/>
    <line x1="613" y1="96" x2="599" y2="186" stroke="{p['gold']}" stroke-opacity="0.58" stroke-width="1"/>
    <line x1="641" y1="96" x2="627" y2="186" stroke="{p['gold']}" stroke-opacity="0.58" stroke-width="1"/>
    <line x1="581" y1="126" x2="663" y2="126" stroke="{p['gold']}" stroke-opacity="0.58" stroke-width="1"/>
    <line x1="576" y1="156" x2="658" y2="156" stroke="{p['gold']}" stroke-opacity="0.58" stroke-width="1"/>
    <g clip-path="url(#pv-clip-{mode})">
      <rect x="570" y="92" width="44" height="98" fill="url(#sheen-{mode})" class="sheen-{mode}"/>
    </g>
    <text x="686" y="114" font-family="{MONO}" font-size="7.8" letter-spacing="1.2" fill="{p['gold']}">COMPLETED · COMPACT SPECIMEN</text>
    <text x="686" y="136" font-family="{SERIF}" font-size="19.5" font-weight="700" fill="{p['ink']}">Solar PV Faults</text>
    <text x="686" y="156" font-family="{SERIF}" font-style="italic" font-size="11.6" fill="{p['muted']}">6-class panel-focused preprocessing,</text>
    <text x="686" y="172" font-family="{SERIF}" font-style="italic" font-size="11.6" fill="{p['muted']}">EfficientNetV2B0 transfer learning.</text>
    <text x="686" y="191" font-family="{MONO}" font-size="8.2" fill="{p['verd']}">Keras + TFLite (FP32 / INT8)</text>
    """
    return svg_wrap(
        w, h,
        "Plate IV — ADRE-CXR and Solar PV Fault Classification",
        "Thoracic evidence-seeking LLM agent with animated citation rays alongside a compact Solar PV wafer diagram with sunlight sheen.",
        styles, defs, body,
    )


# ---------------------------------------------------------------------------
# 7. SEISMIC BRASS PEN-PLOTTER — REAL 53-Week Contribution Trace
# ---------------------------------------------------------------------------

def build_plotter(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    uid = f"plot-{mode}"
    w, h = 920, 140
    defs_base, frame = folio_frame(w, h, p, uid, radial=False)

    weeks = stats.get("weekly") or []
    counts = [int(x.get("count", 0)) for x in weeks]
    is_real = not stats.get("weekly_is_illustrative", True) and len(counts) >= 10
    if not counts:
        counts = [0, 2, 12, 5, 0, 12, 16, 10, 14, 2, 9, 1, 14, 7, 3, 0, 2, 6, 3, 6, 5, 3, 0, 3, 2, 1, 5, 2, 4, 5]
        is_real = False

    max_c = max(max(counts), 1)
    x0, x1 = 42.0, 874.0
    y_base, y_top = 102.0, 44.0
    pts = []
    for i, val in enumerate(counts):
        t = i / max(len(counts) - 1, 1)
        x = x0 + t * (x1 - x0)
        y = y_base - (val / max_c) * (y_base - y_top)
        pts.append((x, y))

    d_line = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    d_fill = d_line + f" L {x1:.1f},{y_base:.1f} L {x0:.1f},{y_base:.1f} Z"

    # Compute exact polyline path length for crisp dashoffset drawing
    total_len = sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(1, len(pts)))
    total_len = max(100.0, total_len)

    contribs = stats.get("contributions_total", 200)
    pub = stats.get("public_commits", 88)
    rest = stats.get("restricted_contributions", 105)
    label_kind = f"Real {len(counts)}-week GitHub contribution trace" if is_real else "Illustrative pen-plotter trace"
    first_day = weeks[0]["first_day"] if weeks and "first_day" in weeks[0] else "12 mo ago"
    last_day = stats.get("updated_at", "today")

    styles = f"""
    @keyframes drawTrace-{mode} {{
      0% {{ stroke-dashoffset: {total_len:.0f}; opacity: 0.9; }}
      78% {{ stroke-dashoffset: 0; opacity: 1; }}
      94% {{ stroke-dashoffset: 0; opacity: 1; }}
      100% {{ stroke-dashoffset: 0; opacity: 0.35; }}
    }}
    .draw-{mode} {{
      stroke-dasharray: {total_len:.0f};
      animation: drawTrace-{mode} 11s ease-in-out infinite;
    }}"""

    body = f"""{frame}
    <text x="42" y="31" font-family="{MONO}" font-size="8.2" letter-spacing="1.5" fill="{p['gold']}">SEISMIC LEDGER · {esc(label_kind.upper())}</text>
    <text x="{w - 42}" y="31" text-anchor="end" font-family="{MONO}" font-size="8" fill="{p['subtle']}">PEAK {esc(max_c)} / WK</text>

    <!-- Antique Chart Paper Gridlines -->
    <line x1="{x0}" y1="{y_top}" x2="{x1}" y2="{y_top}" stroke="{p['hair']}" stroke-width="0.6"/>
    <line x1="{x0}" y1="{(y_top + y_base)/2:.1f}" x2="{x1}" y2="{(y_top + y_base)/2:.1f}" stroke="{p['hair']}" stroke-dasharray="2 5" stroke-width="0.6"/>
    <line x1="{x0}" y1="{y_base}" x2="{x1}" y2="{y_base}" stroke="{p['rule']}" stroke-width="0.9"/>

    <!-- Persistent faint base curve (always readable!) -->
    <path d="{d_fill}" fill="{p['verm']}" fill-opacity="0.08"/>
    <path d="{d_line}" fill="none" stroke="{p['verm']}" stroke-opacity="0.26" stroke-width="1.4" stroke-linejoin="round"/>

    <!-- Animated self-drawing vermilion ink line -->
    <path id="pl-{mode}" d="{d_line}" fill="none" stroke="{p['verm']}" stroke-width="1.9" stroke-linejoin="round" class="draw-{mode}"/>

    <!-- Animated brass stylus nib gliding across real contribution curve -->
    <g>
      <circle cx="0" cy="0" r="3.2" fill="{p['verm']}"/>
      <polygon points="0,0 13,-13 9,-17" fill="{p['gold']}"/>
      <animateMotion dur="11s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;0.78;1" calcMode="linear">
        <mpath href="#pl-{mode}"/>
      </animateMotion>
    </g>

    <text x="{x0}" y="119" font-family="{SERIF}" font-style="italic" font-size="9.8" fill="{p['subtle']}">{esc(first_day)}</text>
    <text x="460" y="119" text-anchor="middle" font-family="{MONO}" font-size="8" fill="{p['muted']}">{esc(contribs)} contribs/yr ({esc(pub)} public commits · {esc(rest)} restricted) · auto-refreshed daily</text>
    <text x="{x1}" y="119" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="9.8" fill="{p['verm']}">{esc(last_day)}</text>
    """
    return svg_wrap(
        w, h,
        "Contribution trace — seismic brass pen-plotter",
        f"Real {len(counts)}-week GitHub contribution trace totaling {contribs} contributions ({pub} public commits, {rest} restricted).",
        styles, defs_base, body,
    )


# ---------------------------------------------------------------------------
# 8. ORNAMENTAL COMPASS DIVIDER
# ---------------------------------------------------------------------------

def build_divider(mode: str) -> str:
    p = PALETTES[mode]
    w, h = 920, 26
    body = f"""
    <line x1="20" y1="13" x2="434" y2="13" stroke="{p['rule']}" stroke-width="0.9"/>
    <line x1="486" y1="13" x2="900" y2="13" stroke="{p['rule']}" stroke-width="0.9"/>
    <line x1="436" y1="9" x2="436" y2="17" stroke="{p['verm']}" stroke-opacity="0.7" stroke-width="1"/>
    <line x1="484" y1="9" x2="484" y2="17" stroke="{p['verm']}" stroke-opacity="0.7" stroke-width="1"/>
    <text x="460" y="17.5" text-anchor="middle" font-family="{SERIF}" font-size="14" fill="{p['gold']}" style="animation: pulse 4s ease-in-out infinite;">✦</text>
    """
    return svg_wrap(w, h, "Section divider", "Ornamental brass compass divider.", "", "", body)


def validate_svg(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    ET.fromstring(text)
    kb = path.stat().st_size / 1024.0
    if kb > 500:
        raise ValueError(f"{path.name} exceeds 500 KB ({kb:.1f} KB)")


def update_readme_recent(stats: dict) -> None:
    if not README.exists():
        return
    txt = README.read_text(encoding="utf-8")
    start_m = "<!-- AUTO:RECENT:START -->"
    end_m = "<!-- AUTO:RECENT:END -->"
    if start_m not in txt or end_m not in txt:
        return
    lines = []
    for item in stats.get("recent") or []:
        lines.append(
            f"- **[{item['label']}]({item['url']})** — {item['note']} *(pushed {item['date_short']})*"
        )
    if not lines:
        return
    block = start_m + "\n" + "\n".join(lines) + "\n" + end_m
    new_txt = re.sub(
        re.escape(start_m) + r".*?" + re.escape(end_m),
        block,
        txt,
        flags=re.S,
    )
    if new_txt != txt:
        README.write_text(new_txt, encoding="utf-8")


def main() -> None:
    stats = load_stats()
    mri_neg = b64_slice("mri_neg100.png")
    mri_zero = b64_slice("mri_0hz.png")
    mri_pos = b64_slice("mri_pos100.png")

    ASSETS.mkdir(parents=True, exist_ok=True)
    generated = []
    for mode in ("dark", "light"):
        outputs = {
            f"codex-hero-{mode}.svg": build_hero(mode, stats),
            f"codex-glance-{mode}.svg": build_glance(mode, stats),
            f"codex-plate-1-freqscout-{mode}.svg": build_plate_1(mode, mri_neg, mri_zero, mri_pos),
            f"codex-plate-2-cure-or-cause-{mode}.svg": build_plate_2(mode),
            f"codex-plate-3-irrigation-{mode}.svg": build_plate_3(mode),
            f"codex-plate-4-adre-solar-{mode}.svg": build_plate_4(mode),
            f"codex-plotter-{mode}.svg": build_plotter(mode, stats),
            f"codex-divider-{mode}.svg": build_divider(mode),
        }
        for name, content in outputs.items():
            out = ASSETS / name
            out.write_text(content, encoding="utf-8")
            validate_svg(out)
            generated.append(out)

    update_readme_recent(stats)
    for p in generated:
        print(f"OK  {p.name:<38} {p.stat().st_size/1024:6.1f} KB")
    print(f"Validated {len(generated)} SVGs cleanly.")


if __name__ == "__main__":
    main()
