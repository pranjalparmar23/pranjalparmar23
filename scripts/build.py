"""Builds the animated SVGs used by the profile README.

    python scripts/build.py            rebuild everything
    python scripts/build.py activity   only the contribution graph and view count (daily workflow)

The activity graph needs GITHUB_TOKEN. Standard library only.
Text is drawn as outlines because GitHub blocks web fonts inside images.
"""
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.request

USER = "pranjalparmar23"
ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
FONT = json.loads((ROOT / "glyphs.json").read_text())

INK, ORANGE, YELLOW = "#2a0f05", "#ff7a45", "#ffd23f"
WHITE, LINE = "#ffffff", "#3a3d40"


class Pal:
    """One card's colours: background, inset surface, hairline, three accents, text, secondary text."""
    def __init__(self, bg, surface, line, a, b, c, ink=WHITE, muted="#ffffff"):
        self.bg, self.surface, self.line, self.a, self.b, self.c = bg, surface, line, a, b, c
        self.ink, self.muted = ink, muted
        self.inset = surface if ink == WHITE else "#f8e7bd"


REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


# ---------- drawing helpers ----------

def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def width(s, size, weight="400"):
    f = FONT[weight]
    return sum(f["glyphs"][c][0] for c in s) * size / f["upm"]


def glyph_paths(s, x, y, size, weight="400"):
    f = FONT[weight]
    k = size / f["upm"]
    for c in s:
        adv, cmds = f["glyphs"][c]
        d = "".join(
            op + " ".join(n(x + v * k) if i % 2 == 0 else n(y - v * k) for i, v in enumerate(a))
            for op, *a in cmds)
        if d:
            yield d
        x += adv * k


def text(s, x, y, size, weight="400", fill=WHITE, anchor="start", extra=""):
    if anchor != "start":
        x -= width(s, size, weight) / (2 if anchor == "middle" else 1)
    return f'<path fill="{fill}" {extra} d="{"".join(glyph_paths(s, x, y, size, weight))}"/>'


def svg(name, w, h, title, css, body, defs=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}" '
        f'role="img" aria-label="{title}"><title>{title}</title>'
        f'<defs>{defs}</defs><style>{css}{REDUCED}</style>{body}</svg>\n')


def panel(w, h, fill, line, r=18):
    return (f'<rect x=".5" y=".5" width="{n(w - 1)}" height="{n(h - 1)}" rx="{r}" fill="{fill}" stroke="{line}"/>')


# ---------- hero ----------

PHRASES = ["AI Engineer & Frontend Developer", "Multi-agent systems in LangGraph", "Full-stack apps, React to Docker"]


def big_word(word, x, y, size, fill=WHITE):
    return text(word, x, y, size, "800", fill)


def big_width(word, size):
    return width(word, size, "800")


LOOP = 13  # seconds for one round of write, test, ship


def appear(cls, at, move=""):
    """Element shows up at `at` percent of the loop and stays until the loop restarts."""
    hidden = f"opacity:0;transform:{move or 'none'}"
    return (f".{cls}{{animation:{cls} {LOOP}s ease-out infinite;animation-delay:-6s}}"
            f"@keyframes {cls}{{0%,{at}%{{{hidden}}}{at + 2}%,96%{{opacity:1;transform:none}}100%{{{hidden}}}}}")


CODE = [("while not solved:", 0, "#ff9d7a"), ("plan()", 1, "#ffd479"), ("build()", 1, "#ffd479"), ("test()", 1, "#ffd479"),
        ("ship()", 0, "#8be0b4")]
CHECKS = ["Agents", "API", "Interface"]


