#!/usr/bin/env python3
"""Generate Theme 2 — Neo-Architectural (Swiss Vermilion) animated SVG suite.

Matches theme2_interactive_studio.html exactly (border=3px, hard shadow=6px,
9-second 3-phase looping animations using pure CSS @keyframes + SMIL — zero JS).
Reads live GitHub metrics from data/stats.json and approved de-identified MRI
slices from assets/slices/. Validates every SVG via ElementTree XML parsing and
refreshes <!-- AUTO:RECENT:START --> ... <!-- AUTO:RECENT:END --> in README.md.
"""

from __future__ import annotations

import base64
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "stats.json"
ASSETS = ROOT / "assets"
SLICES = ASSETS / "slices"
README = ROOT / "README.md"

BORDER_W = 3
SHADOW_OFF = 6

SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "'Cascadia Code', Consolas, 'Courier New', monospace"

PALETTES = {
    "light": dict(
        bg="#F5F2E8", panel="#FFFFFF", panel2="#F2EFE6", stage="#FAF8F2",
        line="#111111", shadow="#111111", text="#111111", muted="#4A4740", subtle="#6B675E",
        a1="#FF4D2D", a2="#10B981", a3="#2563EB",
        s1="#FFE4DD", s2="#D1FAE5", s3="#DBEAFE",
        on1="#111111", on2="#111111", on3="#FFFFFF",
        pat="rgba(17,17,17,0.14)",
    ),
    "dark": dict(
        bg="#101013", panel="#18181D", panel2="#222229", stage="#121216",
        line="#ECEBE4", shadow="#FF4D2D", text="#F5F4EE", muted="#A9A8A0", subtle="#77766E",
        a1="#FF5B3B", a2="#34D399", a3="#60A5FA",
        s1="#3A1812", s2="#0F2E24", s3="#162742",
        on1="#111111", on2="#081C14", on3="#081526",
        pat="rgba(245,244,238,0.11)",
    ),
}


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def b64_slice(filename: str) -> str:
    p = SLICES / filename
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def load_stats() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


# Shared 9-second 3-phase visibility keyframes (P1: 0-3s, P2: 3-6s, P3: 6-9s)
PHASE_CSS = """
  @keyframes p1Vis {
    0%, 31.5% { opacity: 1; }
    33.3%, 98.5% { opacity: 0; }
    100% { opacity: 1; }
  }
  @keyframes p2Vis {
    0%, 31.5% { opacity: 0; }
    33.3%, 64.8% { opacity: 1; }
    66.6%, 100% { opacity: 0; }
  }
  @keyframes p3Vis {
    0%, 64.8% { opacity: 0; }
    66.6%, 98.5% { opacity: 1; }
    100% { opacity: 0; }
  }
  @keyframes p23Vis {
    0%, 31.5% { opacity: 0; }
    33.3%, 98.5% { opacity: 1; }
    100% { opacity: 0; }
  }
  @keyframes blinkCur {
    0%, 46% { opacity: 1; }
    50%, 96% { opacity: 0.12; }
    100% { opacity: 1; }
  }
  @keyframes pulseOp {
    0%, 100% { opacity: 0.55; }
    50% { opacity: 1; }
  }
  .p1  { animation: p1Vis 9s steps(1) infinite; }
  .p2  { animation: p2Vis 9s steps(1) infinite; }
  .p3  { animation: p3Vis 9s steps(1) infinite; }
  .p23 { animation: p23Vis 9s steps(1) infinite; }
  .cur { animation: blinkCur 1.1s steps(1) infinite; }
"""


def card_shell(w: int, h: int, p: dict, label: str, desc: str, body: str,
               defs: str = "", styles: str = "") -> str:
    sw = BORDER_W
    sh = SHADOW_OFF
    pad = sw / 2 + 1
    iw = w - sh - sw - 2
    ih = h - sh - sw - 2
    sh_rect = (
        f'<rect x="{pad + sh}" y="{pad + sh}" width="{iw}" height="{ih}" fill="{p["shadow"]}"/>'
        if sh > 0 else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <desc>{esc(desc)}</desc>
  <style>
    text {{ font-kerning: normal; }}
    {PHASE_CSS}
    {styles}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
    }}
  </style>
  <defs>{defs}</defs>
  {sh_rect}
  <rect x="{pad}" y="{pad}" width="{iw}" height="{ih}" fill="{p['panel']}" stroke="{p['line']}" stroke-width="{sw}"/>
  {body}
