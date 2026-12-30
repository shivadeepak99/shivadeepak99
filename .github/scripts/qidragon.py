"""Draws qidragon.svg: a red qi dragon whose body is your GitHub history. Needs the `gh` CLI."""
import datetime as dt, json, math, subprocess

USER = "shivadeepak99"
W, H, C = 1000, 680, 500
INK, GOLD, RED, DARK = "#ededef", "#ffd27a", "#ff3b3f", "#07040a"


def gql(query):
    out = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"])
    return json.loads(out)["data"]["user"]["contributionsCollection"]


def fetch():
    who = f'user(login:"{USER}")'
    days = {}
    for y in gql(f"{{{who}{{contributionsCollection{{contributionYears}}}}}}")["contributionYears"]:
        cal = gql(f'{{{who}{{contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
                  "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}")
        for w in cal["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    today = dt.date.today().isoformat()
    first = min(k for k, v in days.items() if v)
    return [(k, days[k]) for k in sorted(days) if first <= k <= today]


def longest(counts):
    """(length, start index) of the longest run of non-zero days."""
    best, run = (0, 0), 0
    for i, c in enumerate(counts):
        run = run + 1 if c else 0
        if run > best[0]:
            best = (run, i - run + 1)
    return best


def rnd(k):
    return (math.sin(k * 12.9898) * 43758.5453) % 1


def circ(x, y, r, fill, o=1.0, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" opacity="{o:.2f}" {extra}/>'


TURNS = 3.5 * math.pi  # ends on the far side heading right, where the head sits


def spine(t):
    a, rx = TURNS * t, 232 - 128 * t
    return C + rx * math.cos(a), 440 - 265 * t + 52 * math.sin(a)


def dragon(days, start, length):
    """Returns (behind, in_front) halves of the body."""
    counts = [c for _, c in days]
    n, steps = len(counts), 460
    weekly = [sum(counts[max(0, i - 3):i + 4]) for i in range(n)]
    top = max(weekly) or 1
    halves = {False: [], True: []}
    lit = []  # the streak stays bright even on the far side
    for s in range(steps + 1):
        t = s / steps
        i = round(t * (n - 1))
        x, y = spine(t)
        x2, y2 = spine(t + .001)
        dx, dy = x2 - x, y2 - y
        d = math.hypot(dx, dy)
        nx, ny = dy / d, -dx / d
        if ny > 0:  # fins always point upward
            nx, ny = -nx, -ny
        q = math.sqrt(weekly[i] / top)
        r = 1.5 + 10.5 * min(1, t * 1.7) + 6 * q
        front = math.sin(TURNS * t) > 0
        hot = start <= i < start + length
        part = lit if hot and not front else halves[front]
        if s % 6 == 0 and t > .04:
            h = r + 5 + 24 * q
            part.append(f'<path d="M{x - dx / d * 7:.1f} {y - dy / d * 7:.1f}L{x + nx * h - dx / d * 14:.1f} {y + ny * h - dy / d * 14:.1f} '
                        f'{x + dx / d * 7:.1f} {y + dy / d * 7:.1f}Z" fill="{GOLD if hot else "#ff6a3d"}"/>')
        part.append(circ(x, y, r, "url(#gold)" if hot else "url(#scale)"))
        if s % 4 == 0 and r > 5:  # scale edge and belly plate
            part.append(f'<path d="M{x + nx * r * .8:.1f} {y + ny * r * .8:.1f}Q{x - dx / d * r:.1f} {y - dy / d * r:.1f} {x - nx * r * .8:.1f} {y - ny * r * .8:.1f}" '
                        f'fill="none" stroke="{"#7a3b00" if hot else "#4a0309"}" stroke-width="1.1"/>')
            part.append(circ(x - nx * r * .68, y - ny * r * .68, r * .2, "#ffcf9e", .75))
    for front in (False, True):
        path, pen = "", False
        for s in range(steps + 1):
            t = s / steps
            if (math.sin(TURNS * t) > 0) == front:
                x, y = spine(t)
                path += f'{"L" if pen else "M"}{x:.1f} {y:.1f}'
                pen = True
            else:
                pen = False
        halves[front].append(f'<path class="flow" d="{path}" fill="none" stroke="#fff0d0" stroke-width="2.4" '
                             'stroke-linecap="round" stroke-dasharray="3 57"/>')
    back = f'<g opacity=".55">{"".join(halves[False])}</g>{"".join(lit)}'
    return back, "".join(halves[True])


def lock(x0, y0, cx, cy, x1, y1, w, fill, extra=""):
    """A tapered strand of mane, whisker or antler: wide at the root, sharp at the tip."""
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d * w / 2, dx / d * w / 2
    return (f'<path d="M{x0 + nx:.1f} {y0 + ny:.1f}Q{cx + nx * .6:.1f} {cy + ny * .6:.1f} {x1:.1f} {y1:.1f}'
            f'Q{cx - nx * .6:.1f} {cy - ny * .6:.1f} {x0 - nx:.1f} {y0 - ny:.1f}Z" fill="{fill}" {extra}/>')


def head_front():
    half = "".join(lock(x, y, cx, cy, x1, y1, w, f"url(#{g})") for x, y, cx, cy, x1, y1, w, g in (
        (16, -26, 66, -66, 104, -38, 15, "mane"), (22, -12, 80, -36, 118, -2, 16, "mane"), (24, 2, 76, -4, 108, 34, 15, "mane"),
        (20, 16, 62, 26, 80, 62, 13, "mane"), (20, -18, 58, -40, 90, -20, 5, "gmane"), (24, 8, 58, 10, 82, 36, 5, "gmane")))
    horn = (lock(14, -34, 36, -70, 82, -88, 11, "url(#horn)") + lock(34, -62, 34, -86, 46, -104, 6, "url(#horn)")
            + lock(54, -76, 74, -78, 98, -70, 5, "url(#horn)"))
    whisk = lock(16, 26, 78, 6, 112, 58, 4, "url(#horn)") + lock(112, 58, 124, 80, 146, 74, 1.8, "#ffc45a")
    face = ("M0-44C14-42 30-38 38-24C46-18 44-8 36-4C42 8 34 18 26 20C28 34 16 48 0 52Z")
    side = f"""<g class="sway">{half}</g>{horn}
<path d="{face}" fill="url(#skin)" stroke="url(#horn)" stroke-width="1.2"/>
<path d="M0 22C10 22 20 20 24 16C24 32 14 44 0 46Z" fill="#2a0206"/>
<path d="M19 19Q19 30 14 37Q12 28 12 21ZM8 22l2 8-5-7ZM15 40Q13 33 11 31Q10 37 9 42Z" fill="#fff1d0"/>
<path d="M7-12C14-20 26-24 34-24C30-14 20-8 9-7Z" fill="#1a0003"/>
<path class="pulse" d="M10-12C16-18 24-21 30-21C26-15 19-11 11-9Z" fill="#ffe27a"/>
<path d="M20-19Q17-15 18-12Q22-15 20-19Z" fill="#1a0003"/>
{lock(2, -16, 22, -30, 56, -42, 10, "url(#horn)")}{lock(12, -28, 28, -38, 40, -52, 6, "url(#mane)")}
<path d="M0 0C8 0 18 4 18 12C18 19 10 20 6 15C4 20 0 19 0 18Z" fill="url(#skin)" stroke="url(#horn)" stroke-width="1.2"/>
<path d="M9 9q7 0 5 7q-3-4-7-3z" fill="#1a0003"/>
<g fill="none" stroke="#ff8a5c" stroke-width=".9" opacity=".6"><path d="M0-30q6 4 10-2M0-20q5 3 8-1M26-2q6 6 2 14M14-36q8 0 14 8"/></g>
{lock(8, 40, 22, 62, 14, 82, 9, "url(#mane)")}{whisk}"""
    pearl = f'<path d="M0-46L6-34 0-24-6-34Z" fill="#ffe27a" class="pulse"/>{lock(0, 48, -6, 70, 2, 88, 10, "url(#mane)")}'
    return f'{side}<g transform="scale(-1 1)">{side}</g>{pearl}'


HEAD_DEFS = """<radialGradient id="skin" gradientUnits="userSpaceOnUse" cx="30" cy="-28" r="95"><stop offset="0" stop-color="#ff4a3a"/><stop offset=".45" stop-color="#b30c1a"/><stop offset="1" stop-color="#3d0207"/></radialGradient>
<linearGradient id="mane" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff5a2a"/><stop offset="1" stop-color="#7a040e"/></linearGradient>
<linearGradient id="gmane" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd27a"/><stop offset="1" stop-color="#e0401a"/></linearGradient>
<linearGradient id="horn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0bd"/><stop offset="1" stop-color="#c4761c"/></linearGradient>"""


def cultivator():
    y = 458
    body = (f'<circle cx="{C}" cy="{y - 116}" r="18"/><circle cx="{C}" cy="{y - 139}" r="8"/>'
            f'<path d="M{C - 14} {y - 100}C{C - 46} {y - 94} {C - 52} {y - 60} {C - 62} {y - 26}L{C - 30} {y - 22} {C - 22} {y - 56} {C - 20} {y - 18}H{C + 20}L{C + 22} {y - 56} {C + 30} {y - 22} {C + 62} {y - 26}C{C + 52} {y - 60} {C + 46} {y - 94} {C + 14} {y - 100}Z"/>'
            f'<path d="M{C - 112} {y - 2}C{C - 98} {y - 34} {C - 40} {y - 36} {C} {y - 22}C{C + 40} {y - 36} {C + 98} {y - 34} {C + 112} {y - 2}C{C + 72} {y + 16} {C + 28} {y + 2} {C} {y + 10}C{C - 28} {y + 2} {C - 72} {y + 16} {C - 112} {y - 2}Z"/>')
    hair = f'M{C - 12} {y - 128}C{C - 34} {y - 112} {C - 30} {y - 84} {C - 58} {y - 74}C{C - 34} {y - 74} {C - 22} {y - 90} {C - 14} {y - 104}Z'
    return (f'<g fill="{DARK}" stroke="#ff7a5c" stroke-width="3.2" stroke-linejoin="round">{body}<path d="{hair}"/></g><g fill="{DARK}">{body}</g>'
            f'<path d="M{C - 14} {y - 96}L{C} {y - 62} {C + 14} {y - 96}M{C - 30} {y - 22}Q{C} {y - 34} {C + 30} {y - 22}" fill="none" stroke="#ff7a5c" stroke-width="1.2"/>'
            + circ(C, y - 48, 27, "url(#core)") + circ(C, y - 48, 6, "#fff6e0", 1, 'class="pulse"') + circ(C, y - 120, 2.6, GOLD, 1, 'class="pulse"'))


def draw(days):
    counts = [c for _, c in days]
    length, start = longest(counts)
    date = lambda i: dt.date.fromisoformat(days[i][0])
    span = f"{date(start):%b %d} to {date(start + length - 1):%b %d, %Y}"
    total = sum(counts)
    label = f"{total:,} contributions. Longest streak {length} days, {span}."
    back, front = dragon(days, start, length)
    stars = "".join(circ(rnd(k) * W, rnd(k + .3) * 470, .5 + rnd(k + .7), INK, .08 + rnd(k + .1) * .3) for k in range(150))
    flames = "".join(
        f'<g transform="translate({C + (k - 8) * 17} 446)"><path class="flick" style="animation-delay:-{rnd(k):.2f}s" '
        f'd="M-13 0C-18-{h * .45:.0f} 2-{h * .55:.0f} 0-{h:.0f}C10-{h * .6:.0f} 20-{h * .35:.0f} 13 0Z" fill="url(#fire)" opacity=".5"/></g>'
        for k in range(17) for h in [60 + 120 * (1 - abs(k - 8) / 9) * (.6 + .4 * rnd(k + 2))])
    embers = "".join(f'<g class="rise" style="animation-delay:-{rnd(k) * 5:.2f}s">'
                     f'{circ(210 + rnd(k + .3) * 580, 300 + rnd(k + .6) * 170, .8 + rnd(k + .9) * 2, GOLD if k % 3 else RED)}</g>' for k in range(60))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<title>{label}</title>
<defs>
<radialGradient id="scale" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ff6b52"/><stop offset=".55" stop-color="#d0121f"/><stop offset="1" stop-color="#5c030b"/></radialGradient>
<radialGradient id="gold" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff2b8"/><stop offset=".55" stop-color="#ffac24"/><stop offset="1" stop-color="#a34a00"/></radialGradient>
<radialGradient id="aura"><stop offset="0" stop-color="#e0141f" stop-opacity=".5"/><stop offset="1" stop-color="#e0141f" stop-opacity="0"/></radialGradient>
<radialGradient id="core"><stop offset="0" stop-color="#ffd9a0"/><stop offset="1" stop-color="#ff5a2a" stop-opacity="0"/></radialGradient>
<linearGradient id="fire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff2a2a" stop-opacity="0"/><stop offset=".7" stop-color="#d8121c"/><stop offset="1" stop-color="#ffb066"/></linearGradient>
<linearGradient id="num" x1="0" y1="0" x2="0" y2="1"><stop offset=".15" stop-color="{GOLD}"/><stop offset=".9" stop-color="{RED}"/></linearGradient>
{HEAD_DEFS}
</defs>
<style>
text{{font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;fill:{INK}}}
.big{{font-size:104px;font-weight:700;letter-spacing:-4px}}
.c{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:14px;letter-spacing:3px;fill:#c9c9d1}}
.s{{font-size:13px;fill:#8b8b94}}
.flow{{animation:flow 1.6s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-60}}}}
.float{{animation:float 3.5s ease-in-out infinite alternate}}@keyframes float{{from{{transform:translateY(4px)}}to{{transform:translateY(-6px)}}}}
.sway{{animation:sway 2.5s ease-in-out infinite alternate}}@keyframes sway{{to{{transform:translateY(6px)}}}}
.pulse{{animation:pulse 2.6s ease-in-out infinite alternate}}@keyframes pulse{{to{{opacity:.35}}}}
.flick{{animation:flick 1.3s ease-in-out infinite alternate}}@keyframes flick{{from{{transform:scale(1,.82) skewX(-5deg)}}to{{transform:scale(1.05,1.15) skewX(5deg)}}}}
.rise{{animation:rise 5s linear infinite}}@keyframes rise{{from{{transform:translateY(50px);opacity:0}}20%{{opacity:1}}to{{transform:translateY(-200px);opacity:0}}}}
.wave{{animation:wave 3s ease-out infinite;transform-box:fill-box;transform-origin:center}}@keyframes wave{{from{{transform:scale(.3);opacity:.9}}to{{transform:scale(1.35);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.flow,.float,.sway,.pulse,.flick,.rise,.wave{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" rx="10" fill="#0a0a0b"/>
{stars}
<g transform="translate(0 40)">
<circle class="pulse" cx="{C}" cy="290" r="280" fill="url(#aura)"/>
{flames}
{"".join(f'<ellipse class="wave" style="animation-delay:{k}s" cx="{C}" cy="446" rx="220" ry="30" fill="none" stroke="#ff4a3a" stroke-width="2"/>' for k in range(3))}
{back}
{cultivator()}
{front}
<g transform="translate({C} {spine(1)[1]:.0f}) scale(1.15)"><g class="float">{head_front()}</g></g>
{embers}
</g>
<text class="c" x="40" y="48">THE QI DRAGON</text>
<text class="s" x="40" y="70">Its body is every day since {date(0):%B %Y}. It turns gold for the streak.</text>
<text class="big" x="40" y="632">{total:,}</text><text class="c" x="44" y="658">CONTRIBUTIONS</text>
<text class="big" x="960" y="632" text-anchor="end" style="fill:url(#num)">{length}</text>
<text class="c" x="958" y="658" text-anchor="end">DAY STREAK, {span.upper()}</text>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#26262a"/>
</svg>'''


if __name__ == "__main__":
    assert longest([1, 0, 2, 3, 4, 0, 1]) == (3, 2)
    with open("qidragon.svg", "w", encoding="utf-8") as f:
        f.write(draw(fetch()))
