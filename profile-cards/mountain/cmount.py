"""GitHub activity card, concept MOUNTAINS: peaks whose heights encode the stats. Section cmount. All numbers come from `d`."""
from lib import *
from datetime import date as _D

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def dshort(s):
    a = _D.fromisoformat(s)
    return f"{a.day} {MON[a.month - 1]}"


def info(d):
    ly, tt, st = d["last_year"], d["totals"], d["streak"]
    return dict(
        contrib=("Contributions", ly["contributions"]), prs=("Pull requests", ly["prs"]), total=("All time", tt["contributions"]),
        issues=("Issues", ly["issues"]), stars=("Stars", tt["stars"]), repos=("Repos", tt["contributed_to"]),
        longest=("Best streak", st["longest"]), current=("Streak now", st["current"]))


def sc(v, mx, lo, hi, p=.4):
    return lo + (hi - lo) * (max(v, 0) / max(mx, 1)) ** p


def centre_out(items):
    """Sort by value (desc), largest in the middle, then alternating outwards."""
    s = sorted(items, key=lambda x: -x[2])
    n = len(s)
    lo, hi = (n - 1) // 2, n // 2
    slots = [hi] + ([lo] if lo != hi else [])
    a, b = lo - 1, hi + 1
    while a >= 0 or b < n:
        if b < n:
            slots.append(b); b += 1
        if a >= 0:
            slots.append(a); a -= 1
    out = [None] * n
    for it, sl in zip(s, slots):
        out[sl] = it
    return out


def peak(cx, base, h, hw, c1, c2, ax=0.0, cap=None, cap1=None, cap2=None):
    """Two-tone flat mountain. Apex shifted by ax. cap = fraction of height covered by a jagged snow cap."""
    a = cx + ax
    top = base - h
    s = (f'<path d="M{cx - hw:.1f} {base:.1f}L{a:.1f} {top:.1f}L{a:.1f} {base:.1f}Z" fill="{c1}"/>'
         f'<path d="M{a:.1f} {top:.1f}L{cx + hw:.1f} {base:.1f}L{a:.1f} {base:.1f}Z" fill="{c2}"/>')
    if cap:
        ch = h * cap
        wl = hw * cap * (1 + ax / hw) if hw else 0
        wr = hw * cap * (1 - ax / hw)
        s += (f'<path d="M{a:.1f} {top:.1f}L{a - wl:.1f} {top + ch:.1f}L{a - wl * .55:.1f} {top + ch * .72:.1f}L{a - wl * .2:.1f} {top + ch * 1.08:.1f}L{a:.1f} {top + ch * .8:.1f}Z" fill="{cap1 or "#e9eef5"}"/>'
              f'<path d="M{a:.1f} {top:.1f}L{a:.1f} {top + ch * .8:.1f}L{a + wr * .3:.1f} {top + ch * .98:.1f}L{a + wr * .6:.1f} {top + ch * .7:.1f}L{a + wr:.1f} {top + ch:.1f}Z" fill="{cap2 or "#c3cddb"}"/>')
    return s


def lang_rows(d, n=5):
    L = d["languages"][:n]
    return [(x["name"], x["color"], x["pct"]) for x in L]


def pct(p):
    return "<1%" if p < .5 else f"{p:.0f}%"


def lang_legend(d, cx, y, fg, sub, n=4, size=13, gap=26):
    L = lang_rows(d, n)
    ws = [14 + text_w(f"{a} {pct(p)}", size) + 10 for a, _, p in L]
    x = cx - (sum(ws) + gap * (len(L) - 1)) / 2
    out = ""
    for (a, c, p), w in zip(L, ws):
        out += f'<circle cx="{x + 4:.1f}" cy="{y - 4.5:.1f}" r="4.5" fill="{c}"/>' + t(x + 14, y, a, size, fg, "start")
        out += t(x + 14 + text_w(a, size) + 8, y, pct(p), size, sub, "start")
        x += w + gap
    return out


def lang_bar(d, x0, x1, y, h, bg, n=5, r=0, gap=2):
    L = lang_rows(d, n)
    tot = sum(p for _, _, p in L) or 1
    x = x0
    s = ""
    avail = x1 - x0 - gap * (len(L) - 1)
    for a, c, p in L:
        w = avail * p / tot
        s += f'<rect x="{x:.1f}" y="{y}" width="{max(w, 1.5):.1f}" height="{h}" rx="{r}" fill="{c}"/>'
        x += w + gap
    return s


def disc_label(cx, cy, r, fill, big, small, fgc, bsize=None, font="serif"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>' + t(cx, cy + (bsize or r * .8) * .18, big, bsize or r * .8, fgc, font=font)
            + (t(cx, cy + r + 20, small, 13, fgc if False else "#c9d1d9") if small else ""))


