#!/usr/bin/env python3
"""Draws the README cards in assets/ as self-contained animated SVGs.

  python3 scripts/build.py            redraw everything from scripts/data
  python3 scripts/build.py --refresh  fetch the latest contributions first
                                      (needs GITHUB_TOKEN)

Standard library only. Font: JetBrains Mono (SIL OFL 1.1). Icons: Simple Icons. Edit the text in the CONTENT block, then run it.
"""
import hashlib, json, os, random, sys, urllib.request
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "scripts/data", ROOT / "assets"

# ---------------------------------------------------------------- CONTENT
LOGIN = "4rkam"
NAME = "ARKAM"
TAGLINE = ["Performance marketer @ Azbow.", "I build tools for ads people."]
PLACE = "Colombo, Sri Lanka"
LOG = [  # (text, label on the right)
    ("running Meta, TikTok, Google and LinkedIn ads", "now"),
    ("learning GTM, server-side tracking and Stape", "now"),
    ("ads for retail, electronics, beauty, education, healthcare", "now"),
    ("built Campaign OS: campaign planning in one place", "live"),
    ("built Signalboard: every client in one dashboard", "live"),
    ("built heyarkam.com: portfolio and agency site", "live"),
    ("init: Performance Marketer, Colombo, Sri Lanka", "base"),
]
STACK = [
    ("Meta", "Meta Ads"), ("Tiktok", "TikTok Ads"), ("Googleads", "Google Ads"),
    ("Linkedin", "LinkedIn"), ("Openai", "ChatGPT Ads"), ("Googletagmanager", "GTM"),
    ("Googleanalytics", "Analytics"), ("Googlesheets", "Sheets"), ("Googleappsscript", "Apps Script"),
    ("Html5", "HTML"), ("Css3", "CSS"), ("Javascript", "JavaScript"),
    ("Netlify", "Netlify"), ("Cloudflare", "Cloudflare"), ("Claude", "Claude"),
    ("Canva", "Canva"), ("Figma", "Figma"), ("React", "Remotion"),
]
PROJECTS = [  # (file, title, badge, description lines, tags)
    ("campaign-os", "Campaign OS", "Live", ["All-in-one campaign planning", "platform for digital marketers."], ["planning", "ad ops"]),
    ("signalboard", "Signalboard", "Live", ["Cross-client performance dashboard:", "Meta, TikTok and Google in one view."], ["reporting", "dashboard"]),
    ("heyarkam", "heyarkam", "Live", ["My portfolio and agency site."], ["portfolio", "agency"]),
    ("your-project", "your-project", "Open", ["Need campaigns run, or a tool built?", "Let's talk."], ["heyarkam.com"]),
]

# ------------------------------------------------------------------ STYLE
BG, TILE = "#0f0405", "#1b090a"
RED, HOT, TEXT, MUTED = "#f02a22", "#ff7a70", "#fff4f2", "#a98a88"
SHADES = ["#2a0a0b", "#5a1010", "#8f1714", "#c81f19", "#f02a22", "#ff7a70"]
GAP = 12  # clear strip under each card, since a README cannot set margins
CH = 8.4  # width of one 14px JetBrains Mono character
FONTS = json.loads((DATA / "fonts.json").read_text())
ICONS = json.loads((DATA / "icons.json").read_text())
REPO = "M4 1.5A2.5 2.5 0 0 0 1.500 4v9A2 2 0 0 0 3.500 15H4v-1.500h-.5a.5.5 0 0 1 0-1H13V15H9v0h5.500V1.500zM4 3h9v8H3.500q-.26 0-.5.06V4a1 1 0 0 1 1-1zM5 13v4l1.500-1.200L8 17v-4z"
BASE = f"""
text{{font-family:JB,ui-monospace,Menlo,Consolas,monospace;font-size:14px;fill:{TEXT}}}
.b{{font-weight:700}}.m{{fill:{MUTED}}}.r{{fill:{RED}}}
.box{{transform-box:fill-box;transform-origin:center}}
"""
# People who ask for less motion get the finished picture straight away.
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}.fx{display:none}}"

