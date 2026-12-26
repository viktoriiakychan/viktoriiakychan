"""Draws assets/contrib.svg from your real GitHub contributions. Needs no packages."""
import json, os, urllib.request

WEEKS = 20
STYLE = "city"     # "city", "cakes", "tulips" or "balloons"
C = {'panel': '#191625', 'ink': '#f6f3ff', 'muted': '#aaa3c4', 'ac': '#b9a0ff', 'line': '#2e2945', 'floor': '#242036', 'levels': {1: ('#634bb5', '#523e98', '#523e98'), 2: ('#8468e0', '#634bb5', '#523e98'), 3: ('#b9a0ff', '#7259c8', '#523e98'), 4: ('#e4dbff', '#a288f5', '#8a72d8')}}

def fetch(user, token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{weekday contributionLevel}}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(), {"Authorization": "bearer " + token})
    return parse(json.load(urllib.request.urlopen(req, timeout=30)))

def parse(data):
    lv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-WEEKS:]
    return {c: {d["weekday"]: lv[d["contributionLevel"]] for d in w["contributionDays"]} for c, w in enumerate(weeks)}

def poly(pts, fill, extra=""):
    return '<polygon points="%s" fill="%s" %s/>' % (" ".join(f"{a:.1f},{b:.1f}" for a, b in pts), fill, extra)

def tile(x, y, fill):
    return poly([(x, y), (x+22, y+5.5), (x+9, y+15.5), (x-13, y+10)], fill)

