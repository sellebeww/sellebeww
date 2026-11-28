#!/usr/bin/env python3
"""Generate the Dino Offline profile banners, toolkit badges, and social badges.

Run: python3 scripts/generate-assets.py
Keep badge dimensions in sync with README.md when changing them here.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parents[1] / "assets"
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


def cloud_letters(placement=""):
    """Draw the name as overlapping cloud puffs along each letter's strokes."""
    import math
    glyphs = {
        "V": (18, [[(0, 1), (8, 24), (17, 1)]]),
        "a": (13, [[(11, 12), (6, 10), (1, 13), (0, 20), (3, 24), (7, 24), (11, 19)], [(12, 10), (12, 24)]]),
        "s": (12, [[(11, 11), (6, 10), (1, 12), (1, 15), (5, 17), (9, 18), (11, 21), (8, 24), (2, 24), (0, 23)]]),
        "e": (13, [[(1, 18), (12, 16), (11, 12), (7, 10), (3, 11), (0, 16), (1, 21), (5, 24), (10, 24), (12, 22)]]),
        "l": (5, [[(1, 1), (1, 21), (2, 24), (5, 24)]]),
        "G": (19, [[(17, 4), (12, 1), (6, 2), (2, 6), (0, 13), (2, 20), (7, 24), (13, 24), (18, 21), (18, 14), (11, 14)]]),
        "o": (14, [[(7, 10), (2, 12), (0, 17), (2, 22), (6, 24), (11, 23), (14, 19), (13, 14), (11, 11), (7, 10)]]),
        "y": (14, [[(0, 10), (6, 23)], [(13, 10), (5, 29), (2, 32), (0, 32)]]),
        "u": (14, [[(0, 10), (0, 19), (2, 23), (6, 24), (10, 22), (13, 18)], [(13, 10), (13, 24)]]),
    }
    clouds = []
    left = 5
    for letter in "Vassel Goleyu":
        if letter == " ":
            left += 11
            continue
        advance, strokes = glyphs[letter]
        for stroke in strokes:
            for (x, y), (end_x, end_y) in zip(stroke, stroke[1:]):
                count = math.ceil(math.hypot(end_x - x, end_y - y) / 3.4)
                for n in range(count):
                    cx = left + x + (end_x - x) * n / count
                    cy = 5 + y + (end_y - y) * n / count
                    clouds.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2.7 + .35 * (len(clouds) % 2):.2f}"/>')
            clouds.append(f'<circle cx="{left + end_x}" cy="{5 + end_y}" r="2.8"/>')
        left += advance + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" {placement} viewBox="0 0 {left} 43" role="img" aria-label="Vassel Goleyu">
      <defs><g id="puffs">{''.join(clouds)}</g></defs>
      <use href="#puffs" transform="translate(0 1.8)" fill="#a486aa" stroke="#a486aa" stroke-width=".8"/>
      <use href="#puffs" fill="#ffe9e3"/>
      <use href="#puffs" transform="translate(0 -.8)" fill="#fffaf1"/>
    </svg>'''


def banner(compact):
    width, height = (480, 560) if compact else (960, 410)
    floor = height - 52
    cursor = 28 if compact else 47
    title_y = 136 if compact else 150
    cloud_width = 310 if compact else 378
    cloud_placement = f'x="{width - cloud_width - 30}" y="12" width="{cloud_width}" height="58"'
    tag_width = 192
    dino_x, dino_y, scale = (196, 278, 2) if compact else (584, 118, 2)
    sun_x, sun_y = (365, 320) if compact else (744, 181)
    import json
    source = (ASSETS.parent / "dino.js").read_text()
    rows = json.loads(source.split("const spriteRows = ", 1)[1].split(";", 1)[0])
    colors = json.loads(source.split("const spriteColors = ", 1)[1].split(";", 1)[0])
    pixels = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{colors[c]}"/>'
                     for y, row in enumerate(rows) for x, c in enumerate(row) if c in colors)
    output = svg_open(width, height, "Dino Offline · Web AI Design Automation",
                      "A mint dinosaur in a golden scarf explores a world that changes from morning to night.")
    output += motion_style('''
    .sky { animation: sky 48s linear infinite; }
    .night { opacity: 0; animation: night 48s linear infinite; }
    .sun { animation: sun 48s linear infinite; }
    .mascot { animation: bob 3s ease-in-out infinite; }
    .scarf { transform-origin: 62px 61px; animation: scarf 2.1s ease-in-out infinite; }
    .eye { transform-origin: 86px 34px; animation: blink 4.3s ease-in-out infinite; }
    .clouds { animation: clouds 9s ease-in-out infinite; }
    @keyframes sky {
      0%, 18%, 100% { stop-color: #edabcf; }
      25%, 43% { stop-color: #8ad7ff; }
      50%, 68% { stop-color: #ffa2a2; }
      75%, 93% { stop-color: #202451; }
    }
    @keyframes night { 0%, 68%, 100% { opacity: 0; } 75%, 93% { opacity: 1; } }
    @keyframes sun { 0%, 68%, 100% { opacity: 1; } 75%, 93% { opacity: 0; } }
    @keyframes bob { 50% { transform: translateY(-4px); } }
    @keyframes scarf { 50% { transform: rotate(-10deg); } }
    @keyframes blink { 95% { transform: scaleY(1); } 97% { transform: scaleY(.12); } }
    @keyframes clouds { 50% { transform: translateX(-16px); } }
    ''')
    output += f'''
  <defs>
    <clipPath id="frame"><rect width="{width}" height="{height}" rx="22"/></clipPath>
    <linearGradient id="sky" x2="0" y2="1"><stop class="sky" stop-color="#edabcf"/><stop offset="1" stop-color="#ffedc5"/></linearGradient>
    <linearGradient id="night" x2="0" y2="1"><stop stop-color="#202451"/><stop offset="1" stop-color="#78678f"/></linearGradient>
    <linearGradient id="skin" x2="0" y2="1"><stop stop-color="#cbff99"/><stop offset="1" stop-color="#61d3a0"/></linearGradient>
    <linearGradient id="sun" x2="0" y2="1"><stop stop-color="#fff8c5"/><stop offset="1" stop-color="#ffcc82"/></linearGradient>
    <pattern id="stones" width="92" height="34" patternUnits="userSpaceOnUse">
      <path d="M8 10h13m24 15h7m25-12h4" stroke="#79628c" stroke-width="3" stroke-linecap="round"/>
    </pattern>
    <path id="cloud" d="M2 23q0-9 13-10 4-12 17-12 16-1 20 12 11-5 17 4 13-1 13 8 0 8-10 8H12Q2 33 2 23Z"/>
    <path id="star" d="M0-8Q1-1 8 0 1 1 0 8-1 1-8 0-1-1 0-8Z"/>
    <path id="hill" d="M0 140v-25l45-30q18-17 38-7l30 21 57-67q23-29 50 0l59 67 26-13q18-9 35 0l60 43v11Z"/>
    <path id="fern" d="M0 0q-22-9-19-34 12 4 19 28-7-22 4-40 12 14-1 39 17-30 30-25-2 22-33 32Z"/>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{width}" height="{height}" fill="url(#sky)"/>
    <rect class="night" width="{width}" height="{height}" fill="url(#night)"/>
    <g class="sun" transform="translate({sun_x} {sun_y})">
      <circle r="85" fill="#fff6ce" opacity=".18"/>
      <circle r="71" fill="#fff6ce" opacity=".27"/>
      <circle r="56" fill="url(#sun)"/>
    </g>
    <g class="night" fill="#fff1bc">
      <path transform="translate({sun_x} {sun_y})" d="M10-43A44 44 0 1 0 40 21 39 39 0 0 1 10-43Z"/>
      {''.join(f'<use href="#star" x="{(i * 139 + 47) % width}" y="{54 + i * 71 % (floor - 76)}"/>' for i in range(16))}
    </g>
    <g class="clouds" fill="#fff4e7" opacity=".7">
      <use href="#cloud" transform="translate({int(width * .45)} 67) scale(1.4 1.1)"/>
      <use href="#cloud" transform="translate({int(width * .84)} {int(sun_y * .54)}) scale(1.22)"/>
      <use href="#cloud" transform="translate({int(width * .19)} {int(sun_y * .75)}) scale(.75)"/>
    </g>
    <g fill="#ac87c6">
      <use href="#hill" transform="translate(-20 {floor - 140}) scale(1.13 1)"/>
      <use href="#hill" transform="translate(423 {floor - 140}) scale(1.18 1)"/>
      <use href="#hill" transform="translate(810 {floor - 140})"/>
    </g>
    <g fill="#8769ab">
      <use href="#hill" transform="translate(34 {floor - 97}) scale(.8 .7)"/>
      <use href="#hill" transform="translate(350 {floor - 90}) scale(.87 .66)"/>
      <use href="#hill" transform="translate(682 {floor - 98}) scale(.93 .7)"/>
    </g>
    <g class="night" fill="#3f3d69" transform="translate(0 {floor - 96})">
      <use href="#hill" transform="scale(1.13 .71)"/>
      <use href="#hill" transform="translate(430 0) scale(1.18 .71)"/>
      <use href="#hill" transform="translate(880 0) scale(1.18 .71)"/>
    </g>
    <g transform="translate(0 {floor})">
      <g fill="#5b7994">
        <use href="#fern" transform="translate(58 0) scale(.73)"/>
        <use href="#fern" transform="translate({int(width * .48)} 0) scale(.55)"/>
        <use href="#fern" transform="translate({width - 39} 0) scale(.95)"/>
      </g>
      <rect width="{width}" height="52" fill="#3e305a"/>
      <rect y="8" width="{width}" height="44" fill="url(#stones)"/>
      <path d="M0 2h{width}" stroke="#a6db91" stroke-width="4"/>
      <ellipse cx="{dino_x + 126}" cy="3" rx="104" ry="9" fill="#2d2343" opacity=".54"/>
      <use href="#fern" fill="#73dca2" transform="translate({width - 56} 0) scale(.9)"/>
    </g>
    <g transform="translate({dino_x} {floor - 230}) scale(10)" shape-rendering="crispEdges">
      <g class="mascot">{pixels}<path fill="#342744" d="M9 18h3v4h2v1H9zm5 0h3v3h2v1h-5z"/></g>
    </g>
    <g class="clouds">
      {cloud_letters(cloud_placement)}
    </g>
    <g class="night" fill="#fff3ff" font-family="system-ui, sans-serif" font-weight="900" font-size="{88 if compact else 108}" letter-spacing="-7">
      <text x="{cursor}" y="{title_y}">Dino</text>
      <text x="{cursor}" y="{title_y + (76 if compact else 94)}">Offline.</text>
    </g>
    <g class="sun" fill="#251a36" font-family="system-ui, sans-serif" font-weight="900" font-size="{88 if compact else 108}" letter-spacing="-7">
      <text x="{cursor}" y="{title_y}">Dino</text>
      <text x="{cursor}" y="{title_y + (76 if compact else 94)}" fill="#563679">Offline<tspan fill="#a92961">.</tspan></text>
    </g>
    <g transform="translate({cursor} {title_y + (101 if compact else 121)})" font-family="system-ui, sans-serif" font-size="16" font-weight="800">
      <rect y="4" width="{tag_width}" height="38" rx="9" fill="#352547"/>
      <rect width="{tag_width}" height="38" rx="9" fill="#c9ff9a" stroke="#352547"/>
      <path d="M19 10h5v9h4l-6.5 7L15 19h4Z" fill="#352547"/>
      <text x="36" y="24" fill="#352547">Download game</text>
    </g>
    <text x="{cursor}" y="{height - 19}" fill="#fff4e7" font-family="monospace" font-weight="700" font-size="{16 if compact else 17}" letter-spacing="1.6">WEB AI DESIGN AUTOMATION</text>
  </g>
</svg>'''
    write_svg("dino-offline-mobile.svg" if compact else "dino-offline.svg", output)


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
      0% {{ transform: translateX(-25px); opacity: 0; }}
      {end * .1:.4f}% {{ opacity: .7; }}
      {end * .9:.4f}% {{ opacity: .7; }}
      {end:.4f}%, 100% {{ transform: translateX({width + 25}px); opacity: 0; }}
    }}
''')
    output += f'''
  <defs><clipPath id="badge-clip"><rect x=".5" y=".5" width="{width - 1}" height="43" rx="9"/></clipPath></defs>
  <rect x=".5" y=".5" width="{width - 1}" height="43" rx="9" fill="{background}" stroke="{color}" stroke-opacity=".3"/>
  {stack_icon(name)}
  <text x="36" y="27" fill="{OUTLINE}" font-family="Arial, sans-serif" font-size="13" font-weight="600">{escape(label)}</text>
  <g clip-path="url(#badge-clip)"><path class="badge-shine" d="M-14 0H0l17 44H3Z" fill="#FFFFFF" opacity="0"/></g>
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
    write_svg("cloud-name.svg", cloud_letters())
    banner(False)
    banner(True)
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
    print(f"Generated 2 Dino Offline banners, {count} toolkit badges, and 3 social badges.")
