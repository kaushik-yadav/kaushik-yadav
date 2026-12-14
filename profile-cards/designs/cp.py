"""LeetCode (left) and Codeforces (right) side by side: problems solved plus a small rating graph for each,
drawn in each site's own colours, logo and graph style. Ten layouts of the same card.

Logo paths come from Simple Icons (CC0). Codeforces' graph colours are the ones its profile chart uses:
pastel rank bands with the gold rating line; LeetCode's are its orange contest line and difficulty colours."""
from datetime import date

from . import design
from .common import SANS, polar, text
from .theme import HEAD, fit, frame, monotone, num, text_w

CF_FONT = "Verdana, Arial, sans-serif"
LC_ORANGE = "#ffa116"
LC_DIFF = {"easy": ("Easy", "#1cbaba"), "medium": ("Med.", "#ffb700"), "hard": ("Hard", "#f63737")}
CF_LINE = "#edc240"
CF_BANDS = [(0, 1200, "#cccccc"), (1200, 1400, "#77ff77"), (1400, 1600, "#77ddbb"), (1600, 1900, "#aaaaff"),
            (1900, 2100, "#ff88ff"), (2100, 2300, "#ffcc88"), (2300, 2400, "#ffbb55"), (2400, 2600, "#ff7777"),
            (2600, 3000, "#ff3333"), (3000, 9999, "#aa0000")]
CF_RANK = [(0, "#808080"), (1200, "#008000"), (1400, "#03a89e"), (1600, "#0000ff"), (1900, "#aa00aa"),
           (2100, "#ff8c00"), (2400, "#ff0000")]
CF_TIERS = [("≤ 1100", 0, 1199), ("≤ 1500", 1200, 1599), ("1600+", 1600, 9999)]  # problem-rating tiers, like Easy/Med./Hard

LC_PATH = ("M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 "
           "5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038c2.248 2.165 "
           "5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 "
           "1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 "
           "8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647"
           "-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0z")
LC_BAR = ("M10.617 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0"
          "-1.38-1.382z")

PALS = {
    "lc_dark": dict(bg="#282828", fg="#eff1f6", sub="#a3a3a3", faint="#6f6f6f", track="#3c3c3c", pill="#333333", grid="#3c3c3c", border=None),
    "lc_light": dict(bg="#ffffff", fg="#262626", sub="#8c8c8c", faint="#b0b0b0", track="#eeeeee", pill="#f7f8fa", grid="#eeeeee", border="#e8e8e8"),
    "cf_light": dict(bg="#ffffff", fg="#222222", sub="#777777", faint="#a8a8a8", track="#eeeeee", pill="#f5f5f5", grid="#d8d8d8", border="#e1e1e1", band=0.75),
    "cf_dark": dict(bg="#282828", fg="#eff1f6", sub="#a3a3a3", faint="#6f6f6f", track="#3c3c3c", pill="#333333", grid="#444444", border=None, band=0.3),
    "gh_dark": dict(bg="#0d1117", fg="#e6edf3", sub="#9198a1", faint="#6e7681", track="#21262d", pill="#161b22", grid="#30363d", border="#30363d", band=0.3),
    "clear": dict(bg=None, fg="#777777", sub="#777777", faint="#959da5", track="rgba(127,127,127,.2)", pill="rgba(127,127,127,.09)",
                  grid="rgba(127,127,127,.25)", border=None, band=0.38),
}


def lc(d):
    p = (d.get("platforms") or {}).get("leetcode")
    if not p:
        raise ValueError("no LeetCode data this run; keeping the previous card")
    return p


def cf(d):
    p = (d.get("platforms") or {}).get("codeforces")
    if not p:
        raise ValueError("no Codeforces data this run; keeping the previous card")
    return p


def cf_color(rating, dark=False):
    c = next(col for floor, col in reversed(CF_RANK) if rating >= floor)
    lift = {"#0000ff": "#4d6dff", "#008000": "#2fa52f", "#808080": "#9a9a9a", "#aa00aa": "#c03cc0"} if dark else {}
    return lift.get(c, c)


