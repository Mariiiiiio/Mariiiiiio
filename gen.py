"""Builds the README's SVG components in assets/. Run: python3 gen.py
Live numbers come from the GitHub GraphQL API (token: $GH_TOKEN, else `gh auth token`).
If the API call fails, the script fails and the committed SVGs stay as they were.
Pixel theme: headings and numbers use the pixelfx bitmap font, panels have stepped pixel corners, and
pixelfx effects play in "item slot" screens. The sprite strips and font come from fx.mjs (assets/fx/).
Palette follows mariiiiiio.cloud: #090909 space, #232328 line, #6fe2ff signal, Earth blues, hairline grid
under a cyan haze, mono HUD labels. Sizes are the on-page size (README column ~840px), so text renders 1:1."""
import base64, datetime, json, os, subprocess, textwrap, urllib.request
from html import escape as e

SPACE, PANEL, LINE, INK, MUTE, SIGNAL = "#090909", "#111114", "#232328", "#f7f9fa", "#8b8c90", "#6fe2ff"
EARTH, EARTH_DEEP, ASH, CHIP, DEEP = "#2b5fa3", "#0d2342", "#b4b6bb", "#16161a", "#0f4a62"
SCREEN = "#0b0b0c"  # the sprites are composited onto this colour in fx.mjs
SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Geist Mono','JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
USER = "Mariiiiiio"
# ponytail: byte counts for these are mostly generated output, not code I wrote
IGNORE_LANGS = {"HTML", "Jupyter Notebook", "TeX", "PostScript", "Makefile", "Dockerfile"}
FX = json.load(open("assets/fx/fx.json"))

QUERY = """{user(login:"%s"){followers{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{name stargazerCount
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}""" % USER


def fetch():
    token = os.environ.get("GH_TOKEN") or subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY}).encode(),
                                 {"Authorization": f"bearer {token}", "User-Agent": "profile-readme-gen"})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GraphQL failed: {body.get('errors')}")
    return body["data"]["user"]


def streaks(counts):
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    i = len(counts) - 1
    if counts and counts[i] == 0:  # today may not have activity yet; the streak can still be alive
        i -= 1
    current = 0
    while i >= 0 and counts[i]:
        current, i = current + 1, i - 1
    return current, longest


def pix(x, y, s, k, fill, font="big", cls=""):
    """Pixel text in the pixelfx bitmap font, top-left at (x, y), k screen px per font px. Returns (svg, width)."""
    F, d, cx = FX["font"][font], "", 0
    for ch in s:
        g = F["glyphs"].get(ch) or F["glyphs"].get(ch.upper())
        if not g:
            cx += F["space"] + F["gap"]
            continue
        for r, row in enumerate(g):
            c = 0
            while c < len(row):
                if row[c] == "#":
                    c0 = c
                    while c < len(row) and row[c] == "#":
                        c += 1
                    d += f"M{x+(cx+c0)*k} {y+r*k}h{(c-c0)*k}v{k}h{-(c-c0)*k}z"
                else:
                    c += 1
        cx += len(g[0]) + F["gap"]
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} d="{d}" fill="{fill}" shape-rendering="crispEdges"/>', max(0, cx - F["gap"]) * k


assert pix(0, 0, "I", 1, "#fff")[1] == 3 and pix(0, 0, "I I", 2, "#fff")[1] == 2 * (3 + 1 + 3 + 1 + 3)
assert streaks([1, 1, 0, 1, 1, 1, 0]) == (3, 3) and streaks([0, 0]) == (0, 0) and streaks([1, 0, 1, 1]) == (2, 2)

U = fetch()
REPOS = {r["name"]: r for r in U["repositories"]["nodes"]}
CAL = U["contributionsCollection"]["contributionCalendar"]
DAYS = [d for w in CAL["weeks"] for d in w["contributionDays"]]
CUR, LONGEST = streaks([d["contributionCount"] for d in DAYS])
STARS = sum(r["stargazerCount"] for r in REPOS.values())
LANGS = {}
for r in REPOS.values():
    for ed in r["languages"]["edges"]:
        if ed["node"]["name"] not in IGNORE_LANGS:
            LANGS[ed["node"]["name"]] = LANGS.get(ed["node"]["name"], 0) + ed["size"]
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

