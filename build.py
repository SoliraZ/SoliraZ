"""Generates the animated SVGs of the GitHub profile README (light + dark)."""
import base64
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "fonts")
FONT_FILES = {
    "Serif": ("instrument-serif-latin-400-normal.woff2", "normal", "400"),
    "SerifItalic": ("instrument-serif-latin-400-italic.woff2", "italic", "400"),
    "Sans": ("inter-tight-latin-wght-normal.woff2", "normal", "100 900"),
    "Mono": ("jetbrains-mono-latin-wght-normal.woff2", "normal", "100 800"),
}

THEMES = {
    "light": dict(bg="#F3F1EC", ink="#111111", red="#FF4F1A", redtext="#C43A0C", gray="#5E5B54",
                  dim="#3A3833", sheet="#E2DFD7", rule="#CFCBC1"),
    "dark": dict(bg="#111111", ink="#F3F1EC", red="#FF4F1A", redtext="#FF7A4D", gray="#B5B1A6",
                 dim="#D6D2C8", sheet="#1B1A18", rule="#3A3833"),
}


def font_css(names):
    css = []
    for name in names:
        path, style, weight = FONT_FILES[name]
        data = base64.b64encode(open(os.path.join(FONTS, path), "rb").read()).decode()
        family = "Serif" if name.startswith("Serif") else name
        css.append(
            f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
        )
    return "".join(css)


BASE_CSS = """
.serif{font-family:'Serif',Georgia,serif}
.it{font-style:italic}
.sans{font-family:'Sans',system-ui,sans-serif}
.mono{font-family:'Mono',ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase}
.draw{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.6s cubic-bezier(.65,0,.35,1) forwards}
.rise{opacity:0;transform-box:fill-box;animation:rise 1s cubic-bezier(.16,1,.3,1) forwards}
.fade{opacity:0;animation:fade .8s ease forwards}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes fade{to{opacity:1}}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important;stroke-dashoffset:0!important}}
"""


def svg(w, h, t, fonts, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" fill="none">'
        f"<style>{font_css(fonts)}{BASE_CSS}</style>"
        f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>{body}</svg>'
    )


def d(s):
    return f"animation-delay:{s:.2f}s"


def crop_marks(x, y, w, h, color, size=20, delay=0.0):
    m = []
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        m.append(
            f'<path d="M{cx} {cy + sy * size}V{cy}H{cx + sx * size}" stroke="{color}" '
            f'pathLength="1" class="draw" style="{d(delay)}"/>'
        )
    return "".join(m)


def cote(x1, x2, y, label, t, delay):
    mid = (x1 + x2) / 2
    lw = len(label) * 7.6 + 28
    return (
        f'<path d="M{x1} {y}H{x2}" stroke="{t["red"]}" pathLength="1" class="draw" style="{d(delay)}"/>'
        f'<path d="M{x1} {y - 9}V{y + 9}M{x2} {y - 9}V{y + 9}" stroke="{t["red"]}" class="fade" style="{d(delay)}"/>'
        f'<rect x="{mid - lw / 2}" y="{y - 10}" width="{lw}" height="20" fill="{t["bg"]}" class="fade" style="{d(delay + 0.8)}"/>'
        f'<text x="{mid}" y="{y + 4.5}" text-anchor="middle" class="mono fade" font-size="12" '
        f'fill="{t["redtext"]}" style="{d(delay + 0.9)}">{label}</text>'
    )