def lc_logo(x, y, size):
    s = size / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"><path d="{LC_PATH}" fill="{LC_ORANGE}"/>'
            f'<path d="{LC_BAR}" fill="#b3b3b3"/></g>')


def cf_logo(x, y, size):
    s = size / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"><rect y="7.5" width="6" height="13.5" rx="1.5" fill="#f6c43d"/>'
            f'<rect x="9" y="3" width="6" height="18" rx="1.5" fill="#1480c4"/><rect x="18" y="10.5" width="6" height="10.5" rx="1.5" fill="#b11e26"/></g>')


def _arc(cx, cy, r, a0, a1, color, width, opacity=1.0):
    if a1 - a0 < 0.5:
        return ""
    x0, y0 = polar(cx, cy, r, a0)
    x1, y1 = polar(cx, cy, r, a1)
    op = f' stroke-opacity="{opacity}"' if opacity < 1 else ""
    return (f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.2f},{y1:.2f}" fill="none" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{op}/>')


def segment_ring(cx, cy, r, parts, width=6, gap=7):
    """LeetCode-style ring: each part gets an arc sized by its total, dimly tracked, filled by its solved share.
    parts = [(solved, total, color)]."""
    total = sum(t for _, t, _ in parts) or 1
    out, a = [], 0.0
    for solved, tot, color in parts:
        span = 360 * tot / total
        a0, a1 = a + gap / 2, a + span - gap / 2
        if a1 > a0:
            out.append(_arc(cx, cy, r, a0, a1, color, width, 0.22))
            if solved:
                out.append(_arc(cx, cy, r, a0, a0 + max(1.5, (a1 - a0) * min(1, solved / max(1, tot))), color, width))
        a += span
    return "".join(out)


def check(x, y, color, size=10):
    return (f'<path d="M{x:.1f},{y + size * .55:.1f} l{size * .32:.1f},{size * .32:.1f} l{size * .6:.1f},-{size * .7:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- LeetCode parts ----------

def lc_solved(x, y, p, pal, r=44, pills=True, pill_w=84):
    """Ring at (x + r, y + r) and, optionally, the three difficulty pills to its right."""
    s, tot = p["solved"], p["total"]
    cx, cy = x + r + 4, y + r + 4
    out = [segment_ring(cx, cy, r, [(s[k], tot[k], LC_DIFF[k][1]) for k in ("easy", "medium", "hard")], 5.5)]
    out.append(text(cx, cy + 1, num(s["all"]), 22 if r >= 40 else 18, pal["fg"], "middle", "700"))
    out.append(text(cx, cy + 15, f"/{num(tot['all'])}", 10.5, pal["sub"], "middle"))
    out.append(check(cx - 22, cy + 21, LC_DIFF["easy"][1], 8) + text(cx + 4, cy + 29, "Solved", 10.5, pal["sub"], "middle"))
    if pills:
        px, ph, gap = x + 2 * r + 18, 25, 7
        py0 = cy - (3 * ph + 2 * gap) / 2
        for i, k in enumerate(("easy", "medium", "hard")):
            py = py0 + i * (ph + gap)
            label, color = LC_DIFF[k]
            out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pill_w}" height="{ph}" rx="6" fill="{pal["pill"]}"/>')
            out.append(text(px + 9, py + 16.5, label, 11.5, color, weight="600"))
            out.append(text(px + pill_w - 9, py + 16.5, num(s[k]), 11.5, pal["fg"], "end", "600"))
    return "".join(out)


