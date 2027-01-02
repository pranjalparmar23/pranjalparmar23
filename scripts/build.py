"""Builds the animated SVGs used by the profile README.

    python scripts/build.py            rebuild everything
    python scripts/build.py activity   only the contribution graph, pull requests and view count (daily workflow)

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


INK2, FOREST, CREAM, LEAF, GOLD, GREEN = "#0b1f17", "#0d3f2b", "#eef6ef", "#3ddc84", "#ffd479", "#8be0b4"
TYPE, TYPE_DARK = "#4ade80", "#12703a"  # typed letters on dark and on cream panels
SCREEN, RULE = "#06130d", "#1e4031"  # editor background and hairlines
CW = .6  # every JetBrains Mono character is 0.6 em wide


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


CODE = [("while not solved:", 0, "#b8e04a"), ("plan()", 1, "#ffd479"), ("build()", 1, "#ffd479"), ("test()", 1, "#ffd479"),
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
"""
    b = ['<circle cx="220" cy="176" r="168" fill="#2fbf71" fill-opacity=".16"/><circle cx="220" cy="176" r="124" fill="#2fbf71" fill-opacity=".14"/>']
    # desk and what stands on it
    b.append('<rect x="8" y="296" width="424" height="13" rx="4" fill="#d98a5b"/><path d="M34 309v110M406 309v110" stroke="#a9623d" stroke-width="10"/>')
    b.append('<path d="M196 252h48l6 44h-60z" fill="#04100b"/>')
    b.append('<path d="M46 268c-20-10-24-34-20-50 14 8 24 24 22 46M50 266c-4-24 8-44 24-52 4 20-4 42-20 54" fill="#3fa37a"/>'
             '<path d="M32 264h36l-5 32H37z" fill="#f2c14e"/>')
    b.append('<path d="M374 272h28v16a8 8 0 0 1-8 8h-12a8 8 0 0 1-8-8z" fill="#fff"/><path d="M402 276h5a6 6 0 0 1 0 12h-5" fill="none" stroke="#fff" stroke-width="3.5"/>'
             '<path class="stm" d="M383 266c-5-8 5-12 0-22M393 266c-5-8 5-12 0-22" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2.5" stroke-linecap="round"/>')
    # monitor
    b.append('<rect x="40" y="38" width="360" height="218" rx="14" fill="#04100b"/><rect x="48" y="46" width="344" height="202" rx="8" fill="#0a2419"/>'
             '<path d="M246 46v202" stroke="#1d4a36" stroke-width="1.5"/>')
    typing = [(line, 64 + indent * 18, 78 + i * 27) for i, (line, indent, _) in enumerate(CODE)]
    b += [text(line, x, y, 15.5, "600", color) for (line, x, y), (_, _, color) in zip(typing, CODE)]
    extra, covers = letters("m", typing, 15.5, LOOP / 2 / (sum(len(line) for line, _, _ in CODE) + 2), "#0a2419")
    css += extra
    b += covers
    for i, label in enumerate(CHECKS):
        y = 78 + i * 27
        css += appear(f"k{i}", 44 + i * 5, "translateY(4px)")
        b.append(f'<circle cx="269" cy="{y - 5}" r="8.5" fill="none" stroke="#3f7a5e" stroke-width="2"/>'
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
             '<path d="M197 222c-9 26 2 48-9 74-5 14-4 30 2 42M220 214c-4 34 4 62-2 92-2 12 0 24 2 34M243 224c8 28-2 46 7 72 5 14 4 28-1 40" fill="none" stroke="#3c4a3c" stroke-width="2.5" stroke-linecap="round"/>'
             '<path d="M175 250c-4-40 16-62 45-62s49 22 45 62" fill="none" stroke="#f2c14e" stroke-width="7"/>'
             '<rect x="165" y="238" width="17" height="36" rx="8.5" fill="#f2c14e"/><rect x="258" y="238" width="17" height="36" rx="8.5" fill="#f2c14e"/></g>')
    b.append('<path d="M150 440v-42c0-14 10-22 24-22h92c14 0 24 8 24 22v42z" fill="#1f7a4d"/>')
    return css, "".join(b)


