#!/usr/bin/env python3
"""Generate the lion profile artwork with Python's standard library.

Run: python3 scripts/generate-assets.py
Commit README.md and the generated assets together. Four banners cover mobile,
desktop, light, and dark modes. Every animation respects reduced motion.
Keep badge dimensions in sync with README.md when changing them here.
"""
from pathlib import Path
import random
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PALETTES = {
    "light": {
        "bg": "#FCF3E7", "border": "#D4BBA8", "ink": "#382D3A",
        "muted": "#695560", "grid": "#AD8C81",
        "sky_top": "#AD8AAE", "sky_bottom": "#FFE0B0", "ridge": "#92738F",
        "pine": "#665269", "pine_near": "#483D55", "ridge_far": "#B898A9",
        "ground": "#A9765C", "ground_near": "#84584A",
        "accent": "#674B7A", "pink": "#A0442A",
        "pill": "#EFE1EE",
    },
    "dark": {
        "bg": "#272333", "border": "#67546F", "ink": "#FFF0D2",
        "muted": "#E0CEDB", "grid": "#9B809B",
        "sky_top": "#665079", "sky_bottom": "#EDAB86", "ridge": "#765B7C",
        "pine": "#50435F", "pine_near": "#37324B", "ridge_far": "#8C6A80",
        "ground": "#7A5147", "ground_near": "#553939",
        "accent": "#DDC1F4", "pink": "#F8AF80",
        "pill": "#42354F",
    },
}
OUTLINE = "#3F2D23"
SHEEN = '''<linearGradient id="sheen">
      <stop stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset=".5" stop-color="#FFFFFF"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>'''

def svg_open(width, height, title, description):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-labelledby="title desc">
  <title id="title">{escape(title)}</title>
  <desc id="desc">{escape(description)}</desc>'''


def write_svg(filename, content):
    content = "\n".join(line.rstrip() for line in content.splitlines()) + "\n"
    (ASSETS / filename).write_text(content, encoding="utf-8")


def motion_style(css):
    return f'''<style>
{css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>'''


CHARACTER_MOTION = '''
    .body-bob { transform-origin: 231px 278px; animation: breathe 3s ease-in-out infinite; }
    .head-bop { transform-origin: 236px 198px; animation: bop 3s ease-in-out infinite; }
    .ear { transform-origin: 189px 112px; animation: ear 6s ease-in-out infinite; }
    .tail { transform-origin: 279px 244px; animation: tail 3.6s ease-in-out infinite; }
    .caret { animation: caret 1.1s steps(1, end) infinite; }
    .shades { transform-origin: 241px 145px; animation: shades 7s ease-in-out infinite; }
    .lens-shine { animation: lens-shine 5s ease-in-out infinite; }
    .typing-paw { animation: typing 1.2s ease-in-out infinite; }
    .lens-code { animation: lens-scroll 4s linear infinite; }
    @keyframes breathe { 0%, 100% { transform: scaleY(1); } 50% { transform: scaleY(1.025); } }
    @keyframes bop { 0%, 100% { transform: rotate(-3deg); } 50% { transform: translateY(3px) rotate(3deg); } }
    @keyframes ear { 0%, 65%, 100% { transform: rotate(0); } 70%, 80% { transform: rotate(-9deg); } 75%, 85% { transform: rotate(5deg); } }
    @keyframes tail { 0%, 100% { transform: rotate(-3deg); } 50% { transform: rotate(4deg); } }
    @keyframes shades { 0%, 55%, 100% { transform: translateY(0) rotate(0); } 65%, 80% { transform: translateY(-5px) rotate(-4deg); } }
    @keyframes lens-shine { 0%, 55% { transform: translateX(-45px); opacity: 0; } 60%, 85% { opacity: .65; } 90%, 100% { transform: translateX(112px); opacity: 0; } }
    @keyframes caret { 50% { fill-opacity: 0; } }
    @keyframes lens-scroll { to { transform: translateY(-30px); } }
    @keyframes typing { 0%, 40%, 70%, 100% { transform: translateY(0); } 20%, 55% { transform: translateY(-4px); } }
'''

SCENE_MOTION = '''
    .plant { transform-origin: 64px 221px; animation: sway 4s ease-in-out infinite; }
    .steam { animation: steam 3s ease-out infinite; }
    .steam-two { animation-delay: -1.5s; }
    .screen-glint { animation: screen-shine 6s ease-in-out infinite; }
    .status-ring { transform-box: fill-box; transform-origin: center; animation: ping 3s ease-out infinite; }
    .status { animation: status 12s steps(1, end) infinite; }
    .status-two { animation-delay: -8s; }
    .status-three { animation-delay: -4s; }
    .accent-stroke { animation: underline 5s ease-in-out infinite; }
    @keyframes sway { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(5deg); } }
    @keyframes twinkle { 0%, 100% { transform: scale(.65) rotate(-12deg); opacity: .35; } 50% { transform: scale(1.15) rotate(12deg); opacity: 1; } }
    @keyframes steam { 0% { transform: translateY(4px); opacity: 0; } 25% { opacity: .65; } 100% { transform: translate(3px, -12px); opacity: 0; } }
    @keyframes screen-shine { 0%, 55% { transform: translateX(-76px); opacity: 0; } 60%, 85% { opacity: .25; } 90%, 100% { transform: translateX(142px); opacity: 0; } }
    @keyframes ping { 0% { transform: scale(.75); opacity: .6; } 80%, 100% { transform: scale(2.4); opacity: 0; } }
    @keyframes status { 0%, 33% { opacity: 1; } 33.333%, 100% { opacity: 0; } }
    @keyframes underline { 0%, 100% { stroke-dashoffset: 0; } 50% { stroke-dashoffset: -90; } }
