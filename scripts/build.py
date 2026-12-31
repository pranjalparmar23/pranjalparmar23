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


def big_word(word, x, y, size, first):
    """Sticker letters: coloured face, thick outline and a solid drop, each hopping in turn."""
    faces = ("#ffffff", "#ffe45c", "#8fe3ff", "#ffb3d1", "#a5f0c0")
    out = []
    k = max(size / 84, .42)
    for i, c in enumerate(word):
        if c == " ":
            x += size * .34
            continue
        d = next(glyph_paths(c, x, y, size, "800"))
        drop = "".join(f'<path d="{d}" transform="translate({n(m * k)} {n(m * k)})"/>' for m in (3, 6))
        out.append(f'<g class="q" style="animation-delay:{(first + i) * .11 - 2:.2f}s">'
                   f'<g fill="{INK}" stroke="{INK}" stroke-width="{n(7 * k)}" stroke-linejoin="round"><path d="{d}"/>{drop}</g>'
                   f'<path d="{d}" fill="{faces[(first + i) % len(faces)]}"/></g>')
        x += width(c, size, "800") + 5 * k
    return "".join(out)


def big_width(word, size):
    k = max(size / 84, .42)
    return sum(size * .34 if c == " " else width(c, size, "800") + 5 * k for c in word)


STICKER_CSS = """.q{transform-box:fill-box;transform-origin:50% 100%;animation:q 3.6s ease-in-out infinite}
@keyframes q{0%,38%,100%{transform:none}6%{transform:scale(1.12,.84)}15%{transform:translateY(-12%) scale(.96,1.04) rotate(-5deg)}25%{transform:scale(1.08,.9)}31%{transform:translateY(-6%)}}
.ray{animation:ray 40s linear infinite}@keyframes ray{to{transform:rotate(360deg)}}
.o{transform-box:fill-box;transform-origin:center;animation:o 5s ease-in-out infinite alternate}
@keyframes o{from{transform:translateY(-6px) rotate(-25deg)}to{transform:translateY(6px) rotate(35deg)}}
"""


def sunburst(cx, cy, w, h, color, opacity, r=18):
    """Turning rays clipped to a panel."""
    rays = "".join(f'<path d="M0 0L-55 -900H55Z" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return (f'<clipPath id="sb"><rect width="{n(w)}" height="{n(h)}" rx="{r}"/></clipPath><g clip-path="url(#sb)">'
            f'<g transform="translate({n(cx)} {n(cy)})"><g class="ray" fill="{color}" fill-opacity="{opacity}">{rays}</g></g></g>')


def floaters(spots):
    """Small outlined shapes: (x, y, colour) each."""
    kinds = ('<circle r="8" fill="none" stroke="{c}" stroke-width="5"/>',
             '<path d="M-9 0H9M0-9V9" stroke="{c}" stroke-width="6" stroke-linecap="round"/>',
             '<path d="M0-10L10 8H-10Z" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>',
             '<rect x="-7" y="-7" width="14" height="14" rx="3" fill="{c}"/>')
    return "".join(f'<g transform="translate({n(x)} {n(y)})"><g class="o" style="animation-delay:-{i * 1.7:.1f}s">'
                   f'{kinds[i % 4].replace("{c}", c)}</g></g>' for i, (x, y, c) in enumerate(spots))


def waving_hand(x, y):
    fingers = "".join(f'<path d="M{a} 17V{b}"/>' for a, b in ((8, 7), (14, 4), (20, 5), (26, 9)))
    shape = f'{fingers}<path d="M8 17h18v5a7 7 0 0 1-7 7h-4a8 8 0 0 1-7-5L2 17"/>'
    return (f'<g transform="translate({n(x)} {n(y)})"><g class="hi" stroke-linecap="round" stroke-linejoin="round">'
            f'<g fill="{INK}" stroke="{INK}" stroke-width="9">{shape}</g>'
            f'<g fill="{YELLOW}" stroke="{YELLOW}" stroke-width="4.5">{shape}</g></g></g>')


