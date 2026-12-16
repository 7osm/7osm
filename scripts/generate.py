#!/usr/bin/env python3
"""Render a minimal, self-contained GitHub profile banner in both color modes."""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PALETTES = {
    "dark":  ("#0d1117", "#30363d", "#e6edf3", "#8b949e", "#69717b"),
    "light": ("#ffffff", "#d0d7de", "#1f2328", "#57606a", "#8c959f"),
}

def account_year(owner: str) -> int:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "og-profile-banner"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    url = "https://api.github.com/users/" + quote(owner, safe="")
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        payload = json.load(response)
    return dt.datetime.fromisoformat(payload["created_at"].replace("Z", "+00:00")).year

def render(handle: str, start: int | None, end: int, mode: str) -> str:
    bg, line, fg, muted, wire = PALETTES[mode]
    title = html.escape(handle)
    # A latitude circle on the unit Bloch sphere, orthographically projected.
    # Project the constant-z orbit using a 22-degree camera tilt.
    cx, cy, r = 86, 78, 45
    z = 0.40
    rho = math.sqrt(1 - z*z)
    tilt = math.radians(22)
    orbit = [
        (cx + r*rho*math.cos(t), cy - r*z*math.cos(tilt) + r*rho*math.sin(t)*math.sin(tilt))
        for t in (2*math.pi*i/32 for i in range(33))
    ]
    xvals = ";".join(f"{x:.3f}" for x, y in orbit)
    yvals = ";".join(f"{y:.3f}" for x, y in orbit)
    ox, oy = orbit[0]
    ex, ey, orx, ory = cx, cy-r*z*math.cos(tilt), r*rho, r*rho*math.sin(tilt)
    first, last = 184, 666
    # Do not invent a join year for the initial render.
    if start is None:
        ticks = f'<circle cx="{first}" cy="121" r="3" fill="{fg}"/><circle cx="{last}" cy="121" r="3" fill="{fg}"/><text x="{first}" y="139" text-anchor="start">JOINED</text><text x="{last}" y="139" text-anchor="end">PRESENT</text>'
        desc = "Timeline awaiting account creation metadata."
    else:
        if not 2008 <= start <= end <= 2200:
            raise ValueError("Unexpected account year")
        desc = f"GitHub member since {start}; timeline through {end}."
        years = list(range(start, end+1))
        ticks = ""
        for year in years:
            x = first if end == start else first + (last-first)*(year-start)/(end-start)
            endpoint = year in (start, end)
            radius = 3.1 if endpoint else 2
            ticks += f'<circle cx="{x:.2f}" cy="121" r="{radius}" fill="{fg if endpoint else wire}"/>'
            # Keep labels readable on very old accounts.
            if endpoint or (len(years) <= 9) or (len(years) <= 15 and year%2 == 0):
                align = "start" if year == start else ("end" if year == end else "middle")
                ticks += f'<text x="{x:.2f}" y="139" text-anchor="{align}">{year}</text>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="164" viewBox="0 0 720 164" role="img" aria-labelledby="title desc">
  <title id="title">{title} — systems &amp; computation</title>
  <desc id="desc">Animated projected Bloch sphere. {desc}</desc>
  <style>
    text {{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}}
    .motion {{display:inline}}
    .still {{display:none}}
    @media (prefers-reduced-motion: reduce) {{.motion {{display:none}} .still {{display:inline}}}}
  </style>
  <rect x=".5" y=".5" width="719" height="163" rx="13" fill="{bg}" stroke="{line}"/>
  <g stroke="{wire}" fill="none" stroke-width=".85">
    <circle cx="{cx}" cy="{cy}" r="{r}" stroke="{muted}" stroke-width="1.2"/>
    <ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="13"/>
    <ellipse cx="{cx}" cy="{cy}" rx="17" ry="{r}"/>
    <ellipse cx="{cx}" cy="{cy}" rx="39" ry="{r}" transform="rotate(45 {cx} {cy})" opacity=".65"/>
    <path d="M{cx} 27V129" stroke-dasharray="2 4" opacity=".6"/>
    <ellipse cx="{ex}" cy="{ey:.3f}" rx="{orx:.3f}" ry="{ory:.3f}" stroke="{fg}" stroke-dasharray="2 4" opacity=".65"/>
  </g>
  <g class="motion">
    <line x1="{cx}" y1="{cy}" x2="{ox:.3f}" y2="{oy:.3f}" stroke="{fg}" stroke-width="1.25" opacity=".8">
      <animate attributeName="x2" dur="9s" values="{xvals}" repeatCount="indefinite"/>
      <animate attributeName="y2" dur="9s" values="{yvals}" repeatCount="indefinite"/>
    </line>
    <circle cx="{ox:.3f}" cy="{oy:.3f}" r="3.5" fill="{fg}">
      <animate attributeName="cx" dur="9s" values="{xvals}" repeatCount="indefinite"/>
      <animate attributeName="cy" dur="9s" values="{yvals}" repeatCount="indefinite"/>
    </circle>
  </g>
  <g class="still">
    <line x1="{cx}" y1="{cy}" x2="{ox:.3f}" y2="{oy:.3f}" stroke="{fg}" stroke-width="1.25"/>
    <circle cx="{ox:.3f}" cy="{oy:.3f}" r="3.5" fill="{fg}"/>
  </g>
  <circle cx="{cx}" cy="{cy}" r="2" fill="{muted}"/>
  <line x1="155" y1="31" x2="155" y2="133" stroke="{line}"/>
  <text x="182" y="63" font-size="38" font-weight="600" letter-spacing="-1.8" fill="{fg}">{title}<tspan fill="{muted}">.</tspan></text>
  <text x="184" y="87" font-size="13" fill="{muted}">systems / cryptography / computation</text>
  <g font-size="9" fill="{muted}">
    <line x1="{first}" y1="121" x2="{last}" y2="121" stroke="{line}" stroke-width="1"/>
    {ticks}
  </g>
</svg>
'''

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--owner", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "7osm"))
    parser.add_argument("--preview-year", type=int, help="Offline demo only; never used by the workflow.")
    parser.add_argument("--placeholder", action="store_true", help="Render without an unverified creation year.")
    args = parser.parse_args()
    end = dt.datetime.now(dt.timezone.utc).year
    start = None if args.placeholder else (args.preview_year if args.preview_year is not None else account_year(args.owner))
    for mode in PALETTES:
        dest = ROOT / "assets" / f"banner-{mode}.svg"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(render(args.owner, start, end, mode), encoding="utf-8")

if __name__ == "__main__":
    main()