STYLE = """<style>
.tw{animation:tw 3.6s steps(2) infinite}.tw.b{animation-duration:5.2s;animation-delay:1.3s}.tw.c{animation-duration:4.4s;animation-delay:2.4s}
@keyframes tw{50%{opacity:.08}}
.haze{animation:hz 7s ease-in-out infinite}@keyframes hz{50%{opacity:.55}}
.pulse{animation:pl 2.4s steps(6) infinite;transform-box:fill-box;transform-origin:center}
@keyframes pl{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.4);opacity:0}}
.scan{animation:sc 7s cubic-bezier(.6,0,.4,1) infinite}@keyframes sc{0%{transform:translateY(-40px)}60%,100%{transform:translateY(var(--h))}}
.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.col{animation:wv 6s linear infinite}@keyframes wv{0%,14%,100%{opacity:1}5%{opacity:.35}}
.sweep{animation:sw 6s steps(40) infinite}@keyframes sw{0%{transform:translateX(-60px)}70%,100%{transform:translateX(var(--w))}}
.blk{animation:bk 4s steps(1) infinite}@keyframes bk{0%,100%{opacity:1}92%{opacity:.4}}
/* every animation loops from a fully visible state, so a paused or off-screen image still shows its content */
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def notch(w, h, s=4, x=0, y=0):
    """A rectangle with two-step pixel corners."""
    p = [(2*s, 0), (w-2*s, 0), (w-2*s, s), (w-s, s), (w-s, 2*s), (w, 2*s), (w, h-2*s), (w-s, h-2*s), (w-s, h-s), (w-2*s, h-s),
         (w-2*s, h), (2*s, h), (2*s, h-s), (s, h-s), (s, h-2*s), (0, h-2*s), (0, 2*s), (s, 2*s), (s, s), (2*s, s)]
    return "M" + "L".join(f"{x+a:g} {y+b:g}" for a, b in p) + "Z"


def svg(name, w, h, body, label, uid=""):
    defs = (f'<defs><pattern id="g{uid}" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".045"/></pattern>'
            f'<radialGradient id="hz{uid}"><stop offset="0" stop-color="{SIGNAL}" stop-opacity=".16"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="ea{uid}"><stop offset=".6" stop-color="{EARTH}" stop-opacity=".45"/><stop offset=".8" stop-color="{EARTH_DEEP}" stop-opacity=".3"/><stop offset="1" stop-color="{EARTH_DEEP}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="sc{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SIGNAL}" stop-opacity="0"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity=".07"/></linearGradient>'
            f'<pattern id="px{uid}" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="{SIGNAL}" opacity=".05"/></pattern>'
            f'<clipPath id="cl{uid}"><path d="{notch(w, h, 5)}"/></clipPath></defs>')
    open(f"assets/{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">'
        f"{STYLE}{defs}{body}</svg>")


def earth(ex, ey, er, uid):
    return (f'<circle cx="{ex}" cy="{ey}" r="{er*1.25}" fill="url(#ea{uid})"/>'
            f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="#06080c"/><circle cx="{ex}" cy="{ey}" r="{er}" fill="url(#px{uid})" stroke="{SIGNAL}" stroke-opacity=".55"/>'
            f'<circle cx="{ex}" cy="{ey}" r="{er+5}" fill="none" stroke="{SIGNAL}" stroke-opacity=".08" stroke-width="8"/>')


def stars(w, h, n, seed, avoid=()):
    out = ""
    for k in range(n):
        x = (seed * 97 + k * 211) % (w - 20) + 10
        y = (seed * 53 + k * 137) % (h - 20) + 10
        if any(ax <= x <= ax + aw and ay <= y <= ay + ah for ax, ay, aw, ah in avoid):
            continue
        s = 2 + (k % 3 == 0)
        out += f'<rect class="tw {"abc"[k % 3]}" x="{x}" y="{y}" width="{s}" height="{s}" fill="#fff" opacity=".55"/>'
    return out


def panel(w, h, uid="", haze=(.85, 0), earth_at=None, nstars=6, scan_delay=None, seed=1, avoid=()):
    """Site-style surface with pixel corners: space fill, hairline grid, breathing haze, optional Earth limb, stars, scanline."""
    hx, hy = haze
    out = (f'<g clip-path="url(#cl{uid})"><rect width="{w}" height="{h}" fill="{SPACE}"/>'
           f'<rect width="{w}" height="{h}" fill="url(#g{uid})"/>'
           f'<ellipse class="haze" cx="{w*hx}" cy="{h*hy}" rx="{w*.55}" ry="{h*.9}" fill="url(#hz{uid})"/>')
    if earth_at:
        out += earth(*earth_at, uid)
    out += stars(w, h, nstars, seed, avoid)
    if scan_delay is not None:
        out += f'<rect class="scan" style="animation-delay:{scan_delay}s;--h:{h+40}px" width="{w}" height="40" fill="url(#sc{uid})"/>'
    return out + ("</g>" + f'<path d="{notch(w-1, h-1, 5, .5, .5)}" fill="none" stroke="{LINE}"/>'
                  f'<path d="M20 1.5H{w-20}" stroke="#fff" stroke-opacity=".07"/>')


def sprite(name, x, y, k=1, m=None):
    """A frame strip (a pixelfx effect by default) embedded as a PNG, stepped through with CSS steps()."""
    m = m or FX["effects"][name]
    w, h, n = m["w"], m["h"], m["n"]
    data = base64.b64encode(open(f"assets/fx/{name}.png", "rb").read()).decode()
    return (f'<style>.s-{name}{{animation:s-{name} {n/m["fps"]:.3f}s steps({n}) infinite}}'
            f'@keyframes s-{name}{{to{{transform:translateX(-{w*n}px)}}}}</style>'
            f'<svg x="{x}" y="{y}" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}" overflow="hidden">'
            f'<image class="s-{name}" width="{w*n}" height="{h}" style="image-rendering:pixelated" href="data:image/png;base64,{data}"/></svg>')


def slot(x, y, w, h, name, label=""):
    """An item-slot screen with a pixelfx effect centred in it at the largest whole-pixel scale that fits."""
    m = FX["effects"][name]
    k = max(1, min((w - 8) // m["w"], (h - 8) // m["h"]))
    sx, sy = x + (w - m["w"] * k) // 2, y + (h - m["h"] * k) // 2
    t = 6  # corner tick length
    ticks = "".join(f'<path d="M{a} {b+t*dy}v{-t*dy}h{t*dx}" fill="none" stroke="{SIGNAL}" stroke-width="2" opacity=".8"/>'
                    for a, b, dx, dy in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)])
    out = f'<path d="{notch(w, h, 3, x, y)}" fill="{SCREEN}" stroke="{LINE}"/>' + sprite(name, sx, sy, k) + ticks
    if label:
        out += pix(x + 8, y + h - 12, label, 1, MUTE, "mini")[0]
    return out


def text(x, y, s, size, fill, font=SANS, weight=400, anchor="start", ls=0, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<text{c} x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{e(s)}</text>')


def hud(x, y, s, fill=MUTE, anchor="start", upper=True):
    return text(x, y, s.upper() if upper else s, 10.5, fill, MONO, 500, anchor, ls=1.6)


def lines(x, y, s, size, fill, width_chars, lh):
    return "".join(text(x, y + i * lh, l, size, fill) for i, l in enumerate(textwrap.wrap(s, width_chars)))


def chips(x, y, items, maxw):
    out, cx = "", x
    for it in items:
        w = len(it) * 6.6 + 18
        if cx + w > x + maxw:
            break
        out += (f'<path d="{notch(w, 22, 2, cx, y)}" fill="{CHIP}" stroke="{LINE}"/>'
                + text(cx + w / 2, y + 15, it, 11.5, ASH, anchor="middle"))
        cx += w + 6
    return out


def live_dot(x, y):
    return (f'<rect class="pulse" x="{x-3}" y="{y-3}" width="6" height="6" fill="{SIGNAL}"/>'
            f'<rect x="{x-3}" y="{y-3}" width="6" height="6" fill="{SIGNAL}"/>')


def heading(x, y, s, k, fill=INK):
    """Pixel heading with a one-font-pixel deep-cyan drop shadow, the way old title screens did it."""
    sh, w = pix(x + k, y + k, s, k, DEEP)
    return sh + pix(x, y, s, k, fill)[0], w


def button(name, label, filled=False):
    _, tw = pix(0, 0, label, 2, INK, "mini")
    w = tw + 36
    fill, fg = (SIGNAL, SPACE) if filled else (PANEL, INK)
    svg(name, w, 36, f'<path d="{notch(w-1, 35, 3, .5, .5)}" fill="{fill}" stroke="{SIGNAL if filled else LINE}"/>'
        + pix(18, 13, label, 2, fg, "mini")[0], label)


os.makedirs("assets", exist_ok=True)
button("btn-portfolio", "VISIT PORTFOLIO >", filled=True)
button("btn-resume", "RESUME")
button("btn-linkedin", "LINKEDIN")
button("btn-email", "EMAIL")

W = 840
meta = "LONDON, UK  ·  MSC AI APPLICATIONS & INNOVATION, IMPERIAL COLLEGE LONDON  ·  MARIIIIIIO.CLOUD"
svg("meta", W, 28, text(W / 2, 18, meta, 10.5, MUTE, MONO, 500, "middle", ls=1.4), meta)

# banner: the avatar drifting in zero g over a pixel Earth (space.mjs renders both from the portfolio's assets).
# The earlier pixel banner with item slots is kept as backup/banner-pixel-v1.svg.
SP = json.load(open("assets/fx/space.json"))
BW, BH = 1200, 340
EX, EY, ER, EK = 1000, 880, 660, 5  # globe centre and radius; EK screen px per map px
tw, th = SP["earth"]["w"] * EK, SP["earth"]["h"] * EK
ex0 = EX - SP["earth"]["w"] // 2 * EK  # longitude 0 (London) faces us at the start
ey0 = EY - ER - 17 * EK  # map row 17 (~66N) sits at the limb, so the North Atlantic and Europe show
emap = base64.b64encode(open("assets/fx/earth.png", "rb").read()).decode()
name_svg, nw = heading(0, 0, "WALLACE CHEN", 7)
handle, hw_ = pix(0, 0, "> MARIIIIIIO", 4, SIGNAL, "mini")
b = (f'<style>.spin{{animation:spin 240s steps({SP["earth"]["w"]}) infinite}}@keyframes spin{{to{{transform:translateX({tw}px)}}}}'
     f'.bob{{animation:bob 7s steps(14) infinite}}@keyframes bob{{50%{{transform:translate(-8px,-12px)}}}}</style>'
     f'<defs><clipPath id="globe"><circle cx="{EX}" cy="{EY}" r="{ER}"/></clipPath>'
     f'<radialGradient id="shade" cx=".3" cy=".08" r=".75"><stop offset="0" stop-color="#04060c" stop-opacity="0"/>'
     f'<stop offset=".45" stop-color="#04060c" stop-opacity=".25"/><stop offset="1" stop-color="#04060c" stop-opacity=".92"/></radialGradient>'
     f'<radialGradient id="atmo"><stop offset=".9" stop-color="{SIGNAL}" stop-opacity="0"/><stop offset=".965" stop-color="{SIGNAL}" stop-opacity=".22"/>'
     f'<stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient></defs>'
     f'<g clip-path="url(#clb)"><rect width="{BW}" height="{BH}" fill="{SPACE}"/>'
     f'<ellipse class="haze" cx="{EX}" cy="{EY-ER}" rx="{BW*.5}" ry="{BH*.6}" fill="url(#hzb)"/>'
     + stars(BW, BH, 80, 4, avoid=[(40, 60, 560, 210)])
     + f'<circle cx="{EX}" cy="{EY}" r="{ER*1.06:.0f}" fill="url(#atmo)"/>'
     f'<g clip-path="url(#globe)"><rect x="{EX-ER}" y="{EY-ER}" width="{2*ER}" height="{2*ER}" fill="#0a1a33"/>'
     f'<g class="spin">' + "".join(f'<image x="{ex0 + i*tw}" y="{ey0}" width="{tw}" height="{th}" style="image-rendering:pixelated" href="data:image/png;base64,{emap}"/>' for i in (-1, 0, 1))
     + f'</g><rect x="{EX-ER}" y="{EY-ER}" width="{2*ER}" height="{2*ER}" fill="url(#pxb)"/>'
     f'<rect x="{EX-ER}" y="{EY-ER}" width="{2*ER}" height="{2*ER}" fill="url(#shade)"/></g>'
     f'<circle cx="{EX}" cy="{EY}" r="{ER}" fill="none" stroke="{SIGNAL}" stroke-width="2" opacity=".85"/>'
     f'<g class="bob">{sprite("avatar", 800, 16, 2, SP["avatar"])}</g></g>'
     f'<path d="{notch(BW-1, BH-1, 6, .5, .5)}" fill="none" stroke="{LINE}"/>'
     f'<g stroke="{SIGNAL}" stroke-width="2" fill="none" opacity=".6"><path d="M24 48V24h24M1176 48V24h-24M24 292v24h24M1176 292v24h-24"/></g>'
     + hud(44, 46, "Sector_01 · London, UK", "#8a96a0")
     + text(1156, 46, "SIGNAL ", 12, "#8a96a0", MONO, 500, "end", 2).replace("</text>", "")
     + f'<tspan fill="{SIGNAL}" class="cur">■■■■□</tspan></text>'
     + f'<g transform="translate(64 92)">{name_svg}</g>'
     + f'<g transform="translate(64 166)">{handle}<rect class="cur" x="{hw_ + 8}" y="0" width="12" height="20" fill="{SIGNAL}"/></g>'
     + text(64, 228, "AI tools, Apple-platform apps and research systems", 17, "#9aa4ad")
     + text(64, 252, "that have to prove they work.", 17, "#9aa4ad"))
svg("banner", BW, BH, b, "Wallace Chen (Mariiiiiio), drifting in space over the Earth: AI tools, Apple-platform apps and research systems that have to prove they work.", "b")

# about
H = 264
b = panel(W, H, "a", haze=(.9, .1), earth_at=(W + 40, H + 150, 250), nstars=9, seed=3)
b += hud(32, 44, "About · Sector_01") + text(32, 86, "AI engineer who designs the system first.", 28, INK, ls=-.3)
b += lines(32, 120, "I build with large language models and multi-agent tooling. Most of my effort goes into "
           "requirements, architecture and choosing the right tools, and every system I ship has to show its evidence.", 14.5, ASH, 104, 22)
b += f'<path d="M32 176.5H{W-32}" stroke="{LINE}" stroke-dasharray="4 4"/>'
for i, (n, l) in enumerate([("2+2", "journal & IEEE papers"), ("0.964", "mAP@50, FusionPalmID"), ("102,757", "equipment nodes mapped at Micron")]):
    x = 32 + i * (W - 64) / 3
    b += heading(x, 194, n, 3)[0] + hud(x, 240, l, upper=False)
svg("about", W, H, b, "About: AI engineer who designs the system first.", "a")


def section(name, title, sub, fx, seed):
    H = 112
    b = panel(W, H, name, haze=(.15, 0), nstars=7, seed=seed, avoid=[(W - 170, 0, 170, H)])
    t, tw = heading(32, 28, title, 4)
    b += t + f'<rect class="cur" x="{32 + tw + 10}" y="28" width="12" height="28" fill="{SIGNAL}"/>'
    b += text(32, 88, sub, 14, ASH)
    b += slot(W - 152, 8, 136, 96, fx)
    svg(name, W, H, b, f"{title}: {sub}", name)


section("sec-work", "SELECTED WORK", "Six projects, each with its evidence.", "gem", 5)
section("sec-live", "TELEMETRY", "What I've been shipping lately. Updated daily.", "orb", 8)
section("sec-stack", "TOOLKIT", "What I reach for.", "key", 11)

# live telemetry
H = 330
b = panel(W, H, "t", haze=(.5, 1.1), nstars=8, seed=7, avoid=[(0, 60, W, 200)])
b += live_dot(38, 39) + hud(50, 43, f"Live · @{USER}", SIGNAL) + hud(W - 32, 43, f"Last sync {TODAY} UTC", anchor="end")
for i, (n, l) in enumerate([(f'{CAL["totalContributions"]:,}', "contributions · 12 mo"), (f"{CUR}D", "current streak"),
                            (f"{LONGEST}D", "longest streak"), (str(STARS), f'stars · {U["repositories"]["totalCount"]} public repos')]):
    x = 32 + i * (W - 64) / 4
    b += heading(x, 64, n, 4)[0] + hud(x, 114, l)
mx = max([d["contributionCount"] for d in DAYS] + [1])
cell, gap, x0, y0 = 11, 3, 32, 140
ramp = [CHIP, "#1b4a57", "#2f8aa0", "#4fc1dc", SIGNAL]
for wi, week in enumerate(CAL["weeks"]):
    b += f'<g class="col" style="animation-delay:{wi*6*0.7/53:.3f}s">'
    for d in week["contributionDays"]:
        c = d["contributionCount"]
        lv = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
        wd = datetime.date.fromisoformat(d["date"]).isoweekday() % 7
        b += f'<rect x="{x0 + wi*(cell+gap)}" y="{y0 + wd*(cell+gap)}" width="{cell}" height="{cell}" fill="{ramp[lv]}"/>'
    b += "</g>"
hw = len(CAL["weeks"]) * (cell + gap)
b += f'<rect class="sweep" style="--w:{hw+60}px" x="{x0}" y="{y0-4}" width="56" height="{7*(cell+gap)+4}" fill="{SIGNAL}" opacity=".10"/>'
tot = sum(LANGS.values()) or 1
top = [kv for kv in sorted(LANGS.items(), key=lambda kv: -kv[1])[:5] if kv[1] / tot >= .01]
other = tot - sum(v for _, v in top)
segs = top + ([("Other", other)] if other / tot >= .01 else [])
cols = [SIGNAL, "#3fa9c4", EARTH, "#5b6b8c", "#3a3d46", "#26272c"]
ly, lx, lw = 266, 32, W - 64
b += hud(lx, ly - 10, "Languages · by bytes in public repos")
# an HP-bar of 8px blocks; each language gets a whole number of blocks
blocks, bw = int(lw // 8), 8
acc, cum = 0, 0
for i, (n, v) in enumerate(segs):
    cum += v
    end = round(blocks * cum / tot)
    b += "".join(f'<rect x="{lx + j*bw}" y="{ly}" width="{bw-2}" height="10" fill="{cols[i]}"/>' for j in range(acc, end))
    acc = end
cx = lx
for i, (n, v) in enumerate(segs):
    label = f"{n} {100*v/tot:.0f}%"
    b += f'<rect x="{cx}" y="{ly+25}" width="8" height="8" fill="{cols[i]}"/>' + text(cx + 14, ly + 33, label, 12, ASH)
    cx += len(label) * 7 + 34
svg("telemetry", W, H, b, f'Live GitHub stats: {CAL["totalContributions"]} contributions in the last year, current streak {CUR} days, '
    f"longest {LONGEST} days, {STARS} stars. Top languages: " + ", ".join(n for n, _ in top), "t")

# project cards
CW, CH = 414, 268
PROJECTS = [
    ("FusionPalmID", "palm", "Biometrics · Research", "FusionPalmID", "Contactless authentication that fuses palm print and palm vein images.",
     ("0.964", "mAP@50"), "Published · The Visual Computer, 2025", ["Python", "YOLOv12", "PyTorch", "OpenCV"]),
    ("Ora-Probata", "core", "Quant · Research tool", "Ora Probata", "An evidence-first investing workstation: a signal reaches the screen only after it has proven itself.",
     ("45", "research rounds"), "Paper trading · self-hosted", ["Python", "FastAPI", "WebSocket", "ECharts"]),
    ("LectFolio", "plasma", "macOS · On-device speech", "LectFolio", "Follow an English lecture live, then leave with the key points as notes in your language.",
     ("69", "automated tests"), "Coming to the Mac App Store", ["Swift", "SwiftUI", "Speech", "Translation"]),
    ("Gradatim", "runes", "Agent skills · Platform", "Gradatim", "Agent skills that turn a dependency spreadsheet into a tested, deployable graph platform.",
     ("7", "agent skills"), "Works with Claude Code, Codex, Cursor", ["Python", "Django", "PostgreSQL", "HTMX"]),
    ("Ratiocinator", "coin", "iOS · Local-first", "Ratiocinator", "A local-first iPhone budget that answers how much you can spend right now.",
     ("90", "day cash-flow forecast"), "In my own daily use", ["Swift 6", "SwiftUI", "GRDB", "WidgetKit"]),
    ("pionex-tg-bot", "crystal", "AI agent · Telegram", "Pionex Telegram AI Bot", "Manage spot grid trading bots by chatting in Chinese or English.",
     ("16", "unit tests passing"), "Claude tool use · Docker", ["Python", "Claude", "Telegram", "Docker"]),
]
HAZES = [(.9, 0), (.1, 0), (.9, 1), (.1, 1), (.9, 0), (.1, 0)]
SW, SH = 132, 104  # item slot
for k, (repo, fx, eb, title, tag, (num, numl), status, stack) in enumerate(PROJECTS):
    uid = f"c{k}"
    b = panel(CW, CH, uid, haze=HAZES[k], nstars=5, scan_delay=round(k * 1.1, 1), seed=k + 20, avoid=[(CW - SW - 30, 0, SW + 30, SH + 30)])
    b += slot(CW - SW - 18, 18, SW, SH, fx)
    b += hud(28, 44, eb) + text(28, 70, title, 19, INK, weight=500)
    b += text(28, 96, f"★ {REPOS.get(repo, {}).get('stargazerCount', 0)}   ↗ view repo", 11.5, MUTE, MONO)
    b += lines(28, 146, tag, 13.5, ASH, 54, 20)
    t, tw = heading(28, 180, num, 3)
    b += t + hud(28 + tw + 12, 199, numl, upper=False)
    b += live_dot(32, 218) + text(44, 222, status, 11.5, ASH, MONO)
    b += chips(28, 234, stack, CW - 56)
    svg(f"card-{repo.lower()}", CW, CH, b, f"{title}: {tag} {num} {numl}. {status}.", uid)

# toolkit
GROUPS = [("AI & research", ["Claude API", "Multi-agent", "PyTorch", "YOLO", "OpenCV"]),
          ("Apple platforms", ["Swift", "SwiftUI", "App Intents", "WidgetKit", "Vision"]),
          ("Backend & data", ["Python", "FastAPI", "Django", "PostgreSQL", "Docker"])]
H = 42 + len(GROUPS) * 44
b = panel(W, H, "s", haze=(.95, .5), earth_at=(W + 60, H / 2, 120), nstars=6, seed=13)
for i, (g, items) in enumerate(GROUPS):
    y = 32 + i * 44
    b += hud(32, y + 15, g) + chips(220, y, items, W - 300)
    if i:
        b += f'<path d="M32 {y-11.5}H{W-140}" stroke="{LINE}" stroke-dasharray="4 4"/>'
svg("stack", W, H, b, "Toolkit: " + "; ".join(f"{g}: {', '.join(x)}" for g, x in GROUPS), "s")
print(f"ok · {CAL['totalContributions']} contributions · streak {CUR}/{LONGEST} · {STARS} stars · langs {[n for n,_ in top]}")