def lc_graph(x, y, w, h, p, pal, header=True, years=True, size=19):
    """LeetCode's contest panel: label, rating, top % and the plain orange rating line."""
    c, hist = p["contest"], p.get("contest_history") or []
    out = []
    gy = y
    if header:
        out.append(text(x, y + 10, "Contest rating", 10.5, pal["sub"]))
        out.append(text(x, y + 10 + size + 2, num(c["rating"]) if c["attended"] else "-", size, pal["fg"], weight="700"))
        if c.get("top_percent"):
            out.append(text(x + w, y + 10, "Top", 10.5, pal["sub"], "end"))
            out.append(text(x + w, y + 10 + size + 2, f"{c['top_percent']:g}%", size - 4, LC_ORANGE, "end", "700"))
        gy = y + size + 22
    gh = y + h - gy - (14 if years else 0)
    vals = [e["rating"] for e in hist]
    if len(vals) < 2:
        out.append(text(x, gy + gh / 2, "No contests yet", 11, pal["faint"]))
        return "".join(out)
    lo, hi = min(vals), max(vals)
    pad = max(30, (hi - lo) * 0.12)
    lo, hi = lo - pad, hi + pad
    d0, d1 = _day(hist[0]["date"]), _day(hist[-1]["date"])
    px = (lambda o: x + (o - d0) / ((d1 - d0) or 1) * w)
    py = (lambda v: gy + gh - (v - lo) / (hi - lo) * gh)
    pts = [(px(_day(e["date"])), py(e["rating"])) for e in hist]
    out.append(f'<line x1="{x}" x2="{x + w}" y1="{gy + gh:.1f}" y2="{gy + gh:.1f}" stroke="{pal["grid"]}"/>')
    out.append(f'<path d="{monotone(pts)}" fill="none" stroke="{LC_ORANGE}" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.2" fill="{LC_ORANGE}"/>')
    if years:
        out += _year_labels(d0, d1, px, gy + gh + 12, pal["faint"], SANS)
    return "".join(out)


# ---------- Codeforces parts ----------

def cf_tiers(p):
    br = {int(k): v for k, v in (p.get("by_rating") or {}).items()}
    counts = [sum(v for r, v in br.items() if lo <= r <= hi) for _, lo, hi in CF_TIERS]
    return counts, max(0, p["solved"] - sum(counts))


def cf_solved(x, y, p, pal, r=44, pills=True, pill_w=98, dark=False):
    """Mirror of the LeetCode block: a ring split by problem-rating tier, centre count, tier pills."""
    counts, unrated = cf_tiers(p)
    colors = [cf_color(1000, dark), cf_color(1300, dark), cf_color(1700, dark)]
    cx, cy = x + r + 4, y + r + 4
    parts = [(n, n, col) for n, col in zip(counts, colors)] + ([(unrated, unrated, pal["faint"])] if unrated else [])
    out = [segment_ring(cx, cy, r, parts or [(0, 1, pal["faint"])], 5.5)]
    out.append(text(cx, cy + 1, num(p["solved"]), 22 if r >= 40 else 18, pal["fg"], "middle", "700", CF_FONT))
    out.append(text(cx, cy + 16, "problems", 10, pal["sub"], "middle", family=CF_FONT))
    out.append(text(cx, cy + 29, "solved", 10, pal["sub"], "middle", family=CF_FONT))
    if pills:
        px, ph, gap = x + 2 * r + 18, 25, 7
        py0 = cy - (3 * ph + 2 * gap) / 2
        for i, ((label, _, _), n, col) in enumerate(zip(CF_TIERS, counts, colors)):
            py = py0 + i * (ph + gap)
            out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pill_w}" height="{ph}" rx="4" fill="{pal["pill"]}"/>')
            out.append(text(px + 8, py + 16.5, label, 10.5, col, weight="700", family=CF_FONT))
            out.append(text(px + pill_w - 8, py + 16.5, num(n), 11, pal["fg"], "end", "700", CF_FONT))
    return "".join(out)