def backdrop(cx, cy, w, h):
    """Slow sunburst behind the graph, plus a few floating shapes."""
    rays = "".join(f'<path d="M0 0L-55 -900H55Z" transform="rotate({a})"/>' for a in range(0, 360, 30))
    shapes = [(*((.47, .12) if w > 600 else (.6, .06)), '<circle r="10" fill="none" stroke="#c2255c" stroke-width="6"/>'),
              (.95, .9, '<path d="M-11 0H11M0-11V11" stroke="#1f6fc4" stroke-width="7" stroke-linecap="round"/>'),
              (.93, .09, '<path d="M0-13L13 10H-13Z" fill="#7b3a8c" stroke="#7b3a8c" stroke-width="4" stroke-linejoin="round"/>'),
              (*((.55, .93) if w > 600 else (.1, .94)), '<rect x="-9" y="-9" width="18" height="18" rx="4" fill="#12805a"/>')]
    floats = "".join(f'<g transform="translate({n(w * fx)} {n(h * fy)})"><g class="o" style="animation-delay:-{i * 1.7:.1f}s">{d}</g></g>'
                     for i, (fx, fy, d) in enumerate(shapes))
    return (f'<g transform="translate({cx} {cy})"><g class="ray" fill="{YELLOW}" fill-opacity=".28">{rays}</g></g>{floats}')


def hero(name, w, h, name_size, tx, ty, role_size, cols, rows):
    cycle, slot = 13.5, 4.5  # negative delays below keep the first frame from being blank
    css = f"""
.t{{animation:type {cycle}s linear infinite both}}
@keyframes type{{0%{{opacity:0;transform:translateY(7px)}}1.8%{{opacity:1;transform:none}}
31%{{opacity:1;transform:none}}32.5%,100%{{opacity:0;transform:translateY(-5px)}}}}
.e{{stroke-dasharray:22 200;stroke-dashoffset:22;animation:run 4s linear infinite both}}
@keyframes run{{0%{{stroke-dashoffset:22}}20%,100%{{stroke-dashoffset:-100}}}}
.n{{opacity:0;animation:lit 4s ease-out infinite both}}
@keyframes lit{{0%{{opacity:0}}4%{{opacity:1}}32%,100%{{opacity:0}}}}
.b{{animation:drift 14s ease-in-out infinite alternate}}
@keyframes drift{{to{{transform:translate(-60px,40px)}}}}
.q{{transform-box:fill-box;transform-origin:50% 100%;animation:q 3.6s ease-in-out infinite}}
@keyframes q{{0%,38%,100%{{transform:none}}6%{{transform:scale(1.12,.84)}}15%{{transform:translateY(-9px) scale(.96,1.04) rotate(-5deg)}}25%{{transform:scale(1.08,.9)}}31%{{transform:translateY(-5px)}}}}
.ray{{animation:ray 40s linear infinite}}@keyframes ray{{to{{transform:rotate(360deg)}}}}
.o{{transform-box:fill-box;transform-origin:center;animation:o 5s ease-in-out infinite alternate}}
@keyframes o{{from{{transform:translateY(-9px) rotate(-25deg)}}to{{transform:translateY(9px) rotate(35deg)}}}}
.hi{{transform-box:fill-box;transform-origin:60% 100%;animation:hi 2.6s ease-in-out infinite}}
@keyframes hi{{0%,60%,100%{{transform:none}}10%,30%,50%{{transform:rotate(20deg)}}20%,40%{{transform:rotate(-12deg)}}}}
"""
    defs = (f'<radialGradient id="glow"><stop stop-color="{YELLOW}" stop-opacity=".85"/>'
            f'<stop offset="1" stop-color="{YELLOW}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>')
    b = [panel(w, h, ORANGE, ORANGE), f'<g clip-path="url(#c)"><circle class="b" cx="{w * .8}" cy="{h * .35}" r="{h * .8}" '
                      f'fill="url(#glow)"/></g>']
    b.append(f'<g clip-path="url(#c)">{backdrop(cols[1], rows[1], w, h)}</g>')
    b.append(text("Hi, I'm", tx, ty - name_size * 1.08, 24, "800", INK))
    b.append(waving_hand(tx + width("Hi, I'm", 24, "800") + 12, ty - name_size * 1.08 - 24))
    b.append(big_word("Pranjal", tx, ty, name_size, 0) + big_word("Parmar", tx, ty + name_size * 1.04, name_size, 7))
    ry = ty + name_size * 1.04 + 58
    for i, p in enumerate(PHRASES):
        for j, d in enumerate(glyph_paths(p, tx, ry, role_size, "600")):
            hidden = ' opacity="0"' if i else ""
            b.append(f'<path class="t" fill="{INK}"{hidden} style="animation-delay:{i * slot + j * .035 - 1.6:.2f}s" d="{d}"/>')
    ny = ry + role_size * 2.1
    for line in ("I build agents that plan, use tools and", "check their work, and the apps around them."):
        b.append(text(line, tx, ny, role_size * .74, "400", "#4a1c0a"))
        ny += role_size * 1.2

    # Agent graph: a planner fans work out, the answers come back together
    pw, ph = 88, 36
    mid = rows[1]
    agents = [("Research", rows[0]), ("Code", rows[1]), ("Review", rows[2])]
    edges, pulses = [], []
    for i, (_, y) in enumerate(agents):
        for x1, y1, x2, y2, delay in (
                (cols[0] + pw / 2, mid, cols[1] - pw / 2, y, .25 + i * .3),
                (cols[1] + pw / 2, y, cols[2] - pw / 2, mid, 1.7 + i * .3)):
            m = (x1 + x2) / 2
            d = f"M{n(x1)} {n(y1)}C{n(m)} {n(y1)} {n(m)} {n(y2)} {n(x2)} {n(y2)}"
            edges.append(f'<path d="{d}" stroke="{INK}" stroke-opacity=".35" stroke-width="1.5"/>')
            pulses.append(f'<path class="e" pathLength="100" d="{d}" stroke="{INK}" stroke-width="3" '
                          f'style="animation-delay:{delay - .9:.2f}s"/>')
    b.append(f'<g fill="none">{"".join(edges + pulses)}</g>')
    nodes = [("Planner", cols[0], mid, 0)] + [(t, cols[1], y, 1.05 + i * .3) for i, (t, y) in enumerate(agents)]
    nodes.append(("Answer", cols[2], mid, 2.6))
    for (t, x, y, delay), color in zip(nodes, ("#ffe45c", "#7fe0a7", "#8fd0ff", "#ffb3d1", "#ffffff")):
        r = f'x="{n(x - pw / 2)}" y="{n(y - ph / 2)}" width="{pw}" height="{ph}" rx="10"'
        b.append(f'<rect {r} fill="#ffe3d3" stroke="{INK}" stroke-opacity=".35"/>'
                 f'<rect class="n" {r} fill="{color}" stroke="{INK}" stroke-width="2" '
                 f'style="animation-delay:{delay - .9:.2f}s"/>')
        b.append(text(t, x, y + 4.5, 13, "600", INK, "middle"))
    svg(name, w, h, "Pranjal Parmar, AI Engineer and Frontend Developer", css, "".join(b), defs)