'''


def character_defs():
    return '''
    <linearGradient id="fur" x1="0" y1="0" x2=".75" y2="1"><stop stop-color="#FFE1A0"/><stop offset=".5" stop-color="#FFC266"/><stop offset="1" stop-color="#EF9847"/></linearGradient>
    <linearGradient id="mane" x1="0" y1="0" x2=".8" y2="1"><stop stop-color="#D78650"/><stop offset=".5" stop-color="#B95D3C"/><stop offset="1" stop-color="#86402F"/></linearGradient>
    <linearGradient id="hoodie" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#8CB48B"/><stop offset="1" stop-color="#356449"/></linearGradient>
    <linearGradient id="lens" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#183633"/><stop offset="1" stop-color="#284B40"/></linearGradient>
    <clipPath id="lenses"><path d="M187 128h45l-4 24a10 10 0 0 1-10 8h-18a10 10 0 0 1-10-8Zm61 0h45l-4 24a10 10 0 0 1-10 8h-18a10 10 0 0 1-10-8Z"/></clipPath>'''


# Two copies of a 30px block of code lines per lens, so the scroll loops seamlessly.
LENS_CODE = "".join(f"M{191 + ox + (0, 5, 5, 9, 0)[k % 5]} {131 + 6 * k}h{(15, 20, 11, 17, 9)[k % 5]}"
                    for ox in (0, 61) for k in range(10))


def lion():
    """Shared lion rig: sculpted mane, rounded ears, hoodie and sunglasses."""
    return f'''
    <g stroke-linecap="round" stroke-linejoin="round">
      <g class="tail">
        <path d="M276 252c14 26 40 36 74 34" stroke="{OUTLINE}" stroke-width="15"/>
        <path d="M276 252c14 26 40 36 74 34" stroke="#F6B35B" stroke-width="9"/>
        <g transform="translate(350 286) rotate(100) translate(-343 -216)">
          <path d="M343 216c-17-4-21-18-14-32 3 5 8 6 12 6 13 1 18 16 2 26Z" fill="url(#mane)" stroke="{OUTLINE}" stroke-width="3"/>
          <path d="M336 195q10 5 7 14" stroke="#EFAB69" stroke-width="2.5"/>
        </g>
      </g>
      <g class="body-bob">
        <ellipse cx="231" cy="226" rx="63" ry="52" fill="#FFAD45" stroke="{OUTLINE}" stroke-width="3"/>
        <path d="M177 206q8-25 31-28h45q32 3 36 34l-6 50q-51 17-105-1Z" fill="url(#hoodie)" stroke="{OUTLINE}" stroke-width="3"/>
        <path d="m207 184 24 25 24-25" fill="#2F5540" stroke="{OUTLINE}" stroke-width="3"/>
        <path d="m220 204-3 21m24-21 3 21" stroke="#FFE2A8" stroke-width="3"/>
        <path d="M213 249h42l-5-13h-33Z" fill="#2F5540"/>
        <path d="M185 223 182 249m94-20 2 19m-62-6h35" stroke="#AEC7A1" stroke-width="2.5"/>
        <g class="head-bop">
          <!-- A soft, scalloped silhouette gives the mane a distinct lion shape. -->
          <path d="M199 83q4-22 25-15 15-17 31-2 24-6 30 15 24-1 25 23 19 11 10 32 14 20-2 37 4 24-20 30-5 24-29 20-17 18-34 4-23 10-35-10-24 1-26-23-23-10-14-33-13-20 3-36-4-25 19-30 6-13 17-12Z" fill="url(#mane)" stroke="{OUTLINE}" stroke-width="3.2"/>
          <path d="M182 118q-12 15-6 32m11 31q0 19 16 21m18 7 14 7m44-17q17-5 18-19m7-56q6 13 1 24M208 86q8-10 18-7m26-3 13 9" stroke="#EC9B60" stroke-width="3" opacity=".65"/>
          <g class="ear"><circle cx="188" cy="111" r="18" fill="url(#fur)" stroke="{OUTLINE}" stroke-width="3"/><circle cx="188" cy="112" r="10" fill="#CC805D"/><path d="M181 109q7-8 13 0" stroke="#F5B887" stroke-width="2.5"/></g>
          <circle cx="287" cy="111" r="18" fill="url(#fur)" stroke="{OUTLINE}" stroke-width="3"/>
          <circle cx="287" cy="112" r="10" fill="#CC805D"/>
          <path d="M280 109q7-8 13 0" stroke="#F5B887" stroke-width="2.5"/>
          <path d="M237 94c-35 0-57 18-57 51 0 37 23 62 58 62s57-25 57-62c0-33-23-51-58-51Z" fill="url(#fur)" stroke="{OUTLINE}" stroke-width="3"/>
          <path d="M208 107q29-14 57 0" stroke="#FFE8B6" stroke-width="5"/>
          <path d="M227 97l8 13 5-14 7 11 5-9" fill="#A85D34" opacity=".72"/>
          <path d="M181 155l16 6-15 1m6 12 10 3-8 2m104-24-16 6 15 1m-6 12-10 3 8 2" fill="#A85D34"/>
          <path d="M203 143q5-6 10 0m52 0q5-6 10 0" stroke="{OUTLINE}" stroke-width="3"/>
          <ellipse cx="238" cy="191" rx="21" ry="11" fill="#FFF0CD"/>
          <ellipse cx="223" cy="178" rx="20" ry="16" fill="#FFF4DA"/>
          <ellipse cx="252" cy="178" rx="20" ry="16" fill="#FFF4DA"/>
          <path d="M231 171q8-4 16 0-2 8-8 8t-8-8Z" fill="#714137" stroke="{OUTLINE}" stroke-width="2"/>
          <path d="M235 172h7" stroke="#C8816B" stroke-width="2"/>
          <path d="M239 178v7q-7 7-13 0m13 0q7 7 13 0" stroke="{OUTLINE}" stroke-width="2"/>
          <ellipse cx="195" cy="170" rx="8" ry="5" fill="#EF7E83"/>
          <ellipse cx="282" cy="170" rx="8" ry="5" fill="#EF7E83"/>
          <path d="M214 176h.1m6 4h.1m39-4h.1m-6 4h.1" stroke="#B67C55" stroke-width="2.5"/>
          <path d="m192 179-23-4m23 11-23 3m113-10 24-4m-24 11 24 3" stroke="{OUTLINE}" stroke-width="2"/>
          <g class="headphones">
            <path d="M176 112C174 52 300 52 298 112" stroke="{OUTLINE}" stroke-width="9"/>
            <path d="M176 112C174 52 300 52 298 112" stroke="#5A4870" stroke-width="5"/>
            <path d="M196 74q41-22 82 0" stroke="#8E78A8" stroke-width="1.6" opacity=".8"/>
            <rect x="171" y="99" width="21" height="31" rx="9" fill="#5A4870" stroke="{OUTLINE}" stroke-width="3"/>
            <rect x="283" y="99" width="21" height="31" rx="9" fill="#5A4870" stroke="{OUTLINE}" stroke-width="3"/>
            <path d="M177 106v17m120-17v17" stroke="#F8AF80" stroke-width="3"/>
          </g>
          <g class="shades">
            <path d="M176 127h12m104 0h13m-73 8q8-5 16 0" stroke="{OUTLINE}" stroke-width="5"/>
            <path d="M187 128h45l-4 24a10 10 0 0 1-10 8h-18a10 10 0 0 1-10-8Zm61 0h45l-4 24a10 10 0 0 1-10 8h-18a10 10 0 0 1-10-8Z" fill="url(#lens)" stroke="{OUTLINE}" stroke-width="4"/>
            <g clip-path="url(#lenses)">
              <g class="lens-code" stroke="#8BFFE0" stroke-width="1.8" stroke-opacity=".5"><path d="{LENS_CODE}"/></g>
              <path d="m193 146 25-22m38 23 25-22" stroke="#A7E1BD" stroke-width="4"/>
              <path d="m205 149 25-22m39 23 25-22" stroke="#F6CA8A" stroke-width="2.5"/>
              <g transform="translate(185 124)"><g class="lens-shine" opacity="0"><rect width="22" height="40" transform="skewX(24)" fill="url(#sheen)"/></g></g>
            </g>
          </g>
        </g>
      </g>
    </g>'''


def paws():
    return f'''
    <g stroke="{OUTLINE}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <path d="M282 219q17 10 17 31h-17q5-14-4-21" fill="#4F7F5C"/>
      <path d="M284 243h14" stroke="#AEC7A1" stroke-width="2.2"/>
      <rect x="288" y="249" width="27" height="14" rx="7" fill="#FFB64E"/>
      <path d="M297 256v5m7-5v5" stroke="#A5513C" stroke-width="2"/>
      <g class="typing-paw">
        <rect x="250" y="247" width="33" height="16" rx="8" fill="#FFB64E"/>
        <path d="M261 256v5m8-5v5" stroke="#A5513C" stroke-width="2"/>
      </g>
    </g>'''


def status_pill(p, x, y, scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
      <rect width="244" height="32" rx="16" fill="{p['pill']}"/>
      <circle class="status-ring" cx="17" cy="16" r="4" stroke="{p['accent']}" opacity="0"/>
      <circle cx="17" cy="16" r="4" fill="{p['accent']}"/>
      <g font-family="ui-monospace, 'SFMono-Regular', Consolas, monospace" font-size="12" fill="{p['accent']}">
        <text class="status" x="31" y="21">cooking up cool things</text>
        <text class="status status-two" x="31" y="21" opacity="0">stay curious. stay wild.</text>
        <text class="status status-three" x="31" y="21" opacity="0">100% cat-titude</text>
      </g>
    </g>'''


MUSIC_MOTION = """
    .music-note { animation: note-drift 4s ease-in-out infinite; }
    .scene-charm { animation: note-drift 4.6s -1.9s ease-in-out infinite; }
    .music-bar { transform-box: fill-box; transform-origin: bottom; animation: music-beat .9s ease-in-out infinite alternate; }
    .music-bar:nth-child(2) { animation-delay: -.45s; }
    .music-bar:nth-child(3) { animation-delay: -.7s; }
    .progress { transform-box: fill-box; transform-origin: left center; animation: progress 24s linear infinite; }
    @keyframes progress { from { transform: scaleX(.04); } to { transform: scaleX(1); } }
    @keyframes note-drift { 0%, 100% { transform: translateY(1px); opacity: .58; } 50% { transform: translateY(-5px); opacity: 1; } }
    @keyframes music-beat { from { transform: scaleY(.35); } to { transform: scaleY(1); } }
"""


