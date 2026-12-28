#!/usr/bin/env python3
"""Generate the visual-first GitHub profile assets (Light & Dark themes)
for TaimoorAsad/TaimoorAsad.

Usage:
    python scripts/generate_assets.py --mri-grid <path-to-deidentified-grid.png>

Produces:
    assets/hero-banner-{light,dark}.gif            (920x210 full-width seamless hero)
    assets/research-constellation-{light,dark}.svg (animated node-link constellation)
    assets/arch-freqscout-{light,dark}.gif         (real de-identified 3.0T MRI pipeline)
    assets/arch-cure-or-cause-{light,dark}.gif     (biomedical KG polarity audit flow)
    assets/arch-irrigation-{light,dark}.gif        (ESP32 + LoRa + INT8 + 3-tier fallback)
    assets/arch-adre-cxr-{light,dark}.gif          (evidence-seeking CXR report agent)
    assets/divider-0{1..4}-{light,dark}.svg
"""

from __future__ import annotations

import argparse
import html
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PALETTES = {
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "surface2": "#EFF3F8",
        "ink": "#0F172A",
        "muted": "#475569",
        "subtle": "#64748B",
        "border": "#CBD5E1",
        "grid": "#E2E8F0",
        "cyan": "#0284C7",
        "cyan_bg": "#E0F2FE",
        "violet": "#7C3AED",
        "violet_bg": "#EDE9FE",
        "emerald": "#059669",
        "emerald_bg": "#D1FAE5",
        "alert": "#DC2626",
        "alert_bg": "#FEE2E2",
        "hero_b": "#EFF6FF",
    },
    "dark": {
        "bg": "#0D1117",
        "surface": "#121826",
        "surface2": "#182132",
        "ink": "#F1F5F9",
        "muted": "#94A3B8",
        "subtle": "#64748B",
        "border": "#263244",
        "grid": "#1A2436",
        "cyan": "#38BDF8",
        "cyan_bg": "#0C2538",
        "violet": "#A78BFA",
        "violet_bg": "#211A3B",
        "emerald": "#34D399",
        "emerald_bg": "#0E2920",
        "alert": "#F87171",
        "alert_bg": "#36181C",
        "hero_b": "#111A2E",
    },
}

DIVIDERS = [
    ("01", "Research Constellation", "cyan"),
    ("02", "System Architectures", "violet"),
    ("03", "Tools & Experience", "emerald"),
    ("04", "Contact", "cyan"),
]


def hex_rgb(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)


def blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fonts() -> dict[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    sb = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    sr = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    mb = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\courbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    mr = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    return {
        "hero_name": load_font(sb, 48),
        "hero_sub": load_font(sr, 16),
        "hero_kick": load_font(mb, 12),
        "cap_b": load_font(mb, 11),
        "cap_r": load_font(mr, 10),
        "step_k": load_font(mb, 10),
        "card_t": load_font(sb, 14),
        "card_s": load_font(sr, 11),
        "card_m": load_font(mr, 10),
        "tag": load_font(mb, 9),
    }


def draw_rr(draw: ImageDraw.ImageDraw, xy: list[float], r: int, fill=None, outline=None, width: int = 1):
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def draw_arrow(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int], active: bool = False):
    w = 3 if active else 2
    draw.line([(x0, y), (x1 - 6, y)], fill=color, width=w)
    draw.polygon([(x1 - 7, y - 5), (x1, y), (x1 - 7, y + 5)], fill=color)


# ---------------------------------------------------------------------------
# 1. Full-width seamless Hero Banner (BIG name + BIG generic kinetic mark)
# ---------------------------------------------------------------------------