def cf_graph(x, y, w, h, p, pal, header=True, years=True, size=19, dark=False, points=True):
    """Codeforces' own rating chart: pastel rank bands, rank-boundary ticks, the gold line with white points."""
    hist = p["history"]
    col = cf_color(p["rating"], dark)
    out, gy = [], y
    if header:
        out.append(text(x, y + 10, "Contest rating", 10.5, pal["sub"], family=CF_FONT))
        out.append(text(x, y + 10 + size + 2, num(p["rating"]), size, col, weight="700", family=CF_FONT))
        out.append(text(x + w, y + 10, f"max {num(p['max_rating'])}", 10.5, pal["sub"], "end", family=CF_FONT))
        out.append(text(x + w, y + 10 + size + 2, fit(p["rank"].title(), w * 0.55, size - 5), size - 5, col, "end", "700", CF_FONT))
        gy = y + size + 22
    gh = y + h - gy - (14 if years else 0)
    vals = [e["rating"] for e in hist]
    if len(vals) < 2:
        out.append(text(x, gy + gh / 2, "No rated contests yet", 11, pal["faint"], family=CF_FONT))
        return "".join(out)
    lo, hi = min(vals), max(vals)
    pad = max(60, (hi - lo) * 0.1)
    lo, hi = lo - pad, hi + pad
    d0, d1 = _day(hist[0]["date"]), _day(hist[-1]["date"])
    px = (lambda o: x + (o - d0) / ((d1 - d0) or 1) * w)
    py = (lambda v: gy + gh - (v - lo) / (hi - lo) * gh)
    for b0, b1, bc in CF_BANDS:
        a, b = max(lo, b0), min(hi, b1)
        if b > a:
            out.append(f'<rect x="{x}" y="{py(b):.1f}" width="{w}" height="{py(a) - py(b):.1f}" fill="{bc}" fill-opacity="{pal.get("band", 0.75)}"/>')
            if lo < b0 < hi and py(b0) - gy > 10:
                out.append(f'<line x1="{x}" x2="{x + w}" y1="{py(b0):.1f}" y2="{py(b0):.1f}" stroke="{pal["grid"]}" stroke-width=".6"/>')
                out.append(text(x + w - 3, py(b0) - 3, str(b0), 8.5, pal["sub"], "end", family=CF_FONT))
    out.append(f'<rect x="{x}" y="{gy:.1f}" width="{w}" height="{gh:.1f}" fill="none" stroke="{pal["grid"]}"/>')
    pts = [(px(_day(e["date"])), py(e["rating"])) for e in hist]
    out.append(f'<path d="M{" L".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{CF_LINE}" stroke-width="1.6" stroke-linejoin="round"/>')
    if points:
        r = 2.2 if len(pts) <= 40 else 1.7
        out.append(f'<g fill="#ffffff" stroke="{CF_LINE}" stroke-width="1.2">'
                   + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}"/>' for a, b in pts) + "</g>")
    if years:
        out += _year_labels(d0, d1, px, gy + gh + 12, pal["faint"], CF_FONT)
    return "".join(out)


# ---------- shared bits ----------

def _day(iso):
    return date.fromisoformat(iso[:10]).toordinal()


def _year_labels(d0, d1, px, y, color, family):
    a, b = date.fromordinal(d0), date.fromordinal(d1)
    out, last = [], -99
    for yr in range(a.year + 1, b.year + 1):
        x = px(date(yr, 1, 1).toordinal())
        if x - last > 30:
            out.append(text(x, y, str(yr), 9.5, color, "middle", family=family))
            last = x
    return out


def head(x, y, name, handle, handle_color, pal, family, logo, size=20, w=390):
    out = [logo(x, y - size + 4, size), text(x + size + 8, y, name, 15, pal["fg"], weight="700", family=family)]
    if handle:
        out.append(text(x + w, y, fit(handle, w * 0.45, 12), 12, handle_color, "end", "600" if family == CF_FONT else None, family))
    return "".join(out)


def panel(x, y, w, h, pal, rx=10):
    if not pal["bg"]:
        return ""
    stroke = f' stroke="{pal["border"]}"' if pal.get("border") else ""
    return f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{pal["bg"]}"{stroke}/>'


