#!/usr/bin/env python3
"""Generate all Style D (Swiss Typographic) Light & Dark assets for
TaimoorAsad's GitHub profile README.

Usage:
    python scripts/generate_assets.py --mri-grid <path-to-deidentified-grid.png>

Produces:
    assets/header-{light,dark}.svg
    assets/hero-mark-{light,dark}.gif       (generic Swiss kinetic mark, non-MRI)
    assets/freqscout-pipeline-{light,dark}.gif  (real de-identified MRI crops)
    assets/research-map-{light,dark}.svg    (Pillar x Project dot matrix)
    assets/divider-0{1..6}-{light,dark}.svg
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
        "panel": "#F4F4F5",
        "ink": "#111111",
        "muted": "#52525B",
        "subtle": "#71717A",
        "accent": "#DC2626",
        "accent_soft": "#FEE2E2",
        "ok": "#15803D",
        "ok_soft": "#DCFCE7",
        "border": "#E4E4E7",
        "strong": "#111111",
    },
    "dark": {
        "bg": "#0C0C0E",
        "panel": "#16161A",
        "ink": "#F4F4F5",
        "muted": "#A1A1AA",
        "subtle": "#71717A",
        "accent": "#F87171",
        "accent_soft": "#3B181A",
        "ok": "#4ADE80",
        "ok_soft": "#122B1E",
        "border": "#27272A",
        "strong": "#F4F4F5",
    },
}

DIVIDERS = [
    ("01", "Research Statement"),
    ("02", "Current Questions"),
    ("03", "Method & Research Map"),
    ("04", "Research Projects"),
    ("05", "Methods & Tools"),
    ("06", "Experience & Contact"),
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_rgb(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)


def font_bundle() -> dict[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    sans_bold = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    sans_reg = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    mono_bold = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\courbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    mono_reg = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    return {
        "mono_sm": load_font(mono_reg, 10),
        "mono_xs": load_font(mono_reg, 9),
        "mono_b_sm": load_font(mono_bold, 11),
        "mono_b_xs": load_font(mono_bold, 10),
        "sans_b_md": load_font(sans_bold, 14),
        "sans_reg_sm": load_font(sans_reg, 11),
    }


def write_header_svg(mode: str, p: dict[str, str]) -> None:
    hf = "Helvetica Neue, Arial, Segoe UI, sans-serif"
    mf = "Cascadia Code, Consolas, Courier New, monospace"
    svg = f"""<svg viewBox="0 0 680 132" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Mohammad Taimoor Asad — Research Profile">
  <rect width="680" height="132" fill="{p['bg']}"/>
  <!-- Font-metric-independent pulsing Swiss signal block -->
  <rect x="2" y="11" width="8" height="8" fill="{p['accent']}">
    <animate attributeName="opacity" values="1;1;0.18;0.18;1" dur="2.2s" repeatCount="indefinite"/>
  </rect>
  <text x="17" y="20" font-family="{mf}" font-size="11" font-weight="700" letter-spacing="1.6" fill="{p['accent']}">N° 01 · SEECS, NUST · TUKL R&amp;D LAB</text>
  <text x="2" y="64" font-family="{hf}" font-size="40" font-weight="800" letter-spacing="-1.2" fill="{p['ink']}">Mohammad Taimoor Asad</text>
  <text x="2" y="96" font-family="{hf}" font-size="14" fill="{p['muted']}">Checkable, provenance-aware AI — medical imaging, biomedical safety &amp; edge systems.</text>
  <line x1="0" y1="126" x2="680" y2="126" stroke="{p['strong']}" stroke-width="3"/>
  <rect x="0" y="123" width="64" height="6" fill="{p['accent']}">
    <animate attributeName="x" values="0;616;0" dur="9s" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" repeatCount="indefinite"/>
  </rect>