def arc_keyframes(name, peak, rise, sset, t0, t1, fade, steps=16):
    """Move a body along a smooth arc from rise (at t0%) over peak to set (at t1%).

    t1 above 100 wraps past the end of the cycle. Offsets are relative to the peak,
    where the body is drawn, so a still frame shows it at its highest point.
    """
    cx, cy = 2 * peak[0] - (rise[0] + sset[0]) / 2, 2 * peak[1] - (rise[1] + sset[1]) / 2
    at = lambda t: ((1 - t) ** 2 * rise[0] + 2 * (1 - t) * t * cx + t * t * sset[0],
                    (1 - t) ** 2 * rise[1] + 2 * (1 - t) * t * cy + t * t * sset[1])
    assert max(abs(a - b) for a, b in zip(at(.5), peak)) < 1e-9, "arc must crest at its peak"
    span, hidden = t1 - t0, 0 if fade else 1
    frames = {round((t0 + span * k / steps) % 100, 2): (at(k / steps), 1) for k in range(steps + 1)}
    end = t1 % 100
    frames[round(end + .5, 2)] = (sset, hidden)
    frames[round(end + 1, 2)] = (rise, hidden)
    frames[round(t0 - .5, 2)] = (rise, hidden)
    frames[0] = frames[100] = (at((100 - t0) / span), 1) if t1 > 100 else (rise, hidden)
    body = " ".join(f"{pct:g}% {{ transform: translate({x - peak[0]:.1f}px, {y - peak[1]:.1f}px); opacity: {o}; }}"
                    for pct, ((x, y), o) in sorted(frames.items()))
    return f"    @keyframes {name} {{ {body} }}\n"


def sky_motion(W, cfg):
    """One 24s day: sunrise at 90%, sunset at 48%, night from 48% to 92%.

    Sun and moon both rise on the left and set behind the right-hand mountains.
    """
    return f"""
    .sun {{ animation: sun-arc 24s linear infinite; }}
    .sun-disc {{ animation: sun-tint 24s linear infinite; }}
    .sun-rays {{ animation: spin 30s linear infinite; }}
    .moon {{ animation: moon-arc 24s linear infinite; }}
    .dusk {{ opacity: 0; animation: dusk 24s ease-in-out infinite; }}
    .night {{ opacity: 0; animation: night 24s ease-in-out infinite; }}
    .day {{ animation: day 24s ease-in-out infinite; }}
    .star {{ transform-box: fill-box; transform-origin: center; animation: twinkle 3.4s ease-in-out infinite; }}
    .shoot {{ opacity: 0; animation: shoot 24s linear infinite; }}
    .cloud {{ animation: drift 90s linear infinite; }}
    .bird {{ animation: fly 26s linear infinite; }}
    .wing {{ transform-box: fill-box; transform-origin: center; animation: flap .45s ease-in-out infinite alternate; }}
    .mist {{ animation: mist 14s ease-in-out infinite; }}
    .bulb {{ transform-box: fill-box; transform-origin: center; animation: bulb 2.6s ease-in-out infinite; }}
    .firefly {{ animation: firefly 6s ease-in-out infinite; }}
{arc_keyframes("sun-arc", cfg["sun"], *cfg["sun_path"], 90, 148, fade=True)}{arc_keyframes("moon-arc", cfg["moon"], *cfg["moon_path"], 50, 92, fade=False)}    @keyframes sun-tint {{ 0% {{ fill: #FFD49A; }} 12%, 32% {{ fill: #FFF2CC; }} 44% {{ fill: #FFAE78; }} 48%, 90% {{ fill: #FF9868; }} 100% {{ fill: #FFD49A; }} }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    @keyframes dusk {{ 0% {{ opacity: .55; }} 10%, 34% {{ opacity: 0; }} 45% {{ opacity: 1; }} 54% {{ opacity: .2; }} 58%, 84% {{ opacity: 0; }} 93% {{ opacity: .75; }} 100% {{ opacity: .55; }} }}
    @keyframes night {{ 0%, 48% {{ opacity: 0; }} 58%, 82% {{ opacity: 1; }} 92%, 100% {{ opacity: 0; }} }}
    @keyframes day {{ 0%, 44% {{ opacity: 1; }} 56%, 86% {{ opacity: .06; }} 96%, 100% {{ opacity: 1; }} }}
    @keyframes shoot {{ 0%, 60% {{ opacity: 0; transform: translate(0, 0); }} 60.6% {{ opacity: 1; }} 63%, 100% {{ opacity: 0; transform: translate(-170px, 85px); }} }}
    @keyframes drift {{ from {{ transform: translateX({cfg["cloud_from"]}px); opacity: 0; }} 8%, 92% {{ opacity: 1; }} to {{ transform: translateX({W + 160}px); opacity: 0; }} }}
    @keyframes fly {{ from {{ transform: translate(-40px, 0); }} 50% {{ transform: translate({W // 2}px, -18px); }} to {{ transform: translate({W + 40}px, 6px); }} }}
    @keyframes flap {{ from {{ transform: scaleY(1); }} to {{ transform: scaleY(-.45); }} }}
    @keyframes mist {{ 0%, 100% {{ transform: translateX(-18px); }} 50% {{ transform: translateX(18px); }} }}
    @keyframes bulb {{ 0%, 100% {{ opacity: .55; transform: scale(.85); }} 50% {{ opacity: 1; transform: scale(1.12); }} }}
    @keyframes firefly {{ 0%, 100% {{ transform: translate(0, 0); opacity: .15; }} 30% {{ transform: translate(7px, -9px); opacity: 1; }} 65% {{ transform: translate(-6px, -15px); opacity: .55; }} }}
"""


BULB_COLORS = ["#FFD27A", "#F8AF80", "#DDC1F4", "#9FE3C9"]