def duo(d, lpal, rpal, *, W=820, H=212, gap=8, outer=None, divider=False, cf_dark=False):
    """The standard card: [LeetCode: ring + pills | rating] [Codeforces: ring + pills | rating]."""
    L, C = lc(d), cf(d)
    hw = (W - gap) / 2
    out = []
    if outer:
        out.append(panel(0, 0, W, H, outer, 12))
    else:
        out += [panel(0, 0, hw, H, lpal), panel(hw + gap, 0, hw, H, rpal, 6)]
    if divider:
        out.append(f'<line x1="{W / 2}" x2="{W / 2}" y1="18" y2="{H - 18}" stroke="{(outer or lpal)["grid"]}"/>')
    lx, rx = 16, hw + gap + 16
    out.append(head(lx, 32, "LeetCode", "@" + L["username"], lpal["sub"], lpal, SANS, lc_logo, w=hw - 32))
    out.append(lc_solved(lx - 2, 58, L, lpal, 44, True, 72))
    out.append(lc_graph(lx + 196, 58, hw - 228, H - 74, L, lpal))
    out.append(head(rx, 32, "Codeforces", C["handle"], cf_color(C["rating"], cf_dark), rpal, CF_FONT, cf_logo, w=hw - 32))
    out.append(cf_solved(rx - 2, 58, C, rpal, 44, True, 84, cf_dark))
    out.append(cf_graph(rx + 210, 58, hw - 242, H - 74, C, rpal, dark=cf_dark))
    return out


def _desc(d):
    L, C = lc(d), cf(d)
    return (f"LeetCode: {L['solved']['all']} solved, contest rating {L['contest']['rating']}. "
            f"Codeforces: {C['solved']} solved, rating {C['rating']} ({C['rank']}).")


def _svg(W, H, body, d, title):
    from .common import svg
    return svg(W, H, "".join(body), title, _desc(d))


# ---------- the ten variants ----------

@design("cp-native", "Coding sites, native look", "cp",
        "LeetCode in its own dark profile style beside Codeforces in its classic white style, with solved and rating for each.", 820, 212)
def cp_native(d):
    return _svg(820, 212, duo(d, PALS["lc_dark"], PALS["cf_light"]), d, "LeetCode and Codeforces")


@design("cp-dark", "Coding sites, dark", "cp",
        "LeetCode and Codeforces on one dark card: difficulty rings, contest ratings and rating graphs.", 820, 212)
def cp_dark(d):
    pal = PALS["lc_dark"]
    return _svg(820, 212, duo(d, pal, PALS["cf_dark"], gap=0, outer=pal, divider=True, cf_dark=True), d, "LeetCode and Codeforces")


@design("cp-light", "Coding sites, light", "cp",
        "LeetCode and Codeforces on one white card, each with problems solved and its rating graph.", 820, 212)
def cp_light(d):
    return _svg(820, 212, duo(d, PALS["lc_light"], PALS["cf_light"], gap=0, outer=PALS["lc_light"], divider=True), d,
                "LeetCode and Codeforces")


@design("cp-clear", "Coding sites, transparent", "cp",
        "LeetCode and Codeforces on a transparent card in the same grey-and-blue style as the classic metrics card.", 820, 236)
def cp_clear(d):
    pal = PALS["clear"]
    body = duo(d, pal, pal, H=212, gap=0, divider=True)
    return frame(820, 236, "Competitive programming", f'<g transform="translate(0 30)">{"".join(body)}</g>', icon_name="code",
                 right="LeetCode and Codeforces", desc=_desc(d))


@design("cp-strip", "Coding sites, compact strip", "cp",
        "A slim strip: each site's logo, problems solved, rating and a small rating sparkline.", 820, 112)
