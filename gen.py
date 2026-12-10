"""Builds the README's SVG components in assets/. Run: python3 gen.py
Live numbers come from the GitHub GraphQL API (token: $GH_TOKEN, else `gh auth token`).
If the API call fails, the script fails and the committed SVGs stay as they were.
Palette and motifs follow mariiiiiio.cloud: #090909 space, #111114 panel, #232328 line,
#6fe2ff signal, Earth blues, hairline grid under a cyan haze, mono HUD labels.
Sizes are the on-page size (README column ~840px), so text renders 1:1."""
import datetime, json, os, subprocess, textwrap, urllib.request
from html import escape as e

SPACE, PANEL, LINE, INK, MUTE, SIGNAL = "#090909", "#111114", "#232328", "#f7f9fa", "#8b8c90", "#6fe2ff"
EARTH, EARTH_DEEP, ASH, CHIP = "#2b5fa3", "#0d2342", "#b4b6bb", "#16161a"
SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Geist Mono','JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
USER = "Mariiiiiio"
# ponytail: byte counts for these are mostly generated output, not code I wrote
IGNORE_LANGS = {"HTML", "Jupyter Notebook", "TeX", "PostScript", "Makefile", "Dockerfile"}
os.makedirs("assets", exist_ok=True)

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
.pulse{animation:pl 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pl{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.2);opacity:0}}
.orbit{animation:ob 9s linear infinite}@keyframes ob{to{transform:rotate(360deg)}}
.scan{animation:sc 7s cubic-bezier(.6,0,.4,1) infinite}@keyframes sc{0%{transform:translateY(-40px)}60%,100%{transform:translateY(var(--h))}}
.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.col{animation:wv 6s linear infinite}@keyframes wv{0%,14%,100%{opacity:1}5%{opacity:.35}}
.sweep{animation:sw 6s linear infinite}@keyframes sw{0%{transform:translateX(-60px)}70%,100%{transform:translateX(var(--w))}}
/* every animation loops from a fully visible state, so a paused or off-screen image still shows its content */
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def svg(name, w, h, body, label, uid=""):
    defs = (f'<defs><pattern id="g{uid}" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".045"/></pattern>'
            f'<radialGradient id="hz{uid}"><stop offset="0" stop-color="{SIGNAL}" stop-opacity=".16"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="ea{uid}"><stop offset=".6" stop-color="{EARTH}" stop-opacity=".45"/><stop offset=".8" stop-color="{EARTH_DEEP}" stop-opacity=".3"/><stop offset="1" stop-color="{EARTH_DEEP}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="sc{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SIGNAL}" stop-opacity="0"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity=".07"/></linearGradient>'
            f'<clipPath id="cl{uid}"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>')
    open(f"assets/{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">'
        f"{STYLE}{defs}{body}</svg>")


def panel(w, h, uid="", haze=(.85, 0), earth=None, stars=6, scan_delay=None, seed=1):
    """Site-style surface: space fill, hairline grid, breathing cyan haze, optional Earth limb, stars, scanline."""
    hx, hy = haze
    out = (f'<g clip-path="url(#cl{uid})"><rect width="{w}" height="{h}" fill="{SPACE}"/>'
           f'<rect width="{w}" height="{h}" fill="url(#g{uid})"/>'
           f'<ellipse class="haze" cx="{w*hx}" cy="{h*hy}" rx="{w*.55}" ry="{h*.9}" fill="url(#hz{uid})"/>')
    if earth:
        ex, ey, er = earth
        out += (f'<circle cx="{ex}" cy="{ey}" r="{er*1.25}" fill="url(#ea{uid})"/>'
                f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="#06080c" stroke="{SIGNAL}" stroke-opacity=".55"/>'
                f'<circle cx="{ex}" cy="{ey}" r="{er+5}" fill="none" stroke="{SIGNAL}" stroke-opacity=".08" stroke-width="8"/>')
    for k in range(stars):
        x = (seed * 97 + k * 211) % (w - 20) + 10
        y = (seed * 53 + k * 137) % (h - 20) + 10
        out += f'<rect class="tw {"abc"[k % 3]}" x="{x}" y="{y}" width="2" height="2" fill="#fff" opacity=".55"/>'
    if scan_delay is not None:
        out += f'<rect class="scan" style="animation-delay:{scan_delay}s;--h:{h+40}px" width="{w}" height="40" fill="url(#sc{uid})"/>'
    return out + ("</g>" + f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{LINE}"/>'
                  f'<path d="M16 1.5H{w-16}" stroke="#fff" stroke-opacity=".07"/>')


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
        out += (f'<rect x="{cx}" y="{y}" width="{w}" height="22" rx="6" fill="{CHIP}" stroke="{LINE}"/>'
                + text(cx + w / 2, y + 15, it, 11.5, ASH, anchor="middle"))
        cx += w + 6
    return out