def hum(v, n=None):
    return num(v)


def ridge(pts, base, color, w=840):
    p = "M0 %.1f" % base + "".join(f"L{x:.1f} {y:.1f}" for x, y in pts) + f"L{w} {base:.1f}Z"
    return f'<path d="{p}" fill="{color}"/>'


def zig(seed, y0, amp, step=46, w=840, lo=0.35):
    import random as R
    r = R.Random(seed)
    pts, x, up = [], -20, True
    while x < w + 40:
        pts.append((x, y0 - (amp * (lo + (1 - lo) * r.random()) if up else amp * .1 * r.random())))
        x += step * (.7 + .6 * r.random()); up = not up
    return pts


# =============================================================================================================
@variant("Dusk range", 440)
def v1(d):
    P = "v1-"
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    mx = max(x[2] for x in items)
    W_ = 840
    s = f'<rect width="840" height="440" rx="10" fill="#1a2233"/>'
    s += ridge(zig(3, 300, 80, 52), 336, "#233049")
    s += ridge(zig(8, 316, 52, 40), 340, "#2a3a58")
    base = 338
    order = centre_out(items)
    xs = [420 + (i - 3.5) * 96 for i in range(8)]
    hs = [sc(o[2], mx, 40, 188) for o in order]
    # tall first so short ones sit in front
    idx = sorted(range(8), key=lambda i: -hs[i])
    for i in idx:
        h = hs[i]
        hw = h * .43 + 22
        k = 1 - h / 200
        c1, c2 = mix("#5f7fa8", "#37506f", k * .6), mix("#47658c", "#263c58", k * .6)
        s += peak(xs[i], base, h, hw, c1, c2, cap=.3 if h > 80 else .26)
    for i in range(8):
        k, name, v = order[i]
        top = base - hs[i]
        s += t(xs[i], top - 38, num(v), 24, "#f1f4f9", font="serif") + t(xs[i], top - 17, name, 13, "#a9b8cf")
    # ground
    s += f'<rect y="338" width="840" height="102" fill="#121a29"/>'
    s += lang_bar(d, 150, 690, 360, 12, "", r=0)
    s += lang_legend(d, 420, 402, "#e6edf3", "#8b98ad")
    # moon + sun
    gl = d["rank"]["level"]
    s += f'<circle cx="68" cy="68" r="36" fill="#ece4c6"/>' + t(68, 80, gl, 32, "#2a2f3c", font="serif") + t(68, 124, f"top {d['rank']['top_percent']:.0f}%", 13, "#c3cbdb")
    s += f'<circle cx="772" cy="68" r="36" fill="#e9a870"/>' + t(772, 77, f"{d['prs']['merge_rate']:.1f}%".replace(".0%", "%"), 20, "#2a2f3c", font="serif") + t(772, 124, "PRs merged", 13, "#c3cbdb")
    return s


# =============================================================================================================
@variant("Lake mirror", 450)
def v2(d):
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    mx = max(x[2] for x in items)
    s = '<rect width="840" height="450" rx="10" fill="#15262a"/>'
    s += '<rect y="0" width="840" height="215" rx="10" fill="#1d3338"/><rect y="20" width="840" height="195" fill="#1d3338"/>'
    wl = 232
    order = centre_out(items)
    xs = [420 + (i - 3.5) * 98 for i in range(8)]
    hs = [sc(o[2], mx, 36, 150) for o in order]
    idx = sorted(range(8), key=lambda i: -hs[i])
    # reflection first (clipped to water)
    s += f'<clipPath id="v2-w"><rect y="{wl}" width="840" height="140"/></clipPath><g clip-path="url(#v2-w)"><rect y="{wl}" width="840" height="140" fill="#18302f"/>'
    for i in idx:
        h = hs[i]; hw = h * .34 + 20
        a = xs[i]
        s += f'<path d="M{a - hw:.1f} {wl}L{a:.1f} {wl + h:.1f}L{a + hw:.1f} {wl}Z" fill="#244a4a"/><path d="M{a:.1f} {wl}L{a + hw:.1f} {wl}L{a:.1f} {wl + h:.1f}Z" fill="#1f4041"/>'
    for j in range(6):
        s += f'<rect y="{wl + 20 + j * 21}" width="840" height="3" fill="#18302f"/>'
    s += '</g>'
    for i in idx:
        h = hs[i]; hw = h * .34 + 20
        s += peak(xs[i], wl, h, hw, "#6fa39a", "#4a7f7a", cap=.28, cap1="#f2f0e4", cap2="#cfd2c4")
    for i in range(8):
        k, name, v = order[i]
        s += t(xs[i], wl - hs[i] - 36, num(v), 24, "#f4f1e3", font="serif") + t(xs[i], wl - hs[i] - 15, name, 13, "#a9c9c4")
    # shore
    s += '<rect y="372" width="840" height="78" rx="0" fill="#0f1c1f"/><path d="M0 372H840V440a10 10 0 0 1-10 10H10A10 10 0 0 1 0 440Z" fill="#0f1c1f"/>'
    s += lang_bar(d, 120, 720, 390, 12, "", r=0)
    s += lang_legend(d, 420, 428, "#e3efec", "#86a8a4")
    # corner notes
    gl = d["rank"]["level"]
    s += t(46, 66, gl, 54, "#f4f1e3", "start", font="serif") + t(46, 90, f"grade, top {d['rank']['top_percent']:.0f}%", 13, "#a9c9c4", "start")
    mr = f"{d['prs']['merge_rate']:.1f}%"
    s += t(794, 66, mr, 54, "#f4f1e3", "end", font="serif") + t(794, 90, "of pull requests merged", 13, "#a9c9c4", "end")
    return s