def cp_strip(d):
    L, C = lc(d), cf(d)
    pal, W, H = PALS["lc_dark"], 820, 112
    out = [panel(0, 0, W, H, pal, 12), f'<line x1="410" x2="410" y1="16" y2="{H - 16}" stroke="{pal["grid"]}"/>']
    for hx, logo, name, fam, solved, rating, rcol, graph in (
            (16, lc_logo, "LeetCode", SANS, L["solved"]["all"], L["contest"]["rating"], LC_ORANGE,
             lc_graph(250, 30, 144, 64, L, pal, header=False, years=False)),
            (426, cf_logo, "Codeforces", CF_FONT, C["solved"], C["rating"], cf_color(C["rating"], True),
             cf_graph(660, 30, 144, 64, C, PALS["cf_dark"], header=False, years=False, dark=True, points=False))):
        out.append(logo(hx, 22, 22) + text(hx + 30, 39, name, 14, pal["fg"], weight="700", family=fam))
        out.append(text(hx, 82, num(solved), 24, pal["fg"], weight="700", family=fam) + text(hx, 98, "solved", 10.5, pal["sub"], family=fam))
        out.append(text(hx + 104, 82, num(rating), 24, rcol, weight="700", family=fam) + text(hx + 104, 98, "rating", 10.5, pal["sub"], family=fam))
        out.append(graph)
    return _svg(W, H, out, d, "LeetCode and Codeforces")


@design("cp-stack", "Coding sites, stacked", "cp",
        "A half-width card with LeetCode on top and Codeforces below, each with its ring and rating graph.", 400, 396)
def cp_stack(d):
    L, C = lc(d), cf(d)
    lpal, rpal, W = PALS["lc_dark"], PALS["cf_light"], 400
    out = [panel(0, 0, W, 194, lpal), panel(0, 202, W, 194, rpal, 6)]
    out.append(head(16, 32, "LeetCode", "@" + L["username"], lpal["sub"], lpal, SANS, lc_logo, w=W - 32))
    out.append(lc_solved(14, 56, L, lpal, 40, False))
    out.append(lc_graph(124, 54, W - 140, 126, L, lpal))
    out.append(head(16, 234, "Codeforces", C["handle"], cf_color(C["rating"]), rpal, CF_FONT, cf_logo, w=W - 32))
    out.append(cf_solved(14, 258, C, rpal, 40, False))
    out.append(cf_graph(132, 256, W - 148, 126, C, rpal))
    return _svg(W, 396, out, d, "LeetCode and Codeforces")


@design("cp-hero", "Coding sites, big ratings", "cp",
        "Big contest ratings with a wide rating graph under each, and problems solved as a slim difficulty bar.", 820, 240)
def cp_hero(d):
    L, C = lc(d), cf(d)
    lpal, rpal, W, H = PALS["lc_dark"], PALS["cf_light"], 820, 240
    hw = 406
    out = [panel(0, 0, hw, H, lpal), panel(hw + 8, 0, hw, H, rpal, 6)]
    out.append(head(16, 32, "LeetCode", "@" + L["username"], lpal["sub"], lpal, SANS, lc_logo, w=hw - 32))
    out.append(lc_graph(16, 50, hw - 32, 126, L, lpal, size=30))
    s, tot, x = L["solved"], L["total"], 16
    bar_w = hw - 32
    for k in ("easy", "medium", "hard"):
        seg = bar_w * s[k] / max(1, s["all"])
        out.append(f'<rect x="{x:.1f}" y="196" width="{max(0, seg - 2):.1f}" height="6" rx="3" fill="{LC_DIFF[k][1]}"/>')
        x += seg
    out.append(text(16, 222, f"{num(s['all'])} solved", 12, lpal["fg"], weight="700") +
               text(hw - 16, 222, "  ".join(f"{LC_DIFF[k][0]} {num(s[k])}" for k in ("easy", "medium", "hard")), 11, lpal["sub"], "end"))
    rx = hw + 24
    out.append(head(rx, 32, "Codeforces", C["handle"], cf_color(C["rating"]), rpal, CF_FONT, cf_logo, w=hw - 32))
    out.append(cf_graph(rx + 26, 50, hw - 58, 126, C, rpal, size=30))
    counts, unrated = cf_tiers(C)
    x, colors = rx, [cf_color(1000), cf_color(1300), cf_color(1700)]
    for n, col in zip(counts + [unrated], colors + [rpal["faint"]]):
        seg = (hw - 32) * n / max(1, C["solved"])
        out.append(f'<rect x="{x:.1f}" y="196" width="{max(0, seg - 2):.1f}" height="6" rx="3" fill="{col}"/>')
        x += seg
    out.append(text(rx, 222, f"{num(C['solved'])} solved", 12, rpal["fg"], weight="700", family=CF_FONT) +
               text(rx + hw - 32, 222, "  ".join(f"{lab} {num(n)}" for (lab, _, _), n in zip(CF_TIERS, counts)), 10.5, rpal["sub"], "end", family=CF_FONT))
    return _svg(W, H, out, d, "LeetCode and Codeforces")