</svg>
"""
    (ASSETS / f"header-{mode}.svg").write_text(svg, encoding="utf-8")


def write_divider_svgs(mode: str, p: dict[str, str]) -> None:
    mf = "Cascadia Code, Consolas, Courier New, monospace"
    for num, label in DIVIDERS:
        upper = label.upper()
        esc_label = html.escape(label, quote=True)
        esc_upper = html.escape(upper, quote=True)
        # Approximate text width for rule start
        rule_x = 34 + len(f"{num} // {upper}") * 7.8
        svg = f"""<svg viewBox="0 0 860 28" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Section {num}: {esc_label}">
  <rect width="860" height="28" fill="{p['bg']}"/>
  <rect x="0" y="9" width="8" height="8" fill="{p['accent']}"/>
  <text x="16" y="17.5" font-family="{mf}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{p['ink']}">{num} // {esc_upper}</text>
  <line x1="{rule_x:.0f}" y1="13.5" x2="860" y2="13.5" stroke="{p['border']}" stroke-width="1.2"/>
</svg>
"""
        (ASSETS / f"divider-{num}-{mode}.svg").write_text(svg, encoding="utf-8")


def write_research_map_svg(mode: str, p: dict[str, str]) -> None:
    hf = "Helvetica Neue, Arial, Segoe UI, sans-serif"
    mf = "Cascadia Code, Consolas, Courier New, monospace"
    svg = f"""<svg viewBox="0 0 860 162" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Research Map: Pillar by Project Dot Matrix">
  <rect x="0.5" y="0.5" width="859" height="161" fill="{p['bg']}" stroke="{p['border']}"/>
  <!-- Header row -->
  <rect x="1" y="1" width="858" height="36" fill="{p['panel']}"/>
  <line x1="0" y1="37" x2="860" y2="37" stroke="{p['strong']}" stroke-width="1.4"/>
  <line x1="0" y1="79" x2="860" y2="79" stroke="{p['border']}" stroke-width="1"/>
  <line x1="0" y1="120" x2="860" y2="120" stroke="{p['border']}" stroke-width="1"/>

  <text x="20" y="23" font-family="{mf}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{p['muted']}">FIG 02 · RESEARCH PILLAR × PROJECT</text>
  <text x="348" y="23" text-anchor="middle" font-family="{mf}" font-size="10" font-weight="700" fill="{p['ink']}">FreqScout</text>
  <text x="466" y="23" text-anchor="middle" font-family="{mf}" font-size="10" font-weight="700" fill="{p['ink']}">ADRE-CXR</text>
  <text x="584" y="23" text-anchor="middle" font-family="{mf}" font-size="10" font-weight="700" fill="{p['ink']}">Cure/Cause</text>
  <text x="702" y="23" text-anchor="middle" font-family="{mf}" font-size="10" font-weight="700" fill="{p['ink']}">Irrigation</text>
  <text x="806" y="23" text-anchor="middle" font-family="{mf}" font-size="10" font-weight="700" fill="{p['ink']}">Solar PV</text>

  <!-- Pillar 1 -->
  <text x="20" y="62" font-family="{hf}" font-size="13" font-weight="700" fill="{p['ink']}">Medical Imaging AI</text>
  <circle cx="348" cy="58" r="8" fill="{p['accent']}">
    <animate attributeName="r" values="7.5;9;7.5" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <circle cx="466" cy="58" r="8" fill="{p['accent']}"/>

  <!-- Pillar 2 -->
  <text x="20" y="103" font-family="{hf}" font-size="13" font-weight="700" fill="{p['ink']}">Checkable / Safe Reasoning</text>
  <circle cx="348" cy="99" r="6.5" fill="none" stroke="{p['accent']}" stroke-width="2.4"/>
  <circle cx="466" cy="99" r="6.5" fill="none" stroke="{p['accent']}" stroke-width="2.4"/>
  <circle cx="584" cy="99" r="8" fill="{p['accent']}">
    <animate attributeName="r" values="7.5;9;7.5" dur="2.8s" begin="0.9s" repeatCount="indefinite"/>
  </circle>

  <!-- Pillar 3 -->
  <text x="20" y="144" font-family="{hf}" font-size="13" font-weight="700" fill="{p['ink']}">Fallback-Safe Edge AI</text>
  <circle cx="702" cy="140" r="8" fill="{p['ok']}"/>
  <circle cx="806" cy="140" r="8" fill="{p['ok']}"/>