def live_dot(x, y):
    return f'<circle class="pulse" cx="{x}" cy="{y}" r="3" fill="{SIGNAL}"/><circle cx="{x}" cy="{y}" r="3" fill="{SIGNAL}"/>'


ICONS = {
    "palm": '<path d="M7 13V6.5a1.5 1.5 0 0 1 3 0V11m0-5.5V4.5a1.5 1.5 0 0 1 3 0V11m0-5a1.5 1.5 0 0 1 3 0v5m0-3a1.5 1.5 0 0 1 3 0v7a7 7 0 0 1-12.6 4.2L4.2 15.6a1.6 1.6 0 0 1 2.5-2"/>',
    "chart": '<path d="M5 20V10M5 7V4M12 20v-4M12 13V5M19 20v-8M19 9V6"/><rect x="3.5" y="7" width="3" height="3" rx=".6"/><rect x="10.5" y="13" width="3" height="3" rx=".6"/><rect x="17.5" y="9" width="3" height="3" rx=".6"/>',
    "wave": '<path d="M3 12h2M7 8v8M11 5v14M15 9v6M19 7v10"/>',
    "graph": '<circle cx="5" cy="6" r="2.2"/><circle cx="19" cy="6" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.2 6h9.6M6.2 8l4.6 8M17.8 8l-4.6 8"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2.5"/><path d="M3 10h18M16 14.5h2"/><path d="M6 6l9-3 1.5 3"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
}