@design("cp-bars", "Coding sites, bars", "cp",
        "Problems solved as labelled progress bars for each site, beside each site's rating graph.", 820, 212)
def cp_bars(d):
    L, C = lc(d), cf(d)
    lpal, rpal, W, H = PALS["lc_dark"], PALS["cf_light"], 820, 212
    hw = 406
    out = [panel(0, 0, hw, H, lpal), panel(hw + 8, 0, hw, H, rpal, 6)]
    out.append(head(16, 32, "LeetCode", "@" + L["username"], lpal["sub"], lpal, SANS, lc_logo, w=hw - 32))
    s, tot = L["solved"], L["total"]
    out.append(text(16, 74, num(s["all"]), 26, lpal["fg"], weight="700") + text(16 + text_w(num(s["all"]), 26) * 1.1 + 6, 74, f"/{num(tot['all'])} solved", 11, lpal["sub"]))
    for i, k in enumerate(("easy", "medium", "hard")):
        y = 102 + i * 32
        label, col = LC_DIFF[k]
        out.append(text(16, y, label, 11.5, col, weight="600") + text(176, y, f"{num(s[k])}/{num(tot[k])}", 11, lpal["sub"], "end"))
        out.append(f'<rect x="16" y="{y + 6}" width="160" height="5" rx="2.5" fill="{lpal["track"]}"/>')
        out.append(f'<rect x="16" y="{y + 6}" width="{max(5, 160 * s[k] / max(1, tot[k])):.1f}" height="5" rx="2.5" fill="{col}"/>')
    out.append(lc_graph(204, 58, hw - 220, H - 74, L, lpal))
    rx = hw + 24
    out.append(head(rx, 32, "Codeforces", C["handle"], cf_color(C["rating"]), rpal, CF_FONT, cf_logo, w=hw - 32))
    counts, _ = cf_tiers(C)
    out.append(text(rx, 74, num(C["solved"]), 26, rpal["fg"], weight="700", family=CF_FONT) +
               text(rx + text_w(num(C["solved"]), 26) * 1.3 + 8, 74, "problems solved", 11, rpal["sub"], family=CF_FONT))
    top = max(counts) or 1
    for i, ((label, _, _), n) in enumerate(zip(CF_TIERS, counts)):
        y = 102 + i * 32
        col = cf_color([1000, 1300, 1700][i])
        out.append(text(rx, y, label, 11, col, weight="700", family=CF_FONT) + text(rx + 160, y, num(n), 11, rpal["sub"], "end", family=CF_FONT))
        out.append(f'<rect x="{rx}" y="{y + 6}" width="160" height="5" rx="2.5" fill="{rpal["track"]}"/>')
        out.append(f'<rect x="{rx}" y="{y + 6}" width="{max(5, 160 * n / top):.1f}" height="5" rx="2.5" fill="{col}"/>')
    out.append(cf_graph(rx + 214, 58, hw - 246, H - 74, C, rpal))
    return _svg(W, H, out, d, "LeetCode and Codeforces")


