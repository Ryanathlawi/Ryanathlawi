import base64
import io
import json
import math
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

LOGIN = os.environ.get("PROFILE_LOGIN", "Ryanathlawi")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".assets"
FONTS = ROOT / ".github" / "fonts"
RAW = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/main/.assets"
SITE = "https://athlawi.vercel.app"
WEEKS = 26

THEMES = {
    "dark": dict(ground="#070a11", ink="#eef3fb", dim="#a3b0c4", faint="#7c8aa1", edge="#232c3b", tile="#0f1724",
                 low="#173a57", high="#a9d8ff", fill="#3ba8f5", fillop=".045", accent="#3ba8f5", mark="#f2c27b", on="#04121f"),
    "light": dict(ground="#eef5fb", ink="#0a1626", dim="#4a5a70", faint="#66758a", edge="#d3dee9", tile="#e4eff9",
                  low="#b3d3ec", high="#0b5f9e", fill="#3ba8f5", fillop=".06", accent="#0f76c2", mark="#a85a00", on="#04121f"),
}

PROJECTS = [
    ("GamesCollect", "GamesCollect", "جامع الألعاب", "TypeScript", "Collects the free games Epic, Steam and GOG give away each week", "coin"),
    ("badeel", "Badeel", "بديل", "Rust", "Switches game accounts on seven platforms without typing a password", "swap"),
    ("dropship-ar", "Dropship AR", "دروب شيب", "Rust", "Picks your Overwatch 2 region from a live map of the servers", "globe"),
    ("wun-studio", "Wun Studio", "ون ستوديو", "Python", "Edits GTA V and FiveM textures, then packs them for your server", "texture"),
    ("wun-cut", "Wun Cut", "ون كت", "Python", "An Arabic video editor for the desktop that works offline", "cut"),
    ("chatterino-ar", "Chatterino AR", "شاترينو العربي", "C++", "Twitch chat in Arabic, right to left, with the stream on top", "chat"),
    ("twitch-adblock-ar", "Twitch Adblock AR", "مانع إعلانات تويتش", "JavaScript", "A Chrome extension that plays Twitch without the video ads", "shield"),
    ("fivem-frameworks", "FiveM Frameworks", "إضافة VS Code", "Lua", "Completes QBCore, Qbox and ESX functions while you type", "code"),
]

STACK = [("Languages", ["Rust", "Python", "TypeScript", "JavaScript", "Lua", "Go"]),
         ("Interfaces", ["React", "Next.js", "Qt", "egui"]),
         ("Services", ["Node.js", "Express", "Redis", "Vercel"])]