def ridge_at(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def snowcaps(ridge, G, rise=120):
    """Small snow caps on every peak that rises well above the ground line."""
    caps = ""
    for (x0, y0), (x, y), (x1, y1) in zip(ridge, ridge[1:], ridge[2:]):
        if y < y0 and y < y1 and G - y > rise:
            lx, ly = x + (x0 - x) * .3, y + (y0 - y) * .3
            rx, ry = x + (x1 - x) * .3, y + (y1 - y) * .3
            caps += (f"M{lx:.0f} {ly:.0f}L{x} {y}L{rx:.0f} {ry:.0f}L{x + (rx - x) * .45:.0f} {ry - 5:.0f}"
                     f"L{x} {max(ly, ry) + 2:.0f}L{x - (x - lx) * .45:.0f} {ly - 5:.0f}Z")
    return caps


def facets(ridge, G):
    """Shade the slope right of each peak; light comes from the rising sun on the left."""
    return "".join(f"M{x} {y}L{x1} {y1}L{x1} {G}L{x + (x1 - x) * .2:.0f} {G}Z"
                   for (x0, y0), (x, y), (x1, y1) in zip(ridge, ridge[1:], ridge[2:]) if y < y0 and y < y1)


def star_field(cfg):
    """Seeded so every build draws the same sky; stars stay above the far ridge."""
    rnd, marks, made = random.Random(cfg["star_seed"]), "", 0
    width = cfg["far_ridge"][-1][0]
    while made < cfg["star_count"]:
        x, y = rnd.uniform(12, width - 12), rnd.uniform(14, cfg["ground"] - 100)
        if y > ridge_at(cfg["far_ridge"], x) - 16:
            continue
        delay = f"animation-delay:-{rnd.uniform(0, 3.4):.1f}s"
        if made % 6 == 0:
            marks += f'<path class="star" style="{delay}" d="M{x:.0f} {y - 3.5:.1f}v7m-3.5-3.5h7" stroke="#FFF2CF" stroke-width="1.2"/>'
        else:
            marks += f'<circle class="star" style="{delay}" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.7, 1.6):.1f}"/>'
        made += 1
    return marks


def deck_boards(W, H, G):
    """Planks run toward the viewer and converge on a point above the horizon."""
    vx, vy, gap = W / 2, G - 150, 26
    grow = (H - vy) / (G - vy)
    x_at = lambda i, y: vx + i * gap * (1 + (grow - 1) * (y - G) / (H - G))
    count = int(vx / gap) + 1
    boards = "".join(f"M{x_at(i, G):.1f} {G}L{x_at(i, H):.1f} {H}" for i in range(-count, count + 1))
    seams = ""
    for i in range(-count, count):
        for j in range(1 if H - G < 100 else 3):
            y = G + (H - G) * (((i * .37 + j * .33) % 1) * .8 + .1)
            seams += f"M{x_at(i, y):.1f} {y:.1f}L{x_at(i + 1, y):.1f} {y:.1f}"
    return boards, seams


def string_lights(posts, G):
    """Fairy lights sagging between rail posts: unlit bulbs by day, glows at night."""
    top = G - 40
    wire = bulbs = glows = ""
    for n, (x0, x1) in enumerate(zip(posts, posts[1:])):
        cx, cy = (x0 + x1) / 2, top + 14
        wire += f"M{x0} {top}Q{cx:.0f} {cy} {x1} {top}"
        for k, t in enumerate((.25, .5, .75)):
            bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
            by = (1 - t) ** 2 * top + 2 * (1 - t) * t * cy + t * t * top + 3
            color = BULB_COLORS[(n * 3 + k) % 4]
            bulbs += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.6" fill="{color}"/>'
            glows += (f'<g class="bulb" style="animation-delay:-{(n * 3 + k) * .43 % 2.6:.2f}s">'
                      f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="8" fill="{color}" fill-opacity=".32"/>'
                      f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3.2" fill="#FFF8E6"/></g>')
    return wire, bulbs, glows


def backdrop(p, W, H, cfg):
    """Full-banner mountain scene. G is the ground line; points are (x, y) pixels."""
    G, rail, sun, moon = cfg["ground"], cfg["rail"], cfg["sun"], cfg["moon"]
    far, ridge, firs = cfg["far_ridge"], cfg["ridge"], cfg["firs"]
    outline = lambda pts: f"M{pts[0][0]} {pts[0][1]}" + "".join(f"L{x} {y}" for x, y in pts[1:]) + f"V{H}H{pts[0][0]}Z"
    fir = lambda items: "".join(f'<use href="#fir" transform="translate({x} {y}) scale({k})"/>' for x, y, k in items)
    shoots = "".join(f'<g transform="translate({x} {y})"><path class="shoot" style="animation-delay:{delay}s" d="M0 0l40-20" stroke="url(#shoot-tail)" stroke-width="2"/></g>'
                     for x, y, delay in cfg["shoots"])
    clouds = "".join(f'<g class="cloud" transform="translate({rest} 0)" style="animation-duration:{dur}s;animation-delay:-{delay}s">'
                     f'<use href="#cloud" transform="translate(0 {y + 4}) scale({k})" fill="#E5B9CC" fill-opacity=".45"/>'
                     f'<use href="#cloud" transform="translate(0 {y}) scale({k})" fill="#FFF7EE" fill-opacity=".72"/></g>'
                     for y, k, dur, delay, rest in cfg["clouds"])
    birds = "".join(f'<g class="bird" transform="translate({rest} 0)" style="animation-delay:-{delay}s"><g transform="translate(0 {y})" stroke="#4A3A55" stroke-opacity=".75" stroke-width="1.6">'
                    f'<path class="wing" d="M-7 0q3.5-5 7 0 3.5-5 7 0"/><path class="wing" style="animation-delay:-.2s" d="M-25 8q3-4 6 0 3-4 6 0"/></g></g>'
                    for y, delay, rest in cfg["birds"])
    fireflies = "".join(f'<g transform="translate({x} {y})"><g class="firefly" style="animation-delay:-{i * 1.7 % 6:.1f}s">'
                        f'<circle r="8" fill="url(#sun-halo)"/><circle r="1.8" fill="#FFF4B0"/></g></g>'
                        for i, (x, y) in enumerate(cfg["fireflies"]))
    boards, seams = deck_boards(W, H, G)
    posts = list(range(rail, W + 1, 64))
    wire, bulbs, glows = string_lights(posts, G)
    return f'''
    <defs><path id="far-ridge" d="{outline(far)}"/></defs>
    <rect width="{W}" height="{H}" fill="url(#mountain-sky)"/>
    <rect class="dusk" width="{W}" height="{H}" fill="url(#mountain-dusk)"/>
    <rect class="night" width="{W}" height="{H}" fill="url(#mountain-night)"/>
    <g class="sun">
      <circle cx="{sun[0]}" cy="{sun[1]}" r="70" fill="url(#sun-halo)"/>
      <g transform="translate({sun[0]} {sun[1]})"><circle class="sun-rays" r="31" stroke="#FFE5AA" stroke-width="2.5" stroke-dasharray="2 9" stroke-linecap="round" opacity=".8"/></g>
      <circle class="sun-disc" cx="{sun[0]}" cy="{sun[1]}" r="21" fill="#FFF2CC"/>
    </g>
    <g class="night" fill="#FFF2CF">
      {star_field(cfg)}
      {shoots}
      <g class="moon">
        <circle cx="{moon[0]}" cy="{moon[1]}" r="42" fill="url(#sun-halo)" opacity=".46"/>
        <path transform="translate({moon[0] - 324} {moon[1] - 94})" d="M320 77a17 17 0 1 0 20 22 16 16 0 0 1-20-22Z"/>
      </g>
    </g>
    <g class="day">{clouds}{birds}</g>
    <use href="#far-ridge" fill="{p['ridge_far']}"/>
    <path d="{snowcaps(far, G, 140)}" fill="#FFF3E8" fill-opacity=".5"/>
    <path d="{outline(ridge)}" fill="{p['ridge']}"/>
    <path d="{facets(ridge, G)}" fill="#2A1F36" fill-opacity=".16"/>
    <path d="{snowcaps(ridge, G)}" fill="#FFF3E8" fill-opacity=".8"/>
    <path class="mist" d="M-30 {G - 90}q{W * .12:.0f}-18 {W * .26:.0f}-14c{W * .14:.0f} 4 {W * .2:.0f} 2 {W * .3:.0f}-6 {W * .17:.0f}-12 {W * .3:.0f}-2 {W * .44 + 60:.0f} 12V{H}H-30Z" fill="url(#mountain-mist)"/>
    <path d="M0 {G - 50}Q{W * .25:.0f} {G - 100} {W * .5:.0f} {G - 45}T{W} {G - 55}V{H}H0Z" fill="{p['pine']}"/>
    <g fill="{p['pine']}">{fir(firs[0])}</g>
    <path d="M0 {G - 12}Q{W * .25:.0f} {G - 45} {W * .5:.0f} {G - 10}T{W} {G - 22}V{H}H0Z" fill="{p['pine_near']}"/>
    <g fill="{p['pine_near']}">{fir(firs[1])}</g>
    <use class="night" href="#far-ridge" fill="url(#mountain-shadow)"/>
    <path d="M0 {G}h{W}V{H}H0Z" fill="url(#deck)"/>
    <g stroke="#2A1C22" stroke-width="1.1" opacity=".42"><path d="{boards}"/><path d="{seams}"/></g>
    <path d="{boards}" transform="translate(1.3 0)" stroke="#FFE2C4" stroke-width=".8" opacity=".09"/>
    <rect y="{G}" width="{W}" height="6" fill="#2A1C22" opacity=".3"/>
    <g stroke="{OUTLINE}" stroke-width="1.5">
      {"".join(f'<rect x="{x - 4}" y="{G - 38}" width="8" height="38" rx="2" fill="#8E5F42"/>' for x in posts)}
      <rect x="{rail - 2}" y="{G - 35}" width="{W - rail + 4}" height="7" rx="3" fill="#B9845A"/>
      <rect x="{rail - 2}" y="{G - 18}" width="{W - rail + 4}" height="4" rx="2" fill="#8E5F42"/>
      {"".join(f'<rect x="{x - 6}" y="{G - 42}" width="12" height="5" rx="2" fill="#C99464"/>' for x in posts)}
    </g>
    <path d="M{rail} {G - 32.5}h{W - rail}" stroke="#E7B582" stroke-width="1.2" opacity=".5"/>
    <path d="{wire}" stroke="{OUTLINE}" stroke-width="1.2" opacity=".8"/>
    <g stroke="{OUTLINE}" stroke-width=".8">{bulbs}</g>
    <g class="night"><path d="M0 {G - 42}h{W}V{H}H0Z" fill="url(#deck-shade)"/></g>
    <g class="night">{glows}{fireflies}</g>'''


PAW_LOGO = ('<ellipse cx="188" cy="232" rx="6.5" ry="5.5"/><circle cx="180.5" cy="225" r="2.6"/>'
            '<circle cx="185.5" cy="221.5" r="2.6"/><circle cx="191" cy="221.5" r="2.6"/><circle cx="196" cy="225" r="2.6"/>')


def laptop():
    """The lid faces the lion, so we see its back: stickers and a logo lit from inside."""
    return f'''
    <path d="m119 195 113 0a7 7 0 0 1 7 6l12 57H127l-15-54a7 7 0 0 1 7-9Z" fill="url(#lid)" stroke="{OUTLINE}" stroke-width="3"/>
    <g clip-path="url(#screen-clip)">
      <path d="M118 199.5h114" stroke="#A5D8C8" stroke-width="1.6" opacity=".5"/>
      <g transform="matrix(1 0 .28 1 -63.3 0)">
        <g transform="translate(146 211) rotate(-9)">
          <rect x="-17" y="-9" width="34" height="18" rx="5" fill="#DDC1F4" stroke="{OUTLINE}" stroke-width="1.6"/>
          <path d="m-6-4-5 4 5 4m12-8 5 4-5 4m-4-10-3 12" stroke="#4A3A63" stroke-width="1.8"/>
        </g>
        <path transform="translate(222 243) rotate(14)" d="M0-9l2.6 5.4 5.9.8-4.3 4.1 1 5.9L0 4.4l-5.3 2.8 1-5.9-4.2-4.1 5.9-.8Z" fill="#FFD27A" stroke="{OUTLINE}" stroke-width="1.5"/>
        <g transform="translate(150 245)"><circle r="8" fill="#F8AF80" stroke="{OUTLINE}" stroke-width="1.5"/><path d="M1.5-5-3 1h3l-1.5 4.5L3-1H0Z" fill="#FFF6E8"/></g>
        <g fill="#6DA393">{PAW_LOGO}</g>
        <g class="night"><g fill="#D2FFF3">{PAW_LOGO}</g></g>
      </g>
      <g transform="translate(112 194)"><g class="screen-glint" opacity="0"><rect width="39" height="65" transform="skewX(24)" fill="url(#sheen)"/></g></g>
    </g>
    <path d="M122 258h139v4q0 5-5 5H128q-6 0-6-6Z" fill="#8DB3A6" stroke="{OUTLINE}" stroke-width="2.5"/>'''


def desk(p):
    return f'''
    <ellipse cx="232" cy="295" rx="178" ry="8" fill="#24161E" opacity=".34"/>
    <ellipse cx="64" cy="295" rx="30" ry="4.5" fill="#24161E" opacity=".32"/>
    <ellipse class="night" cx="237" cy="190" rx="140" ry="105" fill="url(#sun-halo)"/>
    <g transform="translate(-6 8) scale(1.1)">
      <g class="plant">
        <path d="M62 229q1-24 0-64m0 49q-8-25-25-34m26 31q6-22 23-32" stroke="#3C6446" stroke-width="3"/>
        <path d="M62 181q-16-8-7-24 14 7 7 24Zm-12 14q-15-1-18-15 14-5 18 15Zm23 0q1-15 17-17 3 15-17 17Zm-13 17q-17 2-24-10 13-8 24 10Zm7 2q7-15 19-11-1 12-19 11Z" fill="#60995C"/>
        <path d="M58 168q2-6 4-8m-15 30q-6-3-9-8m45 4q4-5 9-6" stroke="#8CC383" stroke-width="1.4" opacity=".8"/>
      </g>
      <path d="m43 223 6 29q2 8 9 8h13q8 0 10-8l6-29Z" fill="#BC694A" stroke="{OUTLINE}" stroke-width="2.5"/>
      <path d="M51 234h27m-25 10h22" stroke="#E6966C" stroke-width="3"/>
      <rect x="40" y="219" width="50" height="10" rx="4" fill="#DF8E64" stroke="{OUTLINE}" stroke-width="2"/>
    </g>
    <path d="M150 272h168q13 0 13 11v1q0 10-13 10H150q-13 0-13-10v-1q0-11 13-11Z" fill="#7D5D99" stroke="{OUTLINE}" stroke-width="2.5"/>
    <path d="M152 277h164" stroke="#A386BE" stroke-width="2" opacity=".8"/>
    {lion()}
    <g stroke="{OUTLINE}" stroke-width="2.5">
      <ellipse cx="205" cy="287" rx="15" ry="7.5" fill="#FFB64E"/>
      <ellipse cx="262" cy="287" rx="15" ry="7.5" fill="#FFB64E"/>
      <path d="M201 284v5m8-5v5m49-5v5m8-5v5" stroke="#A5513C" stroke-width="2"/>
    </g>
    <g class="night"><ellipse cx="205" cy="185" rx="110" ry="80" fill="url(#screen-glow)"/></g>
    <g stroke="{OUTLINE}" stroke-width="2.2">
      <rect x="102" y="273" width="10" height="22" rx="3" fill="#8A5A3B"/>
      <rect x="346" y="273" width="10" height="22" rx="3" fill="#8A5A3B"/>
    </g>
    <rect x="86" y="263" width="288" height="13" rx="6.5" fill="#DDA46C" stroke="{OUTLINE}" stroke-width="2.5"/>
    <path d="M91 271.5h278" stroke="#B57C4D" stroke-width="4.5"/>
    <path d="M99 266.5h262" stroke="#F5CC98" stroke-width="1.8" opacity=".75"/>
    {paws()}
    <path d="M358 232h7c13 0 13 18 0 18h-7" stroke="{OUTLINE}" stroke-width="8"/>
    <path d="M358 232h7c13 0 13 18 0 18h-7" stroke="#E9B54F" stroke-width="3.5"/>
    <path d="M330 227h30v25q0 11-11 11h-8q-11 0-11-11Z" fill="#FFD069" stroke="{OUTLINE}" stroke-width="2.5"/>
    <path d="M333.5 231h23" stroke="#6B3F2A" stroke-width="2.5"/>
    <path d="M345 254v-13m-6 8 6-10 6 10m-10 3h8" stroke="#93603D" stroke-width="1.7"/>
    <g stroke="#FFF1E2" stroke-width="2" opacity=".75">
      <path class="steam" d="M339 220c-8-8 6-11 0-20"/><path class="steam steam-two" d="M351 220c-8-8 6-11 0-20"/>
    </g>
    {laptop()}
    <g class="scene-charm" aria-hidden="true">
      <path d="m108 139-5 5 5 5m6-10 5 5-5 5" stroke="{p['accent']}" stroke-width="1.6"/>
      <path d="M368 107v9m-4.5-4.5h9" stroke="{p['accent']}" stroke-width="1.7"/>
      <path d="M381 130v6m-3-3h6" stroke="{p['accent']}" stroke-width="1.3"/>
    </g>
    <path class="music-note" d="M380 169v-16l13-4v16m-13-8 13-4m-13 16c-6-3-10 3-6 4 3 1 6-1 6-4Zm13-4c-6-3-10 3-6 4 3 1 6-1 6-4Z" stroke="{p['accent']}" stroke-width="1.9"/>
    <path class="scene-charm" d="M137 169q-6-6-10-2-4 5 10 13 14-8 10-13-4-4-10 2Z" fill="#EA9D83" opacity=".85"/>'''


def scene(p):
    return f'''
  <g stroke-linecap="round" stroke-linejoin="round">
    {desk(p)}
  </g>'''


def music_card(x, y):
    """Now playing: a passionfruit cut in half stands in for the album art."""
    font = "system-ui, -apple-system, 'Segoe UI', sans-serif"
    return f'''
    <g transform="translate({x} {y})" stroke-linecap="round">
      <rect x="1" y="4" width="140" height="46" rx="12" fill="#1C1424" opacity=".28"/>
      <rect width="140" height="46" rx="12" fill="#30253D" stroke="#DDC1F4" stroke-opacity=".38" stroke-width="1.2"/>
      <rect x="7" y="7" width="32" height="32" rx="8" fill="url(#album)"/>
      <circle cx="23" cy="23" r="10" fill="#6B3A72" stroke="{OUTLINE}" stroke-width="1.2"/>
      <circle cx="23" cy="23" r="7" fill="#FFCF6E"/>
      <g fill="{OUTLINE}"><circle cx="20" cy="21" r="1"/><circle cx="25.5" cy="20" r="1"/><circle cx="23" cy="25.5" r="1"/><circle cx="19.5" cy="26" r=".9"/><circle cx="27" cy="25" r=".9"/></g>
      <text x="47" y="19" fill="#FFF0D0" font-family="{font}" font-size="10" font-weight="700">Passionfruit</text>
      <text x="47" y="31" fill="#E5C9DA" font-family="{font}" font-size="9">Drake</text>
      <g transform="translate(119 16)" fill="#FFD19E">
        <rect class="music-bar" width="3" height="13" rx="1.4"/>
        <rect class="music-bar" x="5" y="-4" width="3" height="17" rx="1.4"/>
        <rect class="music-bar" x="10" y="3" width="3" height="10" rx="1.4"/>
      </g>
      <rect x="47" y="36.5" width="84" height="2.4" rx="1.2" fill="#FFFFFF" fill-opacity=".16"/>
      <rect class="progress" x="47" y="36.5" width="84" height="2.4" rx="1.2" fill="#FFD19E"/>
    </g>'''


DESKTOP_SKY = {
    "ground": 330, "rail": 0, "cloud_from": 380,
    "sun": (650, 58), "sun_path": ((445, 262), (935, 262)),
    "moon": (660, 64), "moon_path": ((445, 262), (935, 262)),
    "star_seed": 11, "star_count": 30,
    "shoots": [(905, 30, 0), (640, 22, 2.4)],
    "clouds": [(70, .9, 95, 10, 470), (134, .6, 125, 70, 905), (44, .7, 110, 52, 760)],
    "birds": [(88, 4, 560), (128, 17, 700)],
    "far_ridge": [(0, 205), (80, 172), (170, 192), (260, 140), (330, 176), (420, 128), (520, 170), (610, 136), (700, 182), (800, 146), (890, 178), (960, 160)],
    "ridge": [(0, 255), (110, 205), (210, 238), (350, 150), (460, 218), (560, 178), (700, 252), (790, 200), (880, 236), (960, 214)],
    "firs": ([(500, 282, .7), (535, 284, .55), (925, 276, .75), (952, 280, .55)],
             [(25, 322, 1.2), (66, 305, .74), (520, 318, 1.05), (945, 316, 1.25)]),
    "fireflies": [(40, 296), (112, 280), (210, 304), (470, 292), (548, 262), (928, 262), (900, 306)],
}
MOBILE_SKY = {
    "ground": 398, "rail": 0, "cloud_from": -160,
    "sun": (150, 214), "sun_path": ((14, 350), (466, 350)),
    "moon": (140, 210), "moon_path": ((14, 350), (466, 350)),
    "star_seed": 5, "star_count": 18,
    "shoots": [(470, 182, 0), (260, 186, 2.4)],
    "clouds": [(222, .7, 70, 8, 300), (268, .5, 90, 50, 75), (205, .55, 80, 33, 40)],
    "birds": [(236, 6, 250)],
    "far_ridge": [(0, 282), (70, 250), (150, 264), (230, 206), (300, 240), (370, 215), (430, 250), (480, 234)],
    "ridge": [(0, 330), (50, 290), (110, 318), (190, 240), (260, 300), (330, 265), (400, 325), (440, 290), (480, 310)],
    "firs": ([(40, 366, .7), (68, 368, .55), (420, 362, .75), (452, 366, .55)],
             [(20, 392, 1.1), (455, 390, 1.3)]),
    "fireflies": [(30, 366), (108, 348), (452, 352), (384, 382), (250, 330)],
}


def banner(theme, mobile=False):
    p = PALETTES[theme]
    width, height = (480, 610) if mobile else (960, 380)
    cfg = MOBILE_SKY if mobile else DESKTOP_SKY
    G = cfg["ground"]
    output = svg_open(width, height, "Small paws. Big ideas.",
                      "A golden lion in headphones codes on a mountain deck while Passionfruit by Drake plays and the sky turns from daylight to starlight.")
    output += motion_style(CHARACTER_MOTION + SCENE_MOTION + sky_motion(width, cfg) + MUSIC_MOTION)
    output += f'''
  <defs>
    {character_defs()}
    {SHEEN}
    <linearGradient id="rainbow"><stop stop-color="#795583"/><stop offset=".43" stop-color="#B780A0"/><stop offset=".74" stop-color="#E8BA72"/><stop offset="1" stop-color="#AF5941"/></linearGradient>
    <path id="fir" d="M-3 0v-16h-23l14-20h-9l14-18h-7L0-79l14 25H7l14 18h-9l14 20H3V0Z"/>
    <linearGradient id="mountain-sky" x2="0" y2="{G}" gradientUnits="userSpaceOnUse"><stop stop-color="{p['sky_top']}"/><stop offset="1" stop-color="{p['sky_bottom']}"/></linearGradient>
    <linearGradient id="mountain-dusk" x2="0" y2="{G}" gradientUnits="userSpaceOnUse"><stop stop-color="#6D4A80"/><stop offset=".65" stop-color="#E48576"/><stop offset="1" stop-color="#FFC38B"/></linearGradient>
    <linearGradient id="mountain-night" x2="0" y2="{G}" gradientUnits="userSpaceOnUse"><stop stop-color="#151C3A"/><stop offset="1" stop-color="#536188"/></linearGradient>
    <linearGradient id="mountain-mist" x2="0" y2="1"><stop stop-color="#FFE0BD" stop-opacity=".5"/><stop offset="1" stop-color="#E0A6B3" stop-opacity="0"/></linearGradient>
    <linearGradient id="mountain-shadow" x2="0" y2="1"><stop stop-color="#252445" stop-opacity=".52"/><stop offset="1" stop-color="#17203D" stop-opacity=".8"/></linearGradient>
    <linearGradient id="deck" x2="0" y1="{G}" y2="{height}" gradientUnits="userSpaceOnUse"><stop stop-color="{p['ground']}"/><stop offset="1" stop-color="{p['ground_near']}"/></linearGradient>
    <radialGradient id="sun-halo"><stop stop-color="#FFE0A0" stop-opacity=".58"/><stop offset="1" stop-color="#FFE0A0" stop-opacity="0"/></radialGradient>
    <{"linearGradient" if mobile else "radialGradient"} id="scrim" {'x2="0" y2="1"' if mobile else 'cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(200 190) scale(470 300)"'}><stop stop-color="{p['bg']}" stop-opacity="{.82 if mobile else .86}"/><stop offset=".55" stop-color="{p['bg']}" stop-opacity="{.5 if mobile else .6}"/><stop offset="1" stop-color="{p['bg']}" stop-opacity="0"/></{"linearGradient" if mobile else "radialGradient"}>
    <linearGradient id="floor-scrim" x2="0" y2="1"><stop stop-color="#1E1418" stop-opacity="0"/><stop offset="1" stop-color="#1E1418" stop-opacity=".55"/></linearGradient>
    <linearGradient id="deck-shade" x2="0" y2="1"><stop stop-color="#141A36" stop-opacity="0"/><stop offset=".3" stop-color="#141A36" stop-opacity=".3"/><stop offset="1" stop-color="#141A36" stop-opacity=".34"/></linearGradient>
    <linearGradient id="shoot-tail"><stop stop-color="#FFF8E6"/><stop offset="1" stop-color="#FFF8E6" stop-opacity="0"/></linearGradient>
    <radialGradient id="screen-glow"><stop stop-color="#8BFFE0" stop-opacity=".34"/><stop offset="1" stop-color="#8BFFE0" stop-opacity="0"/></radialGradient>
    <linearGradient id="lid" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#4D8276"/><stop offset="1" stop-color="#2D5049"/></linearGradient>
    <linearGradient id="album" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#EC8D7A"/><stop offset="1" stop-color="#7E4B9C"/></linearGradient>
    <g id="cloud"><rect x="-44" y="-12" width="88" height="24" rx="12"/><circle cx="-14" cy="-12" r="16"/><circle cx="12" cy="-18" r="21"/><circle cx="32" cy="-6" r="12"/></g>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".8" fill="{p['grid']}" opacity=".45"/></pattern>
    <clipPath id="card"><rect width="{width}" height="{height}" rx="24"/></clipPath>
    <clipPath id="screen-clip"><path d="m119 195 113 0a7 7 0 0 1 7 6l12 57H127l-15-54a7 7 0 0 1 7-9Z"/></clipPath>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{width}" height="{height}" fill="{p['bg']}"/>
    {backdrop(p, width, height, cfg)}
    <rect width="{width}" height="{height * .45 if mobile else height}" fill="url(#scrim)"/>
    {f'<rect y="{G + 50}" width="{width}" height="{height - G - 50}" fill="url(#floor-scrim)"/>' if mobile else ""}
    <rect width="{width}" height="{height}" fill="url(#dots)"/>
    <rect width="{width}" height="5" fill="url(#rainbow)"/>
'''
    if mobile:
        output += f'''
    <text x="32" y="40" font-family="ui-monospace, Consolas, monospace" fill="{p['muted']}" font-size="20">sellebeww / lion.exe<tspan class="caret" fill="{p['accent']}">_</tspan></text>
    <g font-family="'Trebuchet MS', Arial, sans-serif" font-size="53" font-weight="700" letter-spacing="-2">
      <text x="32" y="107" fill="{p['ink']}">Small paws.</text>
      <text x="32" y="165"><tspan fill="{p['accent']}">Big </tspan><tspan fill="{p['pink']}">ideas.</tspan></text>
    </g>
    <path class="accent-stroke" d="M34 178q100-5 251 0" stroke="url(#rainbow)" stroke-width="4" stroke-linecap="round" stroke-dasharray="55 18 9 18"/>
    <g transform="translate(28 150)">{scene(p)}</g>
    {music_card(322, 148)}
    {status_pill(p, 75.3, 493, scale=1.35)}
    <g text-anchor="middle" font-family="ui-monospace, Consolas, monospace" font-size="20" letter-spacing="2" fill="#FFF0D2">
      <text x="240" y="564">WEB · AI · DESIGN</text>
      <text x="240" y="591">AUTOMATION</text>
    </g>
'''
    else:
        output += f'''
    <text x="46" y="52" font-family="ui-monospace, Consolas, monospace" font-size="14" fill="{p['muted']}">sellebeww / lion.exe<tspan class="caret" fill="{p['accent']}">_</tspan></text>
    <g font-family="'Trebuchet MS', Arial, sans-serif" font-size="62" font-weight="700" letter-spacing="-2">
      <text x="46" y="144" fill="{p['ink']}">Small paws.</text>
      <text x="46" y="212"><tspan fill="{p['accent']}">Big </tspan><tspan fill="{p['pink']}">ideas.</tspan></text>
    </g>
    <path class="accent-stroke" d="M48 226q140-5 310 0" stroke="url(#rainbow)" stroke-width="4" stroke-linecap="round" stroke-dasharray="55 18 9 18"/>
    {status_pill(p, 46, 251)}
    <text x="46" y="337" font-family="ui-monospace, Consolas, monospace" font-size="12" letter-spacing="1.5" fill="{p['muted']}">WEB · AI · DESIGN · AUTOMATION</text>
    <g transform="translate(520 74)">{scene(p)}</g>
    {music_card(796, 22)}
'''
    output += f'''
  </g>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="23" stroke="{p['border']}" stroke-width="2"/>
</svg>'''
    suffix = ("-mobile" if mobile else "") + ("-dark" if theme == "dark" else "")
    write_svg(f"lion-mountain-deck{suffix}.svg", output)


def stack_icon(name):
    """Inline vendored vector logos so GitHub never needs nested remote images."""
    icon_name = {
        "html": "html5", "css": "css3", "tailwind": "tailwindcss",
        "react-native": "react", "android-studio": "androidstudio",
        "cpp": "cplusplus",
        "claude-code": "claude-color", "codex": "openai",
        "google-ai-studio": "aistudio", "deepseek": "deepseek-color",
        "antigravity": "antigravity-color",
    }.get(name, name)
    root = ET.parse(ASSETS / "icons" / f"{icon_name}.svg").getroot()
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    root.attrib.update(x="7", y="12", width="20", height="20")
    # The outer artwork uses fill="none"; logos with implicit fills need black.
    root.attrib.setdefault("fill", "#000000")
    return ET.tostring(root, encoding="unicode")


SHINE_SLOT = .72
SHINE_DURATION = .60
SHINE_REST = 1.60


def badge(name, label, width, color, background, index, group_size):
    # Each section starts at index zero and repeats on its own timeline.
    # SVG <img> elements have independent clocks; stagger from each image load.
    cycle = group_size * SHINE_SLOT + SHINE_REST
    end = SHINE_DURATION / cycle * 100
    output = svg_open(width, 44, label, f"{label} toolkit badge")
    output += motion_style(f'''
    .badge-shine {{ animation: shine {cycle:.2f}s linear {index * SHINE_SLOT:.2f}s infinite; }}
    @keyframes shine {{
      0% {{ transform: translateX(-34px); opacity: 0; }}
      {end * .1:.4f}% {{ opacity: .94; }}
      {end * .9:.4f}% {{ opacity: .94; }}
      {end:.4f}%, 100% {{ transform: translateX({width + 21}px); opacity: 0; }}
    }}
''')
    output += f'''
  <defs>
    {SHEEN}
    <clipPath id="badge-clip"><rect x=".5" y=".5" width="{width - 1}" height="43" rx="9"/></clipPath>
  </defs>
  <rect x=".5" y=".5" width="{width - 1}" height="43" rx="9" fill="{background}"/>
  <g clip-path="url(#badge-clip)">
    <g class="badge-shine" opacity="0"><rect width="32" height="44" transform="skewX(-24)" fill="url(#sheen)"/></g>
  </g>
  <rect x=".5" y=".5" width="{width - 1}" height="43" rx="9" stroke="{color}" stroke-opacity=".3"/>
  {stack_icon(name)}
  <text x="36" y="27" fill="{OUTLINE}" font-family="Arial, sans-serif" font-size="13" font-weight="600">{escape(label)}</text>
</svg>'''
    write_svg(f"badge-{name}.svg", output)


# Widths = text x (36) + browser-measured Arial 600 13px label + 12px right padding.
# Keep README image widths in sync with these intrinsic SVG widths.
BADGE_GROUPS = {
    "AI Tools": [
        ("claude-code", "Claude Code", 128, "#BA5938", "#FFEADC"),
        ("codex", "Codex", 88, "#29836B", "#DFF9EC"),
        ("cursor", "Cursor", 91, "#645478", "#EDE6F5"),
        ("google-ai-studio", "Google AI Studio", 155, "#4976C0", "#E5EDFF"),
        ("deepseek", "DeepSeek", 110, "#4976C0", "#E5EDFF"),
        ("antigravity", "Antigravity", 114, "#8657BA", "#F0E4FF"),
        ("perplexity", "Perplexity", 108, "#277C9D", "#DFF6FF"),
        ("higgsfield", "Higgsfield", 108, "#29836B", "#DFF9EC"),
        ("midjourney", "Midjourney", 116, "#8657BA", "#F0E4FF"),
    ],
    "Frontend": [
        ("html", "HTML5", 92, "#BA5938", "#FFEADC"),
        ("css", "CSS3", 82, "#4976C0", "#E5EDFF"),
        ("javascript", "JavaScript", 114, "#8A681D", "#FFF2C9"),
        ("jquery", "jQuery", 90, "#277C9D", "#DFF6FF"),
        ("typescript", "TypeScript", 115, "#4976C0", "#E5EDFF"),
        ("bootstrap", "Bootstrap", 110, "#8657BA", "#F0E4FF"),
        ("tailwind", "Tailwind CSS", 130, "#277C9D", "#DFF6FF"),
        ("react", "React", 84, "#277C9D", "#DFF6FF"),
        ("nextjs", "Next.js", 91, "#645478", "#EDE6F5"),
    ],
    "Backend": [
        ("rails", "Ruby on Rails", 135, "#BC5266", "#FFE4E9"),
        ("python", "Python", 93, "#4976C0", "#E5EDFF"),
        ("php", "PHP", 75, "#7560A8", "#EDE6FF"),
        ("laravel", "Laravel", 94, "#BC5266", "#FFE4E9"),
        ("nodejs", "Node.js", 95, "#29836B", "#DFF9EC"),
        ("express", "Express", 99, "#645478", "#EDE6F5"),
        ("nestjs", "NestJS", 93, "#BF4D7B", "#FFE4EE"),
        ("go", "Go", 67, "#277C9D", "#DFF6FF"),
        ("elixir", "Elixir", 79, "#8657BA", "#F0E4FF"),
    ],
    "Mobile": [
        ("swift", "Swift", 80, "#BA5938", "#FFEADC"),
        ("kotlin", "Kotlin", 85, "#8657BA", "#F0E4FF"),
        ("dart", "Dart", 75, "#29836B", "#DFF9EC"),
        ("flutter", "Flutter", 89, "#4976C0", "#E5EDFF"),
        ("react-native", "React Native", 127, "#277C9D", "#DFF6FF"),
    ],
    "Database & Tools": [
        ("supabase", "Supabase", 110, "#29836B", "#DFF9EC"),
        ("mysql", "MySQL", 93, "#277C9D", "#DFF6FF"),
        ("postgresql", "PostgreSQL", 124, "#4976C0", "#E5EDFF"),
        ("graphql", "GraphQL", 105, "#BF4D7B", "#FFE4EE"),
        ("figma", "Figma", 87, "#8657BA", "#F0E4FF"),
        ("firebase", "Firebase", 102, "#99621F", "#FFF0D2"),
        ("rabbitmq", "RabbitMQ", 110, "#BA5938", "#FFEADC"),
        ("git", "Git", 67, "#BC5266", "#FFE4E9"),
        ("docker", "Docker", 93, "#8657BA", "#F0E4FF"),
        ("prisma", "Prisma", 92, "#7560A8", "#EDE6FF"),
        ("postman", "Postman", 103, "#BA5938", "#FFEADC"),
        ("android-studio", "Android Studio", 142, "#29836B", "#DFF9EC"),
    ],
    "Languages & Creative": [
        ("c", "C", 58, "#4976C0", "#E5EDFF"),
        ("cpp", "C++", 73, "#4976C0", "#E5EDFF"),
        ("csharp", "C#", 65, "#8657BA", "#F0E4FF"),
        ("r", "R", 58, "#4976C0", "#E5EDFF"),
        ("rust", "Rust", 76, "#BA5938", "#FFEADC"),
        ("fortran", "Fortran", 94, "#8657BA", "#F0E4FF"),
        ("lua", "Lua", 72, "#4976C0", "#E5EDFF"),
        ("unity", "Unity", 81, "#645478", "#EDE6F5"),
        ("blender", "Blender", 97, "#BA5938", "#FFEADC"),
    ],
}


def social_badge(name, label, handle, color, icon):
    """An open signature layout: circular medallion, handle, and accent line."""
    stops = {
        "linkedin": [("0", "#3876BA"), ("1", "#9984DA")],
        "instagram": [("0", "#ECA45B"), (".5", "#CF628D"), ("1", "#8657BA")],
        "spotify": [("0", "#148B62"), ("1", "#1DB954")],
    }
    gradient = "".join(f'<stop offset="{offset}" stop-color="{shade}"/>'
                       for offset, shade in stops[name])
    output = svg_open(238, 82, label, f"{label} profile — {handle}")
    output += motion_style('''
    .social-label { fill: #302443; }
    .social-handle { fill: #71647E; }
    .social-accent { animation: glimmer 4s ease-in-out infinite; }
    @keyframes glimmer { 0%, 100% { opacity: .4; } 50% { opacity: 1; } }
    @media (prefers-color-scheme: dark) {
      .social-label { fill: #FFF3E1; }
      .social-handle { fill: #C3B3D9; }
    }
''')
    output += f'''
  <defs>
    <linearGradient id="accent" x1="0" y1="1" x2="1" y2="0">
      {gradient}
    </linearGradient>
  </defs>
  <circle cx="36" cy="39" r="31" stroke="url(#accent)" stroke-opacity=".35"/>
  <circle cx="36" cy="39" r="25" fill="url(#accent)"/>
  <g transform="translate(6.3 9.3) scale(1.35)">{icon}</g>
  <circle class="social-accent" cx="61" cy="21" r="3.5" fill="{color}"/>
  <path class="social-accent" d="M9 63v6m-3-3h6" stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>
  <text class="social-label" x="80" y="32" font-family="'Trebuchet MS', Arial, sans-serif" font-size="17" font-weight="700">{label}</text>
  <text class="social-handle" x="80" y="51" font-family="Arial, sans-serif" font-size="11">{escape(handle)}</text>
  <path d="M80 62h94" stroke="url(#accent)" stroke-width="2" stroke-linecap="round"/>
  <path d="M212 36l9-9m-8 0h8v8" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
    write_svg(f"social-{name}.svg", output)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for theme_name in PALETTES:
        for compact in (False, True):
            banner(theme_name, compact)
    for group in BADGE_GROUPS.values():
        for index, args in enumerate(group):
            badge(*args, index=index, group_size=len(group))
    social_badge("linkedin", "LinkedIn", "vassel-goleyu", "#7899DD", '''
  <circle cx="15" cy="15" r="1.8" fill="#FFFFFF"/>
  <path d="M15 20v10m7 0V20m0 4c0-6 8-6 8 0v6" stroke="#FFFFFF" stroke-width="3"/>''')
    social_badge("instagram", "Instagram", "@vassel_goleyu", "#CF78A0", '''
  <rect x="13" y="13" width="18" height="18" rx="5" stroke="#FFFFFF" stroke-width="2"/>
  <circle cx="22" cy="22" r="4" stroke="#FFFFFF" stroke-width="2"/>
  <circle cx="27.5" cy="16.5" r="1.2" fill="#FFFFFF"/>''')
    social_badge("spotify", "Spotify", "My soundtrack", "#39B983", '''
  <g stroke="#FFFFFF" stroke-linecap="round">
    <path d="M12 17q10-5 21 1" stroke-width="2.7"/>
    <path d="M13.5 23q9-4.5 18 1" stroke-width="2.3"/>
    <path d="M15 28q7-3.5 14 1" stroke-width="2"/>
  </g>''')
    count = sum(len(group) for group in BADGE_GROUPS.values())
    print(f"Generated 4 lion banners, {count} toolkit badges, and 3 social badges.")