</svg>
"""


def stage_bg(uid: str, sx: int, sy: int, swb: int, shb: int, p: dict) -> tuple[str, str]:
    pid = f"dots-{uid}"
    defs = (
        f'<pattern id="{pid}" width="18" height="18" patternUnits="userSpaceOnUse">'
        f'<circle cx="3" cy="3" r="1.4" fill="{p["pat"]}"/></pattern>'
    )
    rect = (
        f'<rect x="{sx}" y="{sy}" width="{swb}" height="{shb}" fill="{p["stage"]}" '
        f'stroke="{p["line"]}" stroke-width="2.4"/>'
        f'<rect x="{sx}" y="{sy}" width="{swb}" height="{shb}" fill="url(#{pid})"/>'
    )
    return defs, rect


def phase_hud(uid: str, sx: int, sy: int, swb: int, shb: int,
              labels: list[str], accents: list[str], ons: list[str], p: dict) -> tuple[str, str]:
    """Pure CSS 3-phase badge + smooth 9s bottom progress bar."""
    out = ""
    for i, lbl in enumerate(labels):
        pw = round(len(lbl) * 7.8 + 26)
        px = sx + swb - pw - 14
        py = sy + 12
        cls = f"p{i + 1}"
        out += (
            f'<g class="{cls}">'
            f'<rect x="{px}" y="{py}" width="{pw}" height="25" fill="{accents[i]}" '
            f'stroke="{p["line"]}" stroke-width="2"/>'
            f'<text x="{px + pw / 2:.1f}" y="{py + 16.5}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" font-weight="700" fill="{ons[i]}">{esc(lbl)}</text>'
            f'</g>'
        )
    max_bar = swb - 6
    styles = f"""
    @keyframes prog-{uid} {{
      0% {{ width: 12px; fill: {accents[0]}; }}
      33% {{ width: {round(max_bar * 0.33)}px; fill: {accents[0]}; }}
      33.5% {{ fill: {accents[1]}; }}
      66% {{ width: {round(max_bar * 0.66)}px; fill: {accents[1]}; }}
      66.5% {{ fill: {accents[2]}; }}
      99% {{ width: {max_bar}px; fill: {accents[2]}; }}
      100% {{ width: 12px; fill: {accents[0]}; }}
    }}
    .prog-{uid} {{ animation: prog-{uid} 9s linear infinite; }}"""
    bar = (
        f'<rect x="{sx + 3}" y="{sy + shb - 8}" width="{max_bar}" height="5" fill="{p["panel2"]}"/>'
        f'<rect x="{sx + 3}" y="{sy + shb - 8}" width="{round(max_bar * 0.5)}" height="5" '
        f'fill="{accents[1]}" class="prog-{uid}"/>'
    )
    return out + bar, styles


def chip_row(chips: list[str], x0: int, y0: int, max_x: int, p: dict) -> str:
    cx, cy, out = x0, y0, ""
    for ch in chips:
        w = round(len(ch) * 7.7 + 20)
        if cx + w > max_x:
            cx = x0
            cy += 31
        out += (
            f'<rect x="{cx}" y="{cy}" width="{w}" height="24" fill="{p["panel2"]}" '
            f'stroke="{p["line"]}" stroke-width="1.6"/>'
            f'<text x="{cx + w / 2:.1f}" y="{cy + 16}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" font-weight="700" fill="{p["text"]}">{esc(ch)}</text>'
        )
        cx += w + 8
    return out


def left_col(kicker: str, titles: list[str], descs: list[str], metric: str,
             chips: list[str], accent: str, on_col: str, p: dict) -> str:
    kw = round(len(kicker) * 7.8 + 22)
    s = (
        f'<rect x="34" y="34" width="{kw}" height="26" fill="{accent}" '
        f'stroke="{p["line"]}" stroke-width="2"/>'
        f'<text x="{34 + kw / 2:.1f}" y="51" text-anchor="middle" font-family="{MONO}" '
        f'font-size="11" font-weight="700" fill="{on_col}">{esc(kicker)}</text>'
    )
    for i, ln in enumerate(titles):
        s += (
            f'<text x="34" y="{104 + i * 38}" font-family="{SANS}" font-size="31" '
            f'font-weight="900" letter-spacing="-0.6" fill="{p["text"]}">{esc(ln)}</text>'
        )
    dy = 104 + len(titles) * 38 + 4
    for i, ln in enumerate(descs):
        s += (
            f'<text x="34" y="{dy + i * 21}" font-family="{MONO}" font-size="12.2" '
            f'fill="{p["muted"]}">{esc(ln)}</text>'
        )
    my = dy + len(descs) * 21 + 22
    s += (
        f'<line x1="34" y1="{my - 14}" x2="394" y2="{my - 14}" stroke="{p["line"]}" '
        f'stroke-opacity="0.4" stroke-width="1.2"/>'
        f'<text x="34" y="{my + 6}" font-family="{MONO}" font-size="12" '
        f'font-weight="700" fill="{accent}">→ {esc(metric)}</text>'
        + chip_row(chips, 34, my + 24, 400, p)
    )
    return s


# ---------------------------------------------------------------------------
# 1. HERO
# ---------------------------------------------------------------------------

def build_hero(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    uid = f"hero-{mode}"
    roles = [
        ("Medical-Imaging AI  ·  3.0T Cardiac MRI", p["a1"]),
        ("Biomedical KG Safety  ·  Polarity Audits", p["a3"]),
        ("Checkable Agents  ·  TinyML Edge IoT", p["a2"]),
    ]
    role_svg = "".join(
        f'<text x="44" y="182" font-family="{MONO}" font-size="17" font-weight="700" '
        f'fill="{col}" class="p{i+1}">{esc(txt)}</text>'
        for i, (txt, col) in enumerate(roles)
    )
    styles = f"""
    @keyframes barSlide-{uid} {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(580px); }}
    }}
    .slide-{uid} {{ animation: barSlide-{uid} 9s ease-in-out infinite; }}"""

    body = f"""
      <rect x="42" y="42" width="136" height="24" fill="{p['s1']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="110" y="58" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['a1']}">SEECS, NUST ’27</text>
      <rect x="188" y="42" width="144" height="24" fill="{p['s2']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="260" y="58" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['a2']}">TUKL R&amp;D LAB</text>
      <rect x="342" y="42" width="150" height="24" fill="{p['s3']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="417" y="58" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['a3']}">CHECKABLE AI</text>
      <text x="42" y="138" font-family="{SANS}" font-size="58" font-weight="900" letter-spacing="-1.6" fill="{p['text']}">Mohammad Taimoor Asad</text>
      {role_svg}
      <text x="44" y="216" font-family="{MONO}" font-size="12.6" fill="{p['muted']}">I build AI prototypes where evidence, uncertainty &amp; safe fallbacks stay visible.</text>
      <rect x="44" y="238" width="760" height="5" fill="{p['panel2']}"/>
      <rect x="44" y="238" width="180" height="5" fill="{p['a1']}" class="slide-{uid}"/>
      <text x="44" y="264" font-family="{MONO}" font-size="11" fill="{p['subtle']}">github.com/TaimoorAsad   ·   B.S. Software Engineering (June 2027)   ·   M.Sc. Data Eng. &amp; AI</text>

      <!-- Animated Bauhaus Geometric Emblem (FIG · 00) -->
      <g transform="translate(886, 22)">
        <rect x="30" y="20" width="196" height="196" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="3"/>
        <g transform="translate(128, 118)">
          <g>
            <polygon points="0,-76 76,0 0,76 -76,0" fill="{p['a1']}" fill-opacity="0.92" stroke="{p['line']}" stroke-width="3"/>
            <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/>
          </g>
          <g>
            <rect x="-46" y="-46" width="92" height="92" fill="{p['panel']}" stroke="{p['line']}" stroke-width="3"/>
            <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="9s" repeatCount="indefinite"/>
          </g>
          <circle cx="0" cy="0" r="20" fill="{p['a3']}" stroke="{p['line']}" stroke-width="3">
            <animate attributeName="r" values="17;23;17" dur="4.5s" repeatCount="indefinite"/>
          </circle>
        </g>
        <rect x="180" y="34" width="26" height="26" fill="{p['a2']}" stroke="{p['line']}" stroke-width="2.5"/>
        <text x="42" y="204" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['text']}">FIG · 00</text>
      </g>"""
    return card_shell(
        1200, 284, p,
        "Mohammad Taimoor Asad — Theme 2 Neo-Architectural Hero",
        "Swiss Vermilion hero banner with cycling focus lines and animated Bauhaus FIG 00 emblem.",
        body, styles=styles,
    )


# ---------------------------------------------------------------------------
# 2. DOSSIER & RESEARCH CONSTELLATION
# ---------------------------------------------------------------------------

def build_dossier(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    uid = f"dos-{mode}"
    defs, rect = stage_bg(uid, 560, 24, 610, 252, p)
    body = f"""
      <text x="36" y="46" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{p['a1']}">WHOAMI // RESEARCHER DOSSIER <tspan class="cur">█</tspan></text>
      <line x1="36" y1="58" x2="528" y2="58" stroke="{p['line']}" stroke-width="1.5"/>
      <g font-family="{MONO}" font-size="12.5">
        <text x="36" y="90" fill="{p['a1']}" font-weight="700">degree</text><text x="144" y="90" fill="{p['text']}">B.S. Software Eng., SEECS, NUST (’27)</text>
        <text x="36" y="118" fill="{p['a2']}" font-weight="700">lab</text><text x="144" y="118" fill="{p['text']}">AI/ML Research Intern, TUKL R&amp;D Lab</text>
        <text x="36" y="146" fill="{p['a3']}" font-weight="700">focus</text><text x="144" y="146" fill="{p['text']}">Provenance-aware medical &amp; edge AI</text>
        <text x="36" y="174" fill="{p['a1']}" font-weight="700">goal</text><text x="144" y="174" fill="{p['text']}">M.Sc. in Data Engineering &amp; AI</text>
      </g>

      <rect x="36" y="198" width="156" height="76" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="2"/>
      <rect x="36" y="198" width="156" height="6" fill="{p['a1']}"/>
      <text x="48" y="220" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a1']}">Q1 · MRI</text>
      <text x="48" y="240" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">Auditable local</text>
      <text x="48" y="257" font-family="{SANS}" font-size="11" fill="{p['muted']}">RF offset choice</text>

      <rect x="204" y="198" width="156" height="76" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="2"/>
      <rect x="204" y="198" width="156" height="6" fill="{p['a3']}"/>
      <text x="216" y="220" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a3']}">Q2 · KG SAFETY</text>
      <text x="216" y="240" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">Mitigating polarity</text>
      <text x="216" y="257" font-family="{SANS}" font-size="11" fill="{p['muted']}">blindness in drugs</text>

      <rect x="372" y="198" width="156" height="76" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="2"/>
      <rect x="372" y="198" width="156" height="6" fill="{p['a2']}"/>
      <text x="384" y="220" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a2']}">Q3 · EDGE AI</text>
      <text x="384" y="240" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">Graceful fallback</text>
      <text x="384" y="257" font-family="{SANS}" font-size="11" fill="{p['muted']}">under fault/offline</text>

      {rect}
      <text x="580" y="50" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1" fill="{p['a1']}">RESEARCH CONSTELLATION</text>
      <path id="sp1-{mode}" d="M684 152 L774 100" fill="none" stroke="{p['line']}" stroke-opacity="0.45" stroke-width="2"/>
      <path id="sp2-{mode}" d="M684 152 L774 152" fill="none" stroke="{p['line']}" stroke-opacity="0.45" stroke-width="2"/>
      <path id="sp3-{mode}" d="M684 152 L774 204" fill="none" stroke="{p['line']}" stroke-opacity="0.45" stroke-width="2"/>
      <path d="M926 100 L976 80 M926 100 L976 116 M926 152 L976 152 M926 204 L976 188 M926 204 L976 224" fill="none" stroke="{p['line']}" stroke-opacity="0.38" stroke-width="1.6"/>
      <circle r="4.6" fill="{p['a1']}"><animateMotion dur="3s" repeatCount="indefinite"><mpath href="#sp1-{mode}"/></animateMotion></circle>
      <circle r="4.6" fill="{p['a3']}"><animateMotion dur="3s" begin="-1s" repeatCount="indefinite"><mpath href="#sp2-{mode}"/></animateMotion></circle>
      <circle r="4.6" fill="{p['a2']}"><animateMotion dur="3s" begin="-2s" repeatCount="indefinite"><mpath href="#sp3-{mode}"/></animateMotion></circle>

      <g transform="translate(634, 152)">
        <circle cx="0" cy="0" r="50" fill="none" stroke="{p['a1']}" stroke-dasharray="4 4" stroke-width="1.6">
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/>
        </circle>
      </g>
      <circle cx="634" cy="152" r="42" fill="{p['s1']}" stroke="{p['line']}" stroke-width="2.4"/>
      <text x="634" y="149" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="800" fill="{p['text']}">Checkable</text>
      <text x="634" y="164" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a1']}">AI Systems</text>

      <rect x="774" y="85" width="152" height="30" fill="{p['panel']}" stroke="{p['a1']}" stroke-width="2"/>
      <circle cx="790" cy="100" r="5" fill="{p['a1']}"/><text x="802" y="104" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">Medical Imaging</text>
      <rect x="774" y="137" width="152" height="30" fill="{p['panel']}" stroke="{p['a3']}" stroke-width="2"/>
      <circle cx="790" cy="152" r="5" fill="{p['a3']}"/><text x="802" y="156" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">KG Drug Safety</text>
      <rect x="774" y="189" width="152" height="30" fill="{p['panel']}" stroke="{p['a2']}" stroke-width="2"/>
      <circle cx="790" cy="204" r="5" fill="{p['a2']}"/><text x="802" y="208" font-family="{SANS}" font-size="11.5" font-weight="700" fill="{p['text']}">Edge &amp; Fallback</text>

      <g font-family="{SANS}" font-size="10.8" font-weight="700">
        <rect x="976" y="67" width="178" height="25" fill="{p['s1']}" stroke="{p['line']}" stroke-width="1.6"/>
        <text x="988" y="83.5" fill="{p['text']}">FreqScout</text><text x="1144" y="83" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{p['a1']}">dev</text>
        <rect x="976" y="103" width="178" height="25" fill="{p['s1']}" stroke="{p['line']}" stroke-width="1.6"/>
        <text x="988" y="119.5" fill="{p['text']}">ADRE-CXR</text><text x="1144" y="119" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{p['a1']}">collab</text>
        <rect x="976" y="139" width="178" height="25" fill="{p['s3']}" stroke="{p['line']}" stroke-width="1.6"/>
        <text x="988" y="155.5" fill="{p['text']}">Cure or Cause?</text><text x="1144" y="155" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{p['a3']}">ms.</text>
        <rect x="976" y="175" width="178" height="25" fill="{p['s2']}" stroke="{p['line']}" stroke-width="1.6"/>
        <text x="988" y="191.5" fill="{p['text']}">Smart Irrigation</text><text x="1144" y="191" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{p['a2']}">done</text>
        <rect x="976" y="211" width="178" height="25" fill="{p['s2']}" stroke="{p['line']}" stroke-width="1.6"/>
        <text x="988" y="227.5" fill="{p['text']}">Solar PV INT8</text><text x="1144" y="227" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{p['a2']}">done</text>
      </g>"""
    return card_shell(
        1200, 304, p,
        "Researcher Dossier and Constellation",
        "Researcher overview, Q1–Q3 questions, and animated research constellation linking 5 projects.",
        body, defs=defs,
    )


# ---------------------------------------------------------------------------
# 3 & 8. SECTION HEADERS
# ---------------------------------------------------------------------------

def build_section(mode: str, num: str, title: str, sub: str, accent: str, on_col: str) -> str:
    p = PALETTES[mode]
    body = f"""
      <rect x="20" y="16" width="44" height="28" fill="{accent}" stroke="{p['line']}" stroke-width="2"/>
      <text x="42" y="34.5" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="800" fill="{on_col}">{esc(num)}</text>
      <text x="78" y="38" font-family="{SANS}" font-size="22" font-weight="900" letter-spacing="0.4" fill="{p['text']}">{esc(title.upper())}</text>
      <text x="1168" y="35" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{p['subtle']}">{esc(sub)}</text>"""
    return card_shell(1200, 62, p, title, sub, body)