ICONS = {
    "coin": '<circle cx="40" cy="40" r="21" fill="{mark}"/><circle cx="40" cy="40" r="15.500" fill="none" stroke="{tile}" stroke-width="1.800" stroke-dasharray="2.500 3"/>'
            '<path d="M30 40h9M34.500 35.500v9" stroke="{tile}" stroke-width="3.600"/><circle cx="46" cy="37.500" r="2.400" fill="{tile}"/><circle cx="50" cy="42.500" r="2.400" fill="{tile}"/>',
    "swap": '<circle cx="31" cy="33" r="8" fill="{accent}"/><circle cx="49" cy="47" r="8" fill="none" stroke="{accent}" stroke-width="3"/>'
            '<path d="M46 25h7a5 5 0 0 1 5 5v4m-4.500-3.500L58 35l4.500-4.500M34 55h-7a5 5 0 0 1-5-5v-4m-4.500 3.500L22 45l4.500 4.500" fill="none" stroke="{mark}" stroke-width="2.600"/>',
    "globe": '<circle cx="40" cy="40" r="21" fill="none" stroke="{accent}" stroke-width="2.600"/><path d="M19 40h42M40 19c-14 13-14 29 0 42M40 19c14 13 14 29 0 42" fill="none" stroke="{accent}" stroke-width="2"/>'
             '<circle cx="49" cy="31" r="6" fill="{mark}" stroke="{tile}" stroke-width="3"/>',
    "texture": '<path d="M20 20h20v20H20zM40 40h20v20H40z" fill="{accent}"/><path d="M40 20h20v20H40zM20 40h20v20H20z" fill="{accent}" opacity=".28"/>'
               '<path d="M33 33h14v14H33z" fill="{tile}" stroke="{mark}" stroke-width="2.800"/>',
    "cut": '<rect x="18" y="26" width="26" height="11" rx="2" fill="{accent}"/><rect x="47" y="26" width="15" height="11" rx="2" fill="{accent}" opacity=".45"/>'
           '<rect x="18" y="43" width="15" height="11" rx="2" fill="{accent}" opacity=".45"/><rect x="36" y="43" width="26" height="11" rx="2" fill="{accent}" opacity=".7"/>'
           '<path d="M45.500 20v40" stroke="{mark}" stroke-width="2.800"/><path d="M40.500 17h10l-5 7z" fill="{mark}"/>',
    "chat": '<path d="M22 21h36a4 4 0 0 1 4 4v24a4 4 0 0 1-4 4v8l-9-8H22a4 4 0 0 1-4-4V25a4 4 0 0 1 4-4z" fill="{accent}"/>'
            '<path d="M54 31H34M54 37.500H27M54 44H41" stroke="{tile}" stroke-width="3.200"/>',
    "shield": '<path d="M40 18l19 7v14c0 12-8 19-19 24-11-5-19-12-19-24V25z" fill="none" stroke="{accent}" stroke-width="3"/><path d="M35 31.500v17l14-8.500z" fill="{mark}"/>',
    "code": '<path d="M32 22c-7 0-5 5-5 10 0 5-2 8-6 8 4 0 6 3 6 8 0 5-2 10 5 10M48 22c7 0 5 5 5 10 0 5 2 8 6 8-4 0-6 3-6 8 0 5 2 10-5 10" fill="none" stroke="{accent}" stroke-width="3"/>'
            '<path d="M36 48V32" stroke="{mark}" stroke-width="3"/><path d="M41 47h6" stroke="{mark}" stroke-width="3"/>',
}


def fetch_days():
    query = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
             "totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": LOGIN})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if "errors" in payload:
        sys.exit("GraphQL: " + json.dumps(payload["errors"]))
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return calendar["totalContributions"], [week["contributionDays"] for week in calendar["weeks"]][-WEEKS:]


def mix(a, b, f):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - f) + int(b[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))


def esc(value):
    return value.replace("&", "&amp;").replace("<", "&lt;")


def font_css(used):
    faces = []
    for weight, text in used.items():
        for family, script in (("L", "latin"), ("A", "arabic")):
            font = TTFont(FONTS / f"ibm-plex-sans-arabic-{script}-{weight}-normal.woff2")
            chars = "".join(c for c in set(text) if ord(c) in font.getBestCmap())
            if not chars:
                continue
            options = subset.Options(layout_features=["*"], flavor="woff2")
            cutter = subset.Subsetter(options)
            cutter.populate(text=chars)
            cutter.subset(font)
            buffer = io.BytesIO()
            font.save(buffer)
            faces.append(f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,"
                         f"{base64.b64encode(buffer.getvalue()).decode()})}}")
    return "".join(faces)


class Sheet:
    def __init__(self, theme, width, height):
        self.t, self.w, self.h = theme, width, height
        self.body, self.used, self.css = [], {}, ""

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, size, value, color="ink", weight=400, end=False, rtl=False, extra=""):
        self.used[weight] = self.used.get(weight, "") + value
        anchor = "end" if end else "start"
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{self.t[color]}" text-anchor="{anchor}"'
                 f'{" direction=" + chr(34) + "rtl" + chr(34) if rtl else ""}{extra}>{esc(value)}</text>')

    def render(self, label):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" '
                f'aria-label="{esc(label)}"><style>{font_css(self.used)}text{{font-family:L,A,"Segoe UI",sans-serif}}{self.css}</style>{"".join(self.body)}</svg>')