# =============================================================================================================
@variant("Base camp", 470)
def v3(d):
    I = info(d)
    mx = I["total"][1]
    s = '<rect width="840" height="470" rx="10" fill="#1b2430"/>'
    base, apy = 392, 86
    hw = 236
    H = base - apy
    s += peak(420 - 175, base, H * .5, 130, "#566b80", "#3d4f62")
    s += peak(420 + 185, base, H * .42, 130, "#566b80", "#3d4f62")
    s += peak(420, base, H, hw, "#6b7f94", "#485a6e", cap=.2, cap1="#eef2f6", cap2="#c5cfda")
    s += f'<path d="M0 {base}H840V460a10 10 0 0 1-10 10H10A10 10 0 0 1 0 460Z" fill="#10161f"/>'
    L = ["total", "prs", "repos", "stars"]
    R = ["contrib", "longest", "issues", "current"]
    slots = [140, 205, 270, 335]

    def alt(k):
        return base - sc(I[k][1], mx, 40, H - 14, .4)

    def side(keys, sgn):
        out = ""
        for k, ly in zip(keys, slots):
            y = alt(k)
            frac = (base - y) / H
            xs = 420 + sgn * hw * (1 - frac)
            lx = 420 + sgn * (hw + 40)
            out += f'<polyline points="{xs:.1f},{y:.1f} {xs + sgn * 14:.1f},{ly:.1f} {lx:.1f},{ly:.1f}" fill="none" stroke="#7d8da1" stroke-width="1.5"/>'
            out += f'<circle cx="{xs:.1f}" cy="{y:.1f}" r="5" fill="#f2c36b"/>'
            name, v = I[k]
            an = "start" if sgn > 0 else "end"
            out += t(lx + sgn * 10, ly + 8, num(v), 24, "#f1f4f9", an, font="serif")
            out += t(lx + sgn * 10, ly + 27, name, 13, "#9fb0c4", an)
        return out
    s += side(L, -1) + side(R, 1)
    s += f'<path d="M420 {apy}V{apy - 38}" stroke="#d7dde6" stroke-width="2"/><path d="M420 {apy - 38}h26v14h-26z" fill="#e5604d"/>'
    s += t(456, apy - 22, d["rank"]["level"], 26, "#f1f4f9", "start", font="serif")
    s += t(456 + text_w(d["rank"]["level"], 26) + 14, apy - 25, f"top {d['rank']['top_percent']:.0f}%", 13, "#9fb0c4", "start")
    s += lang_bar(d, 150, 690, 414, 10, "", r=0)
    s += lang_legend(d, 420, 450, "#e6edf3", "#8b98ad")
    return s