</svg>
"""
    (ASSETS / f"research-map-{mode}.svg").write_text(svg, encoding="utf-8")


def write_hero_mark_gif(mode: str, p: dict[str, str]) -> None:
    """Generic Swiss geometric kinetic mark (completely unrelated to MRI)."""
    ss = 2  # 2x supersampling for silky anti-aliasing
    size = 240
    w = h = size * ss
    cx = cy = w / 2
    n_frames = 36

    bg = hex_rgb(p["bg"])
    panel = hex_rgb(p["panel"])
    ink = hex_rgb(p["ink"])
    border = hex_rgb(p["border"])
    accent = hex_rgb(p["accent"])
    subtle = hex_rgb(p["subtle"])

    frames: list[Image.Image] = []
    for i in range(n_frames):
        t = (i / n_frames) * 2.0 * math.pi
        img = Image.new("RGB", (w, h), panel)
        draw = ImageDraw.Draw(img)

        # Crisp Swiss outer hairline frame + subtle grid
        draw.rectangle([2, 2, w - 3, h - 3], outline=border, width=2 * ss)
        for step in (60, 120, 180):
            draw.line([(step * ss, 18 * ss), (step * ss, (size - 18) * ss)], fill=border, width=ss)
            draw.line([(18 * ss, step * ss), ((size - 18) * ss, step * ss)], fill=border, width=ss)

        # Rotating nested Swiss wireframe squares (pure abstract geometry)
        for radius, speed, lw, col in (
            (74 * ss, 0.5, 3, ink),
            (50 * ss, -1.0, 2, subtle),
        ):
            ang = t * speed + math.pi / 4
            pts = [
                (cx + radius * math.cos(ang + k * math.pi / 2),
                 cy + radius * math.sin(ang + k * math.pi / 2))
                for k in range(4)
            ]
            draw.polygon(pts, outline=col, width=lw * ss)

        # Inner minimalist crosshair
        cross = 14 * ss
        draw.line([(cx - cross, cy), (cx + cross, cy)], fill=ink, width=2 * ss)
        draw.line([(cx, cy - cross), (cx, cy + cross)], fill=ink, width=2 * ss)

        # Orbiting signal vermilion/coral dot + subtle comet arc nodes
        orb_r = 76 * ss
        for trail in (3, 2, 1):
            ta = t - trail * 0.14
            tx = cx + orb_r * math.cos(ta)
            ty = cy + orb_r * math.sin(ta)
            tr = (6 - trail * 1.3) * ss
            draw.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=border if trail == 3 else subtle)

        px = cx + orb_r * math.cos(t)
        py = cy + orb_r * math.sin(t)
        pr = 7.5 * ss
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=accent)

        # Pulsing center signal square
        sq = (5.5 + 1.5 * math.sin(t * 2)) * ss
        draw.rectangle([cx - sq, cy - sq, cx + sq, cy + sq], fill=accent)

        # Corner Swiss registration ticks
        tl = 10 * ss
        for ox, oy, dx, dy in (
            (14 * ss, 14 * ss, 1, 1),
            (w - 14 * ss, 14 * ss, -1, 1),
            (14 * ss, h - 14 * ss, 1, -1),
            (w - 14 * ss, h - 14 * ss, -1, -1),
        ):
            draw.line([(ox, oy), (ox + dx * tl, oy)], fill=ink, width=2 * ss)
            draw.line([(ox, oy), (ox, oy + dy * tl)], fill=ink, width=2 * ss)

        small = img.resize((size, size), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=48)
        frames.append(small)

    out_path = ASSETS / f"hero-mark-{mode}.gif"
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )


def crop_real_mri_slices(grid_path: Path) -> list[tuple[str, Image.Image]]:
    """Crop 3 real de-identified 3.0T bSSFP cardiac MRI tiles (-100, 0, +100 Hz)
    centered on the myocardium/LV while excluding borders, titles, and legend."""
    im = Image.open(grid_path).convert("RGB")
    # Verified subplot coordinates on the 1668x594 13-offset grid:
    #   Row 0 (68..296): col 2 = -100Hz (494..679), col 6 = +0Hz (1458..1643)
    #   Row 1 (324..551): col 3 = +100Hz (735..920)
    # Inner heart-centered square (x+12..x+148, y+42..y+178) cleanly excludes the bottom legend.
    specs = [
        ("-100 Hz", (494, 68)),
        ("0 Hz", (1458, 68)),
        ("+100 Hz", (735, 324)),
    ]
    out: list[tuple[str, Image.Image]] = []
    for label, (x0, y0) in specs:
        crop = im.crop((x0 + 12, y0 + 42, x0 + 148, y0 + 178)).resize((114, 114), Image.LANCZOS)
        out.append((label, crop))
    return out


def write_freqscout_gif(mode: str, p: dict[str, str], mri_slices: list[tuple[str, Image.Image]]) -> None:
    """Swiss-styled animated pipeline GIF featuring REAL de-identified cardiac MRI slices."""
    W, H = 920, 184
    fb = font_bundle()

    bg = hex_rgb(p["bg"])
    panel = hex_rgb(p["panel"])
    ink = hex_rgb(p["ink"])
    muted = hex_rgb(p["muted"])
    subtle = hex_rgb(p["subtle"])
    accent = hex_rgb(p["accent"])
    ok = hex_rgb(p["ok"])
    border = hex_rgb(p["border"])
    strong = hex_rgb(p["strong"])

    # Animation timeline (18 frames @ variable duration via repeated frames, clean 4.2s loop):
    #   0: highlight -100 Hz, Stage 01 active
    #   1: highlight +100 Hz (severe dark-band artifact), Stage 02 active
    #   2: highlight 0 Hz LOCK, Stage 03 active (dwell longer)
    sequence = [
        (0, 0, 1150),
        (2, 1, 1250),
        (1, 2, 2200),
    ]
    # Add short transition pulses for crispness
    stages = [
        ("01 / SEGMENT", "LV / MYO / RV", "Consensus mask", "BFM homogeneity"),
        ("02 / VOTE", "3-Method Check", "Visual · Anatomy · Neural", "Gated LLM arbitration"),
        ("03 / EXPOSE", "7-Block Audit", "Uncertainty + limits", "Local .md / .pdf"),
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []

    for active_slice, active_stage, dur in sequence:
        # 2 micro-frames per state (border/dot subtle pulse)
        for pulse in (0, 1):
            img = Image.new("RGB", (W, H), panel)
            draw = ImageDraw.Draw(img)

            # Outer hairline border
            draw.rectangle([0, 0, W - 1, H - 1], outline=border, width=1)

            # Top caption bar + subtle margin-safe text
            draw.text((tx_cap := 16, 10), "FIG 01 — FREQSCOUT PIPELINE (3.0T bSSFP)", font=fb["mono_b_xs"], fill=ink)
            right_txt = "real de-identified slices · zero PHI"
            rw = draw.textlength(right_txt, font=fb["mono_xs"])
            draw.text((W - 16 - rw, 11), right_txt, font=fb["mono_xs"], fill=subtle)
            draw.line([(16, 28), (W - 16, 28)], fill=border, width=1)

            # 3 REAL cardiac MRI tiles on the left
            tile_y = 40
            tile_s = 114
            gap = 12
            start_x = 16

            for idx, (lbl, slice_img) in enumerate(mri_slices):
                tx = start_x + idx * (tile_s + gap)
                is_active = idx == active_slice
                is_lock = idx == 1 and active_slice == 1
                img.paste(slice_img, (tx, tile_y))

                # Border highlight
                bcol = ok if is_lock else (accent if is_active else border)
                bw = 3 if is_active else 1
                draw.rectangle([tx - 1, tile_y - 1, tx + tile_s, tile_y + tile_s], outline=bcol, width=bw)

                # Minimal LOCK pill on top of 0 Hz when selected
                if is_lock:
                    draw.rectangle([tx, tile_y, tx + 44, tile_y + 15], fill=ok)
                    draw.text((tx + 8, tile_y + 2), "LOCK", font=fb["mono_b_xs"], fill=bg)
                elif is_active and pulse == 0:
                    tag = "SCAN"
                    draw.rectangle([tx, tile_y, tx + 44, tile_y + 15], fill=accent)
                    draw.text((tx + 8, tile_y + 2), tag, font=fb["mono_b_xs"], fill=bg)

                # Offset label beneath slice
                lcol = ok if is_lock else (accent if is_active else subtle)
                lw_px = draw.textlength(lbl, font=fb["mono_b_xs" if is_active else "mono_xs"])
                draw.text(
                    (tx + (tile_s - lw_px) / 2, tile_y + tile_s + 6),
                    lbl,
                    font=fb["mono_b_xs" if is_active else "mono_xs"],
                    fill=lcol,
                )

            # Swiss arrow -> stages
            ax0, ax1, ay = 392, 412, tile_y + tile_s // 2
            draw.line([(ax0, ay), (ax1, ay)], fill=strong, width=2)
            draw.polygon([(ax1, ay - 5), (ax1 + 8, ay), (ax1, ay + 5)], fill=strong)

            # 3 Swiss pipeline cards on the right (428 + 3*152 + 2*10 = 904, right margin = 16px)
            card_w = 152
            card_h = 114
            card_gap = 10
            cx0 = 428
            for sidx, (kicker, title, sub1, sub2) in enumerate(stages):
                x = cx0 + sidx * (card_w + card_gap)
                is_s_active = sidx == active_stage
                is_done_stage = sidx == 2 and active_stage == 2

                outline = ok if is_done_stage else (accent if is_s_active else border)
                fill_c = bg
                draw.rectangle([x, tile_y, x + card_w, tile_y + card_h], fill=fill_c, outline=outline, width=2 if is_s_active else 1)

                # Top active bar
                if is_s_active:
                    draw.rectangle([x, tile_y, x + card_w, tile_y + 5], fill=outline)

                kcol = ok if is_done_stage else (accent if is_s_active else subtle)
                draw.text((x + 11, tile_y + 16), kicker, font=fb["mono_b_xs"], fill=kcol)
                draw.text((x + 11, tile_y + 40), title, font=fb["sans_b_md"], fill=ink)
                draw.text((x + 11, tile_y + 66), sub1, font=fb["sans_reg_sm"], fill=muted)
                draw.text((x + 11, tile_y + 88), sub2, font=fb["mono_xs"], fill=subtle)

            # Footer micro indicator dots
            ind_y = tile_y + tile_s + 11
            for d_i in range(3):
                dx = cx0 + d_i * (card_w + card_gap) + card_w // 2
                dcol = (ok if d_i == 2 else accent) if d_i == active_stage else border
                draw.rectangle([dx - 18, ind_y, dx + 18, ind_y + 3], fill=dcol)

            q = img.convert("P", palette=Image.ADAPTIVE, colors=128)
            frames.append(q)
            durations.append(dur // 2 if pulse == 0 else dur - dur // 2)

    out_path = ASSETS / f"freqscout-pipeline-{mode}.gif"
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Style D GitHub profile assets.")
    parser.add_argument(
        "--mri-grid",
        type=Path,
        required=True,
        help="Path to the de-identified 13-offset cardiac MRI segmentation grid PNG.",
    )
    args = parser.parse_args()
    if not args.mri_grid.exists():
        raise FileNotFoundError(f"MRI grid not found: {args.mri_grid}")

    ASSETS.mkdir(parents=True, exist_ok=True)
    mri_slices = crop_real_mri_slices(args.mri_grid)

    for mode, palette in PALETTES.items():
        write_header_svg(mode, palette)
        write_divider_svgs(mode, palette)
        write_research_map_svg(mode, palette)
        write_hero_mark_gif(mode, palette)
        write_freqscout_gif(mode, palette, mri_slices)

    for f in sorted(ASSETS.iterdir()):
        print(f"{f.name:36s} {f.stat().st_size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