def terrain(weeks, box, size):
    left, top, right, bottom = box
    width, height = size
    step = 6
    dx, dy = (right - left) / (WEEKS - 1), (bottom - top) / 6
    days = [(left + i * dx, top + d["weekday"] * dy, d) for i, week in enumerate(weeks) for d in week if d["contributionCount"]]
    sx, sy = dx * 1.25, dy * .62
    cols, rows = width // step + 5, height // step + 5
    field = []
    for r in range(rows):
        line = []
        for c in range(cols):
            x, y = (c - 2) * step, (r - 2) * step
            if r in (0, rows - 1) or c in (0, cols - 1):
                line.append(-1.0)
                continue
            wx = x + 13 * math.sin(y / 37) + 7 * math.sin(y / 15 + x / 41)
            wy = y + 13 * math.sin(x / 43 + 1) + 7 * math.sin(x / 17 - y / 39)
            h = sum(math.sqrt(d["contributionCount"]) * math.exp(-((wx - px) / sx) ** 2 / 2 - ((wy - py) / sy) ** 2 / 2) for px, py, d in days)
            ripple = .55 + .3 * math.sin(wx / 71 + wy / 113) + .25 * math.sin(wy / 59 - wx / 97 + 2)
            line.append(h + ripple)
        field.append(line)
    return field, step, days


def contours(field, step, level):
    edges = {}

    def cross(r1, c1, r2, c2):
        a, b = field[r1][c1], field[r2][c2]
        f = (level - a) / (b - a)
        return (round((c1 + (c2 - c1) * f - 2) * step, 1), round((r1 + (r2 - r1) * f - 2) * step, 1))

    for r in range(len(field) - 1):
        for c in range(len(field[0]) - 1):
            corners = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
            high = [field[y][x] >= level for y, x in corners]
            hits = []
            for i in range(4):
                j = (i + 1) % 4
                if high[i] != high[j]:
                    hits.append((high[i], cross(*min(corners[i], corners[j]), *max(corners[i], corners[j]))))
            for i, (leaving, point) in enumerate(hits):
                if leaving:
                    edges.setdefault(point, []).append(hits[(i + 1) % len(hits)][1])
    loops = []
    while edges:
        start = next(iter(edges))
        loop, here = [], start
        while here in edges:
            loop.append(here)
            nexts = edges[here]
            following = nexts.pop()
            if not nexts:
                del edges[here]
            here = following
        if len(loop) > 7:
            loops.append(loop)
    return loops


def smooth(loop):
    points = loop[::3]
    mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(points, points[1:] + points[:1])]
    path = f"M{mids[-1][0]:.0f} {mids[-1][1]:.0f}"
    return path + "".join(f"Q{p[0]:.0f} {p[1]:.0f} {m[0]:.0f} {m[1]:.0f}" for p, m in zip(points, mids)) + "Z"


def layers(weeks, box, size, count=15):
    field, step, days = terrain(weeks, box, size)
    top = max(map(max, field))
    paths = []
    for i in range(count):
        level = .42 + (top - .42) * (i / count) ** 1.25
        loops = contours(field, step, level)
        if loops:
            paths.append("".join(map(smooth, loops)))
    return paths, days


