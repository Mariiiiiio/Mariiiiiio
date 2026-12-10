"""Builds the README's SVG components in assets/. Run: python3 gen.py
Style: Raycast-like dark system (#040506 canvas, hairline + inset-highlight cards,
Inter / mono) with the site's cyan (#6fe2ff) as the only accent, matching banner.svg.
Sizes are the on-page size (README column ~840px), so text renders 1:1."""
import os, textwrap
from html import escape as e

CANVAS, CARD, RECESS, BADGE = "#040506", "#07080a", "#111214", "#1b1c1e"
WHITE, ASH, SMOKE, MIST, IRON, SLATE = "#ffffff", "#9c9c9d", "#6a6b6c", "#e6e6e6", "#454647", "#2f3031"
ACCENT = "#6fe2ff"
SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Geist Mono','JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
os.makedirs("assets", exist_ok=True)


def svg(name, w, h, body, label):
    open(f"assets/{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">'
        f'<defs><linearGradient id="lift" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0d10"/><stop offset=".35" stop-color="{CARD}"/></linearGradient></defs>'
        f"{body}</svg>")


def card(w, h, r=16):
    # the "key" treatment: lifted fill, hairline ring, inset top highlight
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="url(#lift)" stroke="#ffffff" stroke-opacity=".11"/>'
            f'<path d="M{r} 1.5H{w-r}" stroke="#fff" stroke-opacity=".09"/>')


