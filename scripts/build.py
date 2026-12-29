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
VERTICALS = ["Retail", "Consumer Electronics", "Beauty", "Education", "Healthcare"]
PROJECTS = [  # (file, title, badge, description lines, tags)
    ("campaign-os", "Campaign OS", "Live", ["All-in-one campaign planning", "platform for digital marketers."], ["planning", "ad ops"]),
    ("signalboard", "Signalboard", "Live", ["Cross-client performance dashboard:", "Meta, TikTok and Google in one view."], ["reporting", "dashboard"]),
    ("heyarkam", "heyarkam", "Live", ["My portfolio and agency site."], ["portfolio", "agency"]),
    ("your-project", "your-project", "Open", ["Need campaigns run, or a tool built?", "Let's talk."], ["heyarkam.com"]),
]

# ------------------------------------------------------------------ STYLE
BG, TILE = "#0f0405", "#1b090a"
RED, HOT, DIM, TEXT, MUTED = "#f02a22", "#ff7a70", "#5a1212", "#fff4f2", "#a98a88"
GAP = 12  # clear strip under each card, since a README cannot set margins
SHADES = ["#2a0a0b", "#5a1010", "#8f1714", "#c81f19", "#f02a22", "#ff7a70"]
FONTS = json.loads((DATA / "fonts.json").read_text())
ICONS = json.loads((DATA / "icons.json").read_text())
CSS = """
text{font-family:JB,ui-monospace,Menlo,Consolas,monospace;font-size:14px;fill:%s}
.b{font-weight:700}.m{fill:%s}.r{fill:%s}
.f{animation:f .5s ease-out both}
@keyframes f{from{opacity:0;transform:translateY(6px)}}
.pop{animation:pop .45s cubic-bezier(.2,1.6,.4,1) both;transform-box:fill-box;transform-origin:center}
@keyframes pop{from{opacity:0;transform:scale(0)}}
.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{50%%{opacity:.35}}
""" % (TEXT, MUTED, RED)
# People who ask for less motion get the finished picture straight away.
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}.fx{display:none}}"

FONT_7 = {  # 5x7 pixel letters
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "R": "11110 10001 10001 11110 10100 10010 10001",
}


def sq(x, y, s, fill, extra="", r=1):
    return f'<rect x="{x:g}" y="{y:g}" width="{s:g}" height="{s:g}" rx="{r}" fill="{fill}" {extra}/>'


def anim(cls, delay):
    return f'class="{cls}" style="animation-delay:{delay:.2f}s"'


def t(x, y, s, cls="", delay=None, extra=""):
    a = anim(f"{cls} f", delay) if delay is not None else f'class="{cls}"'
    return f'<text x="{x:g}" y="{y:g}" {a} {extra}>{escape(s)}</text>'


def head(x, title, cmd="", y=39):
    return (sq(x, y - 11, 11, RED, anim("pop", .1))
            + t(x + 20, y, title, "b", .2, 'font-size="17" style="font-size:17px;animation-delay:.2s"').replace(' style="animation-delay:0.20s"', "", 1)
            + (t(x + 32 + len(title) * 10.2, y, cmd, "m", .35) if cmd else ""))


def save(name, w, h, body, title, css=""):
    faces = "".join(
        f"@font-face{{font-family:JB;font-weight:{k};src:url(data:font/woff2;base64,{v}) format('woff2')}}"
        for k, v in FONTS.items())
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h + GAP}" width="{w}" height="{h + GAP}" role="img">'
        f"<title>{escape(title)}</title><style>{faces}{CSS}{css}{CALM}</style>"
        f'<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>{body}</svg>\n')