def hero(t, narrow, total, weeks):
    w, h = (500, 600) if narrow else (1000, 460)
    box = (40, 60, 460, 330) if narrow else (400, 62, 952, 372)
    s = Sheet(t, w, h)
    paths, days = layers(weeks, box, (w, h))
    fade = ('x1="0" y1="1" x2="0" y2="0"', ".3", ".6") if narrow else ('x1="0" y1="0" x2="1" y2="0"', ".2", ".56")
    s.css = (".c{animation:rise .7s cubic-bezier(.16,1,.3,1) backwards}@keyframes rise{from{opacity:0}}"
             "@media(prefers-reduced-motion:reduce){.c{animation:none}}")
    s.add(f'<defs><clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath><linearGradient id="f" {fade[0]}>'
          f'<stop offset="{fade[1]}" stop-color="#fff" stop-opacity=".16"/><stop offset="{fade[2]}" stop-color="#fff"/></linearGradient>'
          f'<mask id="m"><rect width="{w}" height="{h}" fill="url(#f)"/></mask></defs>'
          f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{t["ground"]}"/><g mask="url(#m)">')
    for i, path in enumerate(paths):
        f = i / (len(paths) - 1)
        s.add(f'<path class="c" style="animation-delay:{.09 * i:.2f}s" d="{path}" fill="{t["fill"]}" fill-opacity="{t["fillop"]}" '
              f'stroke="{mix(t["low"], t["high"], f)}" stroke-width="{1.7 if i % 4 == 0 else 1.05}"/>')
    s.add("</g></g>")
    x, y = (32, 462) if narrow else (52, 286)
    if narrow:
        s.text(x, y, 60, "Ryan Athlawi", weight=700, extra=' letter-spacing="-1.5"')
        s.text(x, y + 46, 32, "ريان الأثلاوي", "accent", 700, rtl=True, end=True)
        s.text(x, y + 98, 21, "I build apps and platforms from scratch", "dim")
    else:
        s.text(x, y, 78, "Ryan Athlawi", weight=700, extra=' letter-spacing="-2"')
        s.text(x, y + 60, 42, "ريان الأثلاوي", "accent", 700, rtl=True, end=True)
        s.text(x, y + 116, 25, "I build apps and platforms from scratch", "dim")
    if days:
        px, py, peak = max(days, key=lambda d: d[2]["contributionCount"])
        when = date.fromisoformat(peak["date"])
        label = f'{when.day} {when:%B}, {peak["contributionCount"]} contributions'
        ly = max(34, py - 62)
        side = px > w - 270
        s.add(f'<path d="M{px:.0f} {py:.0f}V{ly - 14:.0f}" stroke="{t["mark"]}" stroke-width="2"/><circle cx="{px:.0f}" cy="{py:.0f}" r="5" fill="{t["mark"]}"/>')
        halo = f' stroke="{t["ground"]}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'
        s.text(round(px + (-12 if side else 12)), round(ly), 18 if narrow else 17, label, "mark", 700, end=side, extra=halo)
    if not narrow:
        s.text(w - 36, h - 28, 16, f"The terrain is my last {WEEKS} weeks on GitHub", "faint", end=True,
               extra=f' stroke="{t["ground"]}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"')
    return s.render(f"Ryan Athlawi, ريان الأثلاوي. I build apps and platforms from scratch. {total} contributions in the last year.")


def wrap(value, limit):
    lines = [""]
    for word in value.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > limit:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def project(t, narrow, item):
    _, name, arabic, language, about, icon = item
    w, h = (500, 172) if narrow else (1000, 124)
    s = Sheet(t, w, h)
    s.add(f'<g transform="translate(0 {20 if narrow else 20})"><rect width="80" height="80" rx="18" fill="{t["tile"]}"/>{ICONS[icon].format(**t)}</g>')
    if narrow:
        s.text(98, 52, 27, name, weight=700)
        s.text(98, 84, 20, arabic, "accent", 700, rtl=True, end=True)
        s.text(w - 2, 84, 17, language, "faint", end=True)
        for i, line in enumerate(wrap(about, 50)):
            s.text(0, 128 + i * 26, 19, line, "dim")
    else:
        s.text(106, 54, 31, name, weight=700)
        s.text(106, 88, 20, about, "dim")
        s.text(w - 2, 54, 27, arabic, "accent", 700, rtl=True)
        s.text(w - 2, 88, 18, language, "faint", end=True)
    s.add(f'<path d="M0 {h - .5}h{w}" stroke="{t["edge"]}"/>')
    return s.render(f"{name}, {arabic}: {about}. {language}")


def stack(t, narrow):
    w, h = (500, 264) if narrow else (1000, 168)
    s = Sheet(t, w, h)
    for i, (label, items) in enumerate(STACK):
        x, y, size, gap = (0, 60 + i * 84, 21, 15) if narrow else (170, 40 + i * 50, 25, 28)
        s.text(0, y - 32 if narrow else y, 17 if narrow else 19, label, "faint")
        s.used[700] = s.used.get(700, "") + "".join(items)
        spans = "".join(f'<tspan dx="{gap if n else 0}">{esc(item)}</tspan>' for n, item in enumerate(items))
        s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" fill="{t["ink"]}">{spans}</text>')
    return s.render(". ".join(f"{label}: {', '.join(items)}" for label, items in STACK))


def contact(t, narrow, weeks):
    w, h = (500, 236) if narrow else (1000, 176)
    s = Sheet(dict(t, ink=t["on"], dim=t["on"]), w, h)
    paths, _ = layers(weeks, (-40, -60, w + 40, h + 60), (w, h), 9)
    s.add(f'<defs><clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs><g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="#3ba8f5"/>'
          + "".join(f'<path d="{p}" fill="none" stroke="#1e86d4" stroke-width="1.200" opacity=".7"/>' for p in paths) + "</g>")
    halo = ' stroke="#3ba8f5" stroke-width="7" stroke-linejoin="round" paint-order="stroke"'
    if narrow:
        s.text(30, 66, 27, "Have an app in mind?", weight=700, extra=halo)
        s.text(30, 112, 24, "عندك فكرة برنامج؟ راسلني", weight=700, rtl=True, end=True, extra=halo)
        s.text(30, 188, 22, "athlawi.vercel.app", extra=halo)
    else:
        s.text(48, 82, 36, "Have an app in mind?", weight=700, extra=halo)
        s.text(48, 126, 24, "Write to me at athlawi.vercel.app", extra=halo)
        s.text(w - 48, 100, 32, "عندك فكرة برنامج؟ راسلني", weight=700, rtl=True, extra=halo)
    return s.render("Have an app in mind? Write to me at athlawi.vercel.app")


def picture(name, alt):
    sources = "".join(f'<source media="{size}(prefers-color-scheme: {mode})" srcset="{RAW}/{name}{part}-{mode}.svg">'
                      for size, part in (("(max-width: 600px) and ", "-narrow"), ("", "")) for mode in THEMES)
    return f'<picture>{sources}<img src="{RAW}/{name}-dark.svg" width="100%" alt="{esc(alt)}"></picture>'


def readme():
    rows = "\n".join(f'<a href="https://github.com/{LOGIN}/{p[0]}">{picture("project-" + p[0].lower(), f"{p[1]}: {p[4]}")}</a>' for p in PROJECTS)
    skills = ". ".join(f"{label}: {', '.join(items)}" for label, items in STACK)
    return f"""{picture("hero", "Ryan Athlawi, ريان الأثلاوي. I build apps and platforms from scratch")}

I'm a self-taught developer in Jeddah, Saudi Arabia. I make desktop tools, web platforms and game-server systems, mostly solo and from start to finish, and most of them speak Arabic first.

### Projects

{rows}

[See all repositories](https://github.com/{LOGIN}?tab=repositories)

### What I work with

{picture("stack", skills)}

<a href="{SITE}">{picture("contact", "Have an app in mind? Write to me at athlawi.vercel.app")}</a>
"""


def main():
    total, weeks = fetch_days()
    OUT.mkdir(exist_ok=True)
    for mode, theme in THEMES.items():
        for narrow in (False, True):
            art = {"hero": hero(theme, narrow, total, weeks), "stack": stack(theme, narrow), "contact": contact(theme, narrow, weeks)}
            art.update({"project-" + p[0].lower(): project(theme, narrow, p) for p in PROJECTS})
            for name, content in art.items():
                (OUT / f"{name}{'-narrow' if narrow else ''}-{mode}.svg").write_text(content, encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8", newline="\n")


main()
