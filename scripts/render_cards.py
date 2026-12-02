#!/usr/bin/env python3
"""Zero-dependency SVG Bento Console generator for at0rp1d0i-cell GitHub Profile."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "upstream.json"
ASSETS_DIR = ROOT / "assets"

THEMES = {
    "dark": {
        "bg": "#1d2021",
        "bar": "#282828",
        "panel": "#17191a",
        "border": "#3c3836",
        "panel_border": "#32302f",
        "divider": "#32302f",
        "title": "#a89984",
        "primary": "#ebdbb2",
        "secondary": "#d5c4a1",
        "muted": "#8a8279",
        "dim": "#665c54",
        "track": "#32302f",
        "cell_off_fill": "#222526",
        "cell_off_stroke": "#3c3836",
        "cell_off_text": "#665c54",
        "aqua": "#83a598",
        "aqua_bg": "#212e2b",
        "cobalt": "#7aa2f7",
        "cobalt_bg": "#1f2a40",
        "sage": "#8ec07c",
        "sage_bg": "#222f24",
        "terra": "#e08a58",
        "terra_bg": "#33241c",
        "amber": "#fabd2f",
        "amber_bg": "#332a18",
        "purple": "#d3869b",
        "purple_bg": "#322229",
        "dot_r": "#fb4934",
        "dot_y": "#fabd2f",
        "dot_g": "#8ec07c",
    },
    "light": {
        "bg": "#fbf7ee",
        "bar": "#f1ead9",
        "panel": "#f5efe1",
        "border": "#d6cab2",
        "panel_border": "#e2d7c2",
        "divider": "#e2d7c2",
        "title": "#665c54",
        "primary": "#282828",
        "secondary": "#3c3836",
        "muted": "#665c54",
        "dim": "#928374",
        "track": "#e2d7c2",
        "cell_off_fill": "#ede6d6",
        "cell_off_stroke": "#d6cab2",
        "cell_off_text": "#928374",
        "aqua": "#076678",
        "aqua_bg": "#dcecee",
        "cobalt": "#2c5ea8",
        "cobalt_bg": "#dde6f4",
        "sage": "#3f7856",
        "sage_bg": "#ddebe2",
        "terra": "#b85420",
        "terra_bg": "#f3e1d6",
        "amber": "#b57614",
        "amber_bg": "#f2e7cf",
        "purple": "#8f3f71",
        "purple_bg": "#eedce8",
        "dot_r": "#cc241d",
        "dot_y": "#d79921",
        "dot_g": "#689d6a",
    },
}

COMMON_FONT_CSS = """
      .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif; }
      .mono { font-family: "JetBrains Mono", "SF Mono", "Fira Code", Consolas, Menlo, monospace; }