# ---------- link buttons ----------

def button(slug, label, fill, ink, delay):
    w, h = width(label, 15, "800") + 40, 54
    css = """.j{animation:j 3.6s ease-in-out infinite}
@keyframes j{0%,30%,100%{transform:none}10%{transform:translateY(-6px) rotate(-2deg)}20%{transform:translateY(2px)}}"""
    body = (f'<g class="j" style="animation-delay:{delay - 2:.2f}s"><rect x="6" y="11" width="{n(w - 8)}" height="38" rx="12" fill="{INK}"/>'
            f'<rect x="2" y="8" width="{n(w - 8)}" height="37" rx="12" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
            + text(label, (w - 4) / 2, 32, 15, "800", ink, "middle") + "</g>")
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
     art_interview, Pal("#b42335", "#8f1828", "#d35c6b", "#ffc46b", "#ffc46b", "#ffe9a8")),
    ('junior-guidance', 'Junior Guidance',
     'An article hub where seniors share what the industry expects, for students and junior developers.',
     '2 sides', 'seniors write, juniors learn', ['Angular', 'Java', 'Spring Boot', 'MySQL'],
     art_articles, Pal("#ffc53d", "#fff6dc", "#d99a12", "#d9480f", "#0b6b45", "#1f5fbf", "#2b1d00", "#2b1d00")),
    ('steel', 'Steel Defect Detection',
     'Checks pictures of steel, tells you if the surface is defective and marks where. Trained on 12,997 images.',
     '88%', 'accuracy with ResNet50', ['ResNet50', 'CNN', 'Django', 'Streamlit'],
     art_steel, Pal("#36424e", "#2a343e", "#5b6b7a", "#ff8a3d", "#ff8a3d", "#ffe45c")),
    ('brain-tumor', 'Brain Tumor Detection',
     'Sign up, upload an MRI scan and a CNN model checks it for a brain tumor, all from one website.',
     '98.25%', 'accuracy on test scans', ['TensorFlow', 'CNN', 'Flask', 'MERN'],
     art_brain, Pal("#6d2a7a", "#541d5f", "#9b5ba8", "#ff9ed2", "#ffc9e6", "#ffe066")),
    ('doctalk', 'docTalk',
     'Patients find a doctor, see who is available and book a visit. Doctors get an account of their own.',
     '4 of 6', 'stages complete', ['React', 'Node.js', 'MongoDB', 'Tailwind CSS'],
     art_doctor, Pal("#0f62ac", "#0c4f8c", "#4f93cf", "#ffb199", "#ffb199", "#ffe066")),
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
    y = 192 if mobile else 54
    size = 42 if big_width(title, 42) < tw - 60 else 34
    t, line, first = [], "", 0
    y += size * .5
    for word in title.split() + [None]:
        trial = f"{line} {word}".strip()
        if word is None or big_width(trial, size) > tw - 60:
            t.append(big_word(line, tx, y, size, first))
            first += len(line)
            line = word
            y += size * 1.1
        else:
            line = trial
    y += 2 if size == 42 else 4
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
    ax, ay = (15, 14) if mobile else (460 if flip else 14, (h - 144) / 2)
    ac = w - 34 if mobile or not flip else 434
    # the arrow sits level with the title, at the end of the text column
    ty = 183 if mobile else 45
    svg(f"project-{slug}{'-mobile' if mobile else ''}.svg", w, h, f"{title}: {about}", css + ARROW_CSS + STICKER_CSS,
        panel(w, h, p.bg, p.bg) + sunburst(ax + 205, ay + 72, w, h, p.a if p.ink == WHITE else "#ffffff", .13 if p.ink == WHITE else .35) + f'<g transform="translate({n(ax)} {n(ay)})">{body}</g>' + "".join(t)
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
    css += STICKER_CSS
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
    tiles = [("350+", "DSA problems solved", "#ffd23f"), ("6", "projects with case studies", "#ffb3d1")]
    for i, (v, label, color) in enumerate(tiles):
        x0, y0 = pad + (i % cols) * (tw + gap), y + (i // cols) * (th + gap)
        b.append(f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(tw)}" height="{th}" rx="14" fill="{color}"/>')
        b.append(big_word(v, x0 + 18, y0 + th / 2 + 6, 42, i * 4) + text(label, x0 + 18, y0 + th / 2 + 32, 13.5, "600", INK))
        rx, ry = x0 + tw - 18, y0 + (20 if cols == 2 else 14)
        if i == 0:  # sorting bars
            for m, bh in enumerate((16, 30, 22, 40, 28)):
                b.append(f'<rect class="b" x="{n(rx - 58 + m * 12)}" y="{n(ry + 42 - bh)}" width="8" height="{bh}" rx="2" '
                         f'fill="{INK}" style="animation-delay:-{m * .7:.1f}s"/>')
        else:  # one block per project
            for m, c in enumerate(("#0b6b45", "#b42335", "#36424e", "#6d2a7a", "#d97706", "#0f62ac")):
                b.append(f'<rect class="k" x="{n(rx - 58 + m % 3 * 20)}" y="{n(ry + m // 3 * 20)}" width="16" height="16" rx="4" '
                         f'fill="{c}" style="animation-delay:-{4.8 - m * .5:.1f}s"/>')
    rows = len(tiles) // cols
    h = y + th * rows + gap * (rows - 1) + pad
    svg(name, w, h, " ".join(t for t, _ in BIO), css, panel(w, h, "#0c6b6e", "#0c6b6e") + sunburst(w * .86, 60, w, h, "#ffffff", .07) + "".join(b))


def paper(name, w):
    css = """.p{animation:p 3.5s ease-in-out infinite alternate both}@keyframes p{to{transform:translateY(62px)}}.au{transform-box:fill-box;transform-origin:center;animation:au 2.4s ease-in-out infinite}@keyframes au{0%,50%,100%{transform:none}12%{transform:scale(1.12) rotate(-4deg)}25%{transform:scale(1.06) rotate(4deg)}}""" + ARROW_CSS + STICKER_CSS
    b = [f'<rect x="30" y="24" width="72" height="92" rx="8" fill="#fff"/>',
         '<path d="M42 42h48M42 54h40M42 66h48M42 78h30" stroke="#e2a7c0" stroke-width="5" stroke-linecap="round"/>',
         '<rect x="42" y="88" width="48" height="18" rx="3" fill="#c2255c"/>',
         f'<path class="p" d="M22 38h88" stroke="{YELLOW}" stroke-width="4" stroke-linecap="round"/>']
    tx, y = 132, 46
    b.append(text("Published at", tx, y - (8 if w > 600 else 13), 14, "600", "#ffe45c") + big_word("ICETS 2025", tx, y + 30, 32, 0))
    pw = width("1st author", 14, "800") + 26
    px, py = (tx + big_width("ICETS 2025", 32) + 18, y + 3) if w > 600 else (tx + width("Published at", 14, "600") + 12, y - 32)
    b.append(f'<g class="au"><rect x="{n(px + 3)}" y="{n(py + 3)}" width="{n(pw)}" height="28" rx="14" fill="{INK}"/>'
             f'<rect x="{n(px)}" y="{n(py)}" width="{n(pw)}" height="28" rx="14" fill="#ffe45c" stroke="{INK}" stroke-width="2.5"/>'
             + text("1st author", px + 13, py + 19, 14, "800", INK) + "</g>")
    y += 66
    size = 20 if w > 600 else 16
    for line in wrap("Automated Detection of Steel Manufacturing Defects Using Machine Learning Techniques", size, "600",
                     w - tx - (80 if w > 600 else 24)):
        b.append(text(line, tx, y, size, "600"))
        y += size * 1.4
    h = max(140, y + 14)
    b.append(arrow(w - 44, h / 2 if w > 600 else 41, YELLOW, INK))
    svg(name, w, h, "Published at ICETS 2025, 1st author: Automated Detection of Steel Manufacturing Defects", css,
        panel(w, h, "#c2255c", "#c2255c") + sunburst(66, 70, w, h, "#ffb3d1", .16) + "".join(b))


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
    css, defs, b, y = STICKER_CSS, "", [], 26
    left = pad + label_w
    for k, (group, items) in enumerate(STACK):
        if label_w:
            b.append(big_word(group, pad, y + 31, 20, k * 3))
        else:
            b.append(big_word(group, pad, y + 12, 20, k * 3))
            y += 26
        x, chips = 0, []
        for m, (t, color) in enumerate(items):
            cw = width(t, fs, "600") + 36
            chips.append(f'<g class="h" style="animation-delay:-{m * .35:.2f}s"><rect x="{n(x)}" y="{y}" width="{n(cw)}" '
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
    css += ".h{animation:h 2.1s ease-in-out infinite alternate}@keyframes h{from{transform:translateY(-4px)}to{transform:translateY(4px)}}"
    defs += (f'<linearGradient id="f"><stop stop-color="{fill}"/><stop offset="1" stop-color="{fill}" stop-opacity="0"/>'
             f'</linearGradient>')
    fades = (f'<rect x="{left}" y="8" width="36" height="{h - 16}" fill="url(#f)"/>' if label_w else "")
    svg(name, w, h, "Tech stack: " + "; ".join(f"{g}: {', '.join(t for t, _ in i)}" for g, i in STACK), css,
        panel(w, h, fill, LINE) + "".join(b) + fades, defs)


# ---------- section titles ----------

TITLES = [("About me", "#0f8a8d", "#7be0e0"), ("Projects", "#7b3a8c", "#ffb3d1"), ("Tech stack", "#1f6fc4", "#9ad4ff"),
          ("GitHub activity", "#12805a", "#b6f0a0"), ("Profile views", "#c2255c", "#ffc46b")]


def title(label, bg, ray, mobile):
    """Section banner in the same style as the name."""
    w, h, size = (440, 92, 44) if mobile else (880, 124, 66)
    size = min(size, size * (w - 90) / big_width(label, size))
    x = (w - big_width(label, size)) / 2
    side = max(x / 2, 20)
    spots = [(side, h * .3, "#ffe45c"), (w - side, h * .66, "#ffffff")]
    if not mobile:
        spots += [(side * .45, h * .74, "#ffb3d1"), (w - side * .5, h * .26, "#8fe3ff")]
    svg(f"title-{label.lower().replace(' ', '-')}{'-mobile' if mobile else ''}.svg", w, h, label, STICKER_CSS,
        panel(w, h, bg, bg) + sunburst(w / 2, h / 2, w, h, ray, .2) + floaters(spots)
        + big_word(label, x, h / 2 + size * .33, size, 0))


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
""" + STICKER_CSS + """.yr{transform-origin:left;animation:yr 7s cubic-bezier(.2,.8,.2,1) infinite}@keyframes yr{0%{transform:scaleX(0)}18%,100%{transform:none}}
.sq{animation:sq 2.7s ease-in-out infinite}@keyframes sq{0%,60%,100%{opacity:.25}20%{opacity:1}}
.fl{transform-origin:50% 100%;animation:fl .9s ease-in-out infinite alternate}
@keyframes fl{0%{transform:scale(1,.9) skewX(-5deg)}50%{transform:scale(.93,1.08) skewX(3deg)}100%{transform:scale(1.05,.95) skewX(6deg)}}
.tr{transform-origin:50% 100%;animation:tr 2.4s ease-in-out infinite}
@keyframes tr{0%,50%,100%{transform:none}10%{transform:translateY(-6px) rotate(-10deg)}22%{transform:translateY(-6px) rotate(10deg)}34%{transform:rotate(-4deg)}}
.bo{transform-origin:center;animation:bo 1.8s ease-out infinite}
@keyframes bo{0%,40%,100%{transform:scale(1)}8%{transform:scale(1.28) rotate(-8deg)}16%{transform:scale(.95)}24%{transform:scale(1.15) rotate(6deg)}}"""
    icons = [  # drawn in a 40 x 40 box
        "".join(f'<rect class="sq" x="{c * 14}" y="{r * 14}" width="11" height="11" rx="3" fill="#12805a" '
                f'style="animation-delay:-{(r + c) * .3:.1f}s"/>' for r in range(3) for c in range(3)),
        '<path class="i fl" d="M20 0c3 9 14 13 14 25a14 14 0 0 1-28 0c0-6 3-9 5-13 1 4 3 5 5 6 1-7 0-12 4-18z" fill="#c2255c"/>'
        '<path class="i fl" style="animation-delay:-.4s" d="M20 19c2 5 7 7 7 12a7 7 0 0 1-14 0c0-5 5-7 7-12z" fill="#ffe45c"/>',
        '<g class="i tr"><path d="M9 5H2c0 9 4 12 9 13M31 5h7c0 9-4 12-9 13" fill="none" stroke="#7b3a8c" stroke-width="3.5"/>'
        '<path d="M8 1h24v11c0 9-5 13-12 13S8 21 8 12z" fill="#7b3a8c"/><path d="M17 24h6v8h7v6H10v-6h7z" fill="#7b3a8c"/>'
        '<path d="M20 5l2.2 4.6 5 .6-3.700 3.400 1 5L20 16.200l-4.500 2.400 1-5-3.700-3.400 5-.6z" fill="#ffe45c"/></g>',
        '<path class="i bo" d="M24 0L5 23h12l-4 17 21-25H21z" fill="#1f4fbf"/>']
    b, pad, gap, th = [], 26, 12, 136
    tw = (w - 2 * pad - gap * (per_row - 1)) / per_row
    for i, (v, unit, label, when) in enumerate(stats):
        x, y = pad + (i % per_row) * (tw + gap), pad + (i // per_row) * (th + gap)
        color = ("#ffd23f", "#ff9a5c", "#ffb3d1", "#9ad4ff")[i]
        b.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(tw)}" height="{th}" rx="16" fill="{color}"/>'
                 f'<g transform="translate({n(x + tw - 56)} {n(y + 16)})">{icons[i]}</g>')
        vs = min(44, 44 * (tw - 84) / big_width(v, 44))  # long totals shrink to clear the icon
        b.append(big_word(v, x + 16, y + 54, vs, i * 3))
        if unit:
            b.append(text(unit, x + 22 + big_width(v, vs), y + 54, 16, "800", INK))
        b.append(text(label, x + 16, y + 80, 15.5, "600", INK))
        b.append(f'<rect x="{n(x + 12)}" y="{n(y + 95)}" width="{n(width(when, 12.5, "600") + 20)}" height="27" rx="13.5" fill="{INK}"/>'
                 + text(when, x + 22, y + 113, 12.5, "600", color))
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
    css = """.p{animation:p 6s ease-in-out infinite}
@keyframes p{0%,18%,100%{transform:translate(0,0)}24%,42%{transform:translate(13px,5px)}50%,66%{transform:translate(-13px,3px)}74%,88%{transform:translate(6px,-9px)}}
.l{transform-box:fill-box;transform-origin:center;animation:l 6s linear infinite}
@keyframes l{0%,45%,49%,91%,95%,100%{transform:scaleY(1)}47%,93%{transform:scaleY(.06)}}""" + STICKER_CSS
    b = []
    for x in (76, 152):
        b.append(f'<g class="l"><ellipse cx="{x}" cy="80" rx="33" ry="42" fill="#fff" stroke="{INK}" stroke-width="4"/>'
                 f'<g class="p"><circle cx="{x}" cy="80" r="15" fill="{INK}"/><circle cx="{x + 5}" cy="74" r="5" fill="#fff"/></g></g>')
    tx = 212
    b.append(big_word("Views", tx, 88, 52, 0))
    b.append(text(f"as of {day(dt.date.today())}", tx, 118, 14, "600", INK))
    total = len(digits) * (dw + 6) - 6
    x, y = ((w - total) / 2, 142) if mobile else (w - 34 - total, (h - dh) / 2)
    defs = ""
    tiles = ("#c2255c", "#1f6fc4", "#12805a", "#b42335", "#7b3a8c", "#0c6b6e")
    for i, c in enumerate(digits):
        roll = int(c) + 10  # one full turn, then up to the digit
        css += (f".d{i}{{animation:d{i} 8s cubic-bezier(.3,0,.1,1) infinite;animation-delay:{-5 + i * .18:.2f}s}}"
                f"@keyframes d{i}{{0%{{transform:translateY({roll * dh}px)}}32%,100%{{transform:none}}}}")
        defs += f'<clipPath id="v{i}"><rect x="{n(x)}" y="{n(y)}" width="{n(dw)}" height="{dh}" rx="12"/></clipPath>'
        strip = "".join(text(str((int(c) - m) % 10), x + dw / 2, y + 60 - m * dh, 50, "800", WHITE, "middle")
                        for m in range(roll + 1))
        b.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(dw)}" height="{dh}" rx="12" fill="{tiles[i % len(tiles)]}"/>'
                 f'<g clip-path="url(#v{i})"><g class="d{i}">{strip}</g></g>')
        x += dw + 6
    svg(name, w, h, f"{count:,} profile views", css, panel(w, h, "#ffc53d", "#ffc53d") + sunburst(114, 80, w, h, "#ffffff", .3) + "".join(b), defs)


def build_views():
    count = fetch_views()
    if count is not None:
        views("views.svg", 880, count)
        views("views-mobile.svg", 440, count)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if "activity" not in sys.argv[1:]:
        hero("hero.svg", 880, 412, 84, 40, 154, 21, (522, 667, 812), (116, 206, 296))
        hero("hero-mobile.svg", 440, 602, 84, 26, 146, 21, (74, 220, 366), (434, 494, 554))
        for i, b in enumerate([("portfolio", "Portfolio", ORANGE, INK), ("linkedin", "LinkedIn", "#0a66c2", WHITE),
                               ("leetcode", "LeetCode", "#ffc53d", INK), ("x", "Twitter / X", "#0b6b45", WHITE),
                               ("email", "Email", "#b42335", WHITE)]):
            button(*b, i * .35)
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