def write_hero_banner_gif(mode: str, p: dict[str, str]) -> None:
    W, H = 920, 212
    fb = fonts()
    bg = hex_rgb(p["bg"])
    bg2 = hex_rgb(p["hero_b"])
    surface = hex_rgb(p["surface"])
    ink = hex_rgb(p["ink"])
    muted = hex_rgb(p["muted"])
    subtle = hex_rgb(p["subtle"])
    border = hex_rgb(p["border"])
    grid = hex_rgb(p["grid"])
    cyan = hex_rgb(p["cyan"])
    violet = hex_rgb(p["violet"])
    emerald = hex_rgb(p["emerald"])

    # Pre-render static background gradient + subtle grid once
    base = Image.new("RGB", (W, H), bg)
    bdraw = ImageDraw.Draw(base)
    for x in range(W):
        t = x / (W - 1)
        col = blend(bg, bg2, t * 0.85)
        bdraw.line([(x, 0), (x, H)], fill=col)
    for gx in range(0, W, 32):
        bdraw.line([(gx, 0), (gx, H)], fill=grid, width=1)
    for gy in range(0, H, 32):
        bdraw.line([(0, gy), (W, gy)], fill=grid, width=1)
    draw_rr(bdraw, [0, 0, W - 1, H - 1], 12, outline=border, width=1)

    # Left typography (BIG & commanding — no small table shrink!)
    bdraw.rectangle([30, 32, 40, 42], fill=cyan)
    bdraw.text((48, 30), "SEECS, NUST  ·  TUKL R&D LAB  ·  B.S. SE '27", font=fb["hero_kick"], fill=cyan)
    bdraw.text((30, 56), "Mohammad", font=fb["hero_name"], fill=ink)
    bdraw.text((30, 108), "Taimoor Asad", font=fb["hero_name"], fill=ink)
    bdraw.text((32, 170), "Checkable AI — medical imaging, biomedical safety & edge systems.", font=fb["hero_sub"], fill=muted)

    # Right generic kinetic mark box center (completely non-MRI abstract geometry)
    box_s = 166
    bx0, by0 = W - box_s - 28, (H - box_s) // 2
    cx, cy = bx0 + box_s / 2, by0 + box_s / 2

    n_frames = 30
    frames: list[Image.Image] = []
    for i in range(n_frames):
        t = (i / n_frames) * 2.0 * math.pi
        img = base.copy()
        draw = ImageDraw.Draw(img)

        # Bottom animated accent sweep bar
        bar_w = 180
        bar_x = int(30 + (W - 60 - bar_w) * (0.5 - 0.5 * math.cos(t)))
        draw.rectangle([30, H - 5, W - 30, H - 2], fill=grid)
        draw.rectangle([bar_x, H - 5, bar_x + bar_w, H - 2], fill=cyan)

        # Subtle backdrop for generic kinetic mark
        draw_rr(draw, [bx0, by0, bx0 + box_s, by0 + box_s], 10, fill=surface, outline=border, width=1)
        # Registration corner ticks
        tl = 9
        for ox, oy, dx, dy in (
            (bx0 + 10, by0 + 10, 1, 1),
            (bx0 + box_s - 10, by0 + 10, -1, 1),
            (bx0 + 10, by0 + box_s - 10, 1, -1),
            (bx0 + box_s - 10, by0 + box_s - 10, -1, -1),
        ):
            draw.line([(ox, oy), (ox + dx * tl, oy)], fill=ink, width=2)
            draw.line([(ox, oy), (ox, oy + dy * tl)], fill=ink, width=2)

        # Supersampled rotating generic nested wireframes + orbiting dual nodes
        for radius, speed, lw, col in (
            (54, 0.5, 2, ink),
            (37, -1.0, 2, subtle),
        ):
            ang = t * speed + math.pi / 4
            pts = [
                (cx + radius * math.cos(ang + k * math.pi / 2),
                 cy + radius * math.sin(ang + k * math.pi / 2))
                for k in range(4)
            ]
            draw.polygon(pts, outline=col, width=lw)

        # Crosshair & pulsing center
        draw.line([(cx - 11, cy), (cx + 11, cy)], fill=ink, width=1)
        draw.line([(cx, cy - 11), (cx, cy + 11)], fill=ink, width=1)
        sq = 4.5 + 1.5 * math.sin(t * 2)
        draw.rectangle([cx - sq, cy - sq, cx + sq, cy + sq], fill=cyan)

        # Orbiting cyan + violet nodes (generic abstract motion)
        orb_r = 56
        for trail in (3, 2, 1):
            ta = t - trail * 0.16
            tx = cx + orb_r * math.cos(ta)
            ty = cy + orb_r * math.sin(ta)
            tr = 5.0 - trail * 1.1
            draw.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=border if trail == 3 else subtle)
        px = cx + orb_r * math.cos(t)
        py = cy + orb_r * math.sin(t)
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=cyan)

        vx = cx + 38 * math.cos(-t + 1.2)
        vy = cy + 38 * math.sin(-t + 1.2)
        draw.ellipse([vx - 4.5, vy - 4.5, vx + 4.5, vy + 4.5], fill=violet)

        # Tiny emerald anchor dot pulsing
        er = 3.0 + 1.0 * math.cos(t * 2)
        draw.ellipse([bx0 + box_s - 18 - er, by0 + 18 - er, bx0 + box_s - 18 + er, by0 + 18 + er], fill=emerald)

        frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=96))

    out = ASSETS / f"hero-banner-{mode}.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=70, loop=0, optimize=True)


# ---------------------------------------------------------------------------
# 2. Animated Research Constellation SVG (matches user's reference!)
# ---------------------------------------------------------------------------