def header():
    rnd, o = random.Random(7), []
    # Portrait: squares are batched so ~2,000 of them stay cheap to animate.
    rows, cell, batches = json.loads((DATA / "portrait.json").read_text()), 5, {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                batches.setdefault((rnd.randrange(22), int(c)), []).append((x, y))
    drift = [(rnd.randint(-70, 90), rnd.randint(-60, 60)) for _ in range(22)]
    css = "".join(f"@keyframes d{i}{{from{{opacity:0;transform:translate({a}px,{b}px)}}55%{{opacity:.8}}}}"
                  f".d{i}{{animation:d{i} 1.5s cubic-bezier(.2,.8,.2,1) {i * .045:.2f}s both}}" for i, (a, b) in enumerate(drift))
    for (b, shade), pts in sorted(batches.items()):
        d = "".join(f"M{24 + x * cell} {23 + y * cell}h4v4h-4z" for x, y in pts)
        o.append(f'<path class="d{b}" fill="{SHADES[shade]}" d="{d}"/>')
    # Name: each square flickers through the reds, then settles; a glint loops.
    css += ("@keyframes n{0%{opacity:0;fill:#5a1010}25%{opacity:1;fill:#ff7a70}40%{opacity:.25}55%{opacity:1;fill:#8f1714}"
            "70%{opacity:.4;fill:#ff7a70}}.n{animation:n 1.1s steps(6) both}"
            "@keyframes g{0%,88%{opacity:0}94%{opacity:.9}100%{opacity:0}}.g{animation:g 7s linear infinite both}")
    size, x0, y0 = 17, 330, 52
    for i, ch in enumerate(NAME):
        for r, bits in enumerate(FONT_7[ch].split()):
            for c, bit in enumerate(bits):
                col = i * 6 + c
                x, y = x0 + col * size, y0 + r * size
                if bit == "1":
                    o.append(sq(x, y, 14, RED, anim("n", .5 + col * .035 + rnd.random() * .35), 2))
                    o.append(sq(x, y, 14, HOT, anim("g fx", 3 + col * .045 + r * .03), 2))
                elif rnd.random() < .6:  # noise that burns off as the name resolves
                    o.append(sq(x, y, 14, rnd.choice(SHADES[1:4]), anim("n fx noise", .3 + rnd.random() * .5), 2))
    css += "@keyframes z{0%,100%{opacity:0}30%{opacity:.9}60%{opacity:.4}}.noise{opacity:0;animation:z 1.1s steps(5) both}"
    for i, line in enumerate(TAGLINE):
        o.append(f'<g class="big">{t(x0, 210 + i * 25, line, "b", 2 + i * .2)}</g>')
    css += ".big text{font-size:18px}"
    o.append(sq(x0, 255, 10, RED, anim("pop", 2.5)) + t(x0 + 18, 265, PLACE, "m", 2.5))
    save("header", 880, 296, "".join(o), f"Arkam. {' '.join(TAGLINE)} {PLACE}", css)


def about():
    o, y0, step = [head(28, "about", "git log --graph")], 78, 34
    css = "@keyframes l{from{transform:scaleY(0)}}.l{animation:l 1.7s linear .5s both;transform-origin:35px 78px}"
    o.append(f'<rect class="l" x="34" y="{y0}" width="2" height="{step * (len(LOG) - 1)}" fill="{RED}"/>')
    for i, (text, label) in enumerate(LOG):
        y, d = y0 + i * step, .5 + i * .32
        if i == 0:
            o.append(f'<rect x="29" y="{y - 6}" width="12" height="12" rx="2" fill="{BG}" stroke="{RED}" stroke-width="2" {anim("pop", d)}/>')
        else:
            o.append(sq(29, y - 6, 12, RED, anim("pop", d), 2))
        x = 60
        o.append(t(x, y + 5, hashlib.sha1(text.encode()).hexdigest()[:7], "m", d))
        x += 8.4 * 8
        if i == 0:
            o.append(t(x, y + 5, "(HEAD -> main)", "r", d))
            x += 8.4 * 15
        o.append(t(x, y + 5, text, "b", d + .08))
        o.append(t(852, y + 5, label, "m", d + .15, 'text-anchor="end"'))
    save("about", 880, y0 + step * len(LOG) - 4, "".join(o), "About: " + "; ".join(a for a, _ in LOG), css)


def stack():
    o, cols, w, h, gap = [head(28, "stack", f"ls ~/stack | wc -l  {len(STACK)}")], 9, 84, 82, 8.5
    css = ".s text{font-size:11px;text-anchor:middle}"
    for i, (icon, label) in enumerate(STACK):
        x, y = 28 + (i % cols) * (w + gap), 60 + (i // cols) * (h + gap)
        ic = ICONS[icon]
        color = {"000000": "FFFFFF", "412991": "FFFFFF"}.get(ic["hex"], ic["hex"])
        o.append(f'<g {anim("s pop", .35 + i * .06)}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="7" fill="{TILE}"/>'
                 f'<path transform="translate({x + 27:g} {y + 13:g}) scale(1.25)" fill="#{color}" d="{ic["path"]}"/>'
                 f'<text class="b" x="{x + w / 2:g}" y="{y + 66:g}">{escape(label)}</text></g>')
    save("stack", 880, 254, "".join(o), "Stack: " + ", ".join(l for _, l in STACK), css)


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
    o, base, css = [head(28, "stats", "active days / month")], 208, ".v text{font-size:15px;text-anchor:middle}.k text{text-anchor:middle;font-size:12px}"
    top = max(1, max(sum(months[m]) for m in last))
    for i, m in enumerate(last):
        n, x = sum(months[m]), 28 + i * 74
        blocks = max(1, round(n / top * 12)) if n else 0
        for b in range(blocks):
            c = HOT if b == blocks - 1 else SHADES[2 + min(2, b * 3 // max(1, blocks))]
            o.append(f'<rect x="{x}" y="{base - b * 10 - 9}" width="56" height="8" rx="1" fill="{c}" {anim("pop", .4 + i * .1 + b * .05)}/>')
        o.append(f'<g class="v">{t(x + 28, base - blocks * 10 - 9, str(n), "b", .6 + i * .1 + blocks * .05)}</g>')
        o.append(f'<g class="k">{t(x + 28, base + 20, date(*m, 1).strftime("%b").lower(), "m", .5 + i * .1)}</g>')
    x = 520
    o.append(head(x, "verticals", "who I run ads for"))
    for i, v in enumerate(VERTICALS):
        y = 74 + i * 32
        for s in range(4):
            o.append(sq(x + s * 15, y, 12, SHADES[5 - s], anim("pop", .6 + i * .15 + s * .06), 2))
        o.append(t(x + 74, y + 11, v, "b", .8 + i * .15))
    save("stats", 880, 246, "".join(o),
         "Active days per month: " + ", ".join(f"{date(*m, 1):%b} {sum(months[m])}" for m in last)
         + ". Verticals: " + ", ".join(VERTICALS), css)


def streaks(days):
    best = run = 0
    for _, v in days:
        run = run + 1 if v else 0
        best = max(best, run)
    # Today may simply not have happened yet, so it cannot break a streak.
    tail = days if days[-1][1] else days[:-1]
    cur = 0
    for _, v in reversed(tail):
        if not v:
            break
        cur += 1
    return cur, best


def activity(days):
    rnd, o, col = random.Random(3), [], 0
    for i, (d, v) in enumerate(days):
        dow = (d.weekday() + 1) % 7
        if dow == 0 and i:
            col += 1
        x, y = 28 + col * 12.2, 38 + dow * 12.2
        o.append(sq(x, y, 10.2, SHADES[0], r=2))
        if v:
            o.append(sq(x, y, 10.2, SHADES[v + 1], anim("pop", .5 + col * .03 + rnd.random() * .3), 2))
    css = ("@keyframes w{0%{transform:translateX(-60px)}45%,100%{transform:translateX(700px)}}"
           ".w{animation:w 8s linear 2.5s infinite both}.n text{font-size:20px}.u text{font-size:11px}")
    o.append('<defs><linearGradient id="s"><stop stop-color="#ff7a70" stop-opacity="0"/><stop offset=".8" stop-color="#ff7a70" stop-opacity=".28"/>'
             '<stop offset="1" stop-color="#ff7a70" stop-opacity="0"/></linearGradient><clipPath id="c"><rect x="28" y="38" width="646" height="84"/></clipPath></defs>'
             '<g clip-path="url(#c)" class="fx"><rect class="w" x="28" y="38" width="60" height="84" fill="url(#s)"/></g>')
    cur, best = streaks(days)
    active = sum(v > 0 for _, v in days)
    plural = lambda n: f"{n} day" + ("" if n == 1 else "s")
    per = {}
    for d, v in days:
        per[f"{d:%b %Y}"] = per.get(f"{d:%b %Y}", 0) + (v > 0)
    middle = (plural(cur), "current streak") if cur else (max(per, key=per.get), "busiest month")
    for i, (n, label) in enumerate([(plural(active), "active, last year"), middle, (plural(best), "longest streak")]):
        y = 38 + i * 44
        o.append(f'<g class="n">{t(708, y, n, "b r" if i == 0 else "b", 1 + i * .25)}</g><g class="u">{t(708, y + 16, label, "m", 1.1 + i * .25)}</g>')
    save("activity", 880, 160, "".join(o), f"{active} active days in the last year, longest streak {plural(best)}", css)


def projects():
    save("projects", 880, 60, head(28, "projects", "ls ~/projects"), "Projects")
    for i, (file, title, badge, desc, tags) in enumerate(PROJECTS):
        o = [sq(24, 26, 12, RED, anim("pop", .2 + i * .1), 2), t(46, 38, title, "b r", .3 + i * .1, 'style="font-size:18px"').replace("font-size:18px", f"font-size:18px;animation-delay:{.3 + i * .1:.1f}s", 1)]
        o[1] = o[1].replace(f' style="animation-delay:{.3 + i * .1:.2f}s"', "", 1)
        o.append(t(60 + len(title) * 10.8, 38, badge, "m", .4 + i * .1))
        for k in range(4):
            o.append(f'<g class="pulse" style="animation-delay:{k * .25:.2f}s">{sq(364 + k * 13, 27, 10, SHADES[5 - k], r=2)}</g>')
        o += [t(24, 74 + k * 21, line, "m", .5 + i * .1 + k * .1) for k, line in enumerate(desc)]
        x = 24
        o.append(f'<circle cx="{x + 5}" cy="131" r="5" fill="{RED}" {anim("pop", .7)}/>')
        x += 20
        for tag in tags:
            o.append(t(x, 136, tag, "b", .8))
            x += len(tag) * 8.4 + 20
        save(file, 434, 158, "".join(o), f"{title}: {' '.join(desc)}")


def footer():
    n = 58
    o = [t(28, 40, "$", "b r", .1), t(46, 40, "git push origin main", "b", .2), t(28, 68, "Shipping campaigns and the tools behind them, done.", "m", .5)]
    for i in range(n):
        c = RED if i < n - 9 else HOT if i < n - 4 else SHADES[max(0, 3 - (i - n + 4))]
        o.append(sq(28 + i * 14.2, 84, 11.5, c, anim("pop", .6 + i * .035), 2))
    save("footer", 880, 118, "".join(o), "git push origin main")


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
    header(); about(); stack(); stats(days); activity(days); projects(); footer()