"""


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def truncate(text: str, max_len: int) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


def render_hero(t: dict[str, str]) -> str:
    # Right panel: x=474..836 (w=362), y=50..236 (h=186)
    # Bottom Paged-KV micro-diagram: 5 slots (w=36, gap=7 => total 208) at x=604..812
    cell_w, cell_h, gap = 36, 20, 7
    x0 = 604
    y_log = 152
    y_phys = 202

    logical = [
        ("p0", "aqua"),
        ("p1", None),
        ("p2", "cobalt"),
        ("p3", "cobalt"),
        ("p4", "sage"),
    ]
    physical = [
        ("b0", None),
        ("b1", "cobalt"),
        ("b2", "sage"),
        ("b3", "aqua"),
        ("b4", "cobalt"),
    ]
    routes = [
        (0, 3, "aqua"),
        (2, 1, "cobalt"),
        (3, 4, "cobalt"),
        (4, 2, "sage"),
    ]

    def cx(idx: int) -> float:
        return x0 + idx * (cell_w + gap) + cell_w / 2

    route_els = []
    for src, dst, ckey in routes:
        x1, y1 = cx(src), y_log + cell_h
        x2, y2 = cx(dst), y_phys
        ym = (y1 + y2) / 2
        route_els.append(
            f'  <path d="M {x1:.1f} {y1} C {x1:.1f} {ym:.1f}, {x2:.1f} {ym:.1f}, {x2:.1f} {y2}" '
            f'fill="none" stroke="{t[ckey]}" stroke-width="1.35" stroke-opacity="0.72"/>'
        )
        route_els.append(f'  <circle cx="{x2:.1f}" cy="{y2}" r="2.1" fill="{t[ckey]}"/>')

    def render_cells(items: list[tuple[str, str | None]], y_top: int) -> str:
        els = []
        for idx, (label, ckey) in enumerate(items):
            x = x0 + idx * (cell_w + gap)
            if ckey:
                fill, stroke, txt, sw, fw = t[f"{ckey}_bg"], t[ckey], t[ckey], "1.2", "600"
            else:
                fill, stroke, txt, sw, fw = t["cell_off_fill"], t["cell_off_stroke"], t["cell_off_text"], "1", "400"
            els.append(
                f'  <rect x="{x}" y="{y_top}" width="{cell_w}" height="{cell_h}" rx="4" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            )
            els.append(
                f'  <text x="{x + cell_w / 2:.1f}" y="{y_top + 13.5:.1f}" text-anchor="middle" '
                f'class="mono" font-size="10.5" fill="{txt}" font-weight="{fw}">{label}</text>'
            )
        return "\n".join(els)

    routes_svg = "\n".join(route_els)
    logical_svg = render_cells(logical, y_log)
    physical_svg = render_cells(physical, y_phys)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="252" viewBox="0 0 860 252" role="img" aria-label="torpedo_leaf — LLM Inference Infra &amp; Agent Engineering">
  <defs>
    <style>{COMMON_FONT_CSS}
      .title {{ font-size: 12px; fill: {t["title"]}; }}
      .pill {{ font-size: 10.5px; fill: {t["dim"]}; letter-spacing: 0.08em; }}
      .prompt {{ font-size: 12.5px; fill: {t["muted"]}; }}
      .handle {{ font-size: 25px; font-weight: 700; fill: {t["primary"]}; letter-spacing: -0.02em; }}
      .login {{ font-size: 13px; fill: {t["muted"]}; }}
      .tagline {{ font-size: 13.5px; fill: {t["secondary"]}; }}
      .k {{ font-size: 12px; fill: {t["dim"]}; }}
      .v {{ font-size: 12px; fill: {t["primary"]}; }}
      .sec {{ font-size: 10px; font-weight: 600; fill: {t["dim"]}; letter-spacing: 0.1em; }}
      .rowlbl {{ font-size: 10px; fill: {t["muted"]}; letter-spacing: 0.04em; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .cursor {{ animation: blink 1.2s step-end infinite; }}
    </style>
  </defs>

  <!-- Outer Frame -->
  <rect x="0.5" y="0.5" width="859" height="251" rx="12" fill="{t["bg"]}"/>
  <path d="M 1 12 Q 1 1 12 1 L 848 1 Q 859 1 859 12 L 859 36 L 1 36 Z" fill="{t["bar"]}"/>
  <line x1="1" y1="36" x2="859" y2="36" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="859" height="251" rx="12" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Window Controls & Header -->
  <circle cx="22" cy="18.5" r="5" fill="{t["dot_r"]}" opacity="0.82"/>
  <circle cx="39" cy="18.5" r="5" fill="{t["dot_y"]}" opacity="0.82"/>
  <circle cx="56" cy="18.5" r="5" fill="{t["dot_g"]}" opacity="0.82"/>
  <text x="430" y="22.5" text-anchor="middle" class="mono title">torpedo_leaf@workshop — ~/llm-infra</text>
  <text x="838" y="22" text-anchor="end" class="mono pill">GPU · NPU · AGENT</text>

  <!-- Left Column: Identity -->
  <text x="28" y="68" class="mono prompt"><tspan fill="{t["sage"]}">$</tspan> whoami --workshop</text>
  <rect x="168" y="57" width="7" height="13" rx="1" fill="{t["sage"]}" class="cursor"/>

  <text x="28" y="106" class="sans handle">torpedo_leaf</text>
  <text x="192" y="105" class="mono login">/ at0rp1d0i-cell</text>

  <text x="28" y="130" class="sans tagline">LLM Inference Infra &amp; Serving  <tspan fill="{t["dim"]}">·</tspan>  Agent Engineering</text>

  <line x1="28" y1="147" x2="452" y2="147" stroke="{t["divider"]}" stroke-width="1"/>

  <text x="28" y="172" class="mono k">serving</text>
  <text x="102" y="172" class="mono v"><tspan fill="{t["cobalt"]}">SGLang</tspan> <tspan fill="{t["dim"]}">·</tspan> vLLM <tspan fill="{t["dim"]}">·</tspan> PD disaggregation</text>

  <text x="28" y="196" class="mono k">kernels</text>
  <text x="102" y="196" class="mono v">Triton <tspan fill="{t["dim"]}">·</tspan> CUDA <tspan fill="{t["dim"]}">·</tspan> Ascend NPU (<tspan fill="{t["terra"]}">torch_npu</tspan>)</text>

  <text x="28" y="220" class="mono k">ethos</text>
  <text x="102" y="220" class="mono v"><tspan fill="{t["sage"]}">evidence over claims</tspan> <tspan fill="{t["dim"]}">·</tspan> tight scope <tspan fill="{t["dim"]}">·</tspan> open</text>

  <!-- Right Column: PD Disaggregation + Paged-KV Visual Motif -->
  <rect x="474" y="50" width="362" height="186" rx="8" fill="{t["panel"]}" stroke="{t["panel_border"]}" stroke-width="1"/>

  <text x="490" y="70" class="mono sec">SERVING TOPOLOGY</text>
  <text x="820" y="70" text-anchor="end" class="mono sec" fill="{t["muted"]}">PD + PAGED-KV</text>

  <!-- Top Mini-Flow: Prefill -> KV Transfer -> Decode -->
  <rect x="490" y="84" width="90" height="36" rx="6" fill="{t["terra_bg"]}" stroke="{t["terra"]}" stroke-width="1.2"/>
  <text x="535" y="100" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{t["terra"]}">PREFILL</text>
  <text x="535" y="113" text-anchor="middle" class="mono" font-size="9.5" fill="{t["muted"]}">KV write</text>

  <line x1="580" y1="102" x2="612" y2="102" stroke="{t["aqua"]}" stroke-width="1.3" stroke-dasharray="3 2.5"/>
  <polygon points="612,98.5 619,102 612,105.5" fill="{t["aqua"]}"/>

  <rect x="620" y="88" width="76" height="28" rx="14" fill="{t["aqua_bg"]}" stroke="{t["aqua"]}" stroke-width="1.1"/>
  <text x="658" y="105.5" text-anchor="middle" class="mono" font-size="10" font-weight="600" fill="{t["aqua"]}">KV XFER</text>

  <line x1="696" y1="102" x2="723" y2="102" stroke="{t["aqua"]}" stroke-width="1.3" stroke-dasharray="3 2.5"/>
  <polygon points="723,98.5 730,102 723,105.5" fill="{t["aqua"]}"/>

  <rect x="731" y="84" width="89" height="36" rx="6" fill="{t["cobalt_bg"]}" stroke="{t["cobalt"]}" stroke-width="1.2"/>
  <text x="775.5" y="100" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{t["cobalt"]}">DECODE</text>
  <text x="775.5" y="113" text-anchor="middle" class="mono" font-size="9.5" fill="{t["muted"]}">paged read</text>

  <line x1="490" y1="134" x2="820" y2="134" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Bottom Paged-KV Indirection -->
  <text x="490" y="165.5" class="mono rowlbl">LOGICAL</text>
  <text x="490" y="215.5" class="mono rowlbl">PHYS KV</text>

{routes_svg}
{logical_svg}
{physical_svg}
</svg>
'''


def render_track_infra(t: dict[str, str]) -> str:
    # 424 x 204 card
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="424" height="204" viewBox="0 0 424 204" role="img" aria-label="Track 01: LLM Inference Infra">
  <defs>
    <style>{COMMON_FONT_CSS}
      .idx {{ font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em; }}
      .k {{ font-size: 11.5px; fill: {t["dim"]}; }}
      .v {{ font-size: 11.5px; fill: {t["primary"]}; }}
      .lbl {{ font-size: 9.5px; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="423" height="203" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Header -->
  <circle cx="24" cy="25" r="4" fill="{t["cobalt"]}"/>
  <text x="36" y="29" class="mono idx" fill="{t["cobalt"]}">01 / LLM INFERENCE INFRA</text>
  <text x="400" y="29" text-anchor="end" class="mono lbl" fill="{t["dim"]}">SYSTEMS</text>
  <line x1="20" y1="42" x2="404" y2="42" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Structured Spec -->
  <text x="22" y="66" class="mono k">serving</text>
  <text x="94" y="66" class="mono v">SGLang <tspan fill="{t["dim"]}">·</tspan> vLLM <tspan fill="{t["dim"]}">·</tspan> PD disaggregation</text>

  <text x="22" y="88" class="mono k">kernels</text>
  <text x="94" y="88" class="mono v">Triton <tspan fill="{t["dim"]}">·</tspan> CUDA <tspan fill="{t["dim"]}">·</tspan> Ascend NPU</text>

  <text x="22" y="110" class="mono k">method</text>
  <text x="94" y="110" class="mono v">Profiling <tspan fill="{t["dim"]}">·</tspan> memory walls <tspan fill="{t["dim"]}">·</tspan> multimodal</text>

  <!-- Minimalist Roofline Micro-Plot -->
  <rect x="20" y="126" width="384" height="60" rx="7" fill="{t["panel"]}" stroke="{t["panel_border"]}" stroke-width="1"/>
  <text x="32" y="141" class="mono lbl" fill="{t["dim"]}">ROOFLINE</text>
  <text x="392" y="141" text-anchor="end" class="mono lbl" fill="{t["cobalt"]}">compute ceiling</text>

  <!-- Axes -->
  <line x1="34" y1="176" x2="390" y2="176" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="34" y1="146" x2="34" y2="176" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Shaded area + Roofline Curve -->
  <path d="M 34 176 L 214 149 L 386 149 L 386 176 Z" fill="{t["cobalt"]}" fill-opacity="0.09"/>
  <polyline points="34,176 214,149 386,149" fill="none" stroke="{t["cobalt"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Ridge point & Decode marker -->
  <line x1="214" y1="149" x2="214" y2="176" stroke="{t["dim"]}" stroke-width="1" stroke-dasharray="2.5 2.5"/>
  <circle cx="214" cy="149" r="3.2" fill="{t["cobalt"]}"/>
  <text x="222" y="168" class="mono lbl" fill="{t["muted"]}">ridge point</text>

  <circle cx="114" cy="164" r="3.2" fill="{t["terra"]}"/>
  <text x="123" y="170" class="mono lbl" fill="{t["terra"]}">decode (bw)</text>
</svg>
'''


def render_track_agent(t: dict[str, str]) -> str:
    # 424 x 204 card
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="424" height="204" viewBox="0 0 424 204" role="img" aria-label="Track 02: Agent Engineering">
  <defs>
    <style>{COMMON_FONT_CSS}
      .idx {{ font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em; }}
      .k {{ font-size: 11.5px; fill: {t["dim"]}; }}
      .v {{ font-size: 11.5px; }}
      .lbl {{ font-size: 9.5px; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="423" height="203" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Header -->
  <circle cx="24" cy="25" r="4" fill="{t["sage"]}"/>
  <text x="36" y="29" class="mono idx" fill="{t["sage"]}">02 / AGENT ENGINEERING</text>
  <text x="400" y="29" text-anchor="end" class="mono lbl" fill="{t["dim"]}">WORKFLOWS</text>
  <line x1="20" y1="42" x2="404" y2="42" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Structured Spec -->
  <text x="22" y="66" class="mono k">runtime</text>
  <text x="94" y="66" class="mono v" fill="{t["primary"]}">Multi-agent orchestration <tspan fill="{t["dim"]}">·</tspan> gates</text>

  <text x="22" y="88" class="mono k">tooling</text>
  <text x="94" y="88" class="mono v" fill="{t["primary"]}">Terminal HUDs <tspan fill="{t["dim"]}">·</tspan> telemetry <tspan fill="{t["dim"]}">·</tspan> CLI</text>

  <text x="22" y="110" class="mono k">status</text>
  <text x="94" y="110" class="mono v" fill="{t["muted"]}">Active workspaces mostly private</text>

  <!-- Minimalist Agent Loop Micro-Graph -->
  <rect x="20" y="126" width="384" height="60" rx="7" fill="{t["panel"]}" stroke="{t["panel_border"]}" stroke-width="1"/>
  <text x="32" y="141" class="mono lbl" fill="{t["dim"]}">AGENT LOOP</text>
  <text x="392" y="141" text-anchor="end" class="mono lbl" fill="{t["sage"]}">verified handoffs</text>

  <!-- Nodes -->
  <rect x="34" y="148" width="66" height="23" rx="5" fill="{t["sage_bg"]}" stroke="{t["sage"]}" stroke-width="1.15"/>
  <text x="67" y="163" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["sage"]}">Lead</text>

  <line x1="100" y1="159.5" x2="122" y2="159.5" stroke="{t["muted"]}" stroke-width="1.2"/>
  <polygon points="122,156.5 128,159.5 122,162.5" fill="{t["muted"]}"/>

  <rect x="129" y="148" width="66" height="23" rx="5" fill="{t["aqua_bg"]}" stroke="{t["aqua"]}" stroke-width="1.15"/>
  <text x="162" y="163" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["aqua"]}">Plan</text>

  <line x1="195" y1="159.5" x2="217" y2="159.5" stroke="{t["muted"]}" stroke-width="1.2"/>
  <polygon points="217,156.5 223,159.5 217,162.5" fill="{t["muted"]}"/>

  <rect x="224" y="148" width="76" height="23" rx="5" fill="{t["cobalt_bg"]}" stroke="{t["cobalt"]}" stroke-width="1.15"/>
  <text x="262" y="163" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["cobalt"]}">Workers</text>

  <line x1="300" y1="159.5" x2="322" y2="159.5" stroke="{t["muted"]}" stroke-width="1.2"/>
  <polygon points="322,156.5 328,159.5 322,162.5" fill="{t["muted"]}"/>

  <rect x="329" y="148" width="63" height="23" rx="5" fill="{t["amber_bg"]}" stroke="{t["amber"]}" stroke-width="1.15"/>
  <text x="360.5" y="163" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{t["amber"]}">Gate</text>

  <!-- Subtle feedback return trace along bottom -->
  <path d="M 360.5 171 L 360.5 179 L 67 179 L 67 174" fill="none" stroke="{t["sage"]}" stroke-width="1" stroke-dasharray="3 2.5" opacity="0.7"/>
  <polygon points="64.5,175 67,171 69.5,175" fill="{t["sage"]}" opacity="0.8"/>
</svg>
'''


def render_upstream(t: dict[str, str], prs: list[dict]) -> str:
    shown = prs[:8]
    row_h = 30
    header_h = 48
    footer_h = 36
    body_pad_top = 12
    body_pad_bottom = 8
    rows_count = max(1, len(shown))
    height = header_h + body_pad_top + rows_count * row_h + body_pad_bottom + footer_h

    count_label = f"{len(prs)} merged"
    row_els = []
    if shown:
        for i, pr in enumerate(shown):
            y_base = header_h + body_pad_top + i * row_h
            cy = y_base + 14
            repo_ref = f"{pr['repo']}#{pr['number']}"
            repo_disp = truncate(repo_ref, 30)
            title_disp = truncate(pr["title"], 72)
            date_disp = (pr.get("merged_at") or "")[:10]

            if i > 0:
                row_els.append(
                    f'  <line x1="22" y1="{y_base - 4}" x2="838" y2="{y_base - 4}" stroke="{t["divider"]}" stroke-width="0.8" opacity="0.65"/>'
                )
            row_els.append(
                f'  <rect x="22" y="{cy - 10}" width="54" height="17" rx="8.5" fill="{t["purple_bg"]}" stroke="{t["purple"]}" stroke-width="1"/>'
            )
            row_els.append(
                f'  <text x="49" y="{cy + 2}" text-anchor="middle" class="mono" font-size="9.5" font-weight="600" fill="{t["purple"]}">MERGED</text>'
            )
            row_els.append(
                f'  <text x="88" y="{cy + 2.5}" class="mono" font-size="11.5" font-weight="600" fill="{t["primary"]}">{esc(repo_disp)}</text>'
            )
            row_els.append(
                f'  <text x="322" y="{cy + 2.5}" class="sans" font-size="12" fill="{t["secondary"]}">{esc(title_disp)}</text>'
            )
            row_els.append(
                f'  <text x="838" y="{cy + 2.5}" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">{esc(date_disp)}</text>'
            )
    else:
        y_base = header_h + body_pad_top + 16
        row_els.append(
            f'  <text x="24" y="{y_base}" class="mono" font-size="11.5" fill="{t["muted"]}">No merged upstream PRs indexed yet.</text>'
        )

    rows_svg = "\n".join(row_els)
    footer_y = height - 14
    footer_line_y = height - footer_h

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{height}" viewBox="0 0 860 {height}" role="img" aria-label="Track 03: Upstream Contributions">
  <defs>
    <style>{COMMON_FONT_CSS}
      .idx {{ font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em; }}
      .lbl {{ font-size: 10px; fill: {t["dim"]}; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="859" height="{height - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Header -->
  <circle cx="24" cy="24" r="4" fill="{t["purple"]}"/>
  <text x="36" y="28" class="mono idx" fill="{t["purple"]}">03 / UPSTREAM CONTRIBUTIONS</text>
  <rect x="760" y="14" width="78" height="19" rx="9.5" fill="{t["purple_bg"]}" stroke="{t["purple"]}" stroke-width="1"/>
  <text x="799" y="27" text-anchor="middle" class="mono" font-size="10" font-weight="600" fill="{t["purple"]}">{esc(count_label)}</text>
  <line x1="20" y1="44" x2="840" y2="44" stroke="{t["divider"]}" stroke-width="1"/>

  <!-- Merged PR Ledger Rows -->
{rows_svg}

  <!-- Footer -->
  <line x1="20" y1="{footer_line_y}" x2="840" y2="{footer_line_y}" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="22" y="{footer_y}" class="mono lbl"><tspan fill="{t["sage"]}">$</tspan> gh search prs --author at0rp1d0i-cell --merged</text>
  <text x="838" y="{footer_y}" text-anchor="end" class="mono lbl">auto-synced via github actions · click to view all</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prs = data.get("prs", [])

    for name, palette in THEMES.items():
        (ASSETS_DIR / f"hero-{name}.svg").write_text(render_hero(palette), encoding="utf-8")
        (ASSETS_DIR / f"track-infra-{name}.svg").write_text(render_track_infra(palette), encoding="utf-8")
        (ASSETS_DIR / f"track-agent-{name}.svg").write_text(render_track_agent(palette), encoding="utf-8")
        (ASSETS_DIR / f"upstream-{name}.svg").write_text(render_upstream(palette, prs), encoding="utf-8")

    print(f"Rendered 8 SVG cards into {ASSETS_DIR} ({len(prs)} merged upstream PRs).")


if __name__ == "__main__":
    main()