def hero(name, w, h, name_size, tx, ty, role_size, sx, sy):
    cycle, slot = 13.5, 4.5  # negative delays keep the first frame from being blank
    css, scene = coder()
    css += f""".t{{animation:type {cycle}s linear infinite both}}
@keyframes type{{0%{{opacity:0}}1%{{opacity:1}}32.7%{{opacity:1}}33.2%,100%{{opacity:0}}}}
"""
    lines = [("Pranjal", ty), ("Parmar", ty + name_size * 1.04)]
    d = "".join("".join(glyph_paths(t, tx, y, name_size, "800")) for t, y in lines)
    defs = (f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>')
    b = [panel(w, h, "#0d3f2b", "#0d3f2b"), f'<g clip-path="url(#c)"><g transform="translate({sx} {sy})">{scene}</g></g>']
    b.append(text("Hi, I'm", tx, ty - name_size * 1.05, 22, "600", "#ffd479"))
    b.append(f'<path d="{d}" fill="{TYPE}"/>')
    extra, covers = letters("n", [(word, tx, y) for word, y in lines], name_size, .24, "#0d3f2b", TYPE)
    css += extra
    b += covers
    ry = ty + name_size * 1.04 + 56
    for i, phrase in enumerate(PHRASES):
        columns = [c for c, char in enumerate(phrase) if char != " "]
        for j, g in zip(columns, glyph_paths(phrase, tx, ry, role_size, "600")):
            hidden = ' opacity="0"' if i else ""
            b.append(f'<path class="t" fill="#ffd479"{hidden} style="animation-delay:{i * slot + j * .135 - 4.4:.2f}s" d="{g}"/>')
    ny = ry + role_size * 1.95
    for line in ("I build agents that plan, use tools and", "check their work, and the apps around them."):
        b.append(text(line, tx, ny, role_size * .74, "400", "#d8efe0"))
        ny += role_size * 1.2
    svg(name, w, h, "Pranjal Parmar, AI Engineer and Frontend Developer, writing code at her desk until every check passes", css, "".join(b), defs)


# ---------- shared pieces ----------

def letters(prefix, words, size, pace, bg, color=TYPE):
    """Types (word, x, y) items one letter at a time; right after the last letter it starts again from the first.

    A faint copy of each letter stays visible, so the words can always be read. Returns the css and one cover per word.
    """
    slots = sum(len(word) for word, _, _ in words) + 2  # two beats so the last letter is seen
    loop, css, covers, done = slots * pace, "", [], 0
    for i, (word, x, y) in enumerate(words):
        k, m, w = f"{prefix}{i}", len(word), len(word) * size * CW
        a, b = done / slots * 100, (done + m) / slots * 100
        done += m
        steps = f"animation-timing-function:steps({m})"
        before = "" if i == 0 else f"0%,{a - .01:.2f}%{{opacity:0;transform:none}}"
        after = (f"{b:.2f}%,100%{{opacity:1;transform:translateX({n(w)}px)}}" if i == len(words) - 1 else
                 f"{b:.2f}%{{opacity:1;transform:translateX({n(w)}px)}}{b + .01:.2f}%,100%{{opacity:0;transform:translateX({n(w)}px)}}")
        css += (f".v{k}{{transform-box:fill-box;transform-origin:100% 50%;animation:v{k} {loop:.2f}s linear infinite}}"
                f"@keyframes v{k}{{0%,{a:.2f}%{{transform:none;{steps}}}{b:.2f}%,100%{{transform:scaleX(0)}}}}"
                f".c{k}{{animation:c{k} {loop:.2f}s linear infinite}}"
                f"@keyframes c{k}{{{before}{a:.2f}%{{opacity:1;transform:none;{steps}}}{after}}}")
        top, h = y - size * .83, size * 1.06
        covers.append(f'<rect class="v{k}" x="{n(x)}" y="{n(top)}" width="{n(w)}" height="{n(h)}" fill="{bg}" fill-opacity=".74" transform="scale(0)"/>'
                      f'<rect class="c{k}" opacity="0" x="{n(x)}" y="{n(top + 1)}" width="{n(max(2, size * .06))}" height="{n(h - 2)}" fill="{color}"/>')
    return css, covers


GO_CSS = ".go{animation:go 1.8s ease-in-out infinite alternate}@keyframes go{to{transform:translateX(6px)}}"


def go(label, x, y, color):
    end = x + width(label, 14, "600") + 10
    return (text(label, x, y, 14, "600", color) + f'<path class="go" d="M{n(end)} {n(y - 5)}h15m-5-5l5 5-5 5" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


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


# ---------- link buttons ----------

def button(slug, label, fill, side, ink, delay):
    """A keyboard key that gets pressed in turn."""
    w, h = width(label, 15, "600") + 44, 54
    css = """.j{animation:j 6s ease-in-out infinite}@keyframes j{0%,10%,100%{transform:none}3%,6%{transform:translateY(4px)}}"""
    body = (f'<rect x="2" y="9" width="{n(w - 4)}" height="41" rx="8" fill="{side}"/>'
            f'<g class="j" style="animation-delay:{delay - 6:.2f}s"><rect x="2" y="4" width="{n(w - 4)}" height="41" rx="8" fill="{fill}"/>'
            + text(label, w / 2, 30, 15, "600", ink, "middle") + "</g>")
    svg(f"btn-{slug}.svg", w, h, label, css, body)


# ---------- section titles ----------

TITLES = [("About me", "whoami"), ("Projects", "git log --oneline"), ("Freelance", "open chaittalishahh.com"), ("Tech stack", "docker compose up"),
          ("GitHub activity", "git shortlog --since=2022")]


def title(label, command, mobile):
    w, h, size, pad, fs = (440, 64, 27, 26, 11.5) if mobile else (880, 84, 38, 34, 16)
    if mobile:
        command = command.split(" --")[0]  # no room for the options
    line = "$ " + command
    cw = len(line) * fs * CW
    x = w - pad - cw - 6
    base = h / 2 + size * .35
    css, covers = letters("t", [(command, x + fs * 1.2, h / 2 + fs * .35)], fs, .2, FOREST)
    b = (panel(w, h, FOREST, FOREST, 14) + text(label, pad, base, size, "800")
         + text(line, x, h / 2 + fs * .35, fs, "600", GOLD) + "".join(covers))
    svg(f"title-{label.lower().replace(' ', '-')}{'-mobile' if mobile else ''}.svg", w, h, label, css, b)


# ---------- about ----------

BIO = [("I'm an AI Engineer and Frontend Developer at", 0), ("Mphasis.", 1), ("I build", 0), ("multi-agent AI systems", 1),
       ("with LangChain and LangGraph, and", 0), ("full-stack web apps", 1), ("with Azure, React, Python and Docker.", 0)]
SKILLS = ("Azure,", "React,", "Python", "Docker.")
FACTS = [("350+", "DSA problems solved"), ("6", "projects with case studies"), ("1st author", "research paper, ICETS 2025")]


def about(name, w, size):
    """Key phrases get selected one after another, the way text is selected in an editor."""
    css = """.u{transform-box:fill-box;transform-origin:left;animation:u 9s cubic-bezier(.3,0,.1,1) infinite both}
@keyframes u{0%{transform:scaleX(0)}9%,90%{transform:none;opacity:1}96%,100%{transform:none;opacity:0}}"""
    pad = 34 if w > 600 else 26
    marks, words, x, y, lh, k, skills = [], [], pad, 38 + size, size * 1.6, 0, []
    space = width(" ", size, "600")

    def mark(a, b):
        marks.append(f'<rect class="u" x="{n(a - 4)}" y="{n(y - size * .95)}" width="{n(b - a + 8)}" height="{n(size * 1.32)}" rx="4" '
                     f'fill="#b5ebc6" style="animation-delay:{k * .9 - 2:.1f}s"/>')
    for phrase, key in BIO:
        start = None
        for word in phrase.split():
            ww = width(word, size, "600")
            if x + ww > w - pad:
                if key and start is not None:
                    mark(start, x - space)
                start, x, y = None, pad, y + lh
            start = x if start is None else start
            if word in SKILLS:
                words.append(text(word, x, y, size, "800", TYPE_DARK))
                skills.append((word, x, y))
            else:
                words.append(text(word, x, y, size, "600", INK2))
            x += ww + space
        if key:
            mark(start, x - space)
            k += 1
    extra, covers = letters("s", skills, size, .2, CREAM, TYPE_DARK)
    css += extra
    words += covers
    y += 38
    b = []
    if w > 600:
        col = (w - 2 * pad) / 3
        for i, (v, label) in enumerate(FACTS):
            x0 = pad + i * col
            b.append(f'<path d="M{n(x0)} {n(y)}h{n(col - 24)}" stroke="{INK2}" stroke-width="2"/>'
                     + text(v, x0, y + 46, 34, "800", INK2) + text(label, x0, y + 72, 15, "400", "#3f5a4c"))
        h = y + 72 + pad
    else:
        for i, (v, label) in enumerate(FACTS):
            b.append(f'<path d="M{pad} {n(y)}H{w - pad}" stroke="{INK2}" stroke-width="1.5"/>' + text(v, pad, y + 38, 26, "800", INK2)
                     + text(label, w - pad, y + 36, 13, "400", "#3f5a4c", "end"))
            y += 58
        h = y + 8
    svg(name, w, h, " ".join(t for t, _ in BIO), css, panel(w, h, CREAM, CREAM) + "".join(marks + words + b))


# ---------- publication ----------

def scan(x, y, w, h):
    """Steel sheet under inspection: the scan line passes and defects get marked."""
    css = f""".l{{animation:l 6s ease-in-out infinite}}@keyframes l{{0%,100%{{transform:none}}50%{{transform:translateX({n(w - 20)}px)}}}}
.x{{animation:x 6s linear infinite both}}@keyframes x{{0%{{opacity:0}}3%,80%{{opacity:1}}88%,100%{{opacity:0}}}}"""
    b = [f'<clipPath id="st"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#st)">'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7d8791"/>']
    for i in range(int(h / 5)):  # brushed grain
        b.append(f'<path d="M{x + i * 71 % 90} {y + 3 + i * 5}H{x + w - i * 47 % 120}" stroke="#949da6" stroke-opacity="{.35 + i % 3 * .2:.2f}"/>')
    b.append("</g>")
    for i, (fx, fy, d) in enumerate(((.2, .36, "M-14-12l9 9 5 12 14 6"), (.52, .64, "M-5-17q11 9 5 17t8 15"), (.8, .34, "M-15 6l12-7 15-3"))):
        cx, cy = x + w * fx, y + h * fy
        b.append(f'<g transform="translate({n(cx)} {n(cy)})"><path d="{d}" fill="none" stroke="#20262b" stroke-width="2.5" stroke-linecap="round" '
                 f'stroke-linejoin="round"/><rect class="x" x="-25" y="-24" width="50" height="48" fill="none" stroke="{GOLD}" stroke-width="2" '
                 f'style="animation-delay:{fx * 3 - 6:.2f}s"/></g>')
    b.append(f'<path class="l" d="M{x + 10} {y - 6}v{h + 12}" stroke="{LEAF}" stroke-width="2.5"/>')
    return css, "".join(b)


def paper(name, w):
    wide = w > 600
    tx, tw = 34 if wide else 26, 470 if wide else 388
    size = 23 if wide else 20
    b, y = [text("ICETS 2025", tx, 52, 17, "800", GOLD)], 52
    bx = tx + width("ICETS 2025", 17, "800") + 14
    b.append(f'<rect x="{n(bx)}" y="34" width="{n(width("1st author", 14, "800") + 20)}" height="26" rx="4" fill="{GOLD}"/>'
             + text("1st author", bx + 10, 52, 14, "800", INK2))
    y += 42
    for line in wrap("Automated Detection of Steel Manufacturing Defects Using Machine Learning Techniques", size, "600", tw):
        b.append(text(line, tx, y, size, "600"))
        y += size * 1.38
    y += 14
    b.append(go("About the paper", tx, y, LEAF))
    h = y + 34
    if wide:
        css, art = scan(548, 34, 298, h - 68)
    else:
        css, art = scan(26, h, 388, 120)
        h += 146
    svg(name, w, h, "Published at ICETS 2025, 1st author: Automated Detection of Steel Manufacturing Defects", css + GO_CSS,
        panel(w, h, INK2, INK2) + "".join(b) + art)


# ---------- projects ----------

# Code is quoted from the public repositories. Projects without one show results or stages from their case study.
CARDS = [
    ("nomadfinance", "NomadFinance",
     "A multilingual AI safety net for migrant workers. It checks contracts against local labor law, shows the true cost of sending money home and flags scams.",
     "2026", "Google Cloud AI Builder Cup", ["React", "FastAPI", "Gemini", "Firestore", "Cloud Run"], FOREST,
     "Contract Shield", "steps", [("Read the contract", 1), ("Detect language, country and type of job", 1), ("Compare each clause with labor law", 1),
                                  ("Translate the risky clauses", 1), ("Flagged: employer keeps the passport", 2)]),
    ("air-mipp", "AIR-MIPP",
     "Candidates get resume scoring, skill-gap analysis and voice mock interviews. Recruiters get job analysis and ranked candidates.",
     "9 of 14", "phases complete", ["LangGraph", "LangChain", "FastAPI", "React"], INK2,
     "recruiter_graph.py", "code", """jd, candidate = await asyncio.gather(
    self.service.get_jd_data(jd_id, user_id),
    self.service.load_candidate(candidate_id),
)
match = await self.matcher.compute_match(
    candidate["resume_data"],
    jd["parsed_data"],
    role_family=jd.get("role_family"),
)
return jd, candidate, match"""),
    ("junior-guidance", "Junior Guidance",
     "An article hub where seniors share what the industry expects, for students and junior developers.",
     "2 sides", "seniors write, juniors learn", ["Angular", "Java", "Spring Boot", "MySQL"], CREAM,
     "JwtAuthFilter.java", "code", """if(allowedEndPoints.contains(request.getRequestURI())){
    filterChain.doFilter(request, response);
    return;
}
if(authHeader != null && authHeader.startsWith("Bearer ")){
    token = authHeader.substring(7);
    email = jwtService.extractUsername(token);
}"""),
    ("steel", "Steel Defect Detection",
     "Checks pictures of steel, tells you if the surface is defective and marks where. Trained on 12,997 images.",
     "88%", "accuracy with ResNet50", ["ResNet50", "CNN", "Django", "Streamlit"], INK2,
     "pipeline.py", "code", """base_model.trainable = False  # Freeze the base model

model = Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(128, activation='relu'),
    layers.Dense(num_classes, activation='softmax')
])"""),
    ("brain-tumor", "Brain Tumor Detection",
     "Sign up, upload an MRI scan and a CNN model checks it for a brain tumor, all from one website.",
     "98.25%", "accuracy on test scans", ["TensorFlow", "CNN", "Flask", "MERN"], FOREST,
     "Results on unseen scans", "bars", [("Accuracy", 98.25), ("Precision", 97.70), ("Recall", 96.12), ("F1 score", 97.34)]),
    ("doctalk", "docTalk",
     "Patients find a doctor, see who is available and book a visit. Doctors get an account of their own.",
     "4 of 6", "stages complete", ["React", "Node.js", "MongoDB", "Tailwind CSS"], CREAM,
     "Build progress", "steps", [("Pages for patients and doctors", 1), ("Back end and database", 1), ("Accounts and sign-in", 1), ("Pages connected to the back end", 1),
                                 ("Dashboard, search and reviews", 0), ("Payments and booking", 0)]),
]

FREELANCE = ("chaittali-shahh", "Chaittali Shahh",
             "The website of a baby brain coach. It tells her story, organises her videos and lets parents book a free call.",
             "29 pages", "designed and built", ["React", "Vite", "CSS", "GitHub Actions"], INK2,
             "chaittalishahh.com", "steps", [("Her story, told as a timeline", 1), ("22 videos sorted into two series", 1), ("Chat assistant for common questions", 1),
                                             ("202 automated tests passing", 1), ("Live on her own domain", 1)])

TOKENS = re.compile(r"""(?P<c>\#.*$)|(?P<s>"[^"]*"|'[^']*')|(?P<k>\b(?:await|return|if|null|False|True|async|def)\b)|(?P<f>\w+(?=\())|(?P<d>\b\d+\b)|(?P<o>\s+|\w+|.)""")
SHADES = {"c": "#7fa593", "s": GREEN, "k": "#b8e04a", "f": GOLD, "d": "#7fe3e0", "o": CREAM}


def screen(x, y, w, label, kind, content, mobile):
    """Dark work window: code being typed, stages completing, or measured results."""
    css, b, top = "", [], y + 40
    if kind == "code":
        lines = content.split("\n")
        gutter = 14 if mobile else 40
        fs = min(12.5, (w - gutter - 14) / max(map(len, lines)) / CW)
        lh, cw = 21, fs * CW
        bodies = []
        for i, t in enumerate(lines):
            ly = top + 24 + i * lh
            if not mobile:
                b.append(text(f"{i + 1:>2}", x + 12, ly, 11, "400", "#4f7f68"))
            for m in TOKENS.finditer(t):
                if m.group().strip():
                    b.append(text(m.group(), x + gutter + m.start() * cw, ly, fs, "400", SHADES[m.lastgroup]))
            body = t.lstrip()
            if body:
                bodies.append((body, x + gutter + (len(t) - len(body)) * cw, ly))
        css, covers = letters("k", bodies, fs, .06, SCREEN)
        b += covers
        h = 40 + 24 + len(lines) * lh
    elif kind == "steps":
        css += "@keyframes sw{to{transform:rotate(360deg)}}.sw{transform-box:fill-box;transform-origin:center;animation:sw 1.6s linear infinite}"
        for i, (t, state) in enumerate(content):
            ly = top + 30 + i * 33
            color = {1: GREEN, 2: "#ffb454", 0: GOLD}[state]
            at = 6 + i * 11
            css += (f".s{i}{{animation:s{i} 11s ease-out infinite;animation-delay:-7s}}@keyframes s{i}{{0%,{at}%{{opacity:0;transform:translateX(-8px)}}"
                    f"{at + 4}%,96%{{opacity:1;transform:none}}100%{{opacity:0}}}}")
            icon = {1: f'<path d="M{x + 18} {ly - 5}l5 5 10-11" fill="none" stroke="{color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
                    2: f'<path d="M{x + 25.5} {ly - 13}v9m0 5v.5" stroke="{color}" stroke-width="3" stroke-linecap="round"/>',
                    0: f'<circle class="sw" cx="{x + 25.5}" cy="{ly - 5}" r="6.5" fill="none" stroke="{color}" stroke-width="2.4" stroke-dasharray="27 14"/>'}[state]
            if state:
                b.append(f'<g class="s{i}">{icon}</g>')
            else:
                b.append(icon)
            b.append(text(t, x + 46, ly, 13 if mobile else 14.5, "800" if state == 2 else "400", color if state == 2 else CREAM))
        h = 40 + 24 + len(content) * 33
    else:
        css += ".ba{transform-box:fill-box;transform-origin:left;animation:ba 9s cubic-bezier(.2,.8,.2,1) infinite}@keyframes ba{0%{transform:scaleX(0)}16%,100%{transform:none}}"
        for i, (t, v) in enumerate(content):
            ly = top + 28 + i * 41
            full = w - 36
            b.append(text(t, x + 18, ly, 14.5, "400", CREAM) + text(f"{v:.2f}%", x + w - 18, ly, 14.5, "800", GOLD, "end")
                     + f'<rect x="{x + 18}" y="{ly + 9}" width="{n(full)}" height="5" rx="2.5" fill="{RULE}"/>'
                     f'<rect class="ba" x="{x + 18}" y="{ly + 9}" width="{n(full * v / 100)}" height="5" rx="2.5" fill="{LEAF}" style="animation-delay:{i * .25 - 3:.2f}s"/>')
        h = 40 + 26 + len(content) * 41
    frame = (f'<rect x="{x}" y="{n(y)}" width="{w}" height="{n(h)}" rx="10" fill="{SCREEN}" stroke="{RULE}"/>'
             f'<path d="M{x} {n(y + 36)}h{w}" stroke="{RULE}"/>' + text(label, x + 18, y + 23, 13, "600", "#b7d3c4"))
    return css, frame + "".join(b), h


def card(slug, name, summary, stat, stat_label, tech, bg, label, kind, content, mobile=False, window_left=False):
    light = bg == CREAM
    ink, soft, accent, link = (INK2, "#3f5a4c", "#12703a", "#12703a") if light else (WHITE, "#d8efe0", GOLD, LEAF)
    w, tx, tw = (440, 26, 388) if mobile else (880, 496 if window_left else 34, 350)
    t, y = [], 34 if mobile else 38
    size = 31
    y += size * .75
    title = []
    for line in wrap(name, size, "800", tw):
        t.append(text(line, tx, y, size, "800", TYPE_DARK if light else TYPE))
        title.append((line, tx, y))
        y += size * 1.16
    title_css, covers = letters("t", title, size, .2, bg, TYPE_DARK if light else TYPE)
    t += covers
    y += 2
    for line in wrap(summary, 15, "400", tw):
        t.append(text(line, tx, y, 15, "400", soft))
        y += 23
    y += 20
    t.append(text(stat, tx, y, 25, "800", accent) + text(stat_label, tx + width(stat, 25, "800") + 10, y, 14, "600", ink))
    y += 28
    for line in wrap(", ".join(tech), 13, "600", tw):
        t.append(text(line, tx, y, 13, "600", soft))
        y += 20
    y += 14
    t.append(go("Case study", tx, y, link))
    if mobile:
        css, win, wh = screen(tx, y + 24, 388, label, kind, content, True)
        h = y + 24 + wh + 26
    else:
        _, _, wh = screen(0, 0, 432, label, kind, content, False)
        h = max(y + 34, wh + 56)
        css, win, _ = screen(34 if window_left else 414, round((h - wh) / 2), 432, label, kind, content, False)
        shift = (h - (y + 34)) / 2
        t = [f'<g transform="translate(0 {n(shift)})">'] + t + ["</g>"]
    svg(f"project-{slug}{'-mobile' if mobile else ''}.svg", w, h, f"{name}: {summary}", css + title_css + GO_CSS, panel(w, h, bg, bg) + win + "".join(t))


# ---------- tech stack ----------

STACK = [
    ("AI and ML", ["LangChain", "LangGraph", "RAG", "LLMs", "PyTorch",
                   "TensorFlow", "Keras", "scikit-learn", "OpenCV"]),
    ("Frontend", ["React", "Next.js", "Angular", "TypeScript",
                  "Tailwind CSS", "Bootstrap", "HTML5", "CSS3"]),
    ("Backend", ["Python", "FastAPI", "Django", "Flask",
                 "Streamlit", "Java", "Spring Boot", "Node.js",
                 "PHP"]),
    ("Data", ["PostgreSQL", "MySQL", "MongoDB", "Redis",
              "SQLite", "Pandas", "NumPy", "SciPy",
              "Matplotlib", "Power BI"]),
    ("Tools", ["Docker", "Git", "GitHub", "Vercel",
               "Apache", "Figma", "Canva"]),
]


def stack(name, w, label_w):
    """Each group runs past as one line of type; neighbouring lines move in opposite directions."""
    css, defs, b, pad, fs = "", "", [], 34 if label_w else 26, 25 if label_w else 22
    left, y = pad + label_w, 20
    for k, (group, items) in enumerate(STACK):
        color = (GOLD, LEAF)[k % 2]
        if k:
            b.append(f'<path d="M{pad} {y}H{w - pad}" stroke="{RULE}" stroke-width="1.5"/>')
        if label_w:
            b.append(text(group, pad, y + 37, 15, "600", color))
            base, rh = y + 40, 62
        else:
            b.append(text(group, pad, y + 26, 14, "600", color))
            base, rh = y + 58, 78
        x, run = 0, []
        for t in items:
            run.append(text(t, x, base, fs, "600", CREAM))
            x += width(t, fs, "600") + 20
            run.append(f'<circle cx="{n(x)}" cy="{n(base - fs * .3)}" r="3" fill="{color}"/>')
            x += 20
        frm, to = (0, -x) if k % 2 == 0 else (-x, 0)
        css += (f".r{k}{{animation:r{k} {x / 38:.1f}s linear infinite}}"
                f"@keyframes r{k}{{from{{transform:translateX({n(frm)}px)}}to{{transform:translateX({n(to)}px)}}}}")
        defs += f'<clipPath id="k{k}"><rect x="{left}" y="{n(base - fs * 1.1)}" width="{w - left - pad}" height="{n(fs * 1.6)}"/></clipPath>'
        b.append(f'<g clip-path="url(#k{k})"><g transform="translate({left})"><g class="r{k}"><g id="s{k}">{"".join(run)}</g>'
                 f'<use href="#s{k}" x="{n(x)}"/></g></g></g>')
        y += rh
    h = y + 18
    for i, (a, c) in enumerate(((1, 0), (0, 1))):
        defs += f'<linearGradient id="f{i}"><stop stop-color="{INK2}" stop-opacity="{a}"/><stop offset="1" stop-color="{INK2}" stop-opacity="{c}"/></linearGradient>'
    fade = 44 if label_w else 26
    # the fades stop short of the row lines by sitting under the text rows only
    fades = "".join(f'<rect x="{left - 1}" y="{n(20 + i * rh + 3)}" width="{fade}" height="{rh - 6 if label_w else 40}" '
                    f'transform="translate(0 {0 if label_w else 34})" fill="url(#f0)"/>'
                    f'<rect x="{w - pad - fade + 1}" y="{n(20 + i * rh + 3)}" width="{fade}" height="{rh - 6 if label_w else 40}" '
                    f'transform="translate(0 {0 if label_w else 34})" fill="url(#f1)"/>' for i in range(len(STACK)))
    svg(name, w, h, "Tech stack: " + "; ".join(f"{g}: {', '.join(i)}" for g, i in STACK), css, panel(w, h, INK2, INK2) + "".join(b) + fades, defs)


# ---------- contribution activity ----------

def graphql(query):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "readme-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]


def fetch_days():
    """Every day since the account was created. The API returns at most one year per request field."""
    joined = dt.date.fromisoformat(graphql('{user(login:"%s"){createdAt}}' % USER)["user"]["createdAt"][:10])
    today = dt.datetime.now(dt.timezone.utc).date()
    fields = " ".join(
        f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{min(today, dt.date(y, 12, 31))}T23:59:59Z")'
        "{contributionCalendar{weeks{contributionDays{contributionCount date}}}}" for y in range(joined.year, today.year + 1))
    user = graphql('{user(login:"%s"){%s}}' % (USER, fields))["user"]
    found = {dt.date.fromisoformat(d["date"]): d["contributionCount"]
             for c in user.values() for wk in c["contributionCalendar"]["weeks"] for d in wk["contributionDays"]}
    return {d: found[d] for d in sorted(found) if joined <= d <= today}


def fetch_pulls():
    """Pull requests opened, as (public, private).

    Only the owner's own token can count private ones, so a local run saves that number for the daily workflow to reuse.
    """
    saved = ROOT / "private-pulls.json"
    count = '%s:search(query:"author:%s type:pr is:%s",type:ISSUE){issueCount}'
    data = graphql("{viewer{login} %s %s}" % tuple(count % (k, USER, k) for k in ("public", "private")))
    if data["viewer"]["login"] == USER:
        saved.write_text(json.dumps({"private": data["private"]["issueCount"]}) + "\n")
    return data["public"]["issueCount"], json.loads(saved.read_text())["private"]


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


def activity(name, w, history, pulls, week_count, per_row):
    dates, counts = list(history), list(history.values())
    current, longest = streaks(counts)
    best = counts.index(max(counts))
    runs = [(length(r), "day" if length(r) == 1 else "days", span(dates, r)) for r in (current, longest)]
    stats = [(f"{sum(counts):,}", "", "contributions", f"since {dates[0]:%b %Y}"),
             (str(runs[0][0]), runs[0][1], "current streak", runs[0][2]),
             (str(runs[1][0]), runs[1][1], "longest streak", runs[1][2]),
             (str(counts[best]), "", "most in one day", day(dates[best]))]
    css = """.ln{stroke-dasharray:100;animation:ln 10s cubic-bezier(.4,0,.2,1) infinite}@keyframes ln{0%{stroke-dashoffset:100}34%,100%{stroke-dashoffset:0}}
.ar{animation:ar 10s ease-out infinite}@keyframes ar{0%,26%{opacity:0}42%,100%{opacity:1}}
.en{transform-box:fill-box;transform-origin:center;animation:en 2s ease-out infinite}@keyframes en{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.6);opacity:0}}
.w{animation:w 5s ease-in-out infinite both}@keyframes w{0%,30%,100%{opacity:.75}12%{opacity:1}}"""
    b, pad, gap, th = [], 34 if per_row > 2 else 26, 22, 112
    tw = (w - 2 * pad - gap * (per_row - 1)) / per_row
    for i, (v, unit, label, when) in enumerate(stats):
        x, y = pad + (i % per_row) * (tw + gap), 34 + (i // per_row) * (th + 14)
        b.append(f'<path d="M{n(x)} {n(y)}h{n(tw)}" stroke="{LEAF if i == 0 else "#4f7f68"}" stroke-width="2"/>'
                 + text(v, x, y + 46, 38, "800") + (text(unit, x + width(v, 38, "800") + 7, y + 46, 16, "600", "#d8efe0") if unit else "")
                 + text(label, x, y + 72, 15, "600", GOLD) + text(when, x, y + 94, 13.5, "400", "#b7d3c4"))
    y = 34 + ((len(stats) - 1) // per_row + 1) * (th + 14)

    # pull requests, split into public and private
    public, private = pulls
    everything = f"{public + private:,}"
    b.append(f'<path d="M{pad} {n(y)}H{w - pad}" stroke="#4f7f68" stroke-width="2"/>' + text(everything, pad, y + 46, 38, "800"))
    if per_row > 2:
        b.append(text("pull requests", pad, y + 72, 15, "600", GOLD))
        bx, by = pad + tw + gap, y + 30
    else:
        b.append(text("pull requests", pad + width(everything, 38, "800") + 12, y + 46, 15, "600", GOLD))
        bx, by = pad, y + 66
    bw = w - pad - bx
    split = bw * public / max(public + private, 1)
    css += (".pr{transform-box:fill-box;transform-origin:0 50%;animation:pr 8s cubic-bezier(.3,0,.1,1) infinite;animation-delay:-4s}"
            "@keyframes pr{0%{transform:scaleX(0)}28%,100%{transform:none}}")
    b.append(f'<g class="pr"><rect x="{n(bx)}" y="{n(by)}" width="{n(split - 2)}" height="14" rx="3" fill="{LEAF}"/>'
             f'<rect x="{n(bx + split + 2)}" y="{n(by)}" width="{n(max(bw - split - 2, 0))}" height="14" rx="3" fill="{GOLD}"/></g>'
             + text(f"{public:,} public", bx, by + 38, 15, "600", LEAF)
             + text(f"{private:,} private", w - pad, by + 38, 15, "600", GOLD, "end"))
    y = by + 38 + 44

    # running total since the account was opened, with each year's own count under it
    b.append(text("All contributions, added up", pad, y + 12, 15, "600"))
    top, ch, cw = y + 34, 150, w - 2 * pad - 8
    total, run, pts = sum(counts) or 1, 0, []
    step = max(1, len(counts) // 160)
    for i, c in enumerate(counts):
        run += c
        if i % step == 0 or i == len(counts) - 1:
            pts.append((pad + cw * i / max(len(counts) - 1, 1), top + ch - ch * run / total))
    line = "M" + "L".join(f"{n(px)} {n(py)}" for px, py in pts)
    defs = f'<linearGradient id="ag" x2="0" y2="1"><stop stop-color="{LEAF}" stop-opacity=".45"/><stop offset="1" stop-color="{LEAF}" stop-opacity="0"/></linearGradient>'
    b.append(f'<path d="M{pad} {n(top + ch)}H{w - pad}" stroke="{RULE}" stroke-width="1.5"/>'
             f'<path class="ar" style="animation-delay:-5s" d="{line}V{n(top + ch)}H{pad}Z" fill="url(#ag)"/>'
             f'<path class="ln" style="animation-delay:-5s" pathLength="100" d="{line}" fill="none" stroke="{LEAF}" stroke-width="3" stroke-linejoin="round"/>')
    ex, ey = pts[-1]
    b.append(f'<circle class="en" cx="{n(ex)}" cy="{n(ey)}" r="6" fill="{GOLD}"/><circle cx="{n(ex)}" cy="{n(ey)}" r="5" fill="{GOLD}"/>'
             + text(f"{sum(counts):,}", ex - 14, ey + 5, 17, "800", GOLD, "end"))
    years = {}
    for d, c in history.items():
        years.setdefault(d.year, [d, 0])[1] += c
    for i, (yr, (first_day, c)) in enumerate(years.items()):
        x = pad + cw * dates.index(first_day) / max(len(dates) - 1, 1)
        if i:
            b.append(f'<path d="M{n(x)} {n(top + ch)}v-10" stroke="#4f7f68" stroke-width="1.5"/>')
        b.append(text(str(yr), x + (4 if i else 0), top + ch + 20, 13.5, "600", "#b7d3c4") + text(f"{c:,}", x + (4 if i else 0), top + ch + 38, 13.5, "800"))
    y = top + ch + 66

    b.append(text(f"Last {'12' if week_count > 26 else '6'} months", pad, y + 12, 15, "600"))
    top = y + 28
    # calendar columns run Sunday to Saturday
    first = dates[-1] - dt.timedelta(days=dates[-1].isoweekday() % 7 + 7 * (week_count - 1))
    weeks = [[first + dt.timedelta(days=7 * k + m) for m in range(7)] for k in range(week_count)]
    step = (w - 2 * pad + 3) / len(weeks)
    size = step - 3
    ramp = ["#17342a", "#1c5b3c", "#23874f", "#35bd6c", "#8ff0ab"]
    active = sorted(c for d, c in history.items() if c and d >= first)
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)] if active else [1, 1, 1]
    for i, week in enumerate(weeks):
        cells = []
        for row, d in enumerate(week):
            if d > dates[-1]:
                continue
            c = history.get(d, 0)
            level = 0 if not c else 1 + sum(c >= q for q in cuts)
            cells.append(f'<rect x="{n(pad + i * step)}" y="{n(top + row * step)}" width="{n(size)}" height="{n(size)}" rx="2" fill="{ramp[level]}"/>')
        b.append(f'<g class="w" style="animation-delay:{i * 2.6 / len(weeks):.2f}s">{"".join(cells)}</g>')
    h = top + 7 * step + 30
    svg(name, w, h, "GitHub activity: " + ", ".join(f"{' '.join(filter(None, (v, u, t)))} ({d})" for v, u, t, d in stats)
        + f", {everything} pull requests ({public:,} public, {private:,} private)", css,
        panel(w, h, INK2, INK2) + "".join(b), defs)


def build_activity():
    history, pulls = fetch_days(), fetch_pulls()
    activity("activity.svg", 880, history, pulls, 53, 4)
    activity("activity-mobile.svg", 440, history, pulls, 26, 2)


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
    """Counter whose digits roll up to the number."""
    mobile = w < 600
    pad, h, size = (26, 104, 42) if mobile else (34, 116, 56)
    digits, css, defs = f"{count:,}", "", ""
    dw, dh = width("0", size, "800") + 2, size * 1.3
    total = sum(dw if c.isdigit() else width(c, size, "800") for c in digits)
    x, base = w - pad - total, h / 2 + size * .36
    b = [text("Profile views", pad, h / 2 - 1, 21 if mobile else 26, "800", INK2),
         text(f"as of {day(dt.date.today())}", pad, h / 2 + 23, 14, "400", "#3f5a4c")]
    for i, c in enumerate(digits):
        if not c.isdigit():
            b.append(text(c, x, base, size, "800", INK2))
            x += width(c, size, "800")
            continue
        roll = int(c) + 10  # one full turn, then up to the digit
        css += (f".d{i}{{animation:d{i} 9s cubic-bezier(.3,0,.1,1) infinite;animation-delay:{-5 + i * .15:.2f}s}}"
                f"@keyframes d{i}{{0%{{transform:translateY({n(roll * dh)}px)}}30%,100%{{transform:none}}}}")
        defs += f'<clipPath id="v{i}"><rect x="{n(x)}" y="{n(base - size * .95)}" width="{n(dw)}" height="{n(dh)}"/></clipPath>'
        strip = "".join(text(str((int(c) - m) % 10), x + dw / 2, base - m * dh, size, "800", INK2, "middle") for m in range(roll + 1))
        b.append(f'<g clip-path="url(#v{i})"><g class="d{i}">{strip}</g></g>')
        x += dw
    svg(name, w, h, f"{count:,} profile views", css, panel(w, h, CREAM, CREAM) + "".join(b), defs)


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
        for i, (slug, label) in enumerate([("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("leetcode", "LeetCode"),
                                           ("x", "Twitter / X"), ("email", "Email")]):
            button(slug, label, *((LEAF, "#1c8a50", INK2) if i == 0 else (FOREST, "#062417", WHITE)), i * .6)
        about("about.svg", 880, 25)
        about("about-mobile.svg", 440, 21)
        paper("paper.svg", 880)
        paper("paper-mobile.svg", 440)
        for i, c in enumerate(CARDS):
            card(*c, window_left=i % 2 == 0)
            card(*c, mobile=True)
        card(*FREELANCE, window_left=True)
        card(*FREELANCE, mobile=True)
        for t in TITLES:
            title(*t, mobile=False)
            title(*t, mobile=True)
        stack("stack.svg", 880, 130)
        stack("stack-mobile.svg", 440, 0)
    build_activity()
    build_views()