# =============================================================================================================
@variant("Skyline", 410)
def v4(d):
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    order = centre_out(items)
    mx = I["total"][1]
    s = '<rect width="840" height="410" rx="10" fill="#161a22"/>'
    base = 262
    xs = [420 + (i - 3.5) * 98 for i in range(8)]
    hs = [sc(o[2], mx, 46, 176) for o in order]
    s += ridge(zig(5, base - 20, 70, 44), base, "#1f2735")
    pts = [(10, base - 30)]
    vs = []
    for i in range(8):
        if i:
            xm = (xs[i - 1] + xs[i]) / 2
            vh = min(hs[i - 1], hs[i]) * .45
            pts.append((xm, base - vh)); vs.append((xm, base - vh))
        pts.append((xs[i], base - hs[i]))
    pts.append((830, base - 30))
    s += f'<path d="M10 {base}' + "".join(f"L{x:.1f} {y:.1f}" for x, y in pts) + f'L830 {base}Z" fill="#3b5f86"/>'
    for i in range(8):
        h = hs[i]
        xr, yr = (vs[i][0], vs[i][1]) if i < 7 else (830, base - 30)
        s += f'<path d="M{xs[i]:.1f} {base - h:.1f}L{xr:.1f} {yr:.1f}L{xr:.1f} {base}L{xs[i]:.1f} {base}Z" fill="#2d4a6c"/>'
        k, name, v = order[i]
        yt = base - h
        s += f'<circle cx="{xs[i]:.1f}" cy="{yt:.1f}" r="4.5" fill="#f1f4f9"/>'
        s += f'<path d="M{xs[i]:.1f} {yt + 8:.1f}V{base - 4}" stroke="#7aa0c8" stroke-width="1.5" stroke-dasharray="2 4"/>'
        s += t(xs[i], base + 40, num(v), 24, "#f1f4f9", font="serif") + t(xs[i], base + 60, name, 13, "#8d99ad")
    s += f'<path d="M10 {base}H830" stroke="#4a566b" stroke-width="2"/>'
    s += lang_bar(d, 130, 710, 346, 10, "", r=0)
    s += lang_legend(d, 420, 382, "#e6edf3", "#8d99ad")
    s += t(40, 64, d["rank"]["level"], 54, "#f1f4f9", "start", font="serif") + t(40, 88, f"grade, top {d['rank']['top_percent']:.0f}%", 13, "#8d99ad", "start")
    s += t(800, 64, f"{d['prs']['merge_rate']:.1f}%", 54, "#f1f4f9", "end", font="serif") + t(800, 88, "of pull requests merged", 13, "#8d99ad", "end")
    return s


# =============================================================================================================
def blob(cx, cy, r, seed, n=9, rough=.16, sq=.78):
    import random as R
    rg = R.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + (rg.random() - .5) * 2 * rough)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * sq))
    p = f"M{(pts[0][0] + pts[-1][0]) / 2:.1f} {(pts[0][1] + pts[-1][1]) / 2:.1f}"
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        p += f"Q{a[0]:.1f} {a[1]:.1f} {(a[0] + b[0]) / 2:.1f} {(a[1] + b[1]) / 2:.1f}"
    return p + "Z"


def hill(cx, cy, r, rings, seed, tones, sq=.78):
    s = ""
    for j in range(rings):
        k = 1 - j / rings
        s += f'<path d="{blob(cx + (j * r * .015), cy - j * r * .03, r * k, seed + j * 0, sq=sq)}" fill="{tones[min(j, len(tones) - 1)]}"/>'
    return s


@variant("Contour map", 470)
def v5(d):
    I = info(d)
    mx = I["total"][1]
    s = '<rect width="840" height="470" rx="10" fill="#17231f"/>'
    tones = ["#1f3a30", "#25483a", "#2c5744", "#356650", "#3f765d", "#4e8a6e", "#64a083", "#7fb99c"]
    # three big hills
    big = [("contrib", 175, 190), ("total", 420, 185), ("prs", 665, 190)]
    for k, x, y in big:
        v = I[k][1]
        r = sc(v, mx, 20, 104, .5)
        rings = 3 + int(round(5 * (v / mx) ** .35))
        s += hill(x, y, r, min(rings, 8), 7 + len(k), tones)
        s += t(x, y + 6, num(v), 28, "#f4f6ef", font="serif") + t(x, y + 25, I[k][0], 13, "#cfe3d6")
    small = ["longest", "current", "repos", "issues", "stars"]
    for j, k in enumerate(small):
        x = 420 + (j - 2) * 150
        v = I[k][1]
        r = sc(v, mx, 30, 48, .3)
        rings = 4
        s += hill(x, 326, r, rings, 3 + j, tones)
        s += t(x, 334, num(v), 22, "#f4f6ef", font="serif") + t(x, 326 + 48 + 14, I[k][0], 13, "#cfe3d6")
    # compass (grade)
    cx, cy = 70, 62
    s += f'<circle cx="{cx}" cy="{cy}" r="38" fill="none" stroke="#7fb99c" stroke-width="1.5"/>'
    s += f'<path d="M{cx} {cy - 46}L{cx + 6} {cy - 38}H{cx - 6}Z" fill="#e5604d"/>'
    s += t(cx, cy + 10, d["rank"]["level"], 32, "#f4f6ef", font="serif") + t(cx, cy + 62, f"grade, top {d['rank']['top_percent']:.0f}%", 13, "#cfe3d6")
    # key (right)
    s += t(770, 66, f"{d['prs']['merge_rate']:.1f}%", 34, "#f4f6ef", "middle", font="serif") + t(770, 90, "of PRs merged", 13, "#cfe3d6")
    s += t(770, 114, "", 13)
    s += lang_bar(d, 150, 690, 414, 10, "", r=0)
    s += lang_legend(d, 420, 448, "#e8efe9", "#8fb3a1")
    return s