@design("cp-graphs-top", "Coding sites, graphs first", "cp",
        "Each site's rating graph across the top of its half, with solved-by-difficulty pills underneath.", 820, 236)
def cp_graphs_top(d):
    L, C = lc(d), cf(d)
    pal, rpal, W, H = PALS["lc_dark"], PALS["cf_dark"], 820, 236
    out = [panel(0, 0, W, H, pal, 12), f'<line x1="410" x2="410" y1="18" y2="{H - 18}" stroke="{pal["grid"]}"/>']
    out.append(head(16, 32, "LeetCode", "@" + L["username"], pal["sub"], pal, SANS, lc_logo, w=378))
    out.append(lc_graph(16, 48, 378, 114, L, pal))
    s = L["solved"]
    cells = [("Solved", num(s["all"]), pal["fg"])] + [(LC_DIFF[k][0], num(s[k]), LC_DIFF[k][1]) for k in ("easy", "medium", "hard")]
    for i, (lab, v, col) in enumerate(cells):
        x = 16 + i * 96
        out.append(f'<rect x="{x}" y="178" width="88" height="42" rx="8" fill="{pal["pill"]}"/>')
        out.append(text(x + 10, 196, lab, 10.5, col if i else pal["sub"], weight="600") + text(x + 10, 213, v, 14, pal["fg"], weight="700"))
    out.append(head(426, 32, "Codeforces", C["handle"], cf_color(C["rating"], True), rpal, CF_FONT, cf_logo, w=378))
    out.append(cf_graph(452, 48, 352, 114, C, rpal, dark=True))
    counts, _ = cf_tiers(C)
    cells = [("Solved", num(C["solved"]), rpal["fg"])] + [(lab, num(n), cf_color([1000, 1300, 1700][i], True))
                                                          for i, ((lab, _, _), n) in enumerate(zip(CF_TIERS, counts))]
    for i, (lab, v, col) in enumerate(cells):
        x = 426 + i * 96
        out.append(f'<rect x="{x}" y="178" width="88" height="42" rx="6" fill="{rpal["pill"]}"/>')
        out.append(text(x + 10, 196, lab, 10, col if i else rpal["sub"], weight="700", family=CF_FONT) +
                   text(x + 10, 213, v, 14, rpal["fg"], weight="700", family=CF_FONT))
    return _svg(W, H, out, d, "LeetCode and Codeforces")


@design("cp-minimal", "Coding sites, minimal", "cp",
        "A quiet transparent strip: logos, solved count, rating and a hairline rating graph per site.", 820, 150)
def cp_minimal(d):
    L, C = lc(d), cf(d)
    pal = PALS["clear"]
    out = [f'<line x1="410" x2="410" y1="16" y2="134" stroke="{pal["grid"]}"/>']
    for hx, logo, name, fam, solved, rating, rcol, sub in (
            (12, lc_logo, "LeetCode", SANS, L["solved"]["all"], L["contest"]["rating"], LC_ORANGE, f"Top {L['contest']['top_percent']:g}%"),
            (430, cf_logo, "Codeforces", CF_FONT, C["solved"], C["rating"], cf_color(C["rating"]), C["rank"].title())):
        out.append(logo(hx, 16, 18) + text(hx + 26, 30, name, 13, HEAD, family=fam))
        out.append(text(hx, 76, num(rating), 30, rcol, weight="300", family=fam))
        out.append(text(hx, 96, f"rating, {sub}", 11, pal["sub"], family=fam))
        out.append(text(hx, 126, f"{num(solved)} problems solved", 11.5, pal["fg"], family=fam))
    out.append(lc_graph(150, 44, 240, 86, L, pal, header=False))
    out.append(cf_graph(596, 44, 210, 86, C, pal, header=False, points=False))
    return _svg(820, 150, out, d, "LeetCode and Codeforces")