def icon(cx, cy, name):
    return (f'<circle cx="{cx}" cy="{cy}" r="30" fill="none" stroke="{SIGNAL}" stroke-opacity=".14" stroke-dasharray="2 4"/>'
            f'<g class="orbit" style="transform-origin:{cx}px {cy}px"><circle cx="{cx+30}" cy="{cy}" r="2.5" fill="{SIGNAL}"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="22" fill="{PANEL}" stroke="{LINE}"/>'
            f'<g transform="translate({cx-12} {cy-12})" fill="none" stroke="{INK}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def button(name, label, w, filled=False):
    fill, fg = (SIGNAL, SPACE) if filled else (PANEL, INK)
    svg(name, w, 36, f'<rect x=".5" y=".5" width="{w-1}" height="35" rx="8" fill="{fill}" stroke="{SIGNAL if filled else LINE}"/>'
        + text(w / 2, 23, label, 13, fg, weight=600 if filled else 500, anchor="middle"), label)


button("btn-portfolio", "Visit portfolio ↗", 150, filled=True)
button("btn-resume", "Résumé", 92)
button("btn-linkedin", "LinkedIn", 98)
button("btn-email", "Email", 80)

W = 840
meta = "LONDON, UK  ·  MSC AI APPLICATIONS & INNOVATION, IMPERIAL COLLEGE LONDON  ·  MARIIIIIIO.CLOUD"
svg("meta", W, 28, text(W / 2, 18, meta, 10.5, MUTE, MONO, 500, "middle", ls=1.4), meta)

# about
H = 264
b = panel(W, H, "a", haze=(.9, .1), earth=(W + 40, H + 150, 250), stars=9, seed=3)
b += hud(32, 44, "About · Sector_01") + text(32, 86, "AI engineer who designs the system first.", 28, INK, ls=-.3)
b += lines(32, 120, "I build with large language models and multi-agent tooling. Most of my effort goes into "
           "requirements, architecture and choosing the right tools, and every system I ship has to show its evidence.", 14.5, ASH, 104, 22)
b += f'<path d="M32 176.5H{W-32}" stroke="{LINE}"/>'
for i, (n, l) in enumerate([("2 + 2", "journal & IEEE papers"), ("0.964", "mAP@50, FusionPalmID"), ("102,757", "equipment nodes mapped at Micron")]):
    x = 32 + i * (W - 64) / 3
    b += text(x, 214, n, 26, INK, weight=500) + hud(x, 236, l, upper=False)
svg("about", W, H, b, "About: AI engineer who designs the system first.", "a")


def section(name, eb, title, seed):
    b = panel(W, 84, name, haze=(.15, 0), stars=7, seed=seed)
    b += hud(32, 34, eb, SIGNAL) + text(32, 64, title, 22, INK, ls=-.2).replace(
        "</text>", f'<tspan class="cur" fill="{SIGNAL}" font-family="{MONO}"> _</tspan></text>')
    svg(name, W, 84, b, f"{eb}: {title}", name)


section("sec-work", "Selected work", "Six projects, each with its evidence.", 5)
section("sec-live", "Telemetry · updated daily", "What I've been shipping lately.", 8)
section("sec-stack", "Toolkit", "What I reach for.", 11)

# live telemetry
H = 330
b = panel(W, H, "t", haze=(.5, 1.1), stars=8, seed=7)
b += live_dot(38, 39) + hud(50, 43, f"Live · @{USER}", SIGNAL) + hud(W - 32, 43, f"Last sync {TODAY} UTC", anchor="end")
for i, (n, l) in enumerate([(f'{CAL["totalContributions"]:,}', "contributions · 12 mo"), (f"{CUR}d", "current streak"),
                            (f"{LONGEST}d", "longest streak"), (str(STARS), f'stars · {U["repositories"]["totalCount"]} public repos')]):
    x = 32 + i * (W - 64) / 4
    b += text(x, 92, n, 30, INK, weight=500) + hud(x, 114, l)
mx = max([d["contributionCount"] for d in DAYS] + [1])
cell, gap, x0, y0 = 11, 3, 32, 140
ramp = [CHIP, "#1b4a57", "#2f8aa0", "#4fc1dc", SIGNAL]
for wi, week in enumerate(CAL["weeks"]):
    b += f'<g class="col" style="animation-delay:{wi*6*0.7/53:.3f}s">'
    for d in week["contributionDays"]:
        c = d["contributionCount"]
        lv = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
        wd = datetime.date.fromisoformat(d["date"]).isoweekday() % 7
        b += f'<rect x="{x0 + wi*(cell+gap)}" y="{y0 + wd*(cell+gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{ramp[lv]}"/>'
    b += "</g>"
hw = len(CAL["weeks"]) * (cell + gap)
b += f'<rect class="sweep" style="--w:{hw+60}px" x="{x0}" y="{y0-4}" width="60" height="{7*(cell+gap)+4}" fill="{SIGNAL}" opacity=".10"/>'
tot = sum(LANGS.values()) or 1
top = [kv for kv in sorted(LANGS.items(), key=lambda kv: -kv[1])[:5] if kv[1] / tot >= .01]
other = tot - sum(v for _, v in top)
segs = top + ([("Other", other)] if other / tot >= .01 else [])
cols = [SIGNAL, "#3fa9c4", EARTH, "#5b6b8c", "#3a3d46", "#26272c"]
ly, lx, lw = 266, 32, W - 64
b += hud(lx, ly - 10, "Languages · by bytes in public repos")
cx = lx
for i, (n, v) in enumerate(segs):
    sw = lw * v / tot
    b += f'<rect x="{cx:.1f}" y="{ly}" width="{max(sw-2,1):.1f}" height="8" rx="2" fill="{cols[i]}"/>'
    cx += sw
cx = lx
for i, (n, v) in enumerate(segs):
    label = f"{n} {100*v/tot:.0f}%"
    b += f'<rect x="{cx}" y="{ly+24}" width="8" height="8" rx="2" fill="{cols[i]}"/>' + text(cx + 14, ly + 32, label, 12, ASH)
    cx += len(label) * 7 + 34
svg("telemetry", W, H, b, f'Live GitHub stats: {CAL["totalContributions"]} contributions in the last year, current streak {CUR} days, '
    f"longest {LONGEST} days, {STARS} stars. Top languages: " + ", ".join(n for n, _ in top), "t")

# project cards
CW, CH = 414, 268
PROJECTS = [
    ("FusionPalmID", "palm", "Biometrics · Research", "FusionPalmID", "Contactless authentication that fuses palm print and palm vein images.",
     ("0.964", "mAP@50"), "Published · The Visual Computer, 2025", ["Python", "YOLOv12", "PyTorch", "OpenCV"]),
    ("Ora-Probata", "chart", "Quant · Research tool", "Ora Probata", "An evidence-first investing workstation: a signal reaches the screen only after it has proven itself.",
     ("45", "research rounds"), "Paper trading · self-hosted", ["Python", "FastAPI", "WebSocket", "ECharts"]),
    ("LectFolio", "wave", "macOS · On-device speech", "LectFolio", "Follow an English lecture live, then leave with the key points as notes in your language.",
     ("69", "automated tests"), "Coming to the Mac App Store", ["Swift", "SwiftUI", "Speech", "Translation"]),
    ("Gradatim", "graph", "Agent skills · Platform", "Gradatim", "Agent skills that turn a dependency spreadsheet into a tested, deployable graph platform.",
     ("7", "agent skills"), "Works with Claude Code, Codex, Cursor", ["Python", "Django", "PostgreSQL", "HTMX"]),
    ("Ratiocinator", "wallet", "iOS · Local-first", "Ratiocinator", "A local-first iPhone budget that answers how much you can spend right now.",
     ("90", "day cash-flow forecast"), "In my own daily use", ["Swift 6", "SwiftUI", "GRDB", "WidgetKit"]),
    ("pionex-tg-bot", "chat", "AI agent · Telegram", "Pionex Telegram AI Bot", "Manage spot grid trading bots by chatting in Chinese or English.",
     ("16", "unit tests passing"), "Claude tool use · Docker", ["Python", "Claude", "Telegram", "Docker"]),
]
HAZES = [(.9, 0), (.1, 0), (.9, 1), (.1, 1), (.9, 0), (.1, 0)]
for k, (repo, ic, eb, title, tag, (num, numl), status, stack) in enumerate(PROJECTS):
    uid = f"c{k}"
    b = panel(CW, CH, uid, haze=HAZES[k], stars=5, scan_delay=round(k * 1.1, 1), seed=k + 20)
    b += icon(52, 54, ic) + hud(96, 46, eb) + text(96, 70, title, 19, INK, weight=500)
    b += text(CW - 28, 48, f"★ {REPOS.get(repo, {}).get('stargazerCount', 0)}", 11.5, MUTE, MONO, anchor="end") + text(CW - 28, 70, "↗", 15, MUTE, anchor="end")
    b += lines(28, 116, tag, 13.5, ASH, 52, 20)
    b += text(28, 188, num, 26, INK, weight=500) + hud(28 + len(num) * 15.5 + 10, 187, numl, upper=False)
    b += live_dot(32, 208) + text(44, 212, status, 11.5, ASH, MONO)
    b += chips(28, 226, stack, CW - 56)
    svg(f"card-{repo.lower()}", CW, CH, b, f"{title}: {tag} {num} {numl}. {status}.", uid)

# toolkit
GROUPS = [("AI & research", ["Claude API", "Multi-agent", "PyTorch", "YOLO", "OpenCV"]),
          ("Apple platforms", ["Swift", "SwiftUI", "App Intents", "WidgetKit", "Vision"]),
          ("Backend & data", ["Python", "FastAPI", "Django", "PostgreSQL", "Docker"])]
H = 42 + len(GROUPS) * 44
b = panel(W, H, "s", haze=(.95, .5), earth=(W + 60, H / 2, 120), stars=6, seed=13)
for i, (g, items) in enumerate(GROUPS):
    y = 32 + i * 44
    b += hud(32, y + 15, g) + chips(220, y, items, W - 300)
    if i:
        b += f'<path d="M32 {y-11.5}H{W-140}" stroke="{LINE}"/>'
svg("stack", W, H, b, "Toolkit: " + "; ".join(f"{g}: {', '.join(x)}" for g, x in GROUPS), "s")
print(f"ok · {CAL['totalContributions']} contributions · streak {CUR}/{LONGEST} · {STARS} stars · langs {[n for n,_ in top]}")