def header(t):
    w, h = 1280, 500
    f = []
    f.append(f'<rect x="24.5" y="24.5" width="{w - 49}" height="{h - 49}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(0)}"/>')
    f.append(f'<path d="M24 84H{w - 24}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(.2)}"/>')
    for x, anchor, txt in ((56, "start", "Sheet 01 — GitHub profile"), (w / 2, "middle", "45.76° N · 4.83° E  /  43.60° N · 1.44° E"), (w - 56, "end", "Rev. 2026")):
        f.append(f'<text x="{x}" y="60" text-anchor="{anchor}" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(.5)}">{txt}</text>')
    f.append(f'<text x="64" y="232" class="serif rise" font-size="128" letter-spacing="-3.5" fill="{t["ink"]}" style="{d(.6)}">Hamza <tspan class="it">Karkouch</tspan></text>')
    f.append(f'<text x="66" y="298" class="serif rise" font-size="36" letter-spacing="-.5" fill="{t["dim"]}" style="{d(.9)}">Web interfaces built with the <tspan class="it" fill="{t["redtext"]}">rigour</tspan> of a design office.</text>')
    f.append(f'<rect x="800" y="272" width="12" height="28" fill="{t["red"]}" class="blink"/>')
    f.append(cote(66, 800, 344, "Full-stack web developer · front-end leaning", t, 1.3))
    cx, cy, r = 1052, 210, 92
    f.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(1.0)}"/>')
    f.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 34}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(1.3)}"/>')
    f.append(f'<path d="M{cx - r - 26} {cy}H{cx + r + 26}M{cx} {cy - r - 26}V{cy + r + 26}" stroke="{t["gray"]}" stroke-dasharray="14 4 2 4" class="fade" style="{d(1.6)}"/>')
    f.append(f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" class="serif rise" font-size="64" fill="{t["ink"]}" style="{d(1.7)}">h<tspan fill="{t["red"]}">.</tspan></text>')
    f.append(f'<path d="M{cx + r * .7} {cy + r * .7}L{cx + r + 30} {cy + r + 34}H{cx + r + 88}" stroke="{t["red"]}" pathLength="1" class="draw" style="{d(1.9)}"/>')
    f.append(f'<text x="{cx + r + 34}" y="{cy + r + 28}" class="mono fade" font-size="11" fill="{t["redtext"]}" style="{d(2.3)}">Ø 184</text>')
    f.append(f'<text x="64" y="420" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(1.9)}">From industrial design to code</text>')
    f.append(f'<text x="64" y="442" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(2.0)}">Holberton School · RNCP 6</text>')
    bx, by, bw, bh = 808, 384, 448, 92
    f.append(f'<rect x="{bx}.5" y="{by}.5" width="{bw}" height="{bh}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(1.6)}"/>')
    f.append(f'<path d="M{bx} {by + 46}H{bx + bw}M{bx + 224} {by}V{by + bh}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(1.8)}"/>')
    cells = (("Drawn by", "H. Karkouch", bx, by), ("Based in", "Lyon · Toulouse", bx + 224, by),
             ("Status", "Open to work", bx, by + 46), ("Scale", "1:1 · Remote ok", bx + 224, by + 46))
    for i, (lab, val, x, y) in enumerate(cells):
        f.append(f'<text x="{x + 14}" y="{y + 18}" class="mono fade" font-size="10" fill="{t["gray"]}" style="{d(2.0 + i * .08)}">{lab}</text>')
        color = t["redtext"] if lab == "Status" else t["ink"]
        f.append(f'<text x="{x + 14}" y="{y + 36}" class="mono fade" font-size="13" font-weight="500" fill="{color}" style="{d(2.1 + i * .08)}">{val}</text>')
    return svg(w, h, t, ["Serif", "SerifItalic", "Mono"], "".join(f))


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for word in words:
        if len(cur) + len(word) + 1 > n and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def card(t, fig, kind, title, tagline, stack, cta):
    w, h = 620, 400
    f = [f'<rect x="20" y="20" width="{w - 40}" height="{h - 40}" fill="{t["sheet"]}" class="fade" style="{d(0)}"/>']
    f.append(crop_marks(20, 20, w - 40, h - 40, t["ink"], 22, .1))
    f.append(f'<text x="52" y="66" class="mono fade" font-size="11" fill="{t["gray"]}" style="{d(.3)}">{fig}</text>')
    f.append(f'<text x="{w - 52}" y="66" text-anchor="end" class="mono fade" font-size="11" fill="{t["redtext"]}" style="{d(.3)}">{kind}</text>')
    f.append(f'<text x="50" y="158" class="serif rise" font-size="72" letter-spacing="-2" fill="{t["ink"]}" style="{d(.4)}">{title}</text>')
    for i, line in enumerate(wrap(tagline, 52)):
        f.append(f'<text x="52" y="{204 + i * 26}" class="sans rise" font-size="18" fill="{t["dim"]}" style="{d(.6 + i * .06)}">{line}</text>')
    f.append(f'<path d="M52 300H{w - 52}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(.8)}"/>')
    f.append(f'<text x="52" y="328" class="mono fade" font-size="11" fill="{t["gray"]}" style="{d(1.1)}">{stack}</text>')
    f.append(f'<text x="{w - 52}" y="352" text-anchor="end" class="mono fade" font-size="12" font-weight="600" fill="{t["redtext"]}" style="{d(1.3)}">{cta} →</text>')
    return svg(w, h, t, ["Serif", "Sans", "Mono"], "".join(f))


PARTS = [
    ("TypeScript · React · Next.js", "Front-end", "Daily driver"),
    ("Astro · GSAP · Motion", "Sites and motion", "Scroll, timelines"),
    ("Tailwind CSS · CSS Modules", "Styling", "Design systems"),
    ("Node.js · Python · Flask", "Back-end", "APIs, auth"),
    ("PostgreSQL · Prisma · Supabase", "Data", "Schemas, RLS"),
    ("Vitest · Playwright", "Testing", "Unit, e2e, a11y"),
    ("Vercel · GitHub Actions", "Shipping", "CI, previews"),
    ("Figma", "Design", "Before the code"),
    ("Luau · Roblox Studio", "Games", "Side projects"),
]


def nomenclature(t):
    w, row = 1280, 40
    top = 120
    h = top + row * len(PARTS) + 56
    cols = (64, 150, 640, 940)
    f = [f'<text x="64" y="64" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(0)}">03 — Nomenclature</text>',
         f'<text x="{w - 64}" y="64" text-anchor="end" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(0)}">Parts list · stack</text>',
         f'<path d="M64 84H{w - 64}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(.1)}"/>']
    for x, lab in zip(cols, ("Rep.", "Part", "Function", "Notes")):
        f.append(f'<text x="{x}" y="108" class="mono fade" font-size="11" fill="{t["gray"]}" style="{d(.3)}">{lab}</text>')
    for i, (part, fn, note) in enumerate(PARTS):
        y = top + i * row
        dl = .4 + i * .09
        f.append(f'<path d="M64 {y}H{w - 64}" stroke="{t["rule"]}" pathLength="1" class="draw" style="{d(dl)}"/>')
        f.append(f'<text x="{cols[0]}" y="{y + 26}" class="mono fade" font-size="12" fill="{t["redtext"]}" style="{d(dl + .2)}">{i + 1:02d}</text>')
        f.append(f'<text x="{cols[1]}" y="{y + 27}" class="sans rise" font-size="18" font-weight="500" fill="{t["ink"]}" style="{d(dl + .2)}">{part}</text>')
        f.append(f'<text x="{cols[2]}" y="{y + 26}" class="mono fade" font-size="12" fill="{t["dim"]}" style="{d(dl + .3)}">{fn}</text>')
        f.append(f'<text x="{cols[3]}" y="{y + 26}" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(dl + .3)}">{note}</text>')
    yb = top + row * len(PARTS)
    f.append(f'<path d="M64 {yb}H{w - 64}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(1.3)}"/>')
    return svg(w, h, t, ["Sans", "Mono"], "".join(f))


CARDS = {
    "vizboard": ("Fig. 01 — Featured", "Private repo · case study", "VizBoard",
                 "A data visualisation platform for businesses: connect your database, VizBoard builds the charts.",
                 "Next.js · React · TypeScript · PostgreSQL", "Case study"),
    "tunemeeter": ("Fig. 02", "Live", "Tunemeeter",
                   "A microphone test in the browser that gives the exact settings for Voicemeeter.",
                   "React 19 · Web Audio API · AudioWorklet", "Case study"),
    "breezy": ("Fig. 03", "Live", "Breezy",
               "A real-time weather dashboard: city search, geolocation and a five-day forecast.",
               "Next.js · TypeScript · Tailwind CSS", "Case study"),
    "simple-shell": ("Fig. 04", "Open source", "Simple Shell",
                     "A UNIX command interpreter written in C, from scratch.",
                     "C · POSIX system calls", "Source"),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for mode, t in THEMES.items():
        files = {f"header-{mode}.svg": header(t), f"stack-{mode}.svg": nomenclature(t)}
        for slug, args in CARDS.items():
            files[f"card-{slug}-{mode}.svg"] = card(t, *args)
        for name, content in files.items():
            with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
                fh.write(content)
            print(f"{name}: {len(content) // 1024} KB")


if __name__ == "__main__":
    sys.exit(main())