# ---------------------------------------------------------------------------
# 4. FREQSCOUT STUDIO (Real De-Identified Cardiac MRI Slices)
# ---------------------------------------------------------------------------

def build_freqscout(mode: str, mri_neg: str, mri_zero: str, mri_pos: str) -> str:
    p = PALETTES[mode]
    uid = f"fs-{mode}"
    sx, sy, swb, shb = 424, 22, 746, 392
    defs, rect = stage_bg(uid, sx, sy, swb, shb, p)
    hud, hud_css = phase_hud(
        uid, sx, sy, swb, shb,
        ["01 / 03  SCAN OFFSETS", "02 / 03  3-WAY VOTE", "03 / 03  LOCK 0 HZ"],
        [p["a1"], p["a3"], p["a2"]], [p["on1"], p["on3"], p["on2"]], p,
    )
    styles = hud_css + f"""
    @keyframes curveDraw-{uid} {{
      0% {{ stroke-dashoffset: 430; }}
      33%, 92% {{ stroke-dashoffset: 0; }}
      100% {{ stroke-dashoffset: 430; }}
    }}
    @keyframes scanNeg-{uid} {{
      0%, 15% {{ opacity: 1; }} 18%, 100% {{ opacity: 0; }}
    }}
    @keyframes vote1-{uid} {{ 0%, 33% {{ opacity: 0; }} 36%, 98% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes vote2-{uid} {{ 0%, 42% {{ opacity: 0; }} 45%, 98% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes vote3-{uid} {{ 0%, 52% {{ opacity: 0; }} 55%, 98% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    .cd-{uid} {{ animation: curveDraw-{uid} 9s ease-in-out infinite; }}
    .sn-{uid} {{ animation: scanNeg-{uid} 9s steps(1) infinite; }}
    .v1-{uid} {{ animation: vote1-{uid} 9s steps(1) infinite; }}
    .v2-{uid} {{ animation: vote2-{uid} 9s steps(1) infinite; }}
    .v3-{uid} {{ animation: vote3-{uid} 9s steps(1) infinite; }}"""

    left = left_col(
        "MEDICAL MRI · IN PROGRESS", ["FREQSCOUT", "STUDIO"],
        ["Local research workbench for 3.0T", "bSSFP cardiac MRI frequency-offset", "selection (-150 Hz to +150 Hz)."],
        "ZERO PHI · LOCAL 7-STEP PIPELINE",
        ["Next.js 15", "PyTorch", "U-Net", "3.0T bSSFP", "Gated Audit"],
        p["a1"], p["on1"], p,
    )
    body = left + rect + f"""
      <text x="448" y="45" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['muted']}">REAL DE-IDENTIFIED 3.0T bSSFP SLICES (ZERO PHI)</text>
      {hud}

      <!-- -100 Hz Slice -->
      <rect x="444" y="62" width="174" height="194" fill="#05080D" stroke="{p['line']}" stroke-width="2"/>
      <image href="{mri_neg}" x="448" y="66" width="166" height="166" preserveAspectRatio="xMidYMid slice"/>
      <g class="sn-{uid}">
        <rect x="444" y="62" width="174" height="194" fill="none" stroke="{p['a1']}" stroke-width="4"/>
        <rect x="452" y="70" width="58" height="20" fill="{p['a1']}"/>
        <text x="481" y="84" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{p['on1']}">SCAN</text>
      </g>
      <text x="531" y="249" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#94A3B8">-100 Hz · Off-res</text>

      <!-- 0 Hz Optimal Slice -->
      <rect x="642" y="54" width="188" height="206" fill="#05080D" stroke="{p['line']}" stroke-width="2"/>
      <image href="{mri_zero}" x="646" y="58" width="180" height="180" preserveAspectRatio="xMidYMid slice"/>
      <g class="p23">
        <rect x="642" y="54" width="188" height="206" fill="none" stroke="{p['a2']}" stroke-width="4"/>
        <rect x="652" y="64" width="76" height="20" fill="{p['a2']}"/>
        <text x="690" y="78" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="800" fill="{p['on2']}">★ 0 HZ</text>
      </g>
      <text x="736" y="252" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{p['a2']}" class="p3">OPTIMAL · LOCKED</text>
      <text x="736" y="252" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="#94A3B8" class="p1">0 Hz · Candidate</text>
      <text x="736" y="252" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{p['a2']}" class="p2">0 Hz · Candidate</text>

      <!-- +100 Hz Banding Slice -->
      <rect x="854" y="62" width="174" height="194" fill="#05080D" stroke="{p['line']}" stroke-width="2"/>
      <image href="{mri_pos}" x="858" y="66" width="166" height="166" preserveAspectRatio="xMidYMid slice"/>
      <rect x="864" y="72" width="72" height="20" fill="{p['a3']}"/>
      <text x="900" y="86" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{p['on3']}">BANDING</text>
      <text x="941" y="249" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{p['a3']}">+100 Hz · Null</text>

      <!-- 3-Way Vote Console -->
      <rect x="1044" y="62" width="108" height="194" fill="{p['panel']}" stroke="{p['line']}" stroke-width="2"/>
      <text x="1098" y="83" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['muted']}">3-WAY VOTE</text>
      <rect x="1054" y="96" width="88" height="32" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="1098" y="116" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['subtle']}">BFM …</text>
      <g class="v1-{uid}">
        <rect x="1054" y="96" width="88" height="32" fill="{p['s1']}" stroke="{p['a1']}" stroke-width="2"/>
        <text x="1098" y="116" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['text']}">BFM ✓</text>
      </g>
      <rect x="1054" y="136" width="88" height="32" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="1098" y="156" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['subtle']}">ANAT …</text>
      <g class="v2-{uid}">
        <rect x="1054" y="136" width="88" height="32" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="2"/>
        <text x="1098" y="156" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['text']}">ANAT ✓</text>
      </g>
      <rect x="1054" y="176" width="88" height="32" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="1098" y="196" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['subtle']}">NEURAL …</text>
      <g class="v3-{uid}">
        <rect x="1054" y="176" width="88" height="32" fill="{p['s3']}" stroke="{p['a3']}" stroke-width="2"/>
        <text x="1098" y="196" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['text']}">NEURAL ✓</text>
      </g>
      <text x="1098" y="236" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="800" fill="{p['subtle']}" class="p1">WAITING</text>
      <text x="1098" y="236" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="800" fill="{p['a3']}" class="p2">VOTING</text>
      <text x="1098" y="236" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="800" fill="{p['a2']}" class="p3">GATE: PASS</text>

      <!-- Bottom Homogeneity Curve -->
      <rect x="444" y="274" width="430" height="122" fill="{p['panel']}" stroke="{p['line']}" stroke-width="2"/>
      <text x="460" y="294" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['muted']}">MYOCARDIAL HOMOGENEITY CURVE (SCHEMATIC)</text>
      <line x1="464" y1="366" x2="854" y2="366" stroke="{p['line']}" stroke-width="1.4"/>
      <line x1="659" y1="306" x2="659" y2="366" stroke="{p['a2']}" stroke-dasharray="3 3" stroke-width="1.6"/>
      <path d="M466 358 C538 356, 594 310, 659 310 C724 310, 780 356, 852 360 L852 366 L466 366 Z" fill="{p['a2']}" fill-opacity="0.16"/>
      <path id="fsc-{mode}" d="M466 358 C538 356, 594 310, 659 310 C724 310, 780 356, 852 360" fill="none" stroke="{p['a2']}" stroke-width="3" stroke-dasharray="430" class="cd-{uid}"/>
      <g class="p23">
        <circle cx="659" cy="310" r="6" fill="{p['a2']}"/>
        <circle cx="659" cy="310" r="11" fill="none" stroke="{p['a2']}" stroke-opacity="0.5">
          <animate attributeName="r" values="8;16;8" dur="2.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.85;0.1;0.85" dur="2.6s" repeatCount="indefinite"/>
        </circle>
      </g>
      <text x="466" y="384" font-family="{MONO}" font-size="9.5" fill="{p['subtle']}">-150 Hz</text>
      <text x="659" y="384" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a2']}">0 Hz</text>
      <text x="852" y="384" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{p['subtle']}">+150 Hz</text>

      <!-- Bottom-right Audit output -->
      <rect x="888" y="274" width="264" height="122" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <g class="p3">
        <rect x="888" y="274" width="264" height="122" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="2.6"/>
      </g>
      <text x="904" y="295" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a1']}">7-BLOCK AUDIT OUTPUT</text>
      <text x="904" y="320" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['text']}" class="p3">✓ Optimal slice + trace</text>
      <text x="904" y="320" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['muted']}" class="p1">… Collecting evidence</text>
      <text x="904" y="320" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['a3']}" class="p2">… Arbitrating 3-way vote</text>
      <text x="904" y="344" font-family="{SANS}" font-size="12" fill="{p['muted']}">! Uncertainty &amp; limits</text>
      <text x="904" y="368" font-family="{MONO}" font-size="10.5" fill="{p['a2']}">export: local .md / .pdf</text>"""
    return card_shell(
        1200, 440, p,
        "FreqScout Studio — Animated 3.0T Cardiac MRI Explainer",
        "Three real de-identified bSSFP slices, 3-way vote console, homogeneity curve, and 7-block audit output.",
        body, defs=defs, styles=styles,
    )