def text(x, y, s, size, fill, font=SANS, weight=400, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{e(s)}</text>')


def eyebrow(x, y, s, fill=SMOKE):
    return text(x, y, s.upper(), 10.5, fill, MONO, 500, ls=1.2)


def lines(x, y, s, size, fill, width_chars, lh):
    return "".join(text(x, y + i * lh, l, size, fill) for i, l in enumerate(textwrap.wrap(s, width_chars)))


def badges(x, y, items, maxw):
    out, cx = "", x
    for it in items:
        w = len(it) * 6.6 + 16
        if cx + w > x + maxw:
            break
        out += (f'<rect x="{cx}" y="{y}" width="{w}" height="22" rx="6" fill="{BADGE}"/>'
                + text(cx + w / 2, y + 15, it, 11.5, "#d7d8d9", anchor="middle"))
        cx += w + 6
    return out


# ---------- 24px line icons, drawn in Mist ----------
ICONS = {
    "palm": '<path d="M7 13V6.5a1.5 1.5 0 0 1 3 0V11m0-5.5V4.5a1.5 1.5 0 0 1 3 0V11m0-5a1.5 1.5 0 0 1 3 0v5m0-3a1.5 1.5 0 0 1 3 0v7a7 7 0 0 1-12.6 4.2L4.2 15.6a1.6 1.6 0 0 1 2.5-2"/>',
    "chart": '<path d="M5 20V10M5 7V4M12 20v-4M12 13V5M19 20v-8M19 9V6"/><rect x="3.5" y="7" width="3" height="3" rx=".6"/><rect x="10.5" y="13" width="3" height="3" rx=".6"/><rect x="17.5" y="9" width="3" height="3" rx=".6"/>',
    "wave": '<path d="M3 12h2M7 8v8M11 5v14M15 9v6M19 7v10M21 12h0"/>',
    "graph": '<circle cx="5" cy="6" r="2.2"/><circle cx="19" cy="6" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.2 6h9.6M6.2 8l4.6 8M17.8 8l-4.6 8"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2.5"/><path d="M3 10h18M16 14.5h2"/><path d="M6 6l9-3 1.5 3"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
}


def icon(cx, cy, name):
    return (f'<circle cx="{cx}" cy="{cy}" r="22" fill="{RECESS}" stroke="#fff" stroke-opacity=".08"/>'
            f'<g transform="translate({cx-12} {cy-12})" fill="none" stroke="{MIST}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# ---------- buttons (each its own image so each can be a link) ----------
def button(name, label, w, filled=False):
    h = 36
    fill, stroke, fg = (MIST, MIST, IRON) if filled else (RECESS, SLATE, "#d7d8d9")
    svg(name, w, h, f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{fill}" stroke="{stroke}"/>'
        + text(w / 2, 23, label, 13, fg, weight=500, anchor="middle"), label)


button("btn-portfolio", "Visit portfolio ↗", 150, filled=True)
button("btn-resume", "Résumé", 92)
button("btn-linkedin", "LinkedIn", 98)
button("btn-email", "Email", 80)

# ---------- footer-style meta strip ----------
W = 840
meta = "London, UK   |   MSc AI Applications & Innovation, Imperial College London   |   mariiiiiio.cloud"
svg("meta", W, 28, text(W / 2, 18, meta, 12, SMOKE, MONO, ls=.2, anchor="middle"), meta)

# ---------- about ----------
H = 264
stats = [("2 + 2", "journal & IEEE papers"), ("0.964", "mAP@50, FusionPalmID"), ("102,757", "equipment nodes mapped at Micron")]
body = card(W, H, 20) + eyebrow(32, 44, "About") + text(32, 86, "AI engineer who designs the system first.", 28, WHITE, ls=.1)
body += lines(32, 120, "I build with large language models and multi-agent tooling. Most of my effort goes into "
              "requirements, architecture and choosing the right tools, and every system I ship has to show its evidence.",
              14.5, ASH, 104, 22)
body += f'<path d="M32 176.5H{W-32}" stroke="#fff" stroke-opacity=".07"/>'
for i, (n, l) in enumerate(stats):
    x = 32 + i * (W - 64) / 3
    body += text(x, 214, n, 26, WHITE, weight=500) + text(x, 234, l, 12, SMOKE)
svg("about", W, H, body, "About: AI engineer who designs the system first.")

# ---------- section headers ----------
def section(name, eb, title):
    svg(name, W, 84, card(W, 84, 16) + eyebrow(32, 34, eb, ACCENT) + text(32, 64, title, 22, WHITE, ls=.1), f"{eb}: {title}")


section("sec-work", "Selected work", "Six projects, each with its evidence.")
section("sec-stack", "Toolkit", "What I reach for.")

# ---------- project cards ----------
CW, CH = 414, 268
PROJECTS = [
    ("fusionpalmid", "palm", "Biometrics · Research", "FusionPalmID",
     "Contactless authentication that fuses palm print and palm vein images.",
     ("0.964", "mAP@50"), "Published · The Visual Computer, 2025", ["Python", "YOLOv12", "PyTorch", "OpenCV"]),
    ("ora-probata", "chart", "Quant · Research tool", "Ora Probata",
     "An evidence-first investing workstation: a signal reaches the screen only after it has proven itself.",
     ("45", "research rounds"), "Paper trading · self-hosted", ["Python", "FastAPI", "WebSocket", "ECharts"]),
    ("lectfolio", "wave", "macOS · On-device speech", "LectFolio",
     "Follow an English lecture live, then leave with the key points as notes in your language.",
     ("69", "automated tests"), "Coming to the Mac App Store", ["Swift", "SwiftUI", "Speech", "Translation"]),
    ("gradatim", "graph", "Agent skills · Platform", "Gradatim",
     "Agent skills that turn a dependency spreadsheet into a tested, deployable graph platform.",
     ("7", "agent skills"), "Works with Claude Code, Codex, Cursor", ["Python", "Django", "PostgreSQL", "HTMX"]),
    ("ratiocinator", "wallet", "iOS · Local-first", "Ratiocinator",
     "A local-first iPhone budget that answers how much you can spend right now.",
     ("90", "day cash-flow forecast"), "In my own daily use", ["Swift 6", "SwiftUI", "GRDB", "WidgetKit"]),
    ("pionex-tg-bot", "chat", "AI agent · Telegram", "Pionex Telegram AI Bot",
     "Manage spot grid trading bots by chatting in Chinese or English.",
     ("16", "unit tests passing"), "Claude tool use · Docker", ["Python", "Claude", "Telegram", "Docker"]),
]
for slug, ic, eb, title, tag, (num, numl), status, stack in PROJECTS:
    b = card(CW, CH) + icon(50, 52, ic) + eyebrow(84, 44, eb) + text(84, 68, title, 19, WHITE, weight=500)
    b += text(CW - 28, 50, "↗", 15, SMOKE, anchor="end")
    b += lines(28, 112, tag, 13.5, ASH, 52, 20)
    b += text(28, 186, num, 24, WHITE, weight=500) + text(28 + len(num) * 14.5 + 8, 186, numl, 12, SMOKE)
    b += f'<circle cx="32" cy="207" r="3" fill="{ACCENT}"/>' + text(42, 211, status, 11.5, ASH, MONO)
    b += badges(28, 226, stack, CW - 56)
    svg(f"card-{slug}", CW, CH, b, f"{title}: {tag}")

# ---------- toolkit ----------
GROUPS = [
    ("AI & research", ["Claude API", "Multi-agent", "PyTorch", "YOLO", "OpenCV"]),
    ("Apple platforms", ["Swift", "SwiftUI", "App Intents", "WidgetKit", "Vision"]),
    ("Backend & data", ["Python", "FastAPI", "Django", "PostgreSQL", "Docker"]),
]
H = 42 + len(GROUPS) * 44
b = card(W, H, 20)
for i, (g, items) in enumerate(GROUPS):
    y = 32 + i * 44
    b += eyebrow(32, y + 15, g) + badges(220, y, items, W - 252)
    if i:
        b += f'<path d="M32 {y-11.5}H{W-32}" stroke="#fff" stroke-opacity=".06"/>'
svg("stack", W, H, b, "Toolkit: " + "; ".join(f"{g}: {', '.join(x)}" for g, x in GROUPS))
print("ok", sorted(os.listdir("assets")))