# =============================================================================================================
@variant("Sunrise", 450)
def v6(d):
    I = info(d)
    mx = I["total"][1]
    s = '<rect width="840" height="450" rx="10" fill="#2e2323"/>'
    s += '<rect y="150" width="840" height="190" fill="#3a2a27"/><rect y="230" width="840" height="110" fill="#4a332d"/>'
    cx, cy, r = 420, 168, 82
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f0a35e"/><circle cx="{cx}" cy="{cy}" r="{r - 16}" fill="#f6bb7c"/>'
    s += t(cx, cy + 4, d["rank"]["level"], 46, "#3a2420", font="serif") + t(cx, cy + 30, f"top {d['rank']['top_percent']:.0f}%", 14, "#3a2420")
    base = 332
    # PRs peak behind the sun
    hp = sc(I["prs"][1], mx, 30, 150)
    s += peak(420, base, hp * .8, hp * .8 + 20, "#7a4f4a", "#5d3b3b")
    ht = sc(I["total"][1], mx, 30, 150)
    hc = sc(I["contrib"][1], mx, 30, 150)
    s += peak(190, base, ht * 1.05, ht * .62 + 40, "#a96a56", "#7d4a42", cap=.22, cap1="#f6e4cf", cap2="#dcbfa8")
    s += peak(650, base, hc * 1.05, hc * .62 + 40, "#a96a56", "#7d4a42", cap=.22, cap1="#f6e4cf", cap2="#dcbfa8")
    for k, x, h in (("total", 190, ht * 1.05), ("contrib", 650, hc * 1.05)):
        s += t(x, base - h - 36, num(I[k][1]), 26, "#fbeedd", font="serif") + t(x, base - h - 16, I[k][0], 13, "#e8c9ae")
    s += t(420, base - hp * .8 + 24 - 36, "", 13)
    s += t(420 + 0, 262, "", 13)
    s += t(420, 296, num(I["prs"][1]), 24, "#fbeedd", font="serif") + t(420, 314, I["prs"][0], 13, "#e8c9ae")
    # foreground mounds
    ks = ["longest", "current", "repos", "issues", "stars"]
    for j, k in enumerate(ks):
        x = 420 + (j - 2) * 168
        s += f'<path d="M{x - 88} 372Q{x - 60} 318 {x} 316Q{x + 60} 318 {x + 88} 372Z" fill="{["#3d2b2b", "#35262a"][j % 2]}"/>'
    s += '<rect y="372" width="840" height="78" fill="#241a1b"/><path d="M0 372H840V440a10 10 0 0 1-10 10H10A10 10 0 0 1 0 440Z" fill="#241a1b"/>'
    for j, k in enumerate(ks):
        x = 420 + (j - 2) * 168
        s += t(x, 352, num(I[k][1]), 22, "#fbeedd", font="serif") + t(x, 369, I[k][0], 13, "#d9b99f")
    s += lang_bar(d, 150, 690, 392, 10, "", r=0)
    s += lang_legend(d, 420, 430, "#f3e3d2", "#b59a86")
    s += t(60, 70, f"{d['prs']['merge_rate']:.1f}%", 40, "#fbeedd", "start", font="serif") + t(60, 92, "of PRs merged", 13, "#e8c9ae", "start")
    s += t(780, 70, f"since {d['joined'][:4]}", 22, "#fbeedd", "end", font="serif") + t(780, 92, "on GitHub", 13, "#e8c9ae", "end")
    return s