FONT_7 = {  # 5x7 pixel letters
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "R": "11110 10001 10001 11110 10100 10010 10001",
}


class Card:
    """One SVG whose elements all share a loop: build in, hold, wipe out, repeat.

    Every element runs the same-length animation with its own delay, so the
    wipe leaves in the order the card arrived.
    """

    def __init__(self, name, w, h, title, loop, away=1.7):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.loop, self.show = loop, loop - away
        self.out, self.css = [], ""
        self.motion("f", "opacity:0;transform:translateY(5px)")
        self.motion("p", "opacity:0;transform:scale(0)", mid="transform:scale(1.18)")

    def motion(self, cls, hidden, mid="", tin=.4, tout=.4, show=None, steps=""):
        """Define a class: hidden -> (mid) -> normal -> hold -> hidden."""
        pc = lambda s: f"{s / self.loop * 100:.2f}%"
        show = show or self.show
        # Browsers drop empty keyframes, so spell out the resting value of each property.
        rest = ";".join(f"{p}:{v}" for p, v in [("opacity", 1), ("transform", "none"), ("fill", RED)] if p + ":" in hidden)
        self.css += (f"@keyframes {cls}{{0%{{{hidden}}}" + (f"{pc(tin * .6)}{{{mid}}}" if mid else "") + steps
                     + f"{pc(tin)},{pc(show)}{{{rest}}}{pc(show + tout)},100%{{{hidden}}}}}"
                     f".{cls}{{animation:{cls} {self.loop}s ease-out infinite both}}")

    def add(self, *parts):
        self.out += parts

    def rect(self, x, y, w, h, fill, cls="", d=0, r=1, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"{at(cls, d)} {extra}/>')

    def text(self, x, y, s, cls="", d=None, size=None, end=False, anchor=""):
        style = (f"font-size:{size}px;" if size else "") + (f"animation-delay:{d:.2f}s" if d is not None else "")
        anchor = "end" if end else anchor
        self.add(f'<text x="{x:g}" y="{y:g}" class="{cls}{" f" if d is not None else ""}"'
                 + (f' style="{style}"' if style else "") + (f' text-anchor="{anchor}"' if anchor else "")
                 + f">{escape(s)}</text>")

    def head(self, title, cmd="", x=28, d=.1):
        self.rect(x, 28, 11, 11, RED, "p box", d)
        self.text(x + 20, 39, title, "b", d + .1, 17)
        if cmd:
            self.text(x + 32 + len(title) * 10.2, 39, cmd, "m", d + .22)

    def save(self):
        faces = "".join(
            f"@font-face{{font-family:JB;font-weight:{k};src:url(data:font/woff2;base64,{v}) format('woff2')}}"
            for k, v in FONTS.items())
        (OUT / f"{self.name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h + GAP}" width="{self.w}" height="{self.h + GAP}" role="img">'
            f"<title>{escape(self.title)}</title><style>{faces}{BASE}{self.css}{CALM}</style>"
            f'<rect width="{self.w}" height="{self.h}" rx="10" fill="{BG}"/>{"".join(self.out)}</svg>\n')


def at(cls, d):
    return f' class="{cls}" style="animation-delay:{d:.2f}s"' if cls else ""


def header():
    c, rnd = Card("header", 880, 306, f"Arkam. {' '.join(TAGLINE)} {PLACE}", 14), random.Random(7)
    # Face: squares switch on and off at random, in place. They are grouped
    # into batches so ~2,000 of them stay cheap to animate.
    n, batches = 44, {}
    for y, row in enumerate(json.loads((DATA / "portrait.json").read_text())):
        for x, s in enumerate(row):
            if s != ".":
                batches.setdefault((rnd.randrange(n), int(s)), []).append((x, y))
    c.motion("d", "opacity:0", tin=.25, tout=.3, show=12.2)
    for (b, s), pts in sorted(batches.items()):
        d = "".join(f"M{24 + x * 5} {23 + y * 5}h4v4h-4z" for x, y in pts)
        c.add(f'<path fill="{SHADES[s]}" d="{d}"{at("d", .1 + b * .03)}/>')
    # Name: a slab of flickering noise resolves into letters, left to right,
    # with a hot leading edge. Later the letters are wiped the same way.
    size, x0, y0, cols = 17, 330, 54, len(NAME) * 6 - 1
    c.motion("n", "opacity:0;fill:#ff7a70", mid="opacity:1;fill:#ff7a70", tin=.75, tout=.35, show=10.7)
    c.css += "".join(f"@keyframes t{k}{{0%,100%{{fill:{a}}}33%{{fill:{b}}}66%{{fill:{e}}}}}.t{k}{{animation:t{k} {.9 + k * .13:.2f}s steps(1) infinite}}"
                     for k, (a, b, e) in enumerate([(1, 4, 2), (3, 1, 5), (2, 5, 1), (4, 2, 3), (1, 3, 1), (5, 2, 4)])
                     for a, b, e in [(SHADES[a], SHADES[b], SHADES[e])])
    for col in range(cols):
        gone = 1.75 + col * .062  # moment this column turns from noise to letter
        c.css += (f"@keyframes q{col}{{0%,{gone / 14 * 100:.2f}%{{opacity:1}}{(gone + .12) / 14 * 100:.2f}%,100%{{opacity:0}}}}"
                  f".q{col}{{opacity:0;animation:q{col} 14s linear infinite}}")
        x, cell = x0 + col * size, lambda r, extra: f'<rect x="{x}" y="{y0 + r * size}" width="14" height="14" rx="2" {extra}/>'
        c.add(f'<g class="q{col} fx">' + "".join(cell(r, f'class="t{rnd.randrange(6)}"') for r in range(7)) + "</g>")
        if col % 6 < 5:
            bits = FONT_7[NAME[col // 6]].split()
            c.add(f'<g fill="{RED}"{at("n", gone)}>' + "".join(cell(r, "") for r in range(7) if bits[r][col % 6] == "1") + "</g>")
    for i, line in enumerate(TAGLINE):
        c.text(x0, 213 + i * 25, line, "b", 2.9 + i * .18, 18)
    c.rect(x0, 258, 10, 10, RED, "p box", 3.3)
    c.text(x0 + 18, 268, PLACE, "m", 3.35)
    c.save()


def about():
    y0, step = 78, 32
    c = Card("about", 880, y0 + step * len(LOG) - 6, "About: " + "; ".join(a for a, _ in LOG), 13)
    c.motion("l", "transform:scaleY(0)", tin=.45, tout=.2)
    c.css += ".l{transform-box:fill-box;transform-origin:top}"
    c.head("about", "git log --graph")
    for i, (text, label) in enumerate(LOG):
        y, d = y0 + i * step, .5 + i * .4
        if i < len(LOG) - 1:
            c.rect(34, y + 6, 2, step - 6, RED, "l", d + .1, 0)
        if i == 0:
            c.rect(29, y - 6, 12, 12, BG, "p box", d, 2, f'stroke="{RED}" stroke-width="2"')
        else:
            c.rect(29, y - 6, 12, 12, RED, "p box", d, 2)
        x = 60
        c.text(x, y + 5, hashlib.sha1(text.encode()).hexdigest()[:7], "m", d + .05)
        x += CH * 8
        if i == 0:
            c.text(x, y + 5, "(HEAD -> main)", "r", d + .1)
            x += CH * 15
        c.text(x, y + 5, text, "b", d + .15)
        c.text(852, y + 5, label, "m", d + .28, end=True)
    c.save()


def stack():
    c, cols, w, h, gap = Card("stack", 880, 254, "Stack: " + ", ".join(l for _, l in STACK), 12), 9, 84, 82, 8.5
    # Tiles spin like cards: thin, wide, thin, then settle.
    pc = lambda s: f"{s / 12 * 100:.2f}%"
    c.motion("s", "opacity:0;transform:scaleX(0)", tin=.75, tout=.35,
             steps=f"{pc(.2)}{{opacity:.7;transform:scaleX(.45)}}{pc(.4)}{{opacity:.8;transform:scaleX(.04)}}")
    c.head("stack", f"ls ~/stack | wc -l {len(STACK)}")
    for i, (icon, label) in enumerate(STACK):
        x, y, ic = 28 + (i % cols) * (w + gap), 60 + (i // cols) * (h + gap), ICONS[icon]
        color = {"000000": "FFFFFF", "412991": "FFFFFF"}.get(ic["hex"], ic["hex"])
        c.add(f'<g{at("s box", .3 + i * .13)}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="7" fill="{TILE}"/>'
              f'<path transform="translate({x + 27:g} {y + 13:g}) scale(1.25)" fill="#{color}" d="{ic["path"]}"/>'
              f'<text class="b" style="font-size:11px" text-anchor="middle" x="{x + w / 2:g}" y="{y + 66:g}">{escape(label)}</text></g>')
    c.save()


def load_days():
    raw = json.loads((DATA / "activity.json").read_text())
    return [(date.fromisoformat(k), v) for k, v in sorted(raw.items())]


def stats(days):
    months = {}
    for d, v in days:
        months.setdefault((d.year, d.month), []).append(v > 0)
    last = sorted(months)[-6:]
    while len(last) > 1 and not sum(months[last[0]]):  # skip empty months before the first active one
        last.pop(0)
    # How hard the active days were, using GitHub's own four levels.
    active = [v for _, v in days if v]
    mix = [(n, active.count(v), col) for n, v, col in
           [("light days", 1, RED), ("steady days", 2, "#f3e6e2"), ("busy days", 3, HOT), ("peak days", 4, SHADES[2])]]
    total = max(1, len(active))
    c = Card("stats", 880, 246, "Active days per month: " + ", ".join(f"{date(*m, 1):%b} {sum(months[m])}" for m in last)
             + ". Intensity: " + ", ".join(f"{n} {k}" for n, k, _ in mix), 12)
    # Blocks fall in from above, lowest first, and drain from the bottom.
    c.motion("v", "opacity:0;transform:translateY(-46px)", tin=.42, tout=.35)
    c.head("stats", "active days / month")
    base, top = 208, max(1, max(sum(months[m]) for m in last))
    for i, m in enumerate(last):
        n, x = sum(months[m]), 28 + i * 74
        blocks = max(1, round(n / top * 12)) if n else 0
        for b in range(blocks):
            col = HOT if b == blocks - 1 else SHADES[2 + min(2, b * 3 // max(1, blocks))]
            c.rect(x, base - b * 10 - 9, 56, 8, col, "v", .3 + i * .28 + b * .075)
        c.text(x + 28, base - blocks * 10 - 9, str(n), "b", .55 + i * .28 + blocks * .075, 15, anchor="middle")
        c.text(x + 28, base + 20, date(*m, 1).strftime("%b").lower(), "m", .2 + i * .05, 12, anchor="middle")
    x0 = 500
    c.head("intensity", "", x0)
    # 10x10 waffle; largest remainders make the squares add up to exactly 100.
    exact = [k / total * 100 for _, k, _ in mix]
    share = [int(e) for e in exact]
    for i in sorted(range(4), key=lambda i: share[i] - exact[i])[: 100 - sum(share) if active else 0]:
        share[i] += 1
    cells = [col for (_, _, col), s in zip(mix, share) for _ in range(s)]
    for i, col in enumerate(cells):
        c.rect(x0 + i % 10 * 17, 56 + i // 10 * 17, 14.5, 14.5, col, "p box", .3 + i // 10 * .2 + i % 10 * .035, 2)
    for i, ((n, k, col), s) in enumerate(zip(mix, share)):
        y = 72 + i * 28
        c.rect(x0 + 192, y - 10, 11, 11, col, "p box", .5 + i * .3, 2)
        c.text(x0 + 212, y, n, "b", .58 + i * .3)
        c.text(852, y, f"{s}%", "m", .7 + i * .3, end=True)
    c.save()


def streaks(days):
    """Return (current streak, longest streak) as lists of dates."""
    best, run = [], []
    for d, v in days:
        run = run + [d] if v else []
        if len(run) > len(best):
            best = run
    # Today may simply not have happened yet, so it cannot break a streak.
    cur = []
    for d, v in reversed(days if days[-1][1] else days[:-1]):
        if not v:
            break
        cur.insert(0, d)
    return cur, best


def activity(days):
    cur, best = streaks(days)
    active, plural = sum(v > 0 for _, v in days), lambda n: f"{n} day" + ("" if n == 1 else "s")
    c = Card("activity", 880, 196, f"{active} active days in the last year, longest streak {plural(len(best))}", 14, away=1.6)
    c.head("streak", "last 12 months")
    c.motion("o", "opacity:0", tin=.2, tout=.3, show=7.6)
    rnd, x0, y0, pitch, col, where = random.Random(3), 62, 82, 11.6, 0, {}
    for i, (d, v) in enumerate(days):
        dow = (d.weekday() + 1) % 7
        if dow == 0 and i:
            col += 1
        x, y = x0 + col * pitch, y0 + dow * pitch
        where[d] = (x, y, col)
        c.rect(x, y, 9.8, 9.8, "#1d0809", r=2)
        c.rect(x, y, 9.8, 9.8, SHADES[v + 1 if v else 0], "p box", .3 + col * .042 + rnd.random() * .16, 2)
        if d.day == 1 and col < 52:
            c.text(x, y0 - 10, f"{d:%b}", "m", .1 + col * .012, 11)
    for dow, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        c.text(28, y0 + dow * pitch + 9, n, "m", .1 + dow * .04, 11)
    # The longest streak lights up day by day once the year is drawn.
    for i, d in enumerate(best):
        x, y, _ = where[d]
        c.rect(x, y, 9.8, 9.8, HOT, "o", 3.7 + i * .16, 2, 'stroke="#ffd9d5" stroke-width="1.4"')
    x, y, _ = where[days[-1][0]]
    c.css += "@keyframes k{50%{opacity:.25}}.k{animation:k 1.6s ease-in-out infinite}"
    c.rect(x, y, 9.8, 9.8, "none", "k", 0, 2, f'stroke="{HOT}" stroke-width="1.4"')
    span = lambda r: f"{r[0]:%b} {r[0].day} - {r[-1]:%b} {r[-1].day}" if r else ""
    per = {}
    for d, v in days:
        per[f"{d:%b %Y}"] = per.get(f"{d:%b %Y}", 0) + (v > 0)
    peak = max(per, key=per.get)
    middle = (plural(len(cur)), "current streak", span(cur)) if cur else (peak, "busiest month", plural(per[peak]) + " active")
    rows = [(str(active), "active days", "in the last year"), middle, (plural(len(best)), "longest streak", span(best))]
    for i, (n, label, more) in enumerate(rows):
        y, d = 40 + i * 52, 1.2 + i * .5
        c.text(712, y, n, "b r" if i == 0 else "b", d, 19)
        c.text(712, y + 15, label, "m", d + .1, 11)
        c.text(712, y + 28, more, "m", d + .18, 11)
    c.save()


def projects():
    c = Card("projects", 880, 60, "Projects", 12)
    c.head("projects", "ls ~/projects")
    c.save()
    for i, (file, title, badge, desc, tags) in enumerate(PROJECTS):
        c, d = Card(file, 434, 158, f"{title}: {' '.join(desc)}", 11), .1 + i * .06
        c.css += "".join(f"@keyframes w{k}{{0%,100%{{fill:{SHADES[1]}}}{12 + k * 22}%{{fill:{HOT}}}{min(99, 34 + k * 22)}%{{fill:{SHADES[2]}}}}}"
                         f".w{k}{{animation:w{k} 1.8s linear infinite}}" for k in range(4))
        c.add(f'<g{at("f", d)}><path transform="translate(23 23)" fill="{TEXT}" d="{REPO}"/></g>')
        c.text(48, 38, title, "b r", d + .1, 18)
        c.text(62 + len(title) * 10.8, 38, badge, "m", d + .22)
        for k in range(4):
            c.rect(362 + k * 13, 27, 10, 10, SHADES[5 - k], f"w{k}", 0, 2)
        for k, line in enumerate(desc):
            c.text(24, 74 + k * 21, line, "m", d + .4 + k * .15)
        c.add(f'<circle cx="29" cy="131" r="5" fill="{RED}"{at("p box", d + .75)}/>')
        x = 44
        for k, tag in enumerate(tags):
            c.text(x, 136, tag, "b", d + .82 + k * .15)
            x += len(tag) * CH + 20
        c.save()


def buttons():
    globe = "M9 1a8 8 0 1 0 0 16A8 8 0 0 0 9 1zM1.500 9h15M9 1.200c-5 5-5 10.600 0 15.600M9 1.200c5 5 5 10.600 0 15.600"
    folder = "M1.500 4v10.500h15V5.500H9L7.300 3.500H1.500z"
    for i, (file, label, icon) in enumerate([("button-website", "Website", globe), ("button-repos", "GitHub", folder)]):
        c, d, w = Card(file, 210, 58, label, 9), .1 + i * .1, len(label) * 9
        x = (210 - w - 28) / 2
        c.add(f'<g{at("p box", d)}><path transform="translate({x:g} 19)" fill="none" stroke="{RED}" stroke-width="1.800" d="{icon}"/></g>')
        c.text(x + 28, 33, label, "b", d + .15, 15)
        for k in range(w // 6):
            c.rect(x + 28 + k * 6, 41, 4, 3, SHADES[min(5, 2 + k * 4 // (w // 6))], "p box", d + .4 + k * .06)
        c.save()


def footer():
    c, cmd, n = Card("footer", 880, 118, "git push origin main", 12, away=2.6), "git push origin main", 48
    c.motion("c", "opacity:0", tin=.05, tout=.25)
    c.text(28, 40, "$", "b r", .1)
    for i, ch in enumerate(cmd):  # typed one key at a time
        if ch != " ":
            c.add(f'<text x="{46 + i * CH:g}" y="40"{at("b c", .3 + i * .07)}>{ch}</text>')
    c.text(28, 68, "Shipping campaigns and the tools behind them, done.", "m", 1.9)
    for i in range(n):
        c.rect(28 + i * 13.4, 84, 11.2, 11.2, RED if i < n - 9 else HOT, "p box", 2.1 + i * .045, 2)
    c.text(852, 94, "Everything up-to-date", "r", 4.4, 13, end=True)
    c.save()


def refresh():
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionLevel}}}}}}"
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if res.get("errors"):
        sys.exit(f"GitHub API error: {res['errors']}")
    lv = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {d["date"]: lv.index(d["contributionLevel"]) for w in weeks for d in w["contributionDays"]}
    (DATA / "activity.json").write_text(json.dumps(days, indent=0) + "\n")


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        refresh()
    OUT.mkdir(exist_ok=True)
    days = load_days()
    header(); about(); stack(); stats(days); activity(days); projects(); buttons(); footer()