# ---------------------------------------------------------------------------
# 5. CURE OR CAUSE? (Signed KG Polarity Audit)
# ---------------------------------------------------------------------------

def build_cure(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"cc-{mode}"
    sx, sy, swb, shb = 424, 22, 746, 392
    defs, rect = stage_bg(uid, sx, sy, swb, shb, p)
    hud, hud_css = phase_hud(
        uid, sx, sy, swb, shb,
        ["01 / 03  SPLIT & KG", "02 / 03  SPOT BLINDNESS", "03 / 03  POLARITY SAFE"],
        [p["a1"], p["a3"], p["a2"]], [p["on1"], p["on3"], p["on2"]], p,
    )
    left = left_col(
        "KG SAFETY · MS. IN PREP", ["CURE OR", "CAUSE?"],
        ["Auditing polarity blindness when", "biomedical drug-repurposing models", "rank harmful drugs beside cures."],
        "57,835 BENEFIT vs 11,379 HARM PAIRS",
        ["OptimusKG v3.2", "TxGNN", "RotatE", "Qwen3-8B", "Typst"],
        p["a3"], p["on3"], p,
    )
    u_rows = [("Drug A", True), ("Harm X", False), ("Drug B", True), ("Harm Y", False), ("Drug C", True), ("Harm Z", False)]
    a_rows = [("Drug A", True), ("Drug B", True), ("Drug C", True), ("Harm X", False), ("Harm Y", False), ("Harm Z", False)]
    rows = ""
    for i, ((ln, lb), (rn, rb)) in enumerate(zip(u_rows, a_rows)):
        y = 114 + i * 32
        lc, lbg = (p["a2"], p["s2"]) if lb else (p["a3"], p["s3"])
        rc, rbg = (p["a2"], p["s2"]) if rb else (p["a3"], p["s3"])
        rows += (
            f'<rect x="756" y="{y}" width="174" height="26" fill="{lbg}" stroke="{lc}" stroke-width="1.2"/>'
            + (f'<rect x="756" y="{y}" width="174" height="26" fill="none" stroke="{lc}" stroke-width="2.8" class="p2"/>' if not lb else "")
            + f'<text x="766" y="{y+17}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p["text"]}">#{i+1} {ln}</text>'
            + f'<text x="920" y="{y+17}" text-anchor="end" font-family="{MONO}" font-size="10" font-weight="800" fill="{lc}">{"+" if lb else "×"}</text>'
            + f'<g class="p23">'
            + f'<rect x="966" y="{y}" width="174" height="26" fill="{rbg}" stroke="{rc}" stroke-width="1.2"/>'
            + (f'<rect x="966" y="{y}" width="174" height="26" fill="none" stroke="{rc}" stroke-width="2.8" class="p3"/>' if rb else "")
            + f'<text x="976" y="{y+17}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p["text"]}">#{i+1} {rn}</text>'
            + f'<text x="1130" y="{y+17}" text-anchor="end" font-family="{MONO}" font-size="10" font-weight="800" fill="{rc}">{"+" if rb else "×"}</text>'
            + f'</g>'
        )

    body = left + rect + f"""
      <text x="448" y="45" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['muted']}">OPTIMUSKG v3.2 POLARITY AUDIT (SCHEMATIC)</text>
      {hud}
      <rect x="444" y="64" width="268" height="218" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="460" y="85" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a3']}">SIGNED BIOMEDICAL GRAPH</text>
      <path id="ce1-{mode}" d="M492 122 L578 176" fill="none" stroke="{p['a2']}" stroke-width="2.6"/>
      <path id="ce2-{mode}" d="M492 232 L578 176" fill="none" stroke="{p['a2']}" stroke-width="2.6"/>
      <path id="ce3-{mode}" d="M578 176 L664 122" fill="none" stroke="{p['a3']}" stroke-width="2.6"/>
      <path id="ce4-{mode}" d="M578 176 L664 232" fill="none" stroke="{p['a3']}" stroke-width="2.6"/>
      <circle r="5" fill="{p['a2']}"><animateMotion dur="3s" repeatCount="indefinite"><mpath href="#ce1-{mode}"/></animateMotion></circle>
      <circle r="5" fill="{p['a2']}"><animateMotion dur="3s" begin="-1.5s" repeatCount="indefinite"><mpath href="#ce2-{mode}"/></animateMotion></circle>
      <circle r="5" fill="{p['a3']}"><animateMotion dur="3s" begin="-0.7s" repeatCount="indefinite"><mpath href="#ce3-{mode}"/></animateMotion></circle>
      <circle r="5" fill="{p['a3']}"><animateMotion dur="3s" begin="-2.2s" repeatCount="indefinite"><mpath href="#ce4-{mode}"/></animateMotion></circle>
      <circle cx="492" cy="122" r="20" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="2"/><text x="492" y="127" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="{p['a2']}">+</text>
      <circle cx="492" cy="232" r="20" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="2"/><text x="492" y="237" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="{p['a2']}">+</text>
      <circle cx="664" cy="122" r="20" fill="{p['s3']}" stroke="{p['a3']}" stroke-width="2"/><text x="664" y="127" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="{p['a3']}">×</text>
      <circle cx="664" cy="232" r="20" fill="{p['s3']}" stroke="{p['a3']}" stroke-width="2"/><text x="664" y="237" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="{p['a3']}">×</text>
      <circle cx="578" cy="176" r="30" fill="{p['s1']}" stroke="{p['a1']}" stroke-width="2.4"/><text x="578" y="180" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="800" fill="{p['text']}">DIS</text>
      <text x="492" y="268" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{p['a2']}">57.8k Benefit</text>
      <text x="664" y="268" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{p['a3']}">11.4k T1 Harm</text>

      <rect x="444" y="296" width="268" height="98" fill="{p['panel']}" stroke="{p['a2']}" stroke-width="2"/>
      <text x="460" y="317" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a2']}">ANALOGUE-AWARE SPLIT GATE</text>
      <text x="460" y="339" font-family="{SANS}" font-size="11.8" fill="{p['text']}">Morgan r2 Tanimoto ≥ 0.60</text>
      <text x="460" y="360" font-family="{MONO}" font-size="10.8" font-weight="700" fill="{p['a2']}">✓ 6/6 automated leakage checks</text>
      <text x="460" y="380" font-family="{MONO}" font-size="9.5" fill="{p['subtle']}">1,556 degree-matched pairs</text>

      <line x1="714" y1="176" x2="740" y2="176" stroke="{p['a3']}" stroke-width="2.5"/><polygon points="736,170 746,176 736,182" fill="{p['a3']}"/>
      <rect x="744" y="64" width="408" height="260" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="843" y="88" text-anchor="middle" font-family="{MONO}" font-size="10.2" font-weight="700" fill="{p['a3']}">BLIND HITS@10</text>
      <text x="843" y="103" text-anchor="middle" font-family="{MONO}" font-size="8.6" fill="{p['subtle']}">harm mixed near top</text>
      <text x="1053" y="88" text-anchor="middle" font-family="{MONO}" font-size="10.2" font-weight="700" fill="{p['a2']}">POLARITY-AWARE</text>
      <text x="1053" y="103" text-anchor="middle" font-family="{MONO}" font-size="8.6" fill="{p['subtle']}">treatments separated</text>
      <line x1="948" y1="78" x2="948" y2="306" stroke="{p['line']}" stroke-width="1"/>
      {rows}
      <line x1="962" y1="207" x2="1144" y2="207" stroke="{p['a2']}" stroke-dasharray="4 3" stroke-width="2.5" class="p3"/>

      <rect x="744" y="338" width="408" height="56" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="760" y="357" font-family="{MONO}" font-size="9.2" font-weight="700" fill="{p['muted']}">AUDITED MODEL FAMILIES (STAGE 3 TIER 1)</text>
      <text x="760" y="378" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['text']}">S1 Heuristics · S2 TxGNN · S3 RotatE · S4–5 Qwen3-8B</text>"""
    return card_shell(
        1200, 440, p,
        "Cure or Cause? — OptimusKG Polarity Audit Explainer",
        "Signed biomedical graph and blind vs polarity-aware Hits@10 ranking across S1–S5 models.",
        body, defs=defs, styles=hud_css,
    )


# ---------------------------------------------------------------------------
# 6. SMART IRRIGATION EDGE AI
# ---------------------------------------------------------------------------

def build_irrigation(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"ir-{mode}"
    sx, sy, swb, shb = 424, 22, 746, 392
    defs, rect = stage_bg(uid, sx, sy, swb, shb, p)
    hud, hud_css = phase_hud(
        uid, sx, sy, swb, shb,
        ["01 / 03  LORA TELEMETRY", "02 / 03  INT8 FORECAST", "03 / 03  3-TIER FALLBACK"],
        [p["a1"], p["a2"], p["a3"]], [p["on1"], p["on2"], p["on3"]], p,
    )
    styles = hud_css + f"""
    @keyframes irCurve-{uid} {{
      0%, 10% {{ stroke-dashoffset: 360; }}
      55%, 94% {{ stroke-dashoffset: 0; }}
      100% {{ stroke-dashoffset: 360; }}
    }}
    @keyframes t1Hi-{uid} {{ 0%, 66% {{ opacity: 1; }} 67%, 100% {{ opacity: 0; }} }}
    @keyframes t2Hi-{uid} {{ 0%, 66% {{ opacity: 0; }} 67%, 82% {{ opacity: 1; }} 83%, 100% {{ opacity: 0; }} }}
    @keyframes t3Hi-{uid} {{ 0%, 82% {{ opacity: 0; }} 83%, 99% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    .irc-{uid} {{ animation: irCurve-{uid} 9s ease-in-out infinite; }}
    .t1-{uid} {{ animation: t1Hi-{uid} 9s steps(1) infinite; }}
    .t2-{uid} {{ animation: t2Hi-{uid} 9s steps(1) infinite; }}
    .t3-{uid} {{ animation: t3Hi-{uid} 9s steps(1) infinite; }}"""

    left = left_col(
        "EDGE IOT · COMPLETED TEAM", ["SMART", "IRRIGATION AI"],
        ["Forecasts soil moisture on an ESP32", "to water early before stress, with", "graceful offline & fault fallback."],
        "0.853% RMSE · 0.72 KB · R² 0.9822",
        ["ESP32", "INT8 MLP", "LoRa 433MHz", "MQTT", "Node-RED"],
        p["a2"], p["on2"], p,
    )
    body = left + rect + f"""
      <text x="448" y="45" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['muted']}">TINYML PIPELINE · 2,160 HOURLY TEST ROWS</text>
      {hud}
      <rect x="446" y="68" width="128" height="58" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="460" y="91" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a2']}">NODE 1 · WHEAT</text>
      <text x="460" y="110" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">median + EMA</text>
      <rect x="446" y="140" width="128" height="58" fill="{p['panel']}" stroke="{p['a1']}" stroke-width="2.4"/>
      <text x="460" y="163" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a1']}">NODE 2 · TOMATO</text>
      <text x="460" y="182" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">LoRa SF7–SF12</text>
      <rect x="446" y="212" width="128" height="58" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="460" y="235" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a2']}">NODE 3 · CORN</text>
      <text x="460" y="254" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">deep sleep</text>

      <path d="M574 97 H610 V169 H642 M574 169 H642 M574 241 H610 V169" fill="none" stroke="{p['a1']}" stroke-width="2" stroke-dasharray="5 4"/>
      <path id="lbus-{mode}" d="M574 169 H642" fill="none" stroke="none"/>
      <circle r="5" fill="{p['a1']}"><animateMotion dur="2s" repeatCount="indefinite"><mpath href="#lbus-{mode}"/></animateMotion></circle>
      <rect x="578" y="68" width="60" height="17" fill="{p['panel']}" stroke="{p['a1']}" stroke-width="1.2"/>
      <text x="608" y="80" text-anchor="middle" font-family="{MONO}" font-size="8.2" font-weight="700" fill="{p['a1']}">433 MHz</text>

      <rect x="446" y="294" width="234" height="100" fill="{p['panel']}" stroke="{p['a2']}" stroke-width="2.2"/>
      <text x="462" y="317" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a2']}">ESP32 EDGE GATEWAY</text>
      <text x="462" y="340" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{p['text']}">INT8 MLP: 8→24→16→6</text>
      <text x="462" y="361" font-family="{SANS}" font-size="11.2" fill="{p['muted']}">Size: 0.72 KB (vs 2.80 KB FP32)</text>
      <text x="462" y="381" font-family="{MONO}" font-size="10" fill="{p['a1']}">32-slot MQTT ring buffer</text>

      <rect x="644" y="68" width="508" height="196" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.8"/>
      <text x="662" y="90" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['text']}">+1h … +6h MOISTURE FORECAST (ILLUSTRATIVE CURVE)</text>
      <line x1="668" y1="224" x2="1128" y2="224" stroke="{p['line']}" stroke-width="1.2"/>
      <rect x="668" y="182" width="460" height="42" fill="{p['a3']}" fill-opacity="0.10"/>
      <line x1="668" y1="182" x2="1128" y2="182" stroke="{p['a3']}" stroke-dasharray="5 4" stroke-width="1.6"/>
      <text x="1122" y="176" text-anchor="end" font-family="{MONO}" font-size="9" font-weight="700" fill="{p['a3']}">DRY THRESHOLD</text>
      <path d="M674 128 C754 132, 822 162, 892 178 C960 194, 1020 156, 1118 134" fill="none" stroke="{p['a2']}" stroke-width="3.4" stroke-dasharray="520" class="irc-{uid}"/>
      <line x1="892" y1="108" x2="892" y2="224" stroke="{p['a1']}" stroke-dasharray="3 3" stroke-width="1.4"/>
      <circle cx="892" cy="178" r="6" fill="{p['a1']}"/>
      <text x="892" y="242" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="{p['a1']}" class="p23">NOW · IRRIGATE EARLY</text>
      <text x="892" y="242" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="{p['a1']}" class="p1">NOW</text>
      <text x="674" y="242" font-family="{MONO}" font-size="9" fill="{p['subtle']}">measured</text>
      <text x="1122" y="242" text-anchor="end" font-family="{MONO}" font-size="9" fill="{p['a2']}">+6h projected</text>

      <!-- 3-Tier Fallback Cards -->
      <rect x="698" y="294" width="142" height="100" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.6"/>
      <rect x="698" y="294" width="142" height="100" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="2.8" class="t1-{uid}"/>
      <text x="769" y="320" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{p['a2']}">TIER 1 · ONLINE</text>
      <text x="769" y="344" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['text']}">ONLINE AI</text>
      <text x="769" y="366" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">+ rain fusion</text>

      <rect x="854" y="294" width="142" height="100" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.6"/>
      <rect x="854" y="294" width="142" height="100" fill="{p['s1']}" stroke="{p['a1']}" stroke-width="2.8" class="t2-{uid}"/>
      <text x="925" y="320" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{p['a1']}">TIER 2 · LINK OFF</text>
      <text x="925" y="344" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['text']}">OFFLINE EDGE</text>
      <text x="925" y="366" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">ring buffer</text>

      <rect x="1010" y="294" width="142" height="100" fill="{p['panel']}" stroke="{p['line']}" stroke-width="1.6"/>
      <rect x="1010" y="294" width="142" height="100" fill="{p['s3']}" stroke="{p['a3']}" stroke-width="2.8" class="t3-{uid}"/>
      <text x="1081" y="320" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{p['a3']}">TIER 3 · FAULT</text>
      <text x="1081" y="344" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['text']}">SAFE FALLBACK</text>
      <text x="1081" y="366" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{p['muted']}">threshold rule</text>"""
    return card_shell(
        1200, 440, p,
        "Smart Irrigation Edge AI — TinyML & Fallback Explainer",
        "LoRa 433 MHz sensor nodes feeding an ESP32 INT8 MLP (0.72 KB, RMSE 0.853%, R2 0.9822) with 3-tier fallback.",
        body, defs=defs, styles=styles,
    )


# ---------------------------------------------------------------------------
# 7. ADRE-CXR AGENT
# ---------------------------------------------------------------------------

def build_adre(mode: str) -> str:
    p = PALETTES[mode]
    uid = f"ad-{mode}"
    sx, sy, swb, shb = 424, 22, 746, 392
    defs, rect = stage_bg(uid, sx, sy, swb, shb, p)
    hud, hud_css = phase_hud(
        uid, sx, sy, swb, shb,
        ["01 / 03  SCAN CXR STUDY", "02 / 03  RETRIEVE EVIDENCE", "03 / 03  GROUNDED DRAFT"],
        [p["a1"], p["a3"], p["a2"]], [p["on1"], p["on3"], p["on2"]], p,
    )
    styles = hud_css + f"""
    @keyframes scanY-{uid} {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(156px); }}
    }}
    .scn-{uid} {{ animation: scanY-{uid} 3.2s ease-in-out infinite; }}"""

    left = left_col(
        "MEDICAL RAG · COLLABORATIVE", ["ADRE-CXR", "AGENT"],
        ["Adapts ADRE document reasoning to", "chest X-ray reporting: checks missing", "evidence & retrieves refs first."],
        "EVIDENCE-SEEKING REPORT DRAFTING",
        ["LLM Agent", "Medical RAG", "Chest X-Ray", "ADRE", "Python"],
        p["a1"], p["on1"], p,
    )
    body = left + rect + f"""
      <text x="448" y="45" font-family="{MONO}" font-size="11" font-weight="700" fill="{p['muted']}">AGENTIC EVIDENCE-RETRIEVAL LOOP (DIAGRAM)</text>
      {hud}

      <!-- CXR Silhouette -->
      <rect x="446" y="68" width="214" height="314" fill="#080C12" stroke="{p['line']}" stroke-width="2"/>
      <rect x="446" y="68" width="214" height="314" fill="none" stroke="#38BDF8" stroke-width="3" class="p1"/>
      <text x="553" y="92" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="#38BDF8">CXR INPUT · PA VIEW</text>
      <line x1="496" y1="126" x2="610" y2="126" stroke="#8FA1B4" stroke-width="4" stroke-linecap="round"/>
      <rect x="548" y="122" width="10" height="178" rx="4" fill="#64748B" opacity="0.75"/>
      <ellipse cx="516" cy="212" rx="34" ry="74" fill="#2A3646" stroke="#536578" stroke-width="2"/>
      <ellipse cx="590" cy="212" rx="34" ry="74" fill="#2A3646" stroke="#536578" stroke-width="2"/>
      <line x1="460" y1="128" x2="646" y2="128" stroke="#38BDF8" stroke-width="2.5" opacity="0.88" class="scn-{uid}"/>
      <rect x="568" y="182" width="44" height="44" fill="#F43F5E" fill-opacity="0.18" stroke="#FB7185" stroke-width="2.2"/>
      <text x="553" y="346" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#FB7185">FLAG: VERIFY CUE</text>
      <text x="553" y="366" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#7D90A4">illustrative silhouette</text>

      <!-- Agent Box -->
      <line x1="660" y1="150" x2="692" y2="150" stroke="{p['a1']}" stroke-width="2.4"/><polygon points="688,144 698,150 688,156" fill="{p['a1']}"/>
      <rect x="700" y="90" width="186" height="122" fill="{p['panel']}" stroke="{p['a1']}" stroke-width="2.2"/>
      <rect x="700" y="90" width="186" height="122" fill="none" stroke="{p['a3']}" stroke-width="2.6" class="p2"/>
      <text x="793" y="116" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{p['a1']}">ADRE LLM AGENT</text>
      <text x="793" y="142" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{p['text']}">1. Check missing</text>
      <text x="793" y="160" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{p['muted']}">clinical evidence</text>
      <text x="793" y="186" text-anchor="middle" font-family="{MONO}" font-size="9.8" font-weight="700" fill="{p['a3']}">→ 2. Issue RAG query</text>

      <!-- Bidirectional RAG Packets -->
      <path id="ragD-{mode}" d="M772 212 L772 262" fill="none" stroke="{p['a3']}" stroke-width="2" stroke-dasharray="4 3"/>
      <path id="ragU-{mode}" d="M814 262 L814 212" fill="none" stroke="{p['a2']}" stroke-width="2.2"/>
      <circle r="4.6" fill="{p['a3']}"><animateMotion dur="1.5s" repeatCount="indefinite"><mpath href="#ragD-{mode}"/></animateMotion></circle>
      <circle r="4.6" fill="{p['a2']}"><animateMotion dur="1.5s" begin="-0.75s" repeatCount="indefinite"><mpath href="#ragU-{mode}"/></animateMotion></circle>

      <!-- Medical References DB -->
      <path d="M718 282 v70 a75 18 0 0 0 150 0 v-70" fill="{p['s1']}" stroke="{p['a1']}" stroke-width="2"/>
      <ellipse cx="793" cy="282" rx="75" ry="18" fill="{p['panel2']}" stroke="{p['a1']}" stroke-width="2"/>
      <text x="793" y="324" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="800" fill="{p['text']}">MEDICAL</text>
      <text x="793" y="340" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a1']}">REFERENCES</text>

      <!-- Grounded Report Output -->
      <line x1="886" y1="150" x2="918" y2="150" stroke="{p['a2']}" stroke-width="2.4"/><polygon points="914,144 924,150 914,156" fill="{p['a2']}"/>
      <rect x="926" y="76" width="224" height="296" fill="{p['panel']}" stroke="{p['line']}" stroke-width="2"/>
      <rect x="926" y="76" width="224" height="296" fill="none" stroke="{p['a2']}" stroke-width="2.8" class="p3"/>
      <rect x="926" y="76" width="224" height="34" fill="{p['a2']}"/>
      <text x="1038" y="98" text-anchor="middle" font-family="{MONO}" font-size="10.8" font-weight="800" fill="{p['on2']}">GROUNDED REPORT</text>
      <text x="944" y="138" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['muted']}">FINDINGS</text>
      <rect x="944" y="148" width="144" height="9" fill="{p['text']}" opacity="0.72" class="p23"/>
      <g class="p3">
        <rect x="1096" y="145" width="38" height="15" fill="{p['s2']}" stroke="{p['a2']}"/>
        <text x="1115" y="156" text-anchor="middle" font-family="{MONO}" font-size="8.2" font-weight="700" fill="{p['a2']}">[R1]</text>
      </g>
      <rect x="944" y="176" width="128" height="9" fill="{p['muted']}" opacity="0.65" class="p23"/>
      <rect x="944" y="196" width="154" height="9" fill="{p['text']}" opacity="0.72" class="p3"/>
      <g class="p3">
        <rect x="1096" y="193" width="38" height="15" fill="{p['s1']}" stroke="{p['a1']}"/>
        <text x="1115" y="204" text-anchor="middle" font-family="{MONO}" font-size="8.2" font-weight="700" fill="{p['a1']}">[R2]</text>
      </g>
      <line x1="944" y1="226" x2="1132" y2="226" stroke="{p['line']}"/>
      <text x="944" y="250" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['muted']}">IMPRESSION</text>
      <rect x="944" y="262" width="176" height="9" fill="{p['text']}" opacity="0.7" class="p3"/>
      <rect x="944" y="282" width="120" height="9" fill="{p['muted']}" opacity="0.55" class="p3"/>
      <rect x="944" y="316" width="188" height="36" fill="{p['panel2']}" stroke="{p['line']}"/>
      <text x="1038" y="338" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['subtle']}" class="p1">… DRAFTING</text>
      <text x="1038" y="338" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a3']}" class="p2">… RETRIEVING</text>
      <g class="p3">
        <rect x="944" y="316" width="188" height="36" fill="{p['s2']}" stroke="{p['a2']}" stroke-width="1.8"/>
        <text x="1038" y="338" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{p['a2']}">✓ EVIDENCE LINKED</text>
      </g>"""
    return card_shell(
        1200, 440, p,
        "ADRE-CXR Agent — Evidence-Grounded Radiology Explainer",
        "PA chest X-ray silhouette scan, ADRE LLM agent querying medical references, and grounded report drafting.",
        body, defs=defs, styles=styles,
    )


# ---------------------------------------------------------------------------
# 9. MORE INFO, EXPERIENCE & SOLAR PV
# ---------------------------------------------------------------------------

def build_more(mode: str) -> str:
    p = PALETTES[mode]
    exps = [
        ("TUKL R&D Lab, NUST", "AI/ML Research Intern · Agentic cardiac MRI offset selection", p["a1"]),
        ("Cybersecurity Zone, NSTP & AgIStreams", "Cybersecurity Intern · Nmap, Metasploit & LLM reporting", p["a3"]),
        ("Murabbi Pvt Ltd", "AI & ML Intern · CNN skin-cancer detection & classification", p["a2"]),
        ("Freelance AI Developer", "AI agents, n8n automations & full-stack apps (Fiverr)", p["subtle"]),
    ]
    es = f'<line x1="48" y1="78" x2="48" y2="206" stroke="{p["line"]}" stroke-width="2"/>'
    for i, (org, desc, col) in enumerate(exps):
        y = 82 + i * 40
        es += (
            f'<circle cx="48" cy="{y}" r="6" fill="{col}"/>'
            f'<text x="68" y="{y - 2}" font-family="{SANS}" font-size="13.5" font-weight="800" fill="{p["text"]}">{esc(org)}</text>'
            f'<text x="68" y="{y + 15}" font-family="{MONO}" font-size="10.8" fill="{p["muted"]}">{esc(desc)}</text>'
        )
    body = f"""
      <text x="36" y="42" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{p['a1']}">EXPERIENCE</text>
      <line x1="36" y1="54" x2="670" y2="54" stroke="{p['line']}" stroke-width="1.2"/>
      {es}
      <rect x="704" y="26" width="466" height="108" fill="{p['panel2']}" stroke="{p['a2']}" stroke-width="2"/>
      <text x="724" y="50" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a2']}">ADDITIONAL BUILD · COMPLETED</text>
      <text x="724" y="76" font-family="{SANS}" font-size="17" font-weight="800" fill="{p['text']}">Solar PV Panel Fault Classification</text>
      <text x="724" y="99" font-family="{SANS}" font-size="11.6" fill="{p['muted']}">6-class panel preprocessing · EfficientNetV2B0</text>
      <text x="724" y="119" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p['a2']}">→ Exported to Keras + TFLite (FP32 &amp; INT8)</text>
      <g transform="translate(1102, 48)">
        <rect x="0" y="0" width="24" height="24" fill="{p['a1']}" fill-opacity="0.35" stroke="{p['a1']}"/>
        <rect x="28" y="0" width="24" height="24" fill="{p['a3']}" fill-opacity="0.85" stroke="{p['a3']}" style="animation: pulseOp 2.8s ease-in-out infinite;"/>
        <rect x="0" y="28" width="24" height="24" fill="{p['a1']}" fill-opacity="0.35" stroke="{p['a1']}"/>
        <rect x="28" y="28" width="24" height="24" fill="{p['a1']}" fill-opacity="0.35" stroke="{p['a1']}"/>
      </g>
      <rect x="704" y="148" width="466" height="74" fill="{p['panel2']}" stroke="{p['line']}" stroke-width="1.6"/>
      <text x="724" y="172" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{p['a3']}">CURRENTLY · COLLABORATION</text>
      <text x="724" y="195" font-family="{SANS}" font-size="12" fill="{p['text']}">Preparing for M.Sc. in Data Engineering &amp; AI. Open to research</text>
      <text x="724" y="212" font-family="{SANS}" font-size="12" fill="{p['muted']}">collaborations in checkable medical-imaging &amp; agentic AI.</text>"""
    return card_shell(
        1200, 248, p,
        "Experience, Solar PV Fault Classification & Collaboration",
        "Internships at TUKL R&D Lab, NSTP/AgIStreams, Murabbi, Freelance AI on Fiverr, and Solar PV compact build card.",
        body,
    )


# ---------------------------------------------------------------------------
# 10. TOOLBOX & LIVE STATS FOOTER
# ---------------------------------------------------------------------------

def build_toolbox(mode: str, stats: dict) -> str:
    p = PALETTES[mode]
    repos = stats.get("public_repos", 20)
    contribs = stats.get("contributions_total", 200)
    collab = stats.get("collab_repos", 6)
    updated = stats.get("updated_at", "2026-12-29")
    body = (
        f'<text x="36" y="40" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p["a1"]}">ML &amp; IMAGING</text>'
        + chip_row(["Python", "PyTorch", "TensorFlow", "TFLite INT8"], 36, 52, 390, p)
        + f'<text x="430" y="40" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p["a3"]}">AGENTIC, RAG &amp; KGs</text>'
        + chip_row(["LangGraph", "RAG", "Evaluations", "Typst"], 430, 52, 790, p)
        + f'<text x="808" y="40" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{p["a2"]}">SYSTEMS &amp; EDGE</text>'
        + chip_row(["TypeScript", "Next.js", "FastAPI", "ESP32", "MQTT", "LoRa", "n8n"], 808, 52, 1170, p)
        + f'<line x1="36" y1="118" x2="1164" y2="118" stroke="{p["line"]}" stroke-opacity="0.5"/>'
        + f'<text x="600" y="138" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{p["subtle"]}">'
        + f'@TaimoorAsad   ·   {esc(repos)} public repos   ·   {esc(contribs)} contribs/yr   ·   {esc(collab)} collab   ·   updated {esc(updated)}</text>'
    )
    return card_shell(
        1200, 154, p,
        "Toolbox and Live Stats Footer",
        f"Skills across ML, RAG/KGs, and edge systems; {repos} public repos, {contribs} contributions/yr.",
        body,
    )


def validate_svg(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    ET.fromstring(txt)
    kb = path.stat().st_size / 1024.0
    if kb > 500:
        raise ValueError(f"{path.name} exceeds 500 KB ({kb:.1f} KB)")


def update_readme_recent(stats: dict) -> None:
    if not README.exists():
        return
    txt = README.read_text(encoding="utf-8")
    sm, em = "<!-- AUTO:RECENT:START -->", "<!-- AUTO:RECENT:END -->"
    if sm not in txt or em not in txt:
        return
    lines = [
        f"- **[{it['label']}]({it['url']})** — {it['note']} *(pushed {it['date_short']})*"
        for it in (stats.get("recent") or [])
    ]
    if not lines:
        return
    block = sm + "\n" + "\n".join(lines) + "\n" + em
    new_txt = re.sub(re.escape(sm) + r".*?" + re.escape(em), block, txt, flags=re.S)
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
        p = PALETTES[mode]
        outputs = {
            f"t2-hero-{mode}.svg": build_hero(mode, stats),
            f"t2-dossier-{mode}.svg": build_dossier(mode, stats),
            f"t2-sec-01-{mode}.svg": build_section(mode, "01", "Featured Research & System Explainers", "4 animated 1200×440 explainer SVGs", p["a1"], p["on1"]),
            f"t2-freqscout-{mode}.svg": build_freqscout(mode, mri_neg, mri_zero, mri_pos),
            f"t2-cure-{mode}.svg": build_cure(mode),
            f"t2-irrigation-{mode}.svg": build_irrigation(mode),
            f"t2-adre-{mode}.svg": build_adre(mode),
            f"t2-sec-02-{mode}.svg": build_section(mode, "02", "More Info, Experience & Toolbox", "background · additional work · stack", p["a2"], p["on2"]),
            f"t2-more-{mode}.svg": build_more(mode),
            f"t2-toolbox-{mode}.svg": build_toolbox(mode, stats),
        }
        for name, content in outputs.items():
            out = ASSETS / name
            out.write_text(content, encoding="utf-8")
            validate_svg(out)
            generated.append(out)

    update_readme_recent(stats)
    for fp in generated:
        print(f"OK  {fp.name:<28} {fp.stat().st_size / 1024:6.1f} KB")
    print(f"Validated {len(generated)} SVGs cleanly.")


if __name__ == "__main__":
    main()