# =============================================================================================================
def star5(cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .45
        pts.append(f"{cx + math.cos(a) * rr:.1f},{cy + math.sin(a) * rr:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


@variant("Starry night", 496)
def v7(d):
    import random as R
    I = info(d)
    mx = I["total"][1]
    s = '<rect width="840" height="496" rx="10" fill="#0e1a24"/>'
    rg = R.Random(4)
    for _ in range(40):
        s += f'<circle cx="{rg.randint(20, 820)}" cy="{rg.randint(14, 210)}" r="{rg.choice([1, 1, 1.5])}" fill="#8fa6b8"/>'
    base = 338
    s += ridge(zig(11, 300, 60, 50), base, "#16293a")
    for k, x, c1, c2, f in (("total", 420, "#5e8f9a", "#3f6a76", 1.0), ("contrib", 200, "#4f7f8e", "#37606e", 1.0), ("prs", 640, "#4f7f8e", "#37606e", 1.0)):
        h = sc(I[k][1], mx, 30, 172)
        s += peak(x, base, h, h * .5 + 26, c1, c2, cap=.28, cap1="#eaf1f2", cap2="#bccdd2")
        s += t(x, base - h - 36, num(I[k][1]), 26, "#eaf1f2", font="serif") + t(x, base - h - 16, I[k][0], 13, "#9fb8c0")
    # small streak peaks
    for k, x in (("longest", 74), ("current", 766)):
        h = sc(I[k][1], mx, 30, 172)
        s += peak(x, base, h, h * .5 + 26, "#456d7a", "#2f515d", cap=.3, cap1="#eaf1f2", cap2="#bccdd2")
        s += t(x, base - h - 36, num(I[k][1]), 24, "#eaf1f2", font="serif") + t(x, base - h - 16, I[k][0], 13, "#9fb8c0")
    s += f'<rect y="{base}" width="840" height="160" fill="#0a131b"/><path d="M0 {base}H840V486a10 10 0 0 1-10 10H10A10 10 0 0 1 0 486Z" fill="#0a131b"/>'
    # tents = repos, rocks = issues
    nr, ni = I["repos"][1], I["issues"][1]
    nr, ni = min(nr, 14), min(ni, 14)
    for i in range(nr):
        x = 40 + i * 20 - 0
        x = 160 - (nr * 20) / 2 + i * 20 + 10
        s += f'<path d="M{x - 8:.1f} 376L{x:.1f} 360L{x + 8:.1f} 376Z" fill="#d98e4a"/><path d="M{x:.1f} 360L{x + 8:.1f} 376H{x:.1f}Z" fill="#b8733a"/>'
    s += t(160, 408, f"{num(I['repos'][1])} repos", 20, "#eaf1f2", font="serif") + t(160, 427, "contributed to", 13, "#8ea6b1")
    for i in range(ni):
        x = 680 - (ni * 20) / 2 + i * 20 + 10
        s += f'<path d="M{x - 8:.1f} 376Q{x - 7:.1f} 363 {x:.1f} 362Q{x + 7:.1f} 363 {x + 8:.1f} 376Z" fill="#6f8794"/>'
    s += t(680, 408, f"{num(I['issues'][1])} issues", 20, "#eaf1f2", font="serif") + t(680, 427, "opened", 13, "#8ea6b1")
    # stars
    ns = I["stars"][1]
    ns = min(ns, 10)
    sx = 420 - (ns * 30) / 2 + 15
    for i in range(ns):
        s += star5(sx + i * 30, 366, 11, "#f4d06f")
    s += t(420, 408, f"{num(I['stars'][1])} stars", 20, "#eaf1f2", font="serif") + t(420, 427, "on my repos", 13, "#8ea6b1")
    s += lang_bar(d, 150, 690, 446, 8, "", r=0)+lang_legend(d, 420, 480, "#e6edf3", "#8ea6b1")
    # moon + merge
    s += f'<circle cx="74" cy="62" r="34" fill="#ebe6cf"/>' + t(74, 74, d["rank"]["level"], 32, "#1a2530", font="serif") + t(74, 118, f"top {d['rank']['top_percent']:.0f}%", 13, "#b6c6cc")
    s += f'<circle cx="766" cy="62" r="34" fill="none" stroke="#ebe6cf" stroke-width="2"/>' + t(766, 69, f"{d['prs']['merge_rate']:.1f}%", 19, "#ebe6cf", font="serif") + t(766, 118, "PRs merged", 13, "#b6c6cc")
    return s


# =============================================================================================================
@variant("Pixel peaks", 440)
def v8(d):
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    order = centre_out(items)
    mx = I["total"][1]
    B = 12
    s = '<rect width="840" height="440" rx="10" fill="#1b2a27"/>'
    base = 296
    xs = [420 + (i - 3.5) * 98 for i in range(8)]
    ks = [int(round(sc(o[2], mx, 3, 15))) for o in order]
    idx = sorted(range(8), key=lambda i: -ks[i])
    # pixel sun (grade)
    s += f'<rect x="36" y="36" width="60" height="60" fill="#f1d17a"/><rect x="42" y="42" width="48" height="48" fill="#f7e29f"/>' + t(66, 77, d["rank"]["level"], 30, "#2a2f20", font="serif") + t(66, 118, f"top {d['rank']['top_percent']:.0f}%", 13, "#c9d8cf")
    s += f'<rect x="744" y="36" width="60" height="60" fill="#8fd0b0"/><rect x="750" y="42" width="48" height="48" fill="#a9ddc3"/>' + t(774, 74, f"{d['prs']['merge_rate']:.1f}%", 17, "#1c2a27", font="serif") + t(774, 118, "PRs merged", 13, "#c9d8cf")
    for i in idx:
        k = ks[i]
        x0 = xs[i]
        for r in range(k):
            w = (k - r) if (k - r) % 2 else (k - r) + 1
            w = max(1, int(w * .8) | 1)
            y = base - (r + 1) * B
            lx = x0 - w * B / 2
            half = w // 2
            for c in range(w):
                col = ("#6aa58a" if c < half else "#4e8a70" if c == half else "#3c6e59")
                if r >= k - 2:
                    col = "#eef3ee" if c <= half else "#cfdad3"
                s += f'<rect x="{lx + c * B:.1f}" y="{y}" width="{B}" height="{B}" fill="{col}"/>'
        s += t(x0, base + 36, num(order[i][2]), 24, "#eef3ee", font="serif") + t(x0, base + 56, order[i][1], 13, "#9db8ac")
    s += f'<rect y="{base}" width="840" height="6" fill="#2d443d"/>'
    # pixel language strip
    L = lang_rows(d, 5)
    N = 46
    tot = sum(p for _, _, p in L)
    raw = [p / tot * N for _, _, p in L]
    cnt = [max(1, int(x)) for x in raw]
    while sum(cnt) < N:
        j = max(range(len(L)), key=lambda j: raw[j] - cnt[j]); cnt[j] += 1
    while sum(cnt) > N:
        j = max(range(len(L)), key=lambda j: cnt[j]); cnt[j] -= 1
    cw = 12
    x = 420 - N * cw / 2
    for (n_, c, p), m in zip(L, cnt):
        for _ in range(m):
            s += f'<rect x="{x:.1f}" y="372" width="{cw - 2}" height="{cw - 2}" fill="{c}"/>'; x += cw
    s += lang_legend(d, 420, 412, "#e8efe9", "#8fb3a1")
    return s


# =============================================================================================================
@variant("Trail", 460)
def v9(d):
    I = info(d)
    st = d["streak"]
    mx = I["total"][1]
    s = '<rect width="840" height="460" rx="10" fill="#1c2420"/>'
    s += '<rect y="120" width="840" height="190" fill="#222d28"/>'
    keys = [(k, I[k][0], I[k][1]) for k in ("total", "contrib", "prs", "repos", "issues", "stars")]
    order = centre_out(keys)
    xs = [420 + (i - 2.5) * 130 for i in range(6)]
    hs = [sc(o[2], mx, 40, 150) for o in order]
    base = 262
    s += ridge(zig(9, 230, 50, 44), base, "#2b3a33")
    for i in sorted(range(6), key=lambda i: -hs[i]):
        s += peak(xs[i], base, hs[i], hs[i] * .5 + 34, "#7d9a7e", "#587a62", cap=.26, cap1="#f0f0e2", cap2="#cfd4c2")
    for i in range(6):
        s += t(xs[i], base - hs[i] - 36, num(order[i][2]), 24, "#f0f0e2", font="serif") + t(xs[i], base - hs[i] - 16, order[i][1], 13, "#a5bbaa")
    # foreground hill with two trails
    s += f'<path d="M0 {base}Q420 {base - 36} 840 {base}V460a10 10 0 0 1-10 10H10A10 10 0 0 1 0 460Z" fill="#141b18"/>'
    s += f'<rect y="{base}" width="840" height="200" fill="#141b18"/>'
    s += '<path d="M0 262H840V450a10 10 0 0 1-10 10H10A10 10 0 0 1 0 450Z" fill="#141b18"/>'

    def trail(y, n, lit, col, label, sub, cx=420, gap=30):
        out = ""
        x0 = cx - (n - 1) * gap / 2
        out += f'<path d="M{x0 - 12:.1f} {y}H{x0 + (n - 1) * gap + 12:.1f}" stroke="#34443c" stroke-width="3"/>'
        for i in range(n):
            out += f'<circle cx="{x0 + i * gap:.1f}" cy="{y}" r="7.5" fill="{col if i < lit else "#34443c"}"/>'
        return out
    ln, cn = st["longest"], st["current"]
    n = max(ln, 1)
    y1, y2 = 316, 376
    s += trail(y1, n, n, "#f2c36b", "", "")
    s += t(420, y1 - 22, f"{ln} day streak, {dshort(st['longest_start'])} to {dshort(st['longest_end'])}", 14, "#f0f0e2")
    s += trail(y2, max(cn, 1), cn, "#e5835a", "", "") if cn else trail(y2, 1, 0, "#e5835a", "", "")
    s += t(420, y2 - 22, f"{cn} day streak now" if cn else "no streak right now, ready to start one", 14, "#f0f0e2")
    s += lang_bar(d, 150, 690, 410, 10, "", r=0)
    s += lang_legend(d, 420, 446, "#e8efe9", "#8fb3a1")
    s += t(60, 62, d["rank"]["level"], 48, "#f0f0e2", "start", font="serif") + t(60, 86, f"grade, top {d['rank']['top_percent']:.0f}%", 13, "#a5bbaa", "start")
    s += t(780, 62, f"{d['prs']['merge_rate']:.1f}%", 48, "#f0f0e2", "end", font="serif") + t(780, 86, "of PRs merged", 13, "#a5bbaa", "end")
    return s


# =============================================================================================================
def fuji(cx, base, h, hw, c1, c2, cap=None):
    """Curved concave-sided cone, two tone, optional snow cap."""
    top = base - h
    L = f"M{cx - hw:.1f} {base:.1f}Q{cx - hw * .35:.1f} {base - h * .18:.1f} {cx:.1f} {top:.1f}V{base:.1f}Z"
    R = f"M{cx:.1f} {top:.1f}Q{cx + hw * .35:.1f} {base - h * .18:.1f} {cx + hw:.1f} {base:.1f}H{cx:.1f}Z"
    s = f'<path d="{L}" fill="{c1}"/><path d="{R}" fill="{c2}"/>'
    if cap:
        ch = h * cap
        w = hw * .26 * cap / .25
        s += (f'<path d="M{cx:.1f} {top:.1f}Q{cx - w * .3:.1f} {top + ch * .4:.1f} {cx - w:.1f} {top + ch:.1f}L{cx - w * .5:.1f} {top + ch * .8:.1f}L{cx - w * .2:.1f} {top + ch * 1.05:.1f}L{cx:.1f} {top + ch * .78:.1f}Z" fill="#f4eee0"/>'
              f'<path d="M{cx:.1f} {top:.1f}V{top + ch * .78:.1f}L{cx + w * .25:.1f} {top + ch * 1.0:.1f}L{cx + w * .5:.1f} {top + ch * .78:.1f}L{cx + w:.1f} {top + ch:.1f}Q{cx + w * .3:.1f} {top + ch * .4:.1f} {cx:.1f} {top:.1f}Z" fill="#d9cfbb"/>')
    return s


@variant("Woodblock", 460)
def v10(d):
    I = info(d)
    mx = I["total"][1]
    s = '<rect width="840" height="460" rx="10" fill="#e7dcc4"/>'
    INK, SUB = "#1e2a3a", "#4a5668"
    s += '<rect y="250" width="840" height="210" fill="#dcceb0"/><path d="M0 250H840V450a10 10 0 0 1-10 10H10A10 10 0 0 1 0 450Z" fill="#dcceb0"/>'
    s += f'<circle cx="420" cy="86" r="0" fill="#c9442f"/>'
    items = [(k, I[k][0], I[k][1]) for k in I]
    order = centre_out(items)
    xs = [420 + (i - 3.5) * 98 for i in range(8)]
    hs = [sc(o[2], mx, 40, 190) for o in order]
    bases = [330 - min(1, hs[i] / 190) * 0 for i in range(8)]
    pal = [("#3c556f", "#2b4058"), ("#56708a", "#3e566f"), ("#7890a6", "#5d768d")]
    idx = sorted(range(8), key=lambda i: -hs[i])
    for rank, i in enumerate(idx):
        c1, c2 = pal[0 if hs[i] > 130 else 1 if hs[i] > 70 else 2]
        s += fuji(xs[i], 330, hs[i], hs[i] * .62 + 36, c1, c2, cap=.24 if hs[i] > 70 else None)
        if False:
            s += f'<ellipse cx="{xs[i] + 0:.1f}" cy="{330 - hs[i] * .22:.1f}" rx="{hs[i] * .7 + 40:.1f}" ry="9" fill="#e7dcc4"/>'
    for i in range(8):
        k, name, v = order[i]
        s += t(xs[i], 330 - hs[i] - 36, num(v), 24, INK, font="serif") + t(xs[i], 330 - hs[i] - 16, name, 13, SUB)
    s += '<rect y="330" width="840" height="130" fill="#d3c4a4"/><path d="M0 330H840V450a10 10 0 0 1-10 10H10A10 10 0 0 1 0 450Z" fill="#d3c4a4"/>'
    s += lang_bar(d, 150, 690, 360, 10, "", r=0)
    s += lang_legend(d, 420, 400, INK, SUB)
    s += f'<circle cx="74" cy="72" r="36" fill="#c9442f"/>' + t(74, 84, d["rank"]["level"], 34, "#f4eee0", font="serif") + t(74, 126, f"top {d['rank']['top_percent']:.0f}%", 13, INK)
    s += f'<circle cx="766" cy="72" r="36" fill="none" stroke="#c9442f" stroke-width="3"/>' + t(766, 79, f"{d['prs']['merge_rate']:.1f}%", 19, INK, font="serif") + t(766, 126, "PRs merged", 13, INK)
    s += t(420, 436, f"{num(I['total'][1])} contributions since {d['joined'][:4]}", 13, SUB)
    return s
