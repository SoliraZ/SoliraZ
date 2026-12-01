"""Daily update of the profile: activity log SVGs (light/dark) and the revision date in the README.

Reads the public contribution calendar of the user through the GitHub GraphQL API.
Private repositories only show up as anonymous counts, and only if the profile setting
"Include private contributions on my profile" is on.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build import BASE_CSS, THEMES, d, font_css  # noqa: E402

USER = os.environ.get("PROFILE_USER", "SoliraZ")
WEEKS = 12
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
DAYS = "MON TUE WED THU FRI SAT SUN".split()
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch_days():
    token = os.environ["GITHUB_TOKEN"]
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        cal = json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(dt.date.fromisoformat(x["date"]), x["contributionCount"]) for w in cal["weeks"] for x in w["contributionDays"]]
    return cal["totalContributions"], days


def stats(total, days):
    today = days[-1][0]
    last7 = sum(c for _, c in days[-7:])
    best_day, best = max(days, key=lambda x: x[1])
    streak, i = 0, len(days) - 1
    if days[i][1] == 0:
        i -= 1
    while i >= 0 and days[i][1] > 0:
        streak, i = streak + 1, i - 1
    weeks = []
    for k in range(WEEKS, 0, -1):
        chunk = days[len(days) - 7 * k: len(days) - 7 * (k - 1) or None]
        weeks.append((chunk[0][0], sum(c for _, c in chunk)))
    return dict(today=today, last7=last7, year=total, best_day=best_day, best=best, streak=streak, weeks=weeks)


def fmt_day(day):
    return f"{DAYS[day.weekday()]} {day.day:02d} {MONTHS[day.month - 1]}"


def live_svg(t, s):
    w, h = 1280, 430
    f = [f'<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         f'<path d="M0 0V7" stroke="{t["ink"]}" stroke-width="1"/></pattern></defs>']
    f.append(f'<text x="64" y="64" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(0)}">04 — Activity log</text>')
    f.append(f'<text x="{w - 64}" y="64" text-anchor="end" class="mono fade" font-size="12" fill="{t["gray"]}" style="{d(0)}">Auto-updated daily · rev. {s["today"].isoformat()}</text>')
    f.append(f'<path d="M64 84H{w - 64}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(.1)}"/>')
    f.append(f'<text x="64" y="128" class="mono fade" font-size="11" fill="{t["gray"]}" style="{d(.3)}">Last 7 days</text>')
    f.append(f'<text x="58" y="246" class="serif rise" font-size="132" letter-spacing="-4" fill="{t["ink"]}" style="{d(.4)}">{s["last7"]}</text>')
    f.append(f'<text x="64" y="284" class="serif it rise" font-size="30" fill="{t["redtext"]}" style="{d(.55)}">contributions</text>')
    rows = (("This year", f'{s["year"]:,}'.replace(",", " ")), ("Busiest day", f'{fmt_day(s["best_day"])} · {s["best"]}'),
            ("Current streak", f'{s["streak"]} day{"s" if s["streak"] != 1 else ""}'))
    for i, (lab, val) in enumerate(rows):
        y = 326 + i * 26
        f.append(f'<text x="64" y="{y}" class="mono fade" font-size="11" fill="{t["gray"]}" style="{d(.7 + i * .08)}">{lab}</text>')
        f.append(f'<text x="420" y="{y}" text-anchor="end" class="mono fade" font-size="12" font-weight="500" fill="{t["ink"]}" style="{d(.75 + i * .08)}">{val}</text>')
    cx0, cx1, base, hmax = 500, 1180, 360, 220
    n = len(s["weeks"])
    gap = 14
    bw = (cx1 - cx0 - gap * (n - 1)) / n
    top = max(c for _, c in s["weeks"]) or 1
    f.append(f'<path d="M{cx0 - 12} {base}H{cx1 + 12}" stroke="{t["ink"]}" pathLength="1" class="draw" style="{d(.4)}"/>')
    for i, (start, count) in enumerate(s["weeks"]):
        x = cx0 + i * (bw + gap)
        bh = max(2, hmax * (count / top) ** .5)
        dl = .6 + i * .06
        f.append(f'<g class="grow" style="{d(dl)}"><rect x="{x:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="url(#hatch)" opacity=".55"/>'
                 f'<rect x="{x + .5:.1f}" y="{base - bh + .5:.1f}" width="{bw - 1:.1f}" height="{bh - .5:.1f}" stroke="{t["ink"]}"/></g>')
        f.append(f'<text x="{x + bw / 2:.1f}" y="{base + 22}" text-anchor="middle" class="mono fade" font-size="10" fill="{t["gray"]}" style="{d(dl)}">{start.day:02d} {MONTHS[start.month - 1]}</text>')
        if count == top:
            yx = x + bw + 8
            f.append(f'<path d="M{yx:.1f} {base}V{base - bh:.1f}" stroke="{t["red"]}" pathLength="1" class="draw" style="{d(dl + .6)}"/>'
                     f'<path d="M{yx - 6:.1f} {base}H{yx + 6:.1f}M{yx - 6:.1f} {base - bh:.1f}H{yx + 6:.1f}" stroke="{t["red"]}" class="fade" style="{d(dl + .6)}"/>'
                     f'<text x="{x + bw / 2:.1f}" y="{base - bh - 12:.1f}" text-anchor="middle" class="mono fade" font-size="11" fill="{t["redtext"]}" style="{d(dl + 1)}">{count}</text>')
    f.append(f'<text x="{cx1 + 12}" y="{base + 46}" text-anchor="end" class="mono fade" font-size="10" fill="{t["gray"]}" style="{d(1.4)}">Contributions per week · last {n} weeks · private repos counted, never named</text>')
    css = ".grow{opacity:0;transform-box:fill-box;transform-origin:50% 100%;animation:grow 1.1s cubic-bezier(.16,1,.3,1) forwards}@keyframes grow{from{opacity:0;transform:scaleY(0)}to{opacity:1;transform:none}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img">'
            f'<style>{font_css(["Serif", "SerifItalic", "Mono"])}{BASE_CSS}{css}</style>'
            f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>{"".join(f)}</svg>')


def update_readme(s):
    path = os.path.join(ROOT, "README.md")
    text = open(path, encoding="utf-8").read()
    stamp = f"<!-- REV:START --><code>Sheet 01 / 01 · drawn by H. Karkouch · rev. {s['today'].isoformat()}</code><!-- REV:END -->"
    new = re.sub(r"<!-- REV:START -->.*?<!-- REV:END -->", stamp, text, flags=re.S)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)


def main():
    total, days = fetch_days()
    s = stats(total, days)
    for mode, t in THEMES.items():
        with open(os.path.join(ROOT, "assets", f"live-{mode}.svg"), "w", encoding="utf-8") as fh:
            fh.write(live_svg(t, s))
    update_readme(s)
    print(f"rev {s['today']}: {s['last7']} this week, {s['year']} this year, streak {s['streak']}")


if __name__ == "__main__":
    main()