def building(x, y, n, i):
    h = 4 + n * 18
    top, left, right = C["levels"][n]
    a, b, c, d = (x, y-h), (x+22, y+5.5-h), (x+9, y+15.5-h), (x-13, y+10-h)
    s = poly([d, c, (c[0], c[1]+h), (d[0], d[1]+h)], left)
    s += poly([c, b, (b[0], b[1]+h), (c[0], c[1]+h)], right) + poly([a, b, c, d], top)
    for k in range(h // 13):                       # lit windows
        wy = d[1] + 6 + k * 12
        for t in (.22, .6):
            wx = d[0] + 22*t; yy = wy + 5.5*t
            s += poly([(wx, yy), (wx+5, yy+1.3), (wx+5, yy+6.3), (wx, yy+5)], C["ink"], 'opacity=".75"')
    return s

def cylinder(cx, cy, rx, h, side, shade, top):
    ry = rx * .45
    s = f'<path d="M{cx-rx} {cy-h}V{cy}A{rx} {ry} 0 0 0 {cx+rx} {cy}V{cy-h}Z" fill="{side}"/>'
    s += f'<path d="M{cx+rx*.3} {cy-h}V{cy+ry*.95}A{rx} {ry} 0 0 0 {cx+rx} {cy}V{cy-h}Z" fill="{shade}"/>'
    return s + f'<ellipse cx="{cx}" cy="{cy-h}" rx="{rx}" ry="{ry}" fill="{top}"/>'

def cake(x, y, n, i):
    cx, y0 = x+4, y+8
    top, side, shade = C["levels"][n]
    s = ""
    for k in range(n):                       # one tier per level
        rx = 14 - k*2.2; base = y0 - k*14
        s += cylinder(cx, base, rx, 13, side, shade, C["ink"])
        s += "".join(f'<circle cx="{cx+dx*rx:.1f}" cy="{base-13+dy}" r="2.2" fill="{C["ink"]}"/>' for dx, dy in ((-.75, 4), (-.25, 7), (.35, 6), (.8, 3)))
    t = y0 - n*14
    s += f'<path d="M{cx} {t-4}q1 -7 6 -9" fill="none" stroke="#7a2038" stroke-width="1.5"/>'
    return s + f'<circle cx="{cx}" cy="{t-3}" r="4" fill="#e8305a"/><circle cx="{cx-1.3}" cy="{t-4.5}" r="1.3" fill="#fff"/>'

def tulip(x, y, n, i):
    cx, cy = x+4, y+9
    h = 6 + n*15; t = cy - h; w = 8 + n*.8
    top, side, shade = C["levels"][4 if i % 3 == 0 else (3 if i % 3 == 1 else 2)]
    s = f'<ellipse cx="{cx}" cy="{cy}" rx="11" ry="4" fill="#000" opacity=".3"/>'
    s += f'<path d="M{cx} {cy}V{t}" stroke="{C["muted"]}" stroke-width="3" fill="none"/>'
    s += f'<path d="M{cx} {cy}q-13 {-h*.25} -9 {-h*.6}q10 {h*.2} 9 {h*.6}" fill="{C["muted"]}" opacity=".7"/>'
    s += f'<path d="M{cx-w} {t-15}Q{cx-w-2} {t+3} {cx} {t+3}Q{cx+w+2} {t+3} {cx+w} {t-15}L{cx+w*.45} {t-9}L{cx} {t-19}L{cx-w*.45} {t-9}Z" fill="{side}"/>'
    s += f'<path d="M{cx} {t+3}Q{cx+w+2} {t+3} {cx+w} {t-15}L{cx+w*.45} {t-9}Q{cx+w*.6} {t-1} {cx} {t+3}" fill="{shade}"/>'
    return s + f'<path d="M{cx-w*.65} {t-8}q-1 6 3 8" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" opacity=".6"/>'

def balloon(x, y, n, i):
    cx, cy = x+4, y+7
    h = 12 + n*20; rx = 7 + n*1.4; t = cy - h; sway = 4 if i % 2 else -4
    top, side, shade = C["levels"][4 if i % 3 == 0 else (3 if i % 3 == 1 else 2)]
    s = f'<ellipse cx="{cx}" cy="{cy}" rx="6" ry="2.5" fill="#000" opacity=".35"/>'
    s += f'<path d="M{cx} {cy}Q{cx+sway} {cy-h*.5} {cx} {t+rx*1.2}" fill="none" stroke="{C["muted"]}" stroke-width="1"/>'
    s += f'<ellipse cx="{cx}" cy="{t}" rx="{rx}" ry="{rx*1.2}" fill="{side}"/>'
    s += f'<path d="M{cx} {t-rx*1.2}A{rx} {rx*1.2} 0 0 1 {cx} {t+rx*1.2}Q{cx+rx*1.1} {t} {cx} {t-rx*1.2}Z" fill="{shade}"/>'
    s += f'<path d="M{cx-3} {t+rx*1.2+4}l3 -5 3 5z" fill="{side}"/>'
    return s + f'<ellipse cx="{cx-rx*.4}" cy="{t-rx*.5}" rx="{rx*.2}" ry="{rx*.36}" fill="#fff" opacity=".75" transform="rotate(30 {cx-rx*.4} {t-rx*.5})"/>'

SHAPES = {"city": building, "cakes": cake, "tulips": tulip, "balloons": balloon}
TITLES = {"city": "My contribution city", "cakes": "My contribution bakery", "tulips": "My tulip field", "balloons": "My contributions, up and away"}

def draw(days, style=STYLE):
    o = (f'<rect x="1" y="1" width="878" height="418" rx="14" fill="{C["panel"]}" stroke="{C["line"]}" stroke-width="1.5"/>'
         f'<text x="32" y="40" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif" font-size="19" font-weight="800" fill="{C["ink"]}">{TITLES[style]}</text>'
         f'<text x="848" y="40" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="12" text-anchor="end" fill="{C["muted"]}">taller means a busier day</text>')
    cells = [(c, r) for c in range(WEEKS) for r in range(7) if r in days.get(c, {})]
    for c, r in cells:
        o += tile(190 + c*31 - r*20, 132 + c*8 + r*18, C["floor"])
    for c, r in sorted(cells, key=lambda p: p[0]*8 + p[1]*18):   # back to front
        n = days[c][r]
        if n:
            art = SHAPES[style](190 + c*31 - r*20, 132 + c*8 + r*18, n, c + r)
            o += f'<g class="g" style="animation-delay:{c*.05:.2f}s">{art}</g>'
    css = ".g{animation:up .8s ease-out both}@keyframes up{from{transform:translateY(-16px)}}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="420" viewBox="0 0 880 420"><style>{css}</style>{o}</svg>'

if __name__ == "__main__":
    days = fetch(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    open("assets/contrib.svg", "w").write(draw(days))
