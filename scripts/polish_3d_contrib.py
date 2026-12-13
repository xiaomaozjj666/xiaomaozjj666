#!/usr/bin/env python3
"""Post-processor for yoshi389111/github-profile-3d-contrib SVGs.

Replaces the default bottom-left language donut chart and square-swatch legend
with a Swiss-editorial hairline language breakdown aligned to the Obsidian ·
Pearl Silver · Glacier Ice design system, while keeping 100% of the animated
3D isometric contribution towers, 5-axis radar chart, date header, and live
contribution/star/fork footer intact.

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

SANS_STACK = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', "
    "Helvetica, Arial, sans-serif"
)
MONO_STACK = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"

# Editorial language panel geometry inside the 1280x850 viewBox.
# Left edge x=56 aligns vertically with banner-{dark,light}.svg's x=52 / 1200 margin.
# Panel occupies x:[56..416] (width 360), y:[560..750] — leaving >=72px clearance
# from the 3D isometric grid diagonal above/right and >=48px above the footer.
PANEL_X = 56.0
PANEL_Y = 570.0
PANEL_WIDTH = 360.0
BAR_Y = 16.0
BAR_HEIGHT = 5.0
BAR_RADIUS = 2.5
BAR_GAP = 1.5
MIN_SEGMENT_WIDTH = 6.0
FIRST_ROW_Y = 52.0
ROW_PITCH = 38.0
DOT_RADIUS = 3.0  # 6px circular dots

MIN_DISPLAY_PCT = 0.25  # Drop sub-0.9deg single-commit slivers (e.g. 1/514 = 0.19%)
MAX_LANGUAGES = 4


@dataclass(frozen=True)
class ThemePalette:
    name: str
    bg: str
    eyebrow: str
    text_primary: str
    text_secondary: str
    pct_primary: str
    pct_secondary: str
    divider: str
    accent: str
    shades: tuple[str, str, str, str]
    radar_fill_opacity: float
    radar_grid_opacity: float


DARK_PALETTE = ThemePalette(
    name="dark",
    bg="#0d1117",
    eyebrow="#6e7681",
    text_primary="#e6edf3",
    text_secondary="#c9d1d9",
    pct_primary="#c9d1d9",
    pct_secondary="#8b949e",
    divider="#c9d1d9",
    accent="#79c0ff",
    shades=("#79c0ff", "#388bfd", "#8b949e", "#484f58"),
    radar_fill_opacity=0.28,
    radar_grid_opacity=0.38,
)

LIGHT_PALETTE = ThemePalette(
    name="light",
    bg="#ffffff",
    eyebrow="#656d76",
    text_primary="#1f2328",
    text_secondary="#3b434d",
    pct_primary="#1f2328",
    pct_secondary="#57606a",
    divider="#1f2328",
    accent="#0969da",
    shades=("#0969da", "#54aeff", "#57606a", "#afb8c1"),
    radar_fill_opacity=0.20,
    radar_grid_opacity=0.36,
)


@dataclass(frozen=True)
class LanguageShare:
    name: str
    raw_angle: float
    raw_pct: float
    display_pct: float  # Rounded to 1 decimal place; displayed entries sum to 100.0


def qname(tag: str) -> str:
    return f"{{{SVG_NS}}}{tag}"


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1]


def fmt(val: float) -> str:
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def hex_luminance(hex_color: str) -> float | None:
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", hex_color.strip())
    if not m:
        return None
    val = m.group(1)
    r = int(val[0:2], 16) / 255.0
    g = int(val[2:4], 16) / 255.0
    b = int(val[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def detect_palette(root: ET.Element, path: Path, forced: str | None = None) -> ThemePalette:
    if forced == "dark":
        return DARK_PALETTE
    if forced == "light":
        return LIGHT_PALETTE

    for child in root:
        if local_name(child.tag) == "style" and child.text:
            m = re.search(r"\.fill-bg\s*\{[^}]*fill\s*:\s*(#[0-9a-fA-F]{6})", child.text)
            if m:
                lum = hex_luminance(m.group(1))
                if lum is not None:
                    return DARK_PALETTE if lum < 0.5 else LIGHT_PALETTE

    lower = path.name.lower()
    if "dark" in lower:
        return DARK_PALETTE
    return LIGHT_PALETTE


_PATH_TOKEN_RE = re.compile(
    r"[MmLlHhVvAaZzCcSsQqTt]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
)


def parse_donut_slice_angle(d: str) -> float:
    """Compute exact positive sweep angle (radians) from a d3.arc donut <path> d string.

    Walks the outer contour (before the first L / second M / Z) and sums the
    exact circular arc sweep angles across every A command. Handles both normal
    slices (0 < delta < 2*pi) and single-language full-circle donuts (two 180deg
    outer A segments summing to 2*pi).
    """
    tokens = _PATH_TOKEN_RE.findall(d)
    if not tokens:
        return 0.0

    idx = 0
    cmd = ""
    cx = cy = 0.0
    move_count = 0
    total_angle = 0.0

    def next_float() -> float:
        nonlocal idx
        val = float(tokens[idx])
        idx += 1
        return val

    while idx < len(tokens):
        tok = tokens[idx]
        if tok.isalpha():
            cmd = tok
            idx += 1
            if cmd in ("Z", "z", "L", "l"):
                # Reached inner radial connector or path close -> outer contour done
                break
            if cmd in ("M", "m"):
                move_count += 1
                if move_count > 1:
                    # Second subpath starts the inner hole on a 360deg donut
                    break
        if cmd in ("M", "m"):
            x, y = next_float(), next_float()
            if cmd == "m":
                cx += x
                cy += y
            else:
                cx, cy = x, y
            # Subsequent coordinate pairs after M are implicit L -> end outer arc walk
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("A", "a"):
            rx = abs(next_float())
            ry = abs(next_float())
            _xrot = next_float()
            large_arc = int(round(next_float()))
            sweep = int(round(next_float()))
            nx, ny = next_float(), next_float()
            if cmd == "a":
                nx += cx
                ny += cy

            r0 = math.hypot(cx, cy)
            r1 = math.hypot(nx, ny)
            if rx > 0 and abs(r0 - rx) < 2.0 and abs(r1 - rx) < 2.0:
                # Donut arc centered at (0, 0)
                a0 = math.atan2(cy, cx)
                a1 = math.atan2(ny, nx)
                if sweep == 1:
                    delta = (a1 - a0) % (2.0 * math.pi)
                else:
                    delta = (a0 - a1) % (2.0 * math.pi)

                if large_arc == 1 and delta < 1e-4:
                    delta = 2.0 * math.pi
                elif large_arc == 0 and delta > 2.0 * math.pi - 1e-4:
                    delta = 0.0
            elif rx > 0 and ry > 0:
                # General circular arc fallback via chord length
                chord = math.hypot(nx - cx, ny - cy)
                ratio = max(-1.0, min(1.0, chord / (2.0 * rx)))
                small = 2.0 * math.asin(ratio)
                delta = (2.0 * math.pi - small) if large_arc == 1 else small
            else:
                delta = 0.0

            total_angle += delta
            cx, cy = nx, ny
        else:
            # Stop once we leave outer arc contour
            break

    return total_angle


def find_language_donut_group(root: ET.Element) -> tuple[int, ET.Element, ET.Element, ET.Element] | None:
    """Locate the top-level <g> holding the language legend <g> and donut arc <g>."""
    for idx, child in enumerate(root):
        if local_name(child.tag) != "g":
            continue
        if child.attrib.get("id") == "editorial-languages":
            return None

        subgroups = [g for g in child if local_name(g.tag) == "g"]
        if len(subgroups) != 2:
            continue

        arc_g = None
        legend_g = None
        for sg in subgroups:
            paths = [el for el in sg if local_name(el.tag) == "path" and "A" in el.attrib.get("d", "")]
            texts = [el for el in sg if local_name(el.tag) == "text"]
            rects = [el for el in sg if local_name(el.tag) == "rect"]
            if paths and not texts:
                arc_g = sg
            elif texts and rects:
                legend_g = sg

        if arc_g is not None and legend_g is not None:
            return idx, child, legend_g, arc_g

    return None


def extract_language_shares(
    legend_g: ET.Element,
    arc_g: ET.Element,
    min_pct: float = MIN_DISPLAY_PCT,
    max_langs: int = MAX_LANGUAGES,
) -> tuple[list[tuple[str, float]], list[LanguageShare]]:
    """Extract raw geometry-derived shares and filtered, 100%-normalized Top-N shares."""
    arc_paths = [el for el in arc_g if local_name(el.tag) == "path" and el.attrib.get("d")]
    legend_names = [
        (el.text or "").strip()
        for el in legend_g
        if local_name(el.tag) == "text"
    ]

    entries: list[tuple[str, float]] = []
    for i, path_el in enumerate(arc_paths):
        angle = parse_donut_slice_angle(path_el.attrib["d"])
        name = ""
        if i < len(legend_names) and legend_names[i]:
            name = legend_names[i]
        else:
            for sub in path_el:
                if local_name(sub.tag) == "title" and sub.text:
                    # Format is usually "Python 401"
                    name = re.sub(r"\s+\d+(?:\.\d+)?\s*$", "", sub.text.strip())
                    break
        if name and angle > 0.0:
            entries.append((name, angle))

    if not entries:
        raise ValueError("Failed to parse any language arc slices from SVG donut group.")

    total_raw_angle = sum(a for _, a in entries)
    raw_pcts = [(name, (angle / total_raw_angle) * 100.0) for name, angle in entries]

    # Sort descending by exact arc sweep angle
    sorted_entries = sorted(entries, key=lambda item: item[1], reverse=True)

    # Filter out near-zero slivers (< min_pct) and cap cleanly to Top-N
    kept = [
        (name, angle)
        for name, angle in sorted_entries
        if (angle / total_raw_angle) * 100.0 >= min_pct
    ][:max_langs]
    if not kept:
        kept = sorted_entries[:1]

    # Re-normalize kept items to 100.0% using Hamilton largest-remainder rounding (0.1% steps)
    kept_total = sum(a for _, a in kept)
    exact_tenths = [(angle / kept_total) * 1000.0 for _, angle in kept]
    floors = [int(math.floor(x)) for x in exact_tenths]
    remainder = 1000 - sum(floors)
    order = sorted(
        range(len(kept)),
        key=lambda i: (exact_tenths[i] - floors[i], exact_tenths[i]),
        reverse=True,
    )
    for idx in order[:remainder]:
        floors[idx] += 1

    # Guarantee every kept segment displays at least 0.1%
    for i in range(len(floors)):
        if floors[i] == 0:
            donor = max(range(len(floors)), key=lambda j: floors[j])
            if floors[donor] > 1:
                floors[i] += 1
                floors[donor] -= 1

    shares = [
        LanguageShare(
            name=name,
            raw_angle=angle,
            raw_pct=(angle / total_raw_angle) * 100.0,
            display_pct=floors[i] / 10.0,
        )
        for i, (name, angle) in enumerate(kept)
    ]
    return raw_pcts, shares


def compute_bar_segments(
    shares: list[LanguageShare],
    total_width: float = PANEL_WIDTH,
    gap: float = BAR_GAP,
    min_width: float = MIN_SEGMENT_WIDTH,
) -> list[tuple[float, float]]:
    """Compute (x, width) tuples for segmented composition bar with crisp gaps."""
    n = len(shares)
    if n == 0:
        return []
    if n == 1:
        return [(0.0, total_width)]

    avail = total_width - gap * (n - 1)
    total_pct = sum(s.display_pct for s in shares)
    widths = [(s.display_pct / total_pct) * avail for s in shares]

    # Enforce tasteful minimum visual pill width for tiny slices (e.g., 0.4%)
    # while taking the small delta proportionally from wider segments.
    deficit = 0.0
    for i, w in enumerate(widths):
        if w < min_width:
            deficit += min_width - w
            widths[i] = min_width

    if deficit > 0.0:
        slack_indices = [i for i, w in enumerate(widths) if w > min_width + 4.0]
        total_slack = sum(widths[i] - min_width for i in slack_indices)
        if total_slack > 0.0:
            for i in slack_indices:
                take = deficit * ((widths[i] - min_width) / total_slack)
                widths[i] -= take

    # Snap internal boundaries to 0.5px increments for crisp anti-aliased gaps
    segs: list[tuple[float, float]] = []
    cursor = 0.0
    for i, w in enumerate(widths):
        if i == n - 1:
            w = max(1.0, total_width - cursor)
        else:
            w = max(1.0, round(w * 2.0) / 2.0)
        segs.append((cursor, w))
        cursor += w + gap
    return segs


def ensure_defs(root: ET.Element) -> ET.Element:
    for child in root:
        if local_name(child.tag) == "defs":
            return child
    defs = ET.Element(qname("defs"))
    insert_at = 1 if len(root) > 0 and local_name(root[0].tag) == "style" else 0
    root.insert(insert_at, defs)
    return defs


def build_editorial_languages_group(
    root: ET.Element,
    shares: list[LanguageShare],
    palette: ThemePalette,
) -> ET.Element:
    """Build the Swiss-editorial hairline language breakdown SVG group."""
    defs = ensure_defs(root)
    # Remove any prior clipPath if re-running
    for existing in list(defs):
        if existing.attrib.get("id") in ("editorial-lang-bar-clip", "editorial-lang-bar-reveal"):
            defs.remove(existing)

    # Outer pill clip (gives silky rx=2.5 outer caps and razor-sharp 1.5px internal cuts)
    pill_clip = ET.SubElement(defs, qname("clipPath"), {"id": "editorial-lang-bar-clip"})
    ET.SubElement(
        pill_clip,
        qname("rect"),
        {
            "x": "0",
            "y": fmt(BAR_Y),
            "width": fmt(PANEL_WIDTH),
            "height": fmt(BAR_HEIGHT),
            "rx": fmt(BAR_RADIUS),
            "ry": fmt(BAR_RADIUS),
        },
    )

    # Smooth left-to-right animated reveal clip (base width = final width for static viewers)
    reveal_clip = ET.SubElement(defs, qname("clipPath"), {"id": "editorial-lang-bar-reveal"})
    reveal_rect = ET.SubElement(
        reveal_clip,
        qname("rect"),
        {
            "x": "0",
            "y": fmt(BAR_Y - 1.0),
            "width": fmt(PANEL_WIDTH),
            "height": fmt(BAR_HEIGHT + 2.0),
        },
    )
    ET.SubElement(
        reveal_rect,
        qname("animate"),
        {
            "attributeName": "width",
            "values": f"0;{fmt(PANEL_WIDTH)}",
            "dur": "1.6s",
            "calcMode": "spline",
            "keyTimes": "0;1",
            "keySplines": "0.22 1 0.36 1",
            "repeatCount": "1",
            "fill": "freeze",
        },
    )

    # Optically center the panel vertically inside the bottom-left void when
    # fewer than MAX_LANGUAGES survive filtering (keeps >=72px top & >=52px bottom clearance).
    panel_y = PANEL_Y + max(0, MAX_LANGUAGES - len(shares)) * (ROW_PITCH * 0.5)

    group = ET.Element(
        qname("g"),
        {
            "id": "editorial-languages",
            "transform": f"translate({fmt(PANEL_X)}, {fmt(panel_y)})",
        },
    )

    # Quiet tracked uppercase eyebrow with subtle Swiss hairline registration mark
    eyebrow_g = ET.SubElement(group, qname("g"))
    ET.SubElement(
        eyebrow_g,
        qname("line"),
        {
            "x1": "0",
            "y1": "-3.2",
            "x2": "12",
            "y2": "-3.2",
            "stroke": palette.accent,
            "stroke-width": "1.2",
            "stroke-opacity": "0.85",
        },
    )
    eyebrow = ET.SubElement(
        eyebrow_g,
        qname("text"),
        {
            "x": "20",
            "y": "0",
            "fill": palette.eyebrow,
            "class": "ed-mono",
            "style": "font-size: 9.5px; font-weight: 600; letter-spacing: 2px;",
        },
    )
    eyebrow.text = "LANGUAGES"

    # 5px-tall rounded segmented composition bar with 1.5px crisp canvas gaps
    bar_outer = ET.SubElement(group, qname("g"), {"clip-path": "url(#editorial-lang-bar-clip)"})
    bar_inner = ET.SubElement(bar_outer, qname("g"), {"clip-path": "url(#editorial-lang-bar-reveal)"})
    segments = compute_bar_segments(shares)
    for i, (share, (sx, sw)) in enumerate(zip(shares, segments)):
        shade = palette.shades[min(i, len(palette.shades) - 1)]
        seg_rect = ET.SubElement(
            bar_inner,
            qname("rect"),
            {
                "x": fmt(sx),
                "y": fmt(BAR_Y),
                "width": fmt(sw),
                "height": fmt(BAR_HEIGHT),
                "fill": shade,
            },
        )
        title = ET.SubElement(seg_rect, qname("title"))
        title.text = f"{share.name} {share.display_pct:.1f}%"

    # Clean stacked rows: 6px circular dot, crisp sans language name,
    # right-aligned tabular-mono percentage, and subtle hairline dividers.
    for i, share in enumerate(shares):
        row_y = FIRST_ROW_Y + i * ROW_PITCH
        shade = palette.shades[min(i, len(palette.shades) - 1)]
        is_primary = i == 0

        row_g = ET.SubElement(group, qname("g"), {"opacity": "1"})
        # Subtle staggered entrance synchronized with the 3D skyline
        t0 = 0.08 + i * 0.14
        t1 = min(1.0, t0 + 0.34)
        ET.SubElement(
            row_g,
            qname("animate"),
            {
                "attributeName": "opacity",
                "values": "0;0;1;1",
                "keyTimes": f"0;{t0:.2f};{t1:.2f};1",
                "dur": "2.2s",
                "repeatCount": "1",
                "fill": "freeze",
            },
        )

        # Hairline divider above rows 2..N
        if i > 0:
            ET.SubElement(
                row_g,
                qname("line"),
                {
                    "x1": "0",
                    "y1": fmt(row_y - ROW_PITCH * 0.52),
                    "x2": fmt(PANEL_WIDTH),
                    "y2": fmt(row_y - ROW_PITCH * 0.52),
                    "stroke": palette.divider,
                    "stroke-width": "1",
                    "stroke-opacity": "0.12",
                },
            )

        # 6px circular dot (radius = 3px) optically centered with 14.5px cap height
        ET.SubElement(
            row_g,
            qname("circle"),
            {
                "cx": fmt(DOT_RADIUS),
                "cy": fmt(row_y - 5.0),
                "r": fmt(DOT_RADIUS),
                "fill": shade,
            },
        )

        # Language name (clean sans)
        name_el = ET.SubElement(
            row_g,
            qname("text"),
            {
                "x": "16",
                "y": fmt(row_y),
                "fill": palette.text_primary if is_primary else palette.text_secondary,
                "class": "ed-sans",
                "style": (
                    f"font-size: 14.5px; font-weight: {'500' if is_primary else '400'}; "
                    "letter-spacing: 0.1px;"
                ),
            },
        )
        name_el.text = share.name

        # Right-aligned tabular-mono percentage
        pct_el = ET.SubElement(
            row_g,
            qname("text"),
            {
                "x": fmt(PANEL_WIDTH),
                "y": fmt(row_y),
                "text-anchor": "end",
                "fill": palette.pct_primary if is_primary else palette.pct_secondary,
                "class": "ed-mono",
                "style": (
                    f"font-size: 13.5px; font-weight: {'500' if is_primary else '400'}; "
                    "font-variant-numeric: tabular-nums; letter-spacing: 0.2px;"
                ),
            },
        )
        pct_el.text = f"{share.display_pct:.1f}%"

    return group


def polish_styles_and_typography(root: ET.Element, palette: ThemePalette) -> None:
    """Apply subtle typography and chart-outline refinement across the SVG.

    Preserves 100% of 3D tower geometry/animations, radar polygon animation,
    date header, and contribution/star/fork footer elements.
    """
    # 1. Refine <style> block
    for child in root:
        if local_name(child.tag) == "style" and child.text:
            css = child.text
            css = re.sub(
                r"\*\s*\{\s*font-family:[^}]*\}",
                f"* {{ font-family: {SANS_STACK}; }}",
                css,
            )
            css = re.sub(
                r"\.stroke-weak\s*\{[^}]*\}",
                (
                    f".stroke-weak {{ stroke: {palette.pct_secondary}; "
                    f"stroke-opacity: {palette.radar_grid_opacity:.2f}; }}"
                ),
                css,
            )
            css = re.sub(
                r"\.radar\s*\{[^}]*\}",
                (
                    ".radar {\n"
                    "  stroke-width: 2.2px;\n"
                    "  stroke-linejoin: round;\n"
                    f"  stroke: {palette.accent if palette.name == 'light' else '#58a6ff'};\n"
                    f"  fill: {palette.accent if palette.name == 'light' else '#58a6ff'};\n"
                    f"  fill-opacity: {palette.radar_fill_opacity:.2f};\n"
                    "}"
                ),
                css,
            )
            if ".ed-mono" not in css:
                css = (
                    css.rstrip()
                    + f"\n.ed-sans {{ font-family: {SANS_STACK}; }}"
                    + f"\n.ed-mono {{ font-family: {MONO_STACK}; }}\n"
                )
            child.text = css
            break

    # 2. Subtle typography polish on radar labels, date header, and footer
    for child in root:
        if local_name(child.tag) != "g":
            continue
        if child.attrib.get("id") == "editorial-languages":
            continue

        # Radar chart group (contains <polygon class="radar">)
        has_radar = any(
            local_name(el.tag) == "polygon" and "radar" in el.attrib.get("class", "")
            for el in child
        )
        if has_radar:
            for el in child.iter():
                if local_name(el.tag) != "text":
                    continue
                style = el.attrib.get("style", "")
                if "fill-weak" in el.attrib.get("class", ""):
                    # Scale ticks (1, 10, 100, 1K, 10K)
                    el.attrib["class"] = "fill-weak ed-mono"
                    el.attrib["style"] = "font-size: 11.5px; opacity: 0.68;"
                elif "font-size: 20.8px" in style:
                    # Axis names (Commit, Issue, PullReq, Review, Repo)
                    el.attrib["style"] = "font-size: 18px; font-weight: 500; letter-spacing: 0.2px;"
            continue

        # Footer + date header group (contains 'contributions' text)
        texts = [el for el in child if local_name(el.tag) == "text"]
        if any((t.text or "").strip() == "contributions" for t in texts):
            for t in texts:
                txt = (t.text or "").strip()
                style = t.attrib.get("style", "")
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}\s*/\s*\d{4}-\d{2}-\d{2}", txt):
                    t.attrib["class"] = "fill-weak ed-mono"
                    t.attrib["style"] = "font-size: 13px; letter-spacing: 0.8px; opacity: 0.78;"
                elif "font-size: 32px" in style:
                    t.attrib["style"] = (
                        "font-size: 30px; font-weight: 600; letter-spacing: -0.4px;"
                    )
                elif txt == "contributions":
                    t.attrib["style"] = "font-size: 21px; font-weight: 400; letter-spacing: 0.2px;"

    # 3. Guarantee zero harsh black (#000000 / #000 / black) chart strokes remain anywhere
    black_re = re.compile(r"^(?:#000(?:000)?|black|rgb\(\s*0\s*,\s*0\s*,\s*0\s*\))$", re.I)
    for el in root.iter():
        stroke = el.attrib.get("stroke", "").strip()
        if stroke and black_re.match(stroke):
            el.attrib["stroke"] = palette.bg
        style = el.attrib.get("style", "")
        if style and re.search(r"stroke\s*:\s*(?:#000(?:000)?|black)\b", style, re.I):
            el.attrib["style"] = re.sub(
                r"(stroke\s*:\s*)(?:#000(?:000)?|black)\b",
                rf"\1{palette.bg}",
                style,
                flags=re.I,
            )


def polish_svg_file(
    svg_path: Path,
    output_path: Path | None = None,
    forced_theme: str | None = None,
) -> list[LanguageShare]:
    raw_text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw_text)
    palette = detect_palette(root, svg_path, forced=forced_theme)

    found = find_language_donut_group(root)
    if found is None:
        if any(el.attrib.get("id") == "editorial-languages" for el in root):
            print(f"[skip] {svg_path.name}: already polished.")
            return []
        raise RuntimeError(f"Could not locate language donut group in {svg_path}")

    group_idx, old_group, legend_g, arc_g = found
    raw_pcts, shares = extract_language_shares(legend_g, arc_g)

    editorial_group = build_editorial_languages_group(root, shares, palette)
    root.remove(old_group)
    root.insert(group_idx, editorial_group)

    polish_styles_and_typography(root, palette)

    # Serialize cleanly and re-parse to guarantee strict XML well-formedness
    xml_out = ET.tostring(root, encoding="unicode")
    ET.fromstring(xml_out)

    target = output_path if output_path is not None else svg_path
    target.write_text(xml_out + "\n", encoding="utf-8", newline="\n")

    raw_summary = ", ".join(f"{n} {p:.2f}%" for n, p in raw_pcts)
    disp_summary = ", ".join(f"{s.name} {s.display_pct:.1f}%" for s in shares)
    print(
        f"[ok] {target.name} ({palette.name}): "
        f"raw=[{raw_summary}] -> displayed=[{disp_summary}]"
    )
    return shares


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Polish github-profile-3d-contrib SVGs with a Swiss-editorial language breakdown."
    )
    parser.add_argument(
        "svgs",
        nargs="+",
        type=Path,
        help="One or more profile-3d-{dark,light}.svg files to transform in-place.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Optional output directory (defaults to editing input files in-place).",
    )
    parser.add_argument(
        "--theme",
        choices=("dark", "light"),
        default=None,
        help="Force dark or light palette (defaults to auto-detecting from .fill-bg).",
    )
    args = parser.parse_args(argv)

    if args.out_dir is not None:
        args.out_dir.mkdir(parents=True, exist_ok=True)

    for svg_path in args.svgs:
        out_path = (args.out_dir / svg_path.name) if args.out_dir is not None else svg_path
        polish_svg_file(svg_path, output_path=out_path, forced_theme=args.theme)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
