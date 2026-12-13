#!/usr/bin/env python3
"""Deterministic 3D mathematical kinetic banner generator for xiaomaozjj666.

Generates seamless dual-theme SVGs (assets/banner-dark.svg & assets/banner-light.svg)
featuring a true perspective-projected 3D parametric silk manifold with Painter's
Algorithm hidden-surface occlusion, a synchronized 3D alpha-signal filament,
and a precision tracking reticle with vertical plumb projection.

Pure SVG + SMIL (zero <script>, zero <foreignObject>, closed seamless loop).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

WIDTH = 1200
HEIGHT = 340

# 3D wave manifold sampling parameters (balanced for silky 60fps & lean <165 KB SVGs)
NUM_RIBBONS = 24       # Depth-sorted perspective ribbons (back to front)
NUM_SAMPLES = 20       # Smooth control points per ribbon
NUM_PHASES = 10        # Distinct phase keyframes across 0..2pi (+ exact loop closure)
LOOP_DUR = "11s"       # Full silky period (sub-harmonics at 5.5s = LOOP_DUR / 2)
SUB_DUR = "5.5s"

# Camera & perspective projection parameters
CAM_YAW = -0.34        # Gentle architectural oblique turn
CAM_PITCH = 0.54       # Elevated perspective viewing angle showing richer vertical relief
FOCAL = 775.0
CAM_DIST = 4.62
ORIGIN_X = 808.0       # Anchor the 3D sculptural relief cleanly right of typography
ORIGIN_Y = 188.0


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    ink_primary: str
    ink_secondary: str
    ink_muted: str
    ink_faint: str
    accent: str
    accent_bright: str
    accent_soft: str
    echo_stroke: str
    packet_stroke: str
    reticle_core: str
    reticle_cross: str
    ribbon_back: tuple[int, int, int]
    ribbon_mid: tuple[int, int, int]
    ribbon_front: tuple[int, int, int]
    ribbon_peak_tint: tuple[int, int, int]
    ribbon_opacity_back: float
    ribbon_opacity_front: float
    occlusion_opacity: float
    grid_opacity: float
    veil_top_alpha: float


DARK_THEME = Theme(
    name="dark",
    bg="#0d1117",
    ink_primary="#f0f6fc",
    ink_secondary="#c9d1d9",
    ink_muted="#8b949e",
    ink_faint="#484f58",
    accent="#58a6ff",
    accent_bright="#79c0ff",
    accent_soft="#264f78",
    echo_stroke="#a5d6ff",
    packet_stroke="#f0f6fc",
    reticle_core="#f0f6fc",
    reticle_cross="#e6edf3",
    ribbon_back=(27, 35, 48),       # #1b2330 deep slate
    ribbon_mid=(59, 75, 97),        # #3b4b61 cool steel
    ribbon_front=(201, 216, 235),   # #c9d8eb pearl silver
    ribbon_peak_tint=(121, 192, 255),  # #79c0ff glacier crest highlight
    ribbon_opacity_back=0.52,
    ribbon_opacity_front=0.95,
    occlusion_opacity=0.94,
    grid_opacity=0.22,
    veil_top_alpha=0.055,
)

LIGHT_THEME = Theme(
    name="light",
    bg="#ffffff",
    ink_primary="#1f2328",
    ink_secondary="#3b434d",
    ink_muted="#57606a",
    ink_faint="#8c959f",
    accent="#0969da",
    accent_bright="#1f6feb",
    accent_soft="#80b6f5",
    echo_stroke="#54aeff",
    packet_stroke="#0550ae",
    reticle_core="#1f2328",
    reticle_cross="#1f2328",
    ribbon_back=(230, 236, 242),    # #e6ecf2 cool mist
    ribbon_mid=(159, 176, 196),     # #9fb0c4 cool slate
    ribbon_front=(36, 41, 47),      # #24292f architectural graphite ink
    ribbon_peak_tint=(9, 105, 218), # #0969da cobalt ink reflection
    ribbon_opacity_back=0.62,
    ribbon_opacity_front=0.94,
    occlusion_opacity=0.94,
    grid_opacity=0.22,
    veil_top_alpha=0.042,
)


def fmt(val: float) -> str:
    """Compact 1-decimal formatter stripping redundant '.0' suffixes."""
    s = f"{val:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_rgb(
    c1: tuple[int, int, int], c2: tuple[int, int, int], t: float
) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(lerp(c1[0], c2[0], t))),
        int(round(lerp(c1[1], c2[1], t))),
        int(round(lerp(c1[2], c2[2], t))),
    )


def rgb_hex(c: tuple[int, int, int]) -> str:
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"


def surface_height(u: float, v: float, phi: float) -> float:
    """Compute sculpted 3D harmonic silk / quantitative alpha-surface elevation."""
    u_peak = u - 0.08
    env_u = math.exp(-0.28 * (u_peak ** 2))
    env_v = math.exp(-0.42 * (v ** 2))
    envelope = 0.24 + 0.76 * env_u * (0.35 + 0.65 * env_v)

    # Multi-harmonic travelling silk wave (strictly 2*pi-periodic in phi)
    w1 = 0.42 * math.sin(1.85 * u - 1.25 * v - phi)
    w2 = 0.21 * math.cos(3.15 * u + 1.65 * v - 2.0 * phi)
    w3 = 0.13 * math.sin(1.20 * u + 2.45 * v + phi)

    # Sculptural central ridge
    r2 = (u - 0.14) ** 2 + 1.35 * (v - 0.04) ** 2
    ridge = 0.36 * math.exp(-0.85 * r2) * (1.0 + 0.20 * math.cos(phi - 0.8 * u))

    return (w1 + w2 + w3) * envelope + ridge


def signal_point(
    u: float, v_base: float, elevation_offset: float, phase_lag: float, phi: float
) -> tuple[float, float, float]:
    """Exact 3D position (u, v, h) on a living alpha-signal filament."""
    v = v_base + 0.16 * math.sin(1.4 * u - phi + phase_lag)
    h_surf = surface_height(u, v, phi)
    pulse = 0.052 * math.sin(4.2 * u - 2.0 * phi + phase_lag) * math.exp(
        -0.25 * ((u - 0.20) ** 2)
    )
    return v, h_surf, h_surf + elevation_offset + pulse


def project_3d(x: float, y: float, z: float) -> tuple[float, float, float]:
    """True perspective projection from 3D world (x, y_elevation, z_depth) to 2D SVG."""
    cy, sy = math.cos(CAM_YAW), math.sin(CAM_YAW)
    x1 = x * cy - z * sy
    z1 = x * sy + z * cy

    cp, sp = math.cos(CAM_PITCH), math.sin(CAM_PITCH)
    y2 = y * cp - z1 * sp
    z2 = y * sp + z1 * cp

    depth = CAM_DIST - z2
    scale = FOCAL / depth

    sx = ORIGIN_X + x1 * scale
    sy_screen = ORIGIN_Y - y2 * scale
    return sx, sy_screen, depth


def points_to_smooth_q_path(
    pts: list[tuple[float, float]], close_bottom: float | None = None
) -> str:
    """Convert ordered 2D points into a C1-smooth midpoint quadratic Bezier SVG path."""
    n = len(pts)
    if n < 2:
        return ""

    parts: list[str] = []
    if close_bottom is not None:
        parts.append(f"M{fmt(pts[0][0])} {close_bottom:.0f}L{fmt(pts[0][0])} {fmt(pts[0][1])}")
    else:
        parts.append(f"M{fmt(pts[0][0])} {fmt(pts[0][1])}")

    for i in range(1, n - 1):
        cx, cy = pts[i]
        mx = 0.5 * (cx + pts[i + 1][0])
        my = 0.5 * (cy + pts[i + 1][1])
        parts.append(f"Q{fmt(cx)} {fmt(cy)} {fmt(mx)} {fmt(my)}")

    parts.append(f"L{fmt(pts[-1][0])} {fmt(pts[-1][1])}")

    if close_bottom is not None:
        parts.append(f"L{fmt(pts[-1][0])} {close_bottom:.0f}Z")

    return "".join(parts)


def build_ribbon_keyframes(
    v: float, u_min: float = -1.75, u_max: float = 2.35
) -> tuple[str, str]:
    """Compute closed-loop SMIL keyframes for one 3D depth ribbon."""
    frames: list[str] = []
    for k in range(NUM_PHASES):
        phi = 2.0 * math.pi * k / NUM_PHASES
        pts: list[tuple[float, float]] = []
        for j in range(NUM_SAMPLES):
            u = lerp(u_min, u_max, j / (NUM_SAMPLES - 1))
            h = surface_height(u, v, phi)
            sx, sy, _ = project_3d(u * 1.72, h * 1.12, v * 1.58)
            pts.append((sx, sy))
        frames.append(points_to_smooth_q_path(pts, close_bottom=HEIGHT + 65))
    frames.append(frames[0])
    return frames[0], ";".join(frames)


def build_signal_keyframes(
    v_base: float,
    elevation_offset: float,
    phase_lag: float,
    u_min: float = -1.45,
    u_max: float = 2.25,
    samples: int = 24,
) -> tuple[str, str]:
    """Compute open-path 3D alpha-signal filament riding above the manifold crest."""
    frames: list[str] = []
    for k in range(NUM_PHASES):
        phi = 2.0 * math.pi * k / NUM_PHASES
        pts: list[tuple[float, float]] = []
        for j in range(samples):
            u = lerp(u_min, u_max, j / (samples - 1))
            v, _, h_sig = signal_point(u, v_base, elevation_offset, phase_lag, phi)
            sx, sy, _ = project_3d(u * 1.72, h_sig * 1.12, v * 1.58)
            pts.append((sx, sy))
        frames.append(points_to_smooth_q_path(pts, close_bottom=None))
    frames.append(frames[0])
    return frames[0], ";".join(frames)


def build_tracking_node_keyframes(
    v_base: float,
    elevation_offset: float,
    phase_lag: float,
    u_center: float,
    u_amp: float,
    u_phase: float = 0.0,
    steps: int = 32,
) -> tuple[str, str, str, str, str, str]:
    """Compute mathematically locked 3D tracking node + vertical plumb hairline onto surface."""
    node_vals: list[str] = []
    shadow_vals: list[str] = []
    plumb_vals: list[str] = []

    for k in range(steps):
        phi = 2.0 * math.pi * k / steps
        u = u_center + u_amp * math.sin(phi + u_phase)
        v, h_surf, h_sig = signal_point(u, v_base, elevation_offset, phase_lag, phi)
        h_base = h_surf - 0.36

        nx, ny, _ = project_3d(u * 1.72, h_sig * 1.12, v * 1.58)
        bx, by, _ = project_3d(u * 1.72, h_base * 1.12, v * 1.58)

        node_vals.append(f"{fmt(nx)} {fmt(ny)}")
        shadow_vals.append(f"{fmt(bx)} {fmt(by)}")
        plumb_vals.append(f"M{fmt(nx)} {fmt(ny)}L{fmt(bx)} {fmt(by)}")

    node_vals.append(node_vals[0])
    shadow_vals.append(shadow_vals[0])
    plumb_vals.append(plumb_vals[0])

    return (
        f"translate({node_vals[0]})",
        ";".join(node_vals),
        plumb_vals[0],
        ";".join(plumb_vals),
        f"translate({shadow_vals[0]})",
        ";".join(shadow_vals),
    )


def render_svg(theme: Theme) -> str:
    ribbon_elements: list[str] = []
    for idx in range(NUM_RIBBONS):
        t_depth = idx / (NUM_RIBBONS - 1)
        v = lerp(-1.02, 1.02, t_depth)

        if t_depth < 0.52:
            base_rgb = lerp_rgb(theme.ribbon_back, theme.ribbon_mid, t_depth / 0.52)
        else:
            base_rgb = lerp_rgb(
                theme.ribbon_mid, theme.ribbon_front, (t_depth - 0.52) / 0.48
            )

        crest_proximity = math.exp(-((v - 0.14) ** 2) / 0.085)
        final_rgb = lerp_rgb(base_rgb, theme.ribbon_peak_tint, 0.28 * crest_proximity)
        stroke_color = rgb_hex(final_rgb)

        stroke_width = lerp(0.50, 1.50, t_depth ** 1.25)
        stroke_opacity = lerp(
            theme.ribbon_opacity_back, theme.ribbon_opacity_front, t_depth ** 0.85
        )

        init_d, anim_d = build_ribbon_keyframes(v)

        ribbon_elements.append(
            f'      <path d="{init_d}" fill="{theme.bg}" fill-opacity="{theme.occlusion_opacity:.2f}" '
            f'stroke="{stroke_color}" stroke-width="{stroke_width:.2f}" stroke-opacity="{stroke_opacity:.2f}" '
            f'stroke-linejoin="round">'
            f'<animate attributeName="d" values="{anim_d}" dur="{LOOP_DUR}" repeatCount="indefinite"/>'
            f"</path>"
        )

    # Primary & secondary 3D alpha-signal filaments weaving above the crest
    sig_main_init, sig_main_anim = build_signal_keyframes(
        v_base=0.14, elevation_offset=0.12, phase_lag=0.0
    )
    sig_echo_init, sig_echo_anim = build_signal_keyframes(
        v_base=0.22, elevation_offset=0.055, phase_lag=1.15
    )

    # Primary precision orbital reticle (locked onto primary filament)
    (
        node_init,
        node_vals,
        plumb_init,
        plumb_vals,
        shadow_init,
        shadow_vals,
    ) = build_tracking_node_keyframes(
        v_base=0.14,
        elevation_offset=0.12,
        phase_lag=0.0,
        u_center=0.24,
        u_amp=0.68,
        u_phase=0.0,
        steps=32,
    )

    # Secondary harmonic node (strictly locked onto the echo filament!)
    (
        node2_init,
        node2_vals,
        _,
        _,
        _,
        _,
    ) = build_tracking_node_keyframes(
        v_base=0.22,
        elevation_offset=0.055,
        phase_lag=1.15,
        u_center=0.32,
        u_amp=0.60,
        u_phase=2.1,
        steps=32,
    )

    # Architectural subtle perspective reference lines
    horizon_lines: list[str] = []
    for y_ref in (82, 170, 260):
        horizon_lines.append(
            f'    <line x1="48" y1="{y_ref}" x2="1152" y2="{y_ref}" '
            f'stroke="{theme.ink_faint}" stroke-width="0.5" stroke-opacity="{theme.grid_opacity * 0.55:.2f}" '
            f'stroke-dasharray="2 8"/>'
        )
    for x_ref in (52, 488, 845, 1148):
        horizon_lines.append(
            f'    <line x1="{x_ref}" y1="36" x2="{x_ref}" y2="304" '
            f'stroke="{theme.ink_faint}" stroke-width="0.5" stroke-opacity="{theme.grid_opacity * 0.42:.2f}"/>'
        )

    crosshairs: list[str] = []
    for cx, cy in ((488, 82), (845, 82), (1148, 82), (488, 260), (1148, 260)):
        crosshairs.append(
            f'    <path d="M{cx - 4} {cy}H{cx + 4}M{cx} {cy - 4}V{cy + 4}" '
            f'stroke="{theme.ink_muted}" stroke-width="0.7" stroke-opacity="0.35"/>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="J — xiaomaozjj666 · LLM Agent Engineering, A-Share Quant &amp; Security Systems">
  <defs>
    <!-- Seamless horizontal mask keeping left editorial space 100% crisp & unobstructed -->
    <linearGradient id="field-fade-x" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0.00" stop-color="#000000"/>
      <stop offset="0.31" stop-color="#000000"/>
      <stop offset="0.47" stop-color="#ffffff"/>
      <stop offset="0.94" stop-color="#ffffff"/>
      <stop offset="1.00" stop-color="#000000"/>
    </linearGradient>
    <linearGradient id="field-fade-y" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0.00" stop-color="#000000"/>
      <stop offset="0.08" stop-color="#ffffff"/>
      <stop offset="0.89" stop-color="#ffffff"/>
      <stop offset="1.00" stop-color="#000000"/>
    </linearGradient>
    <mask id="manifold-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{WIDTH}" height="{HEIGHT}">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="url(#field-fade-x)"/>
    </mask>
    <mask id="vertical-vignette" maskUnits="userSpaceOnUse" x="0" y="0" width="{WIDTH}" height="{HEIGHT}">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="url(#field-fade-y)"/>
    </mask>

    <!-- Restrained cool glacier zenith aura behind the 3D sculptural peak -->
    <radialGradient id="peak-aura" cx="71%" cy="47%" r="36%">
      <stop offset="0%" stop-color="{theme.accent}" stop-opacity="{theme.veil_top_alpha * 2.1:.3f}"/>
      <stop offset="55%" stop-color="{theme.accent}" stop-opacity="{theme.veil_top_alpha * 0.45:.3f}"/>
      <stop offset="100%" stop-color="{theme.bg}" stop-opacity="0"/>
    </radialGradient>

    <!-- Soft canvas cushions so margin micro-telemetry never clashes with foreground waves -->
    <radialGradient id="corner-cushion" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{theme.bg}" stop-opacity="0.96"/>
      <stop offset="62%" stop-color="{theme.bg}" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="{theme.bg}" stop-opacity="0"/>
    </radialGradient>

    <!-- Signal filament gradient -->
    <linearGradient id="signal-grad" x1="36%" y1="0%" x2="98%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent_soft}" stop-opacity="0.06"/>
      <stop offset="28%" stop-color="{theme.accent}" stop-opacity="0.92"/>
      <stop offset="68%" stop-color="{theme.accent_bright}" stop-opacity="1.00"/>
      <stop offset="92%" stop-color="{theme.accent}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{theme.accent_soft}" stop-opacity="0.04"/>
    </linearGradient>

    <!-- Spatial envelope for the travelling light-packet so it glows strictly along the visible crest -->
    <linearGradient id="packet-grad" gradientUnits="userSpaceOnUse" x1="600" y1="0" x2="1160" y2="0">
      <stop offset="0%" stop-color="{theme.accent_bright}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{theme.accent_bright}" stop-opacity="0.78"/>
      <stop offset="54%" stop-color="{theme.packet_stroke}" stop-opacity="1.00"/>
      <stop offset="84%" stop-color="{theme.accent_bright}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{theme.accent_bright}" stop-opacity="0"/>
    </linearGradient>

    <!-- Crisp restrained glow solely for the living signal filament -->
    <filter id="signal-glow" x="-10%" y="-30%" width="120%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <!-- Subtle travelling glint along the editorial hairline rule -->
    <linearGradient id="rule-glint" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme.accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{theme.accent_bright}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{theme.accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="rule-clip">
      <rect x="52" y="191" width="356" height="4"/>
    </clipPath>
  </defs>

  <!-- Seamless canvas background matching exact GitHub theme surface -->
  <rect width="{WIDTH}" height="{HEIGHT}" fill="{theme.bg}"/>

  <!-- Architectural reference hairlines & Swiss registration marks -->
  <g id="swiss-grid">
{chr(10).join(horizon_lines)}
{chr(10).join(crosshairs)}
  </g>

  <!-- Subtle cool glacier zenith aura behind the 3D relief -->
  <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#peak-aura)"/>

  <!-- 3D Perspective-Projected Parametric Silk Manifold (24 occluded depth layers) -->
  <g mask="url(#vertical-vignette)">
    <g id="silk-manifold" mask="url(#manifold-mask)">
{chr(10).join(ribbon_elements)}

      <!-- Secondary phase-lagged echo harmonic filament -->
      <path d="{sig_echo_init}" fill="none" stroke="{theme.echo_stroke}" stroke-width="0.95" stroke-opacity="0.38" stroke-linecap="round">
        <animate attributeName="d" values="{sig_echo_anim}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </path>

      <!-- Primary 3D glacier-ice / cobalt-ink alpha-signal filament riding the wave crest -->
      <path d="{sig_main_init}" fill="none" stroke="url(#signal-grad)" stroke-width="1.95" stroke-linecap="round" filter="url(#signal-glow)">
        <animate attributeName="d" values="{sig_main_anim}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </path>

      <!-- Silky travelling optical light-packet gliding along the primary filament (exact 5.5s harmonic) -->
      <path d="{sig_main_init}" fill="none" stroke="url(#packet-grad)" stroke-width="2.4" stroke-linecap="round" pathLength="100" stroke-dasharray="10 110" stroke-dashoffset="10" filter="url(#signal-glow)">
        <animate attributeName="d" values="{sig_main_anim}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
        <animate attributeName="stroke-dashoffset" values="10;-110" dur="{SUB_DUR}" repeatCount="indefinite"/>
        <animate attributeName="stroke-opacity" values="0;0.92;1;0.92;0" keyTimes="0;0.18;0.55;0.88;1" dur="{SUB_DUR}" repeatCount="indefinite"/>
      </path>

      <!-- Architectural vertical plumb line from tracking node to reference datum -->
      <path d="{plumb_init}" fill="none" stroke="{theme.accent}" stroke-width="0.7" stroke-opacity="0.58" stroke-dasharray="2 3">
        <animate attributeName="d" values="{plumb_vals}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </path>

      <!-- Datum projection shadow point -->
      <g transform="{shadow_init}">
        <circle r="2.0" fill="none" stroke="{theme.accent}" stroke-width="0.8" stroke-opacity="0.52"/>
        <animateTransform attributeName="transform" type="translate" values="{shadow_vals}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </g>

      <!-- Secondary harmonic node mathematically locked onto echo filament -->
      <g transform="{node2_init}">
        <circle r="2.2" fill="{theme.echo_stroke}" fill-opacity="0.78"/>
        <animateTransform attributeName="transform" type="translate" values="{node2_vals}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </g>

      <!-- Primary precision orbital reticle tracking the live 3D crest -->
      <g transform="{node_init}">
        <circle r="11" fill="none" stroke="{theme.accent_bright}" stroke-width="0.7" stroke-opacity="0.34">
          <animate attributeName="r" values="8.5;13.5;8.5" dur="{SUB_DUR}" repeatCount="indefinite"/>
          <animate attributeName="stroke-opacity" values="0.48;0.14;0.48" dur="{SUB_DUR}" repeatCount="indefinite"/>
        </circle>
        <path d="M-7 0H-3.5M3.5 0H7M0 -7V-3.5M0 3.5V7" stroke="{theme.reticle_cross}" stroke-width="0.85" stroke-opacity="0.82"/>
        <circle r="2.7" fill="{theme.reticle_core}" filter="url(#signal-glow)"/>
        <animateTransform attributeName="transform" type="translate" values="{node_vals}" dur="{LOOP_DUR}" repeatCount="indefinite"/>
      </g>
    </g>
  </g>

  <!-- Editorial Swiss Typography (Left Negative Space — 100% Unobstructed) -->
  <g id="editorial-typography">
    <!-- Top-left registration index -->
    <g transform="translate(52, 48)">
      <path d="M-3.5 0H3.5M0 -3.5V3.5" stroke="{theme.accent}" stroke-width="1.1"/>
      <line x1="10" y1="0" x2="30" y2="0" stroke="{theme.accent}" stroke-width="0.9" stroke-opacity="0.75"/>
      <text x="40" y="3.5" fill="{theme.ink_muted}" font-family="ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace" font-size="10" letter-spacing="2.8">01 / ENGINEERING &amp; QUANT</text>
    </g>

    <!-- Monumental editorial monogram J + quiet handle -->
    <text x="50" y="168" fill="{theme.ink_primary}" font-family="Georgia, 'Times New Roman', serif" font-size="96" font-weight="400" letter-spacing="-2">J</text>
    <line x1="112" y1="128" x2="112" y2="164" stroke="{theme.accent}" stroke-width="1.15" stroke-opacity="0.80"/>
    <text x="129" y="151" fill="{theme.ink_secondary}" font-family="ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace" font-size="16" letter-spacing="2.4">xiaomaozjj666</text>

    <!-- Architectural hairline divider with subtle travelling light glint -->
    <line x1="52" y1="193" x2="408" y2="193" stroke="{theme.ink_faint}" stroke-width="0.75" stroke-opacity="0.55"/>
    <line x1="52" y1="193" x2="98" y2="193" stroke="{theme.accent}" stroke-width="1.4"/>
    <g clip-path="url(#rule-clip)">
      <rect x="-40" y="192" width="76" height="2" fill="url(#rule-glint)">
        <animate attributeName="x" values="20;425;425" keyTimes="0;0.55;1" dur="{SUB_DUR}" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Restrained human subtitle -->
    <text x="52" y="227" fill="{theme.ink_secondary}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13.5" font-weight="400" letter-spacing="0.4">LLM Agent Engineering · A-Share Quant · Security Systems</text>
  </g>

  <!-- Quiet right-margin mathematical telemetry & locus (feathered canvas cushions keep text razor-clear) -->
  <g id="margin-telemetry">
    <ellipse cx="1078" cy="48" rx="115" ry="22" fill="url(#corner-cushion)"/>
    <text x="1148" y="51.5" text-anchor="end" fill="{theme.ink_muted}" font-family="ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace" font-size="9.5" letter-spacing="2.1" opacity="0.72">31.23°N · 121.47°E</text>

    <ellipse cx="1025" cy="296" rx="190" ry="26" fill="url(#corner-cushion)"/>
    <g transform="translate(1148, 299)">
      <text x="-13" y="0" text-anchor="end" fill="{theme.ink_muted}" font-family="ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace" font-size="9.5" letter-spacing="2.4" opacity="0.88">SHANGHAI · UTC+8 · JJZ68.CN</text>
      <polygon points="0,-3.2 3.2,0 0,3.2 -3.2,0" fill="{theme.accent}" transform="translate(-3, -3.2)"/>
    </g>
  </g>
</svg>
"""
    # Validate strict XML well-formedness before returning
    ET.fromstring(svg)
    return svg


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    assets_dir = repo_root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    for theme in (DARK_THEME, LIGHT_THEME):
        svg_text = render_svg(theme)
        out_path = assets_dir / f"banner-{theme.name}.svg"
        out_path.write_text(svg_text, encoding="utf-8", newline="\n")
        size_kb = out_path.stat().st_size / 1024.0
        print(f"Wrote {out_path.name}: {size_kb:.1f} KB (valid XML)")


if __name__ == "__main__":
    main()