def coder():
    """A woman at her desk, seen from behind: code gets written, checks pass, she celebrates. 440 x 412 box."""
    css = """.arm{animation:arm 13s cubic-bezier(.4,0,.2,1) infinite;animation-delay:-6s}
@keyframes arm{0%,66%,86%,100%{transform:rotate(-16deg)}70%,82%{transform:rotate(-138deg)}76%{transform:rotate(-130deg)}}
.fore{animation:fore 13s cubic-bezier(.4,0,.2,1) infinite;animation-delay:-6s}
@keyframes fore{0%,66%,86%,100%{transform:rotate(112deg)}70%,82%{transform:rotate(-36deg)}76%{transform:rotate(-48deg)}}
.typ{animation:typ .42s ease-in-out infinite alternate}@keyframes typ{to{transform:translateY(-2.5px)}}
.hd{animation:hd 6.5s ease-in-out infinite;transform-origin:220px 290px}
@keyframes hd{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
.stm{stroke-dasharray:14 40;animation:stm 3s linear infinite}@keyframes stm{to{stroke-dashoffset:-54}}
.climb{stroke-dasharray:100;animation:climb 13s ease-in-out infinite;animation-delay:-6s}
@keyframes climb{0%,52%{stroke-dashoffset:100}70%,96%{stroke-dashoffset:0}100%{stroke-dashoffset:100}}
.car{animation:car 1s steps(1) infinite}@keyframes car{50%{opacity:0}}
"""
    b = ['<circle cx="220" cy="176" r="168" fill="#ff7a59" fill-opacity=".16"/><circle cx="220" cy="176" r="124" fill="#ff7a59" fill-opacity=".14"/>']
    # desk and what stands on it
    b.append('<rect x="8" y="296" width="424" height="13" rx="4" fill="#d98a5b"/><path d="M34 309v110M406 309v110" stroke="#a9623d" stroke-width="10"/>')
    b.append('<path d="M196 252h48l6 44h-60z" fill="#1a0a18"/>')
    b.append('<path d="M46 268c-20-10-24-34-20-50 14 8 24 24 22 46M50 266c-4-24 8-44 24-52 4 20-4 42-20 54" fill="#3fa37a"/>'
             '<path d="M32 264h36l-5 32H37z" fill="#f2c14e"/>')
    b.append('<path d="M374 272h28v16a8 8 0 0 1-8 8h-12a8 8 0 0 1-8-8z" fill="#fff"/><path d="M402 276h5a6 6 0 0 1 0 12h-5" fill="none" stroke="#fff" stroke-width="3.5"/>'
             '<path class="stm" d="M383 266c-5-8 5-12 0-22M393 266c-5-8 5-12 0-22" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2.5" stroke-linecap="round"/>')
    # monitor
    b.append('<rect x="40" y="38" width="360" height="218" rx="14" fill="#1a0a18"/><rect x="48" y="46" width="344" height="202" rx="8" fill="#2b1429"/>'
             '<path d="M246 46v202" stroke="#4b2a47" stroke-width="1.5"/>')
    for i, (line, indent, color) in enumerate(CODE):
        x, y = 64 + indent * 18, 78 + i * 27
        css += appear(f"c{i}", 3 + i * 8, "translateX(-6px)")
        b.append(f'<g class="c{i}">{text(line, x, y, 15.5, "600", color)}'
                 f'</g>')
    b.append(f'<rect class="car" x="{n(68 + width("ship()", 15.5, "600"))}" y="173" width="8" height="17" fill="#fff"/>')
    for i, label in enumerate(CHECKS):
        y = 78 + i * 27
        css += appear(f"k{i}", 44 + i * 5, "translateY(4px)")
        b.append(f'<circle cx="269" cy="{y - 5}" r="8.5" fill="none" stroke="#6b4566" stroke-width="2"/>'
                 f'<g class="k{i}"><circle cx="269" cy="{y - 5}" r="9.5" fill="#3fa37a"/><path d="M264.500 {y - 5}l3.500 3.500 6-7" fill="none" '
                 f'stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>' + text(label, 287, y, 14.5, "600"))
    b.append('<path class="climb" pathLength="100" d="M264 206L286 198 306 202 328 182 348 178 376 154" fill="none" stroke="#ffd479" '
             'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    # her: right arm rises when the checks pass
    skin, jacket, dark = "#c98f6b", "#f4efe9", "#d9cfc6"
    b.append(f'<g transform="translate(272 334)"><g class="arm"><path d="M0 0V60" stroke="{jacket}" stroke-width="30" stroke-linecap="round"/>'
             f'<g transform="translate(0 60)"><g class="fore"><path d="M0 0V50" stroke="{jacket}" stroke-width="25" stroke-linecap="round"/>'
             f'<path d="M0 60v8" stroke="{skin}" stroke-width="21" stroke-linecap="round"/></g></g></g></g>')
    b.append(f'<path class="typ" d="M168 336L150 386" stroke="{jacket}" stroke-width="30" stroke-linecap="round"/>')
    b.append(f'<path d="M203 286h34v30h-34z" fill="{skin}"/>'
             f'<path d="M220 306c30 4 58 8 66 34 5 22 5 50 5 80H149c0-30 0-58 5-80 8-26 36-30 66-34z" fill="{jacket}"/>'
             f'<path d="M220 372v46" stroke="{dark}" stroke-width="2.5"/>')
    hair = "#1d0d14"
    b.append(f'<g class="hd"><path d="M220 196c-31 0-47 23-46 52 1 27-9 44-13 66-4 24 8 44 24 46 8 8 21 3 28-3 8 9 22 8 29 1 17 3 33-16 32-40-1-26-9-42-8-68 1-31-15-54-46-54z" fill="{hair}"/>'
             '<path d="M197 222c-9 26 2 48-9 74-5 14-4 30 2 42M220 214c-4 34 4 62-2 92-2 12 0 24 2 34M243 224c8 28-2 46 7 72 5 14 4 28-1 40" fill="none" stroke="#57303a" stroke-width="2.5" stroke-linecap="round"/>'
             '<path d="M175 250c-4-40 16-62 45-62s49 22 45 62" fill="none" stroke="#f2c14e" stroke-width="7"/>'
             '<rect x="165" y="238" width="17" height="36" rx="8.5" fill="#f2c14e"/><rect x="258" y="238" width="17" height="36" rx="8.5" fill="#f2c14e"/></g>')
    b.append('<path d="M150 440v-42c0-14 10-22 24-22h92c14 0 24 8 24 22v42z" fill="#7d2c4d"/>')
    return css, "".join(b)


def hero(name, w, h, name_size, tx, ty, role_size, sx, sy):
    cycle, slot = 13.5, 4.5  # negative delays keep the first frame from being blank
    css, scene = coder()
    css += f""".t{{animation:type {cycle}s linear infinite both}}
@keyframes type{{0%{{opacity:0}}1%{{opacity:1}}31%{{opacity:1}}32.5%,100%{{opacity:0}}}}
.sh{{animation:sh 6.5s ease-in-out infinite}}@keyframes sh{{0%,20%{{transform:translateX(-260px)}}75%,100%{{transform:translateX(460px)}}}}
"""
    lines = [("Pranjal", ty), ("Parmar", ty + name_size * 1.04)]
    d = "".join("".join(glyph_paths(t, tx, y, name_size, "800")) for t, y in lines)
    defs = (f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath><clipPath id="nm"><path d="{d}"/></clipPath>'
            '<linearGradient id="sg"><stop stop-color="#ffb24d" stop-opacity="0"/><stop offset=".5" stop-color="#ff8a5c"/>'
            '<stop offset="1" stop-color="#ffb24d" stop-opacity="0"/></linearGradient>')
    b = [panel(w, h, "#4a1535", "#4a1535"), f'<g clip-path="url(#c)"><g transform="translate({sx} {sy})">{scene}</g></g>']
    b.append(text("Hi, I'm", tx, ty - name_size * 1.05, 22, "600", "#ffd479"))
    b.append(f'<path d="{d}" fill="#fff"/><g clip-path="url(#nm)"><rect class="sh" x="{tx}" y="{n(ty - name_size)}" width="230" '
             f'height="{n(name_size * 2.4)}" fill="url(#sg)"/></g>')
    ry = ty + name_size * 1.04 + 56
    for i, phrase in enumerate(PHRASES):
        for j, g in enumerate(glyph_paths(phrase, tx, ry, role_size, "600")):
            hidden = ' opacity="0"' if i else ""
            b.append(f'<path class="t" fill="#ffd479"{hidden} style="animation-delay:{i * slot + j * .04 - 1.6:.2f}s" d="{g}"/>')
    ny = ry + role_size * 1.95
    for line in ("I build agents that plan, use tools and", "check their work, and the apps around them."):
        b.append(text(line, tx, ny, role_size * .74, "400", "#f6dfe8"))
        ny += role_size * 1.2
    svg(name, w, h, "Pranjal Parmar, AI Engineer and Frontend Developer, writing code at her desk until every check passes", css, "".join(b), defs)


# ---------- link buttons ----------

def button(slug, label, fill, side, ink, delay):
    """A keyboard key that gets pressed in turn."""
    w, h = width(label, 15, "600") + 44, 54
    css = """.j{animation:j 5s ease-in-out infinite}@keyframes j{0%,12%,100%{transform:none}4%,7%{transform:translateY(5px)}}"""
    body = (f'<rect x="2" y="9" width="{n(w - 4)}" height="42" rx="10" fill="{side}"/>'
            f'<g class="j" style="animation-delay:{delay - 5:.2f}s"><rect x="2" y="3" width="{n(w - 4)}" height="41" rx="10" fill="{fill}"/>'
            + text(label, w / 2, 29, 15, "600", ink, "middle") + "</g>")
    svg(f"btn-{slug}.svg", w, h, label, css, body)


# ---------- project cards ----------

def art_nomad(p):
    css = """.r{stroke-dasharray:14 200;stroke-dashoffset:14;animation:r 3.6s ease-in-out infinite both}
@keyframes r{0%{stroke-dashoffset:14}70%,100%{stroke-dashoffset:-100}}
.p{transform-box:fill-box;transform-origin:center;animation:p 3.6s ease-out infinite both}
@keyframes p{0%{transform:scale(.4);opacity:.9}60%,100%{transform:scale(2.4);opacity:0}}"""
    pts = [(62, 92), (150, 48), (232, 88), (346, 42)]
    b = []
    for y in range(24, 121, 12):  # dotted ground
        b.append(f'<path d="M26 {y}H384" stroke="{p.line}" stroke-width="2" stroke-linecap="round" stroke-dasharray="0 12"/>')
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        d = f"M{x1} {y1}Q{(x1 + x2) / 2} {min(y1, y2) - 34} {x2} {y2}"
        b.append(f'<g fill="none"><path d="{d}" stroke="{p.a}" stroke-opacity=".55" stroke-width="1.5"/>'
                 f'<path class="r" pathLength="100" d="{d}" stroke="{p.c}" stroke-width="3" stroke-linecap="round" '
                 f'style="animation-delay:{i * .9}s"/></g>')
    for i, (x, y) in enumerate(pts):
        b.append(f'<circle class="p" cx="{x}" cy="{y}" r="9" fill="none" stroke="{p.c}" style="animation-delay:{i * .9}s"/>'
                 f'<circle cx="{x}" cy="{y}" r="5" fill="{p.ink}"/>')
    return css, "".join(b)


def art_interview(p):
    css = """.v{transform-box:fill-box;transform-origin:center;animation:v 1.5s ease-in-out infinite alternate both}
@keyframes v{from{transform:scaleY(.25)}to{transform:scaleY(1)}}
.d{stroke-dasharray:84 100;animation:d 5s cubic-bezier(.2,.8,.2,1) infinite both}
@keyframes d{0%{stroke-dasharray:0 100}40%,92%{stroke-dasharray:84 100;opacity:1}100%{stroke-dasharray:84 100;opacity:0}}"""
    hs = [18, 34, 52, 30, 66, 44, 78, 58, 36, 70, 48, 84, 54, 32, 62, 40, 26, 46, 20]
    b = [f'<rect class="v" x="{34 + i * 12}" y="{72 - v / 2}" width="6" height="{v}" rx="3" fill="url(#w)" '
         f'style="animation-delay:-{(i * 37 % 19) * .16:.2f}s"/>' for i, v in enumerate(hs)]
    b.append(f'<circle cx="330" cy="72" r="36" fill="none" stroke="{p.line}" stroke-width="8"/>'
             f'<circle class="d" cx="330" cy="72" r="36" pathLength="100" fill="none" stroke="{p.c}" stroke-width="8" '
             f'stroke-linecap="round" transform="rotate(-90 330 72)"/>'
             f'<path d="M316 73l10 10 19-21" fill="none" stroke="{p.ink}" stroke-width="4" stroke-linecap="round" '
             f'stroke-linejoin="round"/>')
    return css, "".join(b)


def art_steel(p):
    css = """.l{animation:l 4.5s ease-in-out infinite both}
@keyframes l{0%{transform:translateX(0)}50%{transform:translateX(330px)}100%{transform:translateX(0)}}
.x{animation:x 4.5s ease-out infinite both}
@keyframes x{0%{opacity:0}4%{opacity:1}50%{opacity:1}60%,100%{opacity:0}}"""
    b = [f'<rect x="36" y="22" width="338" height="100" rx="8" fill="#8297aa"/>']
    for i in range(12):  # brushed metal
        b.append(f'<path d="M{44 + i * 37 % 60} {30 + i * 7.6:.1f}H{360 - i * 53 % 90}" stroke="#97aabb"/>')
    b.append('<path d="M104 58l12 9 6 15 13 7M256 48q14 10 8 22t10 20M322 92l14-7" fill="none" stroke="#07070c" '
             'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, y, w, h, t in ((94, 48, 52, 50, .6), (246, 38, 40, 62, 1.35), (312, 76, 34, 26, 1.75)):
        b.append(f'<rect class="x" x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{p.c}" fill-opacity=".12" '
                 f'stroke="{p.c}" stroke-width="2" style="animation-delay:{t}s"/>')
    b.append(f'<path class="l" d="M40 14V130" stroke="{p.a}" stroke-width="3" stroke-linecap="round"/>')
    return css, "".join(b)


def art_brain(p):
    css = """.k{animation:k 5s ease-in-out infinite alternate both}
@keyframes k{from{transform:translateY(0)}to{transform:translateY(96px)}}
.m{transform-box:fill-box;transform-origin:center;animation:m 2.5s ease-in-out infinite alternate both}
@keyframes m{from{transform:scale(.8);opacity:.55}to{transform:scale(1.15);opacity:1}}
.q{animation:q 3s ease-in-out infinite alternate both}@keyframes q{from{opacity:.35}to{opacity:1}}"""
    b = [f'<ellipse cx="205" cy="72" rx="60" ry="50" fill="{p.surface}" stroke="{p.b}" stroke-width="2.5"/>',
         f'<path d="M205 28V116" stroke="{p.line}" stroke-width="2"/>']
    folds = ["M194 40q-16-4-20 8t-16 10M194 60q-18 0-20 12t-18 8M194 84q-14 0-16 10t-14 4",
             "M216 40q16-4 20 8t16 10M216 60q18 0 20 12t18 8M216 84q14 0 16 10t14 4"]
    b += [f'<path class="q" d="{d}" fill="none" stroke="{p.a}" stroke-width="3" stroke-linecap="round" '
          f'style="animation-delay:-{i * 1.5}s"/>' for i, d in enumerate(folds)]
    b.append(f'<circle class="m" cx="236" cy="66" r="9" fill="{p.c}"/>')
    b.append(f'<path class="k" d="M128 24H282" stroke="{p.c}" stroke-opacity=".7" stroke-width="2"/>')
    for s in (-1, 1):  # neighbouring slices
        for i, r in enumerate((.62, .4)):
            x = 205 + s * (106 + i * 52)
            b.append(f'<ellipse cx="{x}" cy="72" rx="{60 * r * .55:.1f}" ry="{50 * r * 1.3:.1f}" fill="none" stroke="{p.b}" '
                     f'stroke-opacity="{.5 - i * .22:.2f}" stroke-width="2"/>')
    return css, "".join(b)


def art_articles(p):
    css = """.w{transform-box:fill-box;transform-origin:left;animation:w 6s cubic-bezier(.2,.8,.2,1) infinite both}
@keyframes w{0%{transform:scaleX(0)}12%,88%{transform:scaleX(1);opacity:1}96%,100%{transform:scaleX(1);opacity:0}}"""
    b = []
    for c, x in enumerate((44, 156, 268)):
        b.append(f'<rect x="{x}" y="22" width="98" height="104" rx="9" fill="{p.surface}" stroke="{p.line}"/>'
                 f'<rect class="w" x="{x + 12}" y="34" width="74" height="26" rx="5" fill="{(p.a, p.b, p.c)[c]}" '
                 f'style="animation-delay:{c * .5}s"/>')
        for i, lw in enumerate((74, 66, 74, 42)):
            b.append(f'<rect class="w" x="{x + 12}" y="{70 + i * 12}" width="{lw}" height="5" rx="2.5" fill="{p.muted}" '
                     f'fill-opacity=".6" style="animation-delay:{c * .5 + .25 + i * .18:.2f}s"/>')
    return css, "".join(b)


def art_doctor(p):
    css = """.h{stroke-dasharray:26 200;stroke-dashoffset:26;animation:h 3s linear infinite both}
@keyframes h{to{stroke-dashoffset:-100}}
.o{opacity:0;animation:o 6s ease-out infinite both}
@keyframes o{0%{opacity:0}4%{opacity:1}28%{opacity:1}34%,100%{opacity:0}}"""
    d = "M36 74H84l9-14 10 28 13-56 14 72 10-30H188"
    b = [f'<path d="{d}" fill="none" stroke="{p.line}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path class="h" pathLength="100" d="{d}" fill="none" stroke="{p.c}" stroke-width="3.5" stroke-linejoin="round" '
         f'stroke-linecap="round"/>']
    picks = {(3, 0): 0, (1, 2): 2, (4, 1): 4}
    for r in range(3):
        for c in range(5):
            x, y = 222 + c * 31, 28 + r * 31
            b.append(f'<rect x="{x}" y="{y}" width="25" height="25" rx="6" fill="{p.surface}" stroke="{p.line}"/>')
            if (c, r) in picks:
                b.append(f'<g class="o" style="animation-delay:{picks[c, r]}s"><rect x="{x}" y="{y}" width="25" height="25" '
                         f'rx="6" fill="{p.a}"/><path d="M{x + 7} {y + 13}l4 4 8-9" fill="none" stroke="{p.bg}" '
                         f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return css, "".join(b)


CARDS = [
    ('nomadfinance', 'NomadFinance',
     'A multilingual AI safety net for migrant workers. It checks contracts against local labor law, shows the true cost of sending money home and flags scams.',
     '2026', 'Google Cloud AI Builder Cup', ['React', 'FastAPI', 'Gemini', 'Firestore', 'Cloud Run'],
     art_nomad, Pal("#0b6b45", "#09563a", "#3b9270", "#9be8bd", "#9be8bd", "#ffd23f")),
    ('air-mipp', 'AIR-MIPP',
     'Candidates get resume scoring, skill-gap analysis and voice mock interviews. Recruiters get job analysis and ranked candidates.',
     '9 of 14', 'phases complete', ['LangGraph', 'LangChain', 'FastAPI', 'React'],
     art_interview, Pal("#9c2336", "#761627", "#d35c6b", "#ffc46b", "#ffc46b", "#ffe9a8")),
    ('junior-guidance', 'Junior Guidance',
     'An article hub where seniors share what the industry expects, for students and junior developers.',
     '2 sides', 'seniors write, juniors learn', ['Angular', 'Java', 'Spring Boot', 'MySQL'],
     art_articles, Pal("#e8b04a", "#fff6dc", "#d99a12", "#d9480f", "#0b6b45", "#1f5fbf", "#2b1d00", "#2b1d00")),
    ('steel', 'Steel Defect Detection',
     'Checks pictures of steel, tells you if the surface is defective and marks where. Trained on 12,997 images.',
     '88%', 'accuracy with ResNet50', ['ResNet50', 'CNN', 'Django', 'Streamlit'],
     art_steel, Pal("#36424e", "#2a343e", "#5b6b7a", "#ff8a3d", "#ff8a3d", "#ffe45c")),
    ('brain-tumor', 'Brain Tumor Detection',
     'Sign up, upload an MRI scan and a CNN model checks it for a brain tumor, all from one website.',
     '98.25%', 'accuracy on test scans', ['TensorFlow', 'CNN', 'Flask', 'MERN'],
     art_brain, Pal("#5c2767", "#43194d", "#9b5ba8", "#ff9ed2", "#ffc9e6", "#ffe066")),
    ('doctalk', 'docTalk',
     'Patients find a doctor, see who is available and book a visit. Doctors get an account of their own.',
     '4 of 6', 'stages complete', ['React', 'Node.js', 'MongoDB', 'Tailwind CSS'],
     art_doctor, Pal("#17508a", "#103c6a", "#4f93cf", "#ffb199", "#ffb199", "#ffe066")),
]


def wrap(s, size, weight, limit):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, size, weight) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


ARROW_CSS = ".go{animation:go 1.6s ease-in-out infinite alternate both}@keyframes go{to{transform:translateX(5px)}}"


def arrow(x, y, fill, ink):
    return (f'<circle cx="{x}" cy="{y}" r="17" fill="{fill}"/><path class="go" d="M{x - 9} {y}h13m-5-5l5 5-5 5" fill="none" '
            f'stroke="{ink}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def card(slug, title, about, stat, stat_label, tech, art, p, flip, mobile=False):
    css, body = art(p)
    defs = (f'<linearGradient id="w" gradientUnits="userSpaceOnUse" x1="34" y1="0" x2="260" y2="0">'
            f'<stop stop-color="{p.a}"/><stop offset="1" stop-color="{p.c}"/></linearGradient>')
    w = 440 if mobile else 880
    tx, tw = (26, 388) if mobile else ((34, 410) if flip else (448, 398))
    y = 220 if mobile else 54
    size = 38 if big_width(title, 38) < tw - 60 else 32
    t, line = [], ""
    y += size * .5
    for word in title.split() + [None]:
        trial = f"{line} {word}".strip()
        if word is None or big_width(trial, size) > tw - 60:
            t.append(big_word(line, tx, y, size, p.ink))
            line = word
            y += size * 1.1
        else:
            line = trial
    y += 2
    for line in wrap(about, 15, "400", tw):
        t.append(text(line, tx, y, 15, "400", p.ink))
        y += 22
    y += 20
    t.append(text(stat, tx, y, 28, "800", p.a if p.ink != WHITE else p.c))
    t.append(text(stat_label, tx + width(stat, 28, "800") + 10, y, 14, "600", p.ink))
    y += 18
    x = tx
    for name in tech:
        cw = width(name, 12.5, "600") + 20
        if x + cw > tx + tw:
            x, y = tx, y + 34
        t.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(cw)}" height="27" rx="8" fill="{p.surface}"/>'
                 + text(name, x + 10, y + 18, 12.5, "600", p.ink))
        x += cw + 7
    h = y + 27 + 28
    ax, ay = (15, 32) if mobile else (460 if flip else 14, (h - 144) / 2)
    ac = w - 34 if mobile or not flip else 434
    # the arrow sits level with the title, at the end of the text column
    ty = 226 if mobile else 45
    svg(f"project-{slug}{'-mobile' if mobile else ''}.svg", w, h, f"{title}: {about}", css + ARROW_CSS,
        panel(w, h, p.bg, p.bg)
        + f'<g transform="translate({n(ax)} {n(ay)})"><rect x="8" y="-14" width="394" height="172" rx="14" fill="{p.inset}"/>{body}</g>' + "".join(t)
        + arrow(ac, ty, p.a if p.ink != WHITE else p.c, WHITE if p.ink != WHITE else INK), defs)


# ---------- about ----------

BIO = [("I'm an AI Engineer and Frontend Developer at", 0), ("Mphasis.", "#ffd23f"), ("I build", 0),
       ("multi-agent AI systems", "#ff9a6b"), ("with LangChain and LangGraph, and", 0),
       ("full-stack web apps", "#8ee6a8"), ("with Azure, React, Python and Docker.", 0)]


def about(name, w, size):
    css = """.u{transform-box:fill-box;transform-origin:left;animation:u 8s cubic-bezier(.2,.8,.2,1) infinite both}
@keyframes u{0%{transform:scaleX(0)}10%,92%{transform:scaleX(1);opacity:1}97%,100%{transform:scaleX(1);opacity:0}}
.b{transform-box:fill-box;transform-origin:bottom;animation:b 2.4s ease-in-out infinite alternate both}
@keyframes b{from{transform:scaleY(.3)}to{transform:scaleY(1)}}
.k{animation:k 4.8s ease-in-out infinite both}@keyframes k{0%,40%,100%{opacity:.3}12%{opacity:1}}"""
    pad = 34 if w > 600 else 26
    b, x, y, lh, k = [], pad, 34 + size, size * 1.62, 0
    space = width(" ", size, "600")
    for part, color in BIO:
        start = None
        for word in part.split():
            ww = width(word, size, "600")
            if x + ww > w - pad:
                if color and start is not None:  # close the underline before wrapping
                    b.append(f'<rect class="u" x="{n(start)}" y="{n(y + size * .28)}" width="{n(x - space - start)}" height="5" '
                             f'rx="2.5" fill="{color}" style="animation-delay:{k * .5 - 1}s"/>')
                start, x, y = None, pad, y + lh
            start = x if start is None else start
            b.append(text(word, x, y, size, "600", color or WHITE))
            x += ww + space
        if color:
            b.append(f'<rect class="u" x="{n(start)}" y="{n(y + size * .28)}" width="{n(x - space - start)}" height="5" '
                     f'rx="2.5" fill="{color}" style="animation-delay:{k * .5 - 1}s"/>')
            k += 1
    y += 36
    cols = 2 if w > 600 else 1
    gap, th = 14, 104 if cols == 2 else 88
    tw = (w - 2 * pad - gap * (cols - 1)) / cols
    tiles = [("350+", "DSA problems solved", "#ffd479"), ("6", "projects with case studies", "#ffb3d1")]
    for i, (v, label, color) in enumerate(tiles):
        x0, y0 = pad + (i % cols) * (tw + gap), y + (i // cols) * (th + gap)
        b.append(f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(tw)}" height="{th}" rx="14" fill="#084a4d"/>')
        b.append(big_word(v, x0 + 18, y0 + th / 2 + 6, 42, color) + text(label, x0 + 18, y0 + th / 2 + 32, 14, "600"))
        rx, ry = x0 + tw - 18, y0 + (20 if cols == 2 else 14)
        if i == 0:  # sorting bars
            for m, bh in enumerate((16, 30, 22, 40, 28)):
                b.append(f'<rect class="b" x="{n(rx - 58 + m * 12)}" y="{n(ry + 42 - bh)}" width="8" height="{bh}" rx="2" '
                         f'fill="{color}" style="animation-delay:-{m * .7:.1f}s"/>')
        else:  # one block per project
            for m, c in enumerate(("#8ee6a8", "#ff9a8a", "#c5d2de", "#e3a6f0", "#ffd479", "#9ad4ff")):
                b.append(f'<rect class="k" x="{n(rx - 58 + m % 3 * 20)}" y="{n(ry + m // 3 * 20)}" width="16" height="16" rx="4" '
                         f'fill="{c}" style="animation-delay:-{4.8 - m * .5:.1f}s"/>')
    rows = len(tiles) // cols
    h = y + th * rows + gap * (rows - 1) + pad
    svg(name, w, h, " ".join(t for t, _ in BIO), css, panel(w, h, "#0c6b6e", "#0c6b6e") + "".join(b))


def paper(name, w):
    css = """.p{animation:p 3.5s ease-in-out infinite alternate both}@keyframes p{to{transform:translateY(62px)}}.au{animation:au 4s ease-in-out infinite}@keyframes au{0%,30%{transform:translateX(-60px) skewX(-20deg)}70%,100%{transform:translateX(130px) skewX(-20deg)}}""" + ARROW_CSS
    b = [f'<rect x="30" y="24" width="72" height="92" rx="8" fill="#fff"/>',
         '<path d="M42 42h48M42 54h40M42 66h48M42 78h30" stroke="#e2a7c0" stroke-width="5" stroke-linecap="round"/>',
         '<rect x="42" y="88" width="48" height="18" rx="3" fill="#c2255c"/>',
         f'<path class="p" d="M22 38h88" stroke="{YELLOW}" stroke-width="4" stroke-linecap="round"/>']
    tx, y = 132, 46
    b.append(text("Published at", tx, y - (8 if w > 600 else 13), 14, "600", "#ffe45c") + big_word("ICETS 2025", tx, y + 30, 32))
    pw = width("1st author", 14, "800") + 26
    px, py = (tx + big_width("ICETS 2025", 32) + 18, y + 3) if w > 600 else (tx + width("Published at", 14, "600") + 12, y - 32)
    pill = f'x="{n(px)}" y="{n(py)}" width="{n(pw)}" height="28" rx="6"'
    b.append(f'<clipPath id="pl"><rect {pill}/></clipPath><rect {pill} fill="#ffd479"/><g clip-path="url(#pl)">'
             f'<rect class="au" x="{n(px)}" y="{n(py)}" width="22" height="28" fill="#fff" fill-opacity=".8"/></g>'
             + text("1st author", px + 13, py + 19, 14, "800", INK))
    y += 66
    size = 20 if w > 600 else 16
    for line in wrap("Automated Detection of Steel Manufacturing Defects Using Machine Learning Techniques", size, "600",
                     w - tx - (80 if w > 600 else 24)):
        b.append(text(line, tx, y, size, "600"))
        y += size * 1.4
    h = max(140, y + 14)
    b.append(arrow(w - 44, h / 2 if w > 600 else 41, YELLOW, INK))
    svg(name, w, h, "Published at ICETS 2025, 1st author: Automated Detection of Steel Manufacturing Defects", css,
        panel(w, h, "#8c2148", "#8c2148") + "".join(b))


# ---------- tech stack ----------

STACK = [
    ("AI and ML", [("LangChain", "#3fb68b"), ("LangGraph", "#3fb68b"), ("RAG", "#ff8fc7"), ("LLMs", "#ff8fc7"), ("PyTorch", "#ee4c2c"),
                   ("TensorFlow", "#ff6f00"), ("Keras", "#e03c3c"), ("scikit-learn", "#f7931e"), ("OpenCV", "#5cb85c")]),
    ("Frontend", [("React", "#61dafb"), ("Next.js", "#ffffff"), ("Angular", "#e23237"), ("TypeScript", "#3b8bd8"),
                  ("Tailwind CSS", "#38b2ac"), ("Bootstrap", "#a259ff"), ("HTML5", "#e34f26"), ("CSS3", "#3c9be0")]),
    ("Backend", [("Python", "#ffd43b"), ("FastAPI", "#009688"), ("Django", "#2ba977"), ("Flask", "#ffffff"),
                 ("Streamlit", "#fe4b4b"), ("Java", "#ed8b00"), ("Spring Boot", "#6db33f"), ("Node.js", "#6da55f"),
                 ("PHP", "#777bb4")]),
    ("Data", [("PostgreSQL", "#4f8fc4"), ("MySQL", "#4479a1"), ("MongoDB", "#4ea94b"), ("Redis", "#dc382d"),
              ("SQLite", "#3f8fbf"), ("Pandas", "#8a63d2"), ("NumPy", "#4dabcf"), ("SciPy", "#3b7fd0"),
              ("Matplotlib", "#f3a43b"), ("Power BI", "#f2c811")]),
    ("Tools", [("Docker", "#2496ed"), ("Git", "#f05033"), ("GitHub", "#ffffff"), ("Vercel", "#ffffff"),
               ("Apache", "#d42029"), ("Figma", "#f24e1e"), ("Canva", "#00c4cc")]),
]


def readable(color):
    """Dark or white text, whichever contrasts more with the colour."""
    lin = [((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
           for v in (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    lum = .2126 * lin[0] + .7152 * lin[1] + .0722 * lin[2]
    return WHITE if 1.05 / (lum + .05) > (lum + .05) / .06 else "#16110f"


def stack(name, w, label_w):
    """Each group is a belt of tags that never stops; neighbouring belts run in opposite directions."""
    fill, ch, fs, gap, pad = "#1c1e20", 46, 17, 12, 26
    css, defs, b, y = "", "", [], 26
    left = pad + label_w
    for k, (group, items) in enumerate(STACK):
        if label_w:
            b.append(big_word(group, pad, y + 30, 18, "#ffd479"))
        else:
            b.append(big_word(group, pad, y + 12, 18, "#ffd479"))
            y += 26
        x, chips = 0, []
        for m, (t, color) in enumerate(items):
            cw = width(t, fs, "600") + 36
            chips.append(f'<g><rect x="{n(x)}" y="{y}" width="{n(cw)}" '
                         f'height="{ch}" rx="12" fill="{color}"/>' + text(t, x + 18, y + 29, fs, "600", readable(color)) + "</g>")
            x += cw + gap
        frm, to = (0, -x) if k % 2 == 0 else (-x, 0)
        css += (f".r{k}{{animation:r{k} {x / 42:.1f}s linear infinite}}"
                f"@keyframes r{k}{{from{{transform:translateX({n(frm)}px)}}to{{transform:translateX({n(to)}px)}}}}")
        defs += f'<clipPath id="k{k}"><rect x="{left}" y="{y - 8}" width="{w - left - 1}" height="{ch + 16}"/></clipPath>'
        b.append(f'<g clip-path="url(#k{k})"><g transform="translate({left})"><g class="r{k}"><g id="s{k}">{"".join(chips)}</g>'
                 f'<use href="#s{k}" x="{n(x)}"/></g></g></g>')
        y += ch + (18 if label_w else 22)
    h = y + 8
    defs += (f'<linearGradient id="f"><stop stop-color="{fill}"/><stop offset="1" stop-color="{fill}" stop-opacity="0"/>'
             f'</linearGradient>')
    fades = (f'<rect x="{left - 2}" y="8" width="38" height="{h - 16}" fill="url(#f)"/>' if label_w else "")
    svg(name, w, h, "Tech stack: " + "; ".join(f"{g}: {', '.join(t for t, _ in i)}" for g, i in STACK), css,
        panel(w, h, fill, LINE) + "".join(b) + fades, defs)


# ---------- section titles ----------

TITLES = [("About me", "#0c6b6e", "#8fe3d8"), ("Projects", "#5c2767", "#ffb3d1"), ("Tech stack", "#1c1e20", "#ff9d7a"),
          ("GitHub activity", "#12352a", "#8ee6a8"), ("Profile views", "#17375e", "#ffd479")]


def title(label, bg, accent, mobile):
    """The heading is typed out, then its branch is committed, reviewed and merged."""
    w, h, size, x = (440, 76, 34, 22) if mobile else (880, 100, 50, 34)
    end, base = x + big_width(label, size), h / 2 + size * .35
    css = """.l{animation:l 8s linear infinite both}@keyframes l{0%{opacity:.3}1%,94%{opacity:1}100%{opacity:.3}}
.ca{animation:ca 1s steps(1) infinite}@keyframes ca{50%{opacity:0}}
.br{stroke-dasharray:100;animation:br 8s ease-in-out infinite}@keyframes br{0%,12%{stroke-dashoffset:100}55%,94%{stroke-dashoffset:0}100%{stroke-dashoffset:100}}
.nd{animation:nd 8s ease-out infinite both}@keyframes nd{0%{opacity:0}3%,60%{opacity:1}66%,100%{opacity:0}}"""
    b = [f'<path class="l" style="animation-delay:{i * .09 - 3:.2f}s" d="{d}" fill="#fff"/>'
         for i, d in enumerate(glyph_paths(label, x, base, size, "800"))]
    b.append(f'<rect class="ca" x="{n(end + 8)}" y="{n(base - size * .76)}" width="{n(size * .12)}" height="{n(size * .84)}" fill="{accent}"/>')
    x1, x2 = end + 44, w - x - 6
    if x2 - x1 > 90:
        lo, hi, s = h * .66, h * .32, (x2 - x1) / 6
        branch = f"M{n(x1)} {n(lo)}C{n(x1 + s)} {n(lo)} {n(x1 + s * .6)} {n(hi)} {n(x1 + s * 1.6)} {n(hi)}H{n(x2 - s * 1.6)}C{n(x2 - s * .6)} {n(hi)} {n(x2 - s)} {n(lo)} {n(x2)} {n(lo)}"
        b.append(f'<path d="M{n(x1)} {n(lo)}H{n(x2)}" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>'
                 f'<path class="br" style="animation-delay:-3s" pathLength="100" d="{branch}" fill="none" stroke="{accent}" stroke-width="3.5"/>')
        for i, (cx, cy) in enumerate(((x1, lo), (x1 + s * 1.8, hi), (x1 + s * 3, hi), (x1 + s * 4.2, hi), (x2, lo))):
            b.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="6.5" fill="{bg}" stroke="{accent}" stroke-width="3"/>'
                     f'<circle class="nd" style="animation-delay:{1 + i * .75 - 3:.2f}s" cx="{n(cx)}" cy="{n(cy)}" r="8" fill="{accent}"/>')
    svg(f"title-{label.lower().replace(' ', '-')}{'-mobile' if mobile else ''}.svg", w, h, label, css, panel(w, h, bg, bg) + "".join(b))


# ---------- contribution activity ----------

def graphql(query):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "readme-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]


def fetch_days():
    """Every day since the account was created. The API returns at most one year per request field."""
    joined = dt.date.fromisoformat(graphql('{user(login:"%s"){createdAt}}' % USER)["createdAt"][:10])
    today = dt.datetime.now(dt.timezone.utc).date()
    fields = " ".join(
        f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{min(today, dt.date(y, 12, 31))}T23:59:59Z")'
        "{contributionCalendar{weeks{contributionDays{contributionCount date}}}}" for y in range(joined.year, today.year + 1))
    user = graphql('{user(login:"%s"){%s}}' % (USER, fields))
    found = {dt.date.fromisoformat(d["date"]): d["contributionCount"]
             for c in user.values() for wk in c["contributionCalendar"]["weeks"] for d in wk["contributionDays"]}
    return {d: found[d] for d in sorted(found) if joined <= d <= today}


def day(d, year=True):
    return f"{d.day} {d:%b}" + (f" {d.year}" if year else "")


def span(dates, run):
    """Readable date range for a (first, last) index pair, or for no streak at all."""
    if run is None:
        return "no active streak"
    a, b = dates[run[0]], dates[run[1]]
    if a == b:
        return day(a)
    if (a.year, a.month) == (b.year, b.month):
        return f"{a.day} to {day(b)}"
    return f"{day(a, a.year != b.year)} to {day(b)}"


def length(run):
    return run[1] - run[0] + 1 if run else 0


def streaks(counts):
    """(first, last) indexes of the current and the longest streak."""
    runs, start = [], None
    for i, c in enumerate(counts + [0]):
        if c and start is None:
            start = i
        elif not c and start is not None:
            runs.append((start, i - 1))
            start = None
    # today may not have a contribution yet, so a streak ending yesterday still counts
    current = runs[-1] if runs and runs[-1][1] >= len(counts) - 2 else None
    return current, max(runs, key=lambda r: r[1] - r[0], default=None)


def activity(name, w, history, week_count, per_row):
    dates, counts = list(history), list(history.values())
    current, longest = streaks(counts)
    best = counts.index(max(counts))
    runs = [(length(r), "day" if length(r) == 1 else "days", span(dates, r)) for r in (current, longest)]
    stats = [(f"{sum(counts):,}", "", "contributions", f"since {dates[0]:%b %Y}"),
             (str(runs[0][0]), runs[0][1], "current streak", runs[0][2]),
             (str(runs[1][0]), runs[1][1], "longest streak", runs[1][2]),
             (str(counts[best]), "", "most in one day", day(dates[best]))]
    css = """.w{animation:w 5s ease-in-out infinite both}
@keyframes w{0%,30%,100%{opacity:.72}12%{opacity:1}}
.i{transform-box:fill-box}
.yr{transform-origin:left;animation:yr 7s cubic-bezier(.2,.8,.2,1) infinite}@keyframes yr{0%{transform:scaleX(0)}18%,100%{transform:none}}
.sq{animation:sq 2.7s ease-in-out infinite}@keyframes sq{0%,60%,100%{opacity:.25}20%{opacity:1}}
.fl{transform-origin:50% 100%;animation:fl .9s ease-in-out infinite alternate}
@keyframes fl{0%{transform:scale(1,.9) skewX(-5deg)}50%{transform:scale(.93,1.08) skewX(3deg)}100%{transform:scale(1.05,.95) skewX(6deg)}}
.tr{transform-origin:50% 100%;animation:tr 2.4s ease-in-out infinite}
@keyframes tr{0%,60%,100%{transform:none}30%{transform:translateY(-3px)}}
.bo{transform-origin:center;animation:bo 1.8s ease-out infinite}
@keyframes bo{0%,60%,100%{opacity:1}30%{opacity:.45}}"""
    icons = [  # drawn in a 40 x 40 box
        "".join(f'<rect class="sq" x="{c * 14}" y="{r * 14}" width="11" height="11" rx="3" fill="#ffd479" '
                f'style="animation-delay:-{(r + c) * .3:.1f}s"/>' for r in range(3) for c in range(3)),
        '<path class="i fl" d="M20 0c3 9 14 13 14 25a14 14 0 0 1-28 0c0-6 3-9 5-13 1 4 3 5 5 6 1-7 0-12 4-18z" fill="#ff9a5c"/>'
        '<path class="i fl" style="animation-delay:-.4s" d="M20 19c2 5 7 7 7 12a7 7 0 0 1-14 0c0-5 5-7 7-12z" fill="#1c4738"/>',
        '<g class="i tr"><path d="M9 5H2c0 9 4 12 9 13M31 5h7c0 9-4 12-9 13" fill="none" stroke="#ffb3d1" stroke-width="3.5"/>'
        '<path d="M8 1h24v11c0 9-5 13-12 13S8 21 8 12z" fill="#ffb3d1"/><path d="M17 24h6v8h7v6H10v-6h7z" fill="#ffb3d1"/>'
        '<path d="M20 5l2.2 4.6 5 .6-3.700 3.400 1 5L20 16.200l-4.500 2.400 1-5-3.700-3.400 5-.6z" fill="#1c4738"/></g>',
        '<path class="i bo" d="M24 0L5 23h12l-4 17 21-25H21z" fill="#9ad4ff"/>']
    b, pad, gap, th = [], 26, 12, 136
    tw = (w - 2 * pad - gap * (per_row - 1)) / per_row
    for i, (v, unit, label, when) in enumerate(stats):
        x, y = pad + (i % per_row) * (tw + gap), pad + (i // per_row) * (th + gap)
        color = ("#ffd479", "#ff9a5c", "#ffb3d1", "#9ad4ff")[i]
        b.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(tw)}" height="{th}" rx="14" fill="#1c4738"/>'
                 f'<g transform="translate({n(x + tw - 56)} {n(y + 16)})">{icons[i]}</g>')
        vs = min(44, 44 * (tw - 84) / big_width(v, 44))  # long totals shrink to clear the icon
        b.append(big_word(v, x + 16, y + 54, vs, color))
        if unit:
            b.append(text(unit, x + 22 + big_width(v, vs), y + 54, 16, "600"))
        b.append(text(label, x + 16, y + 80, 15.5, "600"))
        b.append(text(when, x + 16, y + 110, 13, "400", "#d5e8de"))
    y = pad + ((len(stats) - 1) // per_row + 1) * (th + gap) + 16

    # one bar per year on GitHub
    years = {}
    for d, c in history.items():
        years[d.year] = years.get(d.year, 0) + c
    b.append(text("Year by year", pad, y + 12, 15, "600"))
    y += 28
    bar_w = w - 2 * pad - 50
    for i, (yr, total) in enumerate(years.items()):
        color = ("#ffd23f", "#ff9a5c", "#ffb3d1", "#9ad4ff", "#8ee6a8")[i % 5]
        size = max(6, (bar_w - 60) * total / max(max(years.values()), 1))
        b.append(text(str(yr), pad, y + 15, 14, "600")
                 + f'<rect x="{pad + 50}" y="{y}" width="{n(bar_w)}" height="20" rx="6" fill="#1c4738"/>'
                 + f'<rect class="i yr" style="animation-delay:{i * .15 - 1.5:.2f}s" x="{pad + 50}" y="{y}" width="{n(size)}" height="20" rx="6" fill="{color}"/>'
                 + text(f"{total:,}", pad + 58 + size, y + 15, 14, "600"))
        y += 27
    y += 16
    b.append(text(f"Last {'12' if week_count > 26 else '6'} months", pad, y + 12, 15, "600"))
    top = y + 26

    # calendar columns run Sunday to Saturday
    first = dates[-1] - dt.timedelta(days=dates[-1].isoweekday() % 7 + 7 * (week_count - 1))
    weeks = [[first + dt.timedelta(days=7 * k + m) for m in range(7)] for k in range(week_count)]
    step = (w - 2 * pad + 3) / len(weeks)
    size = step - 3
    ramp = ["#1c4738", "#2f8a5b", "#8ccf4d", YELLOW, ORANGE]
    active = sorted(c for d, c in history.items() if c and d >= first)
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)] if active else [1, 1, 1]
    for i, week in enumerate(weeks):
        cells = []
        for row, d in enumerate(week):
            if d > dates[-1]:
                continue
            c = history.get(d, 0)
            level = 0 if not c else 1 + sum(c >= q for q in cuts)
            cells.append(f'<rect x="{n(pad + i * step)}" y="{n(top + row * step)}" width="{n(size)}" height="{n(size)}" '
                         f'rx="{n(size * .25)}" fill="{ramp[level]}"/>')
        b.append(f'<g class="w" style="animation-delay:{i * 2.6 / len(weeks):.2f}s">{"".join(cells)}</g>')
    h = top + 7 * step + 22
    svg(name, w, h, "GitHub activity: " + ", ".join(f"{' '.join(filter(None, (v, u, t)))} ({d})" for v, u, t, d in stats), css, panel(w, h, "#12352a", "#12352a") + "".join(b))


def build_activity():
    history = fetch_days()
    activity("activity.svg", 880, history, 53, 4)
    activity("activity-mobile.svg", 440, history, 26, 2)


# ---------- profile views ----------

def fetch_views():
    """Current count from the komarev badge, or None so the last graphic is kept."""
    try:
        req = urllib.request.Request(f"https://komarev.com/ghpvc/?username={USER}", headers={"User-Agent": "readme-build"})
        with urllib.request.urlopen(req, timeout=30) as r:
            found = re.findall(r">\s*([\d,]+)\s*</text>", r.read().decode())
        return int(found[-1].replace(",", "")) if found else None
    except OSError as e:
        print(f"profile views not refreshed: {e}")
        return None


def views(name, w, count):
    """Watching eyes and a counter whose digits roll up to the number."""
    mobile = w < 600
    h, dw, dh = (250 if mobile else 160), (60 if mobile else 66), 84
    digits = str(count)
    if mobile:
        dw = min(dw, (w - 52) / len(digits) - 6)
    css = """.p{animation:p 7s ease-in-out infinite}@keyframes p{0%,20%,100%{transform:none}30%,50%{transform:translateX(13px)}60%,82%{transform:translateX(-13px)}}"""
    b = ['<path d="M34 80q48-56 96 0q-48 56-96 0z" fill="none" stroke="#ffd479" stroke-width="5" stroke-linejoin="round"/>'
         '<g class="p"><circle cx="82" cy="80" r="17" fill="#ffd479"/><circle cx="82" cy="80" r="7" fill="#17375e"/></g>']
    tx = 156
    b.append(text("Profile visits so far", tx, 78, 21 if not mobile else 19, "800"))
    b.append(text(f"as of {day(dt.date.today())}", tx, 104, 14, "400", "#d3e0ef"))
    total = len(digits) * (dw + 6) - 6
    x, y = ((w - total) / 2, 142) if mobile else (w - 34 - total, (h - dh) / 2)
    defs = ""
    for i, c in enumerate(digits):
        roll = int(c) + 10  # one full turn, then up to the digit
        css += (f".d{i}{{animation:d{i} 8s cubic-bezier(.3,0,.1,1) infinite;animation-delay:{-5 + i * .18:.2f}s}}"
                f"@keyframes d{i}{{0%{{transform:translateY({roll * dh}px)}}32%,100%{{transform:none}}}}")
        defs += f'<clipPath id="v{i}"><rect x="{n(x)}" y="{n(y)}" width="{n(dw)}" height="{dh}" rx="12"/></clipPath>'
        strip = "".join(text(str((int(c) - m) % 10), x + dw / 2, y + 60 - m * dh, 50, "800", "#ffd479", "middle")
                        for m in range(roll + 1))
        b.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(dw)}" height="{dh}" rx="12" fill="#0f2746"/>'
                 f'<g clip-path="url(#v{i})"><g class="d{i}">{strip}</g></g>')
        x += dw + 6
    svg(name, w, h, f"{count:,} profile views", css, panel(w, h, "#17375e", "#17375e") + "".join(b), defs)


def build_views():
    count = fetch_views()
    if count is not None:
        views("views.svg", 880, count)
        views("views-mobile.svg", 440, count)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if "activity" not in sys.argv[1:]:
        hero("hero.svg", 880, 412, 80, 40, 158, 20, 432, 0)
        hero("hero-mobile.svg", 440, 726, 80, 26, 140, 20, 0, 326)
        for i, b in enumerate([("portfolio", "Portfolio", "#e8674a", "#a33d25", INK), ("linkedin", "LinkedIn", "#17508a", "#0c3056", WHITE),
                               ("leetcode", "LeetCode", "#e8b04a", "#a87616", INK), ("x", "Twitter / X", "#0b6b45", "#064029", WHITE),
                               ("email", "Email", "#8c2148", "#56112b", WHITE)]):
            button(*b, i * .6)
        about("about.svg", 880, 24)
        about("about-mobile.svg", 440, 21)
        paper("paper.svg", 880)
        paper("paper-mobile.svg", 440)
        for i, c in enumerate(CARDS):
            card(*c, flip=i % 2 == 1)
            card(*c, flip=False, mobile=True)
        for t in TITLES:
            title(*t, mobile=False)
            title(*t, mobile=True)
        stack("stack.svg", 880, 140)
        stack("stack-mobile.svg", 440, 0)
    build_activity()
    build_views()