def write_constellation_svg(mode: str, p: dict[str, str]) -> None:
    hf = "Helvetica Neue, Segoe UI, Arial, sans-serif"
    mf = "Cascadia Code, Consolas, Courier New, monospace"
    svg = f"""<svg viewBox="0 0 920 212" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Research Constellation linking Checkable AI Systems to three pillars and five projects">
  <rect x="0.5" y="0.5" width="919" height="211" rx="12" fill="{p['surface']}" stroke="{p['border']}"/>
  <text x="22" y="24" font-family="{mf}" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="{p['cyan']}">RESEARCH CONSTELLATION</text>

  <!-- Connecting curves: Hub (156,112) -> 3 Pillars (348, 62 / 112 / 162) -->
  <path id="c-img" d="M 156 112 C 235 112, 260 62, 348 62" fill="none" stroke="{p['cyan']}" stroke-width="1.6" stroke-opacity="0.5"/>
  <path id="c-kg"  d="M 156 112 L 348 112" fill="none" stroke="{p['violet']}" stroke-width="1.6" stroke-opacity="0.5"/>
  <path id="c-edg" d="M 156 112 C 235 112, 260 162, 348 162" fill="none" stroke="{p['emerald']}" stroke-width="1.6" stroke-opacity="0.5"/>

  <!-- Curves: Pillars -> 5 Project pills (x=622, evenly spaced y=48,80,112,144,176) -->
  <path d="M 520 62 C 566 62, 578 48, 622 48" fill="none" stroke="{p['cyan']}" stroke-width="1.4" stroke-opacity="0.42"/>
  <path d="M 520 62 C 566 62, 578 80, 622 80" fill="none" stroke="{p['cyan']}" stroke-width="1.4" stroke-opacity="0.42"/>
  <path d="M 520 112 L 622 112" fill="none" stroke="{p['violet']}" stroke-width="1.4" stroke-opacity="0.48"/>
  <path d="M 520 162 C 566 162, 578 144, 622 144" fill="none" stroke="{p['emerald']}" stroke-width="1.4" stroke-opacity="0.42"/>
  <path d="M 520 162 C 566 162, 578 176, 622 176" fill="none" stroke="{p['emerald']}" stroke-width="1.4" stroke-opacity="0.42"/>

  <!-- Subtle traveling signal dots along Hub -> Pillar paths -->
  <circle r="3" fill="{p['cyan']}">
    <animateMotion dur="3.6s" repeatCount="indefinite" path="M 156 112 C 235 112, 260 62, 348 62"/>
  </circle>
  <circle r="3" fill="{p['violet']}">
    <animateMotion dur="4.0s" begin="1.1s" repeatCount="indefinite" path="M 156 112 L 348 112"/>
  </circle>
  <circle r="3" fill="{p['emerald']}">
    <animateMotion dur="3.8s" begin="2.0s" repeatCount="indefinite" path="M 156 112 C 235 112, 260 162, 348 162"/>
  </circle>

  <!-- Left Core Hub with rotating outer dashed ring -->
  <g transform="translate(156, 112)">
    <circle r="54" fill="none" stroke="{p['cyan']}" stroke-opacity="0.32" stroke-width="1.3" stroke-dasharray="4 4">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
    </circle>
    <circle r="44" fill="{p['cyan_bg']}" stroke="{p['cyan']}" stroke-width="2"/>
    <text y="-4" text-anchor="middle" font-family="{hf}" font-size="13" font-weight="700" fill="{p['ink']}">Checkable</text>
    <text y="13" text-anchor="middle" font-family="{hf}" font-size="12.5" font-weight="700" fill="{p['cyan']}">AI Systems</text>
  </g>

  <!-- Middle 3 Pillar Nodes -->
  <circle cx="348" cy="62" r="7.5" fill="{p['cyan']}"/>
  <text x="364" y="66.5" font-family="{hf}" font-size="13.5" font-weight="700" fill="{p['ink']}">Medical Imaging</text>

  <circle cx="348" cy="112" r="7.5" fill="{p['violet']}"/>
  <text x="364" y="116.5" font-family="{hf}" font-size="13.5" font-weight="700" fill="{p['ink']}">Biomedical Safety &amp; KGs</text>

  <circle cx="348" cy="162" r="7.5" fill="{p['emerald']}"/>
  <text x="364" y="166.5" font-family="{hf}" font-size="13.5" font-weight="700" fill="{p['ink']}">Edge &amp; Fallback AI</text>

  <!-- Right 5 Evenly Spaced Project Pills -->
  <rect x="622" y="36" width="272" height="24" rx="12" fill="{p['cyan_bg']}" stroke="{p['cyan']}" stroke-opacity="0.55"/>
  <text x="636" y="52" font-family="{hf}" font-size="11.5" font-weight="700" fill="{p['ink']}">FreqScout Studio</text>
  <text x="881" y="51.5" text-anchor="end" font-family="{mf}" font-size="9" font-weight="700" fill="{p['cyan']}">dev</text>

  <rect x="622" y="68" width="272" height="24" rx="12" fill="{p['cyan_bg']}" stroke="{p['cyan']}" stroke-opacity="0.55"/>
  <text x="636" y="84" font-family="{hf}" font-size="11.5" font-weight="700" fill="{p['ink']}">ADRE-CXR</text>
  <text x="881" y="83.5" text-anchor="end" font-family="{mf}" font-size="9" font-weight="700" fill="{p['cyan']}">collab</text>

  <rect x="622" y="100" width="272" height="24" rx="12" fill="{p['violet_bg']}" stroke="{p['violet']}" stroke-opacity="0.6"/>
  <text x="636" y="116" font-family="{hf}" font-size="11.5" font-weight="700" fill="{p['ink']}">Cure or Cause?</text>
  <text x="881" y="115.5" text-anchor="end" font-family="{mf}" font-size="9" font-weight="700" fill="{p['violet']}">ms. prep</text>

  <rect x="622" y="132" width="272" height="24" rx="12" fill="{p['emerald_bg']}" stroke="{p['emerald']}" stroke-opacity="0.55"/>
  <text x="636" y="148" font-family="{hf}" font-size="11.5" font-weight="700" fill="{p['ink']}">Smart Irrigation Edge AI</text>
  <text x="881" y="147.5" text-anchor="end" font-family="{mf}" font-size="9" font-weight="700" fill="{p['emerald']}">done</text>

  <rect x="622" y="164" width="272" height="24" rx="12" fill="{p['emerald_bg']}" stroke="{p['emerald']}" stroke-opacity="0.55"/>
  <text x="636" y="180" font-family="{hf}" font-size="11.5" font-weight="700" fill="{p['ink']}">Solar PV Fault Class.</text>
  <text x="881" y="179.5" text-anchor="end" font-family="{mf}" font-size="9" font-weight="700" fill="{p['emerald']}">done</text>
</svg>
"""
    (ASSETS / f"research-constellation-{mode}.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 3. Minimal XML-escaped Section Dividers
# ---------------------------------------------------------------------------

def write_dividers(mode: str, p: dict[str, str]) -> None:
    mf = "Cascadia Code, Consolas, Courier New, monospace"
    for num, label, accent_key in DIVIDERS:
        upper = label.upper()
        esc_label = html.escape(label, quote=True)
        esc_upper = html.escape(upper, quote=True)
        rule_x = 38 + len(f"{num} // {upper}") * 8.1
        svg = f"""<svg viewBox="0 0 920 26" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Section {num}: {esc_label}">
  <rect width="920" height="26" fill="{p['bg']}"/>
  <circle cx="5" cy="13" r="4" fill="{p[accent_key]}"/>
  <text x="17" y="17" font-family="{mf}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{p['ink']}">{num} // {esc_upper}</text>
  <line x1="{rule_x:.0f}" y1="13" x2="920" y2="13" stroke="{p['border']}" stroke-width="1.2"/>
</svg>
"""
        (ASSETS / f"divider-{num}-{mode}.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# 4. Architecture GIF #1 — FreqScout (REAL de-identified 3.0T bSSFP slices)
# ---------------------------------------------------------------------------

def crop_real_mri_slices(grid_path: Path) -> list[tuple[str, Image.Image]]:
    im = Image.open(grid_path).convert("RGB")
    specs = [
        ("-100 Hz", (494, 68)),
        ("0 Hz", (1458, 68)),
        ("+100 Hz", (735, 324)),
    ]
    return [
        (lbl, im.crop((x0 + 12, y0 + 42, x0 + 148, y0 + 178)).resize((114, 114), Image.LANCZOS))
        for lbl, (x0, y0) in specs
    ]


def write_arch_freqscout(mode: str, p: dict[str, str], mri_slices: list[tuple[str, Image.Image]]) -> None:
    W, H = 920, 184
    fb = fonts()
    bg, panel = hex_rgb(p["bg"]), hex_rgb(p["surface"])
    ink, muted, subtle = hex_rgb(p["ink"]), hex_rgb(p["muted"]), hex_rgb(p["subtle"])
    cyan, emerald, alert = hex_rgb(p["cyan"]), hex_rgb(p["emerald"]), hex_rgb(p["alert"])
    border = hex_rgb(p["border"])

    stages = [
        ("01 / SEGMENT", "LV / MYO / RV", "Consensus mask", "BFM homogeneity"),
        ("02 / VOTE", "3-Method Check", "Visual · Anatomy · Neural", "Gated arbitration"),
        ("03 / EXPOSE", "7-Block Audit", "Uncertainty + limits", "Local .md / .pdf"),
    ]
    seq = [(0, 0, 1100), (2, 1, 1200), (1, 2, 2200)]

    frames, durations = [], []
    for act_slice, act_stage, dur in seq:
        for pulse in (0, 1):
            img = Image.new("RGB", (W, H), panel)
            draw = ImageDraw.Draw(img)
            draw_rr(draw, [0, 0, W - 1, H - 1], 10, outline=border, width=1)
            draw.text((16, 10), "ARCH 01 · FREQSCOUT STUDIO  (3.0T bSSFP CARDIAC MRI)", font=fb["cap_b"], fill=ink)
            rt = "real de-identified slices · zero PHI"
            draw.text((W - 16 - draw.textlength(rt, font=fb["cap_r"]), 11), rt, font=fb["cap_r"], fill=subtle)
            draw.line([(16, 28), (W - 16, 28)], fill=border, width=1)

            ty, ts, gap, sx = 40, 114, 12, 16
            for idx, (lbl, sl) in enumerate(mri_slices):
                tx = sx + idx * (ts + gap)
                is_act = idx == act_slice
                is_lock = idx == 1 and act_slice == 1
                img.paste(sl, (tx, ty))
                bcol = emerald if is_lock else (alert if (is_act and idx == 2) else (cyan if is_act else border))
                draw.rectangle([tx - 1, ty - 1, tx + ts, ty + ts], outline=bcol, width=3 if is_act else 1)
                if is_lock:
                    draw.rectangle([tx, ty, tx + 44, ty + 16], fill=emerald)
                    draw.text((tx + 8, ty + 3), "LOCK", font=fb["tag"], fill=bg)
                elif is_act and pulse == 0:
                    tag = "BAND!" if idx == 2 else "SCAN"
                    draw.rectangle([tx, ty, tx + 46, ty + 16], fill=bcol)
                    draw.text((tx + 7, ty + 3), tag, font=fb["tag"], fill=bg)
                lcol = bcol if is_act else subtle
                lw = draw.textlength(lbl, font=fb["cap_b"] if is_act else fb["cap_r"])
                draw.text((tx + (ts - lw) / 2, ty + ts + 6), lbl, font=fb["cap_b"] if is_act else fb["cap_r"], fill=lcol)

            draw_arrow(draw, 390, 420, ty + ts // 2, cyan if act_stage < 2 else emerald, active=True)

            cw, ch, cg, cx0 = 152, 114, 12, 428
            for sidx, (k, t, s1, s2) in enumerate(stages):
                x = cx0 + sidx * (cw + cg)
                is_s = sidx == act_stage
                col = emerald if (sidx == 2 and act_stage == 2) else (cyan if is_s else border)
                draw_rr(draw, [x, ty, x + cw, ty + ch], 7, fill=bg, outline=col, width=2 if is_s else 1)
                if is_s:
                    draw.rectangle([x + 1, ty + 1, x + cw - 1, ty + 6], fill=col)
                draw.text((x + 11, ty + 18), k, font=fb["step_k"], fill=col if is_s else subtle)
                draw.text((x + 11, ty + 40), t, font=fb["card_t"], fill=ink)
                draw.text((x + 11, ty + 66), s1, font=fb["card_s"], fill=muted)
                draw.text((x + 11, ty + 88), s2, font=fb["card_m"], fill=subtle)
                dx = x + cw // 2
                draw.rectangle([dx - 18, ty + ch + 11, dx + 18, ty + ch + 14], fill=col if is_s else border)

            frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=128))
            durations.append(dur // 2 if pulse == 0 else dur - dur // 2)

    out = ASSETS / f"arch-freqscout-{mode}.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)


# ---------------------------------------------------------------------------
# Shared Left-Visual (366x114) + Arrow + Right-3-Stage (3x152x114) Frame Builder
# Matches ARCH 01 (FreqScout) pixel-for-pixel vertically!
# ---------------------------------------------------------------------------

def render_left_plus_3stages(
    filename_stem: str,
    mode: str,
    p: dict[str, str],
    header_left: str,
    header_right: str,
    accent_key: str,
    stages: list[tuple[str, str, str, str]],
    visual_drawer,
    caption_under_visual: str,
    seq: list[tuple[int, int]] | None = None,
) -> None:
    """visual_drawer(canvas_img_2x, draw_2x, active_stage, pulse, p, fb2x) renders
    into a 2x supersampled 732x228 RGB canvas pasted cleanly at (16, 40) -> 366x114."""
    W, H = 920, 184
    fb = fonts()
    # Scaled-up fonts for crisp 2x supersampled left visual canvas
    fb2 = {
        "mono_b": load_font([r"C:\Windows\Fonts\consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"], 18),
        "mono": load_font([r"C:\Windows\Fonts\consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"], 16),
        "mono_xs": load_font([r"C:\Windows\Fonts\consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"], 14),
        "sans_b": load_font([r"C:\Windows\Fonts\segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"], 20),
    }

    bg, panel = hex_rgb(p["bg"]), hex_rgb(p["surface"])
    ink, muted, subtle = hex_rgb(p["ink"]), hex_rgb(p["muted"]), hex_rgb(p["subtle"])
    accent = hex_rgb(p[accent_key])
    emerald = hex_rgb(p["emerald"])
    border = hex_rgb(p["border"])

    if seq is None:
        seq = [(0, 1150), (1, 1150), (2, 2200)]

    frames, durations = [], []
    ty, vw, vh = 40, 366, 114
    cw, ch, cg, cx0 = 152, 114, 12, 428

    for act_stage, dur in seq:
        for pulse in (0, 1):
            img = Image.new("RGB", (W, H), panel)
            draw = ImageDraw.Draw(img)
            draw_rr(draw, [0, 0, W - 1, H - 1], 10, outline=border, width=1)
            draw.text((16, 10), header_left, font=fb["cap_b"], fill=ink)
            draw.text((W - 16 - draw.textlength(header_right, font=fb["cap_r"]), 11), header_right, font=fb["cap_r"], fill=subtle)
            draw.line([(16, 28), (W - 16, 28)], fill=border, width=1)

            # 2x supersampled bespoke domain visual on the left
            canvas2 = Image.new("RGB", (vw * 2, vh * 2), bg)
            d2 = ImageDraw.Draw(canvas2)
            draw_rr(d2, [0, 0, vw * 2 - 1, vh * 2 - 1], 14, fill=bg, outline=border, width=2)
            visual_drawer(canvas2, d2, act_stage, pulse, p, fb2)
            vis = canvas2.resize((vw, vh), Image.LANCZOS)
            img.paste(vis, (16, ty))

            # Subtle caption centered under left visual
            cw_px = draw.textlength(caption_under_visual, font=fb["cap_r"])
            draw.text((16 + (vw - cw_px) / 2, ty + vh + 6), caption_under_visual, font=fb["cap_r"], fill=subtle)

            # Connecting arrow
            draw_arrow(draw, 390, 420, ty + ch // 2, accent if act_stage < 2 else emerald, active=True)

            # Right 3 stage cards (exact same geometry as ARCH 01!)
            for sidx, (k, t, s1, s2) in enumerate(stages):
                x = cx0 + sidx * (cw + cg)
                is_s = sidx == act_stage
                col = emerald if (sidx == 2 and act_stage == 2) else (accent if is_s else border)
                draw_rr(draw, [x, ty, x + cw, ty + ch], 7, fill=bg, outline=col, width=2 if is_s else 1)
                if is_s:
                    draw.rectangle([x + 1, ty + 1, x + cw - 1, ty + 6], fill=col)
                draw.text((x + 11, ty + 18), k, font=fb["step_k"], fill=col if is_s else subtle)
                draw.text((x + 11, ty + 40), t, font=fb["card_t"], fill=ink)
                draw.text((x + 11, ty + 66), s1, font=fb["card_s"], fill=muted)
                draw.text((x + 11, ty + 88), s2, font=fb["card_m"], fill=subtle)
                dx = x + cw // 2
                draw.rectangle([dx - 18, ty + ch + 11, dx + 18, ty + ch + 14], fill=col if is_s else border)

            frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=96))
            durations.append(dur // 2 if pulse == 0 else dur - dur // 2)

    out = ASSETS / f"{filename_stem}-{mode}.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)


# --- Visual #2: Biomedical KG + Polarity Separation Bars (schematic) ---

def draw_kg_polarity_visual(img, d, act_stage, pulse, p, fb2):
    ink, muted, subtle = hex_rgb(p["ink"]), hex_rgb(p["muted"]), hex_rgb(p["subtle"])
    border = hex_rgb(p["border"])
    violet = hex_rgb(p["violet"])
    violet_bg = hex_rgb(p["violet_bg"])
    emerald = hex_rgb(p["emerald"])
    emerald_bg = hex_rgb(p["emerald_bg"])
    alert = hex_rgb(p["alert"])
    alert_bg = hex_rgb(p["alert_bg"])
    surface = hex_rgb(p["surface"])

    # Left half: Knowledge Graph (Disease hub -> + Benefit & x Harm drug nodes)
    hx, hy = 175, 114
    benefits = [(66, 56), (76, 174), (178, 38)]
    harms = [(280, 62), (274, 174)]

    for bx, by in benefits:
        ew = 5 if (act_stage == 0 and pulse == 0) or act_stage == 2 else 3
        d.line([(hx, hy), (bx, by)], fill=emerald, width=ew)
        d.ellipse([bx - 16, by - 16, bx + 16, by + 16], fill=emerald_bg, outline=emerald, width=3)
        d.text((bx - 6, by - 11), "+", font=fb2["mono_b"], fill=emerald)

    for rx, ry in harms:
        ew = 5 if (act_stage in (1, 2) and pulse == 0) else 3
        d.line([(hx, hy), (rx, ry)], fill=alert, width=ew)
        d.ellipse([rx - 16, ry - 16, rx + 16, ry + 16], fill=alert_bg, outline=alert, width=3)
        d.text((rx - 6, ry - 10), "x", font=fb2["mono_b"], fill=alert)

    # Disease hub
    d.ellipse([hx - 34, hy - 34, hx + 34, hy + 34], fill=violet_bg, outline=violet, width=4)
    d.text((hx - 20, hy - 10), "DIS", font=fb2["mono_b"], fill=ink)

    # Divider line inside visual
    d.line([(348, 22), (348, 206)], fill=border, width=2)

    # Right half: Polarity Ranking Gauge (unaware mixed -> harm-aware separated)
    d.text((374, 18), "UNAWARE RANK" if act_stage < 2 else "HARM-AWARE RANK", font=fb2["mono_b"], fill=alert if act_stage < 2 else emerald)
    d.text((374, 38), "benefit (+) vs harm (x)", font=fb2["mono_xs"], fill=subtle)

    # 6 rank slots (top = rank 1, bottom = rank 6)
    if act_stage < 2:
        # Mixed polarity blindness (harm sneaks into top ranks!)
        slots = [
            (True, 0.88),
            (False, 0.78),   # harm near top!
            (True, 0.71),
            (False, 0.64),   # harm mixed in
            (True, 0.50),
            (False, 0.36),
        ]
    else:
        # Separated cleanly!
        slots = [
            (True, 0.90),
            (True, 0.80),
            (True, 0.68),
            (False, 0.36),
            (False, 0.25),
            (False, 0.16),
        ]

    bx0, bar_max = 408, 286
    for i, (is_ben, frac) in enumerate(slots):
        y = 66 + i * 24
        d.text((374, y), f"#{i+1}", font=fb2["mono_xs"], fill=muted)
        draw_rr(d, [bx0, y + 2, bx0 + bar_max, y + 16], 4, fill=surface)
        col = emerald if is_ben else alert
        bw = max(24, int(bar_max * frac))
        draw_rr(d, [bx0, y + 2, bx0 + bw, y + 16], 4, fill=col)

    # Dashed separation line when Harm-Aware is active
    if act_stage == 2:
        for sx in range(374, 696, 14):
            d.line([(sx, 134), (min(sx + 8, 696), 134)], fill=emerald, width=2)


# --- Visual #3: Soil Cross-Section + LoRa Radio + Forecast Curve ---

def draw_irrigation_visual(img, d, act_stage, pulse, p, fb2):
    bg, surface = hex_rgb(p["bg"]), hex_rgb(p["surface"])
    ink, muted, subtle = hex_rgb(p["ink"]), hex_rgb(p["muted"]), hex_rgb(p["subtle"])
    border = hex_rgb(p["border"])
    emerald = hex_rgb(p["emerald"])
    emerald_bg = hex_rgb(p["emerald_bg"])
    cyan = hex_rgb(p["cyan"])
    alert = hex_rgb(p["alert"])
    soil = (104, 74, 48) if p["bg"] == "#FFFFFF" else (62, 46, 33)
    soil_top = (130, 96, 62) if p["bg"] == "#FFFFFF" else (84, 63, 45)
    stem = emerald

    # Left half: Minimalist plant + soil + moisture bar + LoRa radio arcs
    # Soil bed
    draw_rr(d, [22, 134, 212, 206], 8, fill=soil, outline=soil_top, width=2)
    # Roots
    d.line([(86, 136), (72, 168)], fill=(215, 195, 165), width=3)
    d.line([(86, 136), (102, 172)], fill=(215, 195, 165), width=3)
    d.line([(86, 136), (86, 186)], fill=(215, 195, 165), width=3)
    # Stem & two crisp leaves
    d.line([(86, 134), (86, 66)], fill=stem, width=6)
    d.pieslice([40, 56, 86, 98], start=180, end=350, fill=emerald)
    d.pieslice([86, 44, 134, 86], start=190, end=360, fill=emerald)
    # Probe & ESP32 node
    d.rectangle([144, 96, 174, 134], fill=surface, outline=cyan, width=3)
    d.line([(159, 134), (159, 186)], fill=cyan, width=4)
    d.line([(159, 96), (159, 70)], fill=ink, width=3)
    d.ellipse([154, 64, 164, 74], fill=cyan if (act_stage == 0 or pulse == 0) else subtle)

    # LoRa 433 MHz pulsing radio arcs
    arc_count = 3 if (act_stage == 0 and pulse == 0) or act_stage == 1 else 2
    for r_i in range(1, arc_count + 1):
        rr = 14 + r_i * 15
        d.arc([159 - rr, 69 - rr, 159 + rr, 69 + rr], start=300, end=355, fill=cyan, width=3)
    d.text((196, 36), "433 MHz", font=fb2["mono_xs"], fill=cyan)

    # Vertical moisture gauge beside soil
    draw_rr(d, [230, 126, 250, 204], 5, fill=surface, outline=border, width=2)
    fill_h = 46 if act_stage < 2 else 58
    draw_rr(d, [233, 204 - fill_h, 247, 201], 4, fill=cyan if act_stage < 2 else emerald)
    d.text((224, 102), "H2O", font=fb2["mono_xs"], fill=muted)

    # Divider
    d.line([(278, 22), (278, 206)], fill=border, width=2)

    # Right half: +1h..+6h illustrative moisture curve + 3-tier LED status strip
    d.text((302, 18), "+1h ... +6h FORECAST (ILLUSTRATIVE)", font=fb2["mono_xs"], fill=muted)
    ax0, ax1, ay0, ay1 = 306, 696, 52, 146
    d.line([(ax0, ay1), (ax1, ay1)], fill=border, width=2)
    # Dashed MIN safe threshold
    thresh_y = 122
    for tx in range(ax0, ax1, 14):
        d.line([(tx, thresh_y), (min(tx + 8, ax1), thresh_y)], fill=alert, width=2)
    d.text((ax1 - 68, thresh_y + 4), "MIN SAFE", font=fb2["mono_xs"], fill=alert)

    # Curve points dipping toward dry threshold (or rebounding after watering at stage 2)
    if act_stage < 2:
        pts = [(306, 72), (382, 78), (458, 92), (534, 108), (610, 126), (686, 138)]
        c_col = cyan
    else:
        pts = [(306, 72), (382, 78), (458, 92), (534, 102), (610, 82), (686, 70)]
        c_col = emerald
    d.line(pts, fill=c_col, width=5)
    for px, py in pts:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=c_col)

    # 3-Tier Fallback LED strip
    tiers = [("T1 ONLINE AI", 306, cyan), ("T2 EDGE BUF", 442, muted), ("T3 THRESHOLD", 574, alert)]
    for ti, (lbl, tx, tc) in enumerate(tiers):
        on = ti == act_stage
        box_col = tc if on else border
        fill_c = surface if not on else (hex_rgb(p["cyan_bg"]) if ti == 0 else (hex_rgb(p["emerald_bg"]) if ti == 1 else hex_rgb(p["alert_bg"])))
        draw_rr(d, [tx, 166, tx + 122, 200], 6, fill=fill_c, outline=box_col, width=3 if on else 1)
        d.text((tx + 10, 175), lbl, font=fb2["mono_xs"], fill=tc if on else subtle)


# --- Visual #4: Chest X-Ray Scan Reticle + RAG Stack + Grounded Report ---

def draw_adre_cxr_visual(img, d, act_stage, pulse, p, fb2):
    ink, muted, subtle = hex_rgb(p["ink"]), hex_rgb(p["muted"]), hex_rgb(p["subtle"])
    border = hex_rgb(p["border"])
    cyan = hex_rgb(p["cyan"])
    cyan_bg = hex_rgb(p["cyan_bg"])
    emerald = hex_rgb(p["emerald"])
    emerald_bg = hex_rgb(p["emerald_bg"])
    surface = hex_rgb(p["surface"])
    alert = hex_rgb(p["alert"])

    # Left: Dark-frame stylized chest X-ray radiograph
    rx0, ry0, rx1, ry1 = 22, 22, 200, 204
    draw_rr(d, [rx0, ry0, rx1, ry1], 10, fill=(15, 20, 28), outline=cyan if act_stage == 0 else border, width=4 if act_stage == 0 else 2)
    # Clavicle + spine + dual lung lobes
    d.line([(62, 50), (160, 50)], fill=(120, 134, 150), width=4)
    d.rectangle([107, 46, 115, 170], fill=(104, 118, 134))
    d.ellipse([48, 56, 102, 166], fill=(56, 68, 84), outline=(92, 106, 122), width=2)
    d.ellipse([120, 56, 174, 166], fill=(56, 68, 84), outline=(92, 106, 122), width=2)
    # Subtle rib arcs
    for ry in (76, 98, 120, 142):
        d.line([(56, ry), (98, ry + 6)], fill=(78, 92, 108), width=2)
        d.line([(124, ry + 6), (166, ry)], fill=(78, 92, 108), width=2)

    # Moving scan line & flagged finding reticle
    scan_y = 66 + (act_stage * 36) + (12 if pulse == 0 else 0)
    d.line([(rx0 + 10, scan_y), (rx1 - 10, scan_y)], fill=cyan, width=3)
    draw_rr(d, [126, 96, 168, 136], 4, outline=alert if act_stage == 0 else cyan, width=3)
    d.text((rx0 + 14, ry1 - 24), "CXR STUDY", font=fb2["mono_xs"], fill=(160, 178, 198))

    # Query beam CXR -> RAG
    bcol = cyan if act_stage in (0, 1) else border
    for bx in range(208, 258, 12):
        d.line([(bx, 112), (min(bx + 7, 258), 112)], fill=bcol, width=3)
    d.polygon([(256, 105), (268, 112), (256, 119)], fill=bcol)

    # Center: Stacked Medical RAG Reference Cards
    for off, col_out in ((16, border), (8, border), (0, cyan if act_stage == 1 else border)):
        cx0, cy0 = 278 + off, 48 - off
        draw_rr(d, [cx0, cy0, cx0 + 148, cy0 + 132], 8, fill=cyan_bg if (act_stage == 1 and off == 0) else surface, outline=col_out, width=3 if (act_stage == 1 and off == 0) else 2)
    d.text((300, 66), "MED RAG", font=fb2["mono_b"], fill=cyan if act_stage == 1 else ink)
    for ly, lw in ((102, 106), (120, 88), (138, 96), (156, 68)):
        d.rectangle([298, ly, 298 + lw, ly + 8], fill=cyan if (act_stage == 1 and pulse == 0) else subtle)

    # Evidence beam RAG -> Report
    rcol = emerald if act_stage == 2 else border
    for bx in range(450, 500, 12):
        d.line([(bx, 112), (min(bx + 7, 500), 112)], fill=rcol, width=3)
    d.polygon([(498, 105), (510, 112), (498, 119)], fill=rcol)

    # Right: Grounded Clinical Report Card
    draw_rr(d, [518, 26, 706, 200], 9, fill=emerald_bg if act_stage == 2 else surface, outline=emerald if act_stage == 2 else border, width=4 if act_stage == 2 else 2)
    d.text((536, 42), "REPORT DRAFT", font=fb2["mono_b"], fill=emerald if act_stage == 2 else ink)
    lines = [(76, 148), (98, 126), (120, 138), (142, 110)]
    for li, (ly, lw) in enumerate(lines):
        lit = act_stage == 2 and (pulse == 1 or li < 3)
        d.rectangle([536, ly, 536 + lw, ly + 9], fill=ink if lit else muted)
        # Cite tag pill
        if act_stage == 2:
            draw_rr(d, [676, ly - 1, 694, ly + 10], 3, fill=emerald)
    d.text((536, 170), "evidence cited" if act_stage == 2 else "pending check", font=fb2["mono_xs"], fill=emerald if act_stage == 2 else subtle)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate visual-first GitHub profile assets.")
    parser.add_argument("--mri-grid", type=Path, required=True, help="De-identified 13-offset MRI grid PNG.")
    args = parser.parse_args()
    if not args.mri_grid.exists():
        raise FileNotFoundError(f"MRI grid not found: {args.mri_grid}")

    ASSETS.mkdir(parents=True, exist_ok=True)
    for old in ASSETS.iterdir():
        if old.is_file():
            old.unlink()

    mri_slices = crop_real_mri_slices(args.mri_grid)

    for mode, p in PALETTES.items():
        write_hero_banner_gif(mode, p)
        write_constellation_svg(mode, p)
        write_dividers(mode, p)
        write_arch_freqscout(mode, p, mri_slices)

        render_left_plus_3stages(
            "arch-cure-or-cause", mode, p,
            "ARCH 02 · CURE OR CAUSE?  (BIOMEDICAL KG SAFETY)",
            "OptimusKG v3.2 · collab · ms. in prep",
            "violet",
            [
                ("01 / GRAPH", "OptimusKG v3.2", "57.8k benefit pairs", "11.4k T1 harm pairs"),
                ("02 / AUDIT", "Analogue Split", "Heuristics · TxGNN", "RotatE · Qwen3-8B"),
                ("03 / REPORT", "Polarity Metrics", "Benefit vs harm rank", "Typst paper in repo"),
            ],
            draw_kg_polarity_visual,
            "schematic polarity separation · benefit (+) vs contraindicated (x)",
        )

        render_left_plus_3stages(
            "arch-irrigation", mode, p,
            "ARCH 03 · SMART IRRIGATION EDGE AI  (IOT + TINYML)",
            "completed · team project · 2,160 rows",
            "emerald",
            [
                ("01 / SENSE", "Field Nodes ×3", "ESP32 + LoRa SX1278", "433 MHz · MQTT buf"),
                ("02 / FORECAST", "INT8 MLP Edge", "8 → 24 → 16 → 6", "0.72 KB · RMSE 0.85%"),
                ("03 / FALLBACK", "3-Tier Control", "Online · Offline AI", "Safe threshold fail"),
            ],
            draw_irrigation_visual,
            "sensor node · LoRa pulse · illustrative forecast curve",
        )

        render_left_plus_3stages(
            "arch-adre-cxr", mode, p,
            "ARCH 04 · ADRE-CXR  (EVIDENCE-GROUNDED REPORT AGENT)",
            "collaborative · active repository",
            "cyan",
            [
                ("01 / INSPECT", "Chest X-Ray", "Flag missing cues", "ADRE reasoning loop"),
                ("02 / RETRIEVE", "Medical RAG", "Reference lookup", "Prior to drafting"),
                ("03 / DRAFT", "Grounded Text", "Evidence-backed", "Traceable sources"),
            ],
            draw_adre_cxr_visual,
            "stylized CXR scan · medical RAG retrieval · cited draft",
        )

    for f in sorted(ASSETS.iterdir()):
        print(f"{f.name:36s} {f.stat().st_size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
