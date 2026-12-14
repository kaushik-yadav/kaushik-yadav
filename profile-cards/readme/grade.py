from .lib import *


SCALE = ["C", "C+", "B-", "B", "B+", "A-", "A", "A+", "S"]


BOUNDS = [0, 12.5, 25, 37.5, 50, 62.5, 75, 87.5, 99, 100]


INK = "#0d1117"


def gl(level):
    """Grade as shown on a card: a real minus sign for B- and A-."""
    return str(level).replace("-", "−")


def grade(d):
    rk = d["rank"]
    score = float(rk["score"])
    lvl = rk["level"]
    i = SCALE.index(lvl) if lvl in SCALE else max(k for k in range(9) if score >= BOUNDS[k])
    lo, hi = BOUNDS[i], BOUNDS[i + 1]
    nxt = SCALE[i + 1] if i < 8 else None
    return dict(level=lvl, score=score, i=i, lo=lo, hi=hi, frac=clamp((score - lo) / (hi - lo), 0, 1), next=nxt,
                gap=max(0.0, hi - score) if nxt else 0.0)


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


RAMP = [hsl(5 + 22.5 * i, .74, .57) for i in range(9)]


tw = width


def card(h, fill=None, stroke=None, rx=14, extra=""):
    return (f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="{rx}" fill="{fill or C["panel"]}" '
            f'stroke="{stroke or C["line"]}" {extra}/>')


def heading(title="GitHub activity", x=28, y=38, anchor="start", ic="chart", color=None, size=17, icon_color=None, font="sans", weight=700):
    """Icon plus sentence-case title. anchor start: left edge at x. anchor middle: the pair is centred on x."""
    color = color or C["fg"]
    tl = tw(title, size, font, weight)
    gap = 9
    total = 18 + gap + tl
    x0 = x if anchor == "start" else x - total / 2 if anchor == "middle" else x - total
    return (icon(ic, x0, y - 15, 18, icon_color or C["sub"], 1.6)
            + t(x0 + 18 + gap, y, title, size, color, "start", weight, font))


def unit_num(x, y, value, unit, size, color=None, anchor="start", usize=None, ucolor=None, weight=700, font="sans"):
    """A number with a smaller unit after it, as one text element so they stay together."""
    usize = usize or max(13, size * .5)
    f = f' font-family="{STACKS[font]}"' if font != "sans" else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color or C["fg"]}"{f}>{esc(value)}'
            f'<tspan dx="{max(4, size * .15):.1f}" font-size="{usize}" font-weight="400" fill="{ucolor or C["sub"]}"'
            f'{"" if font == "sans" else " font-family=" + chr(34) + STACKS["sans"] + chr(34)}>{esc(unit)}</tspan></text>')


def totals(d):
    tt, st = d["totals"], d["streak"]
    return dict(contrib=tt["contributions"], commits=tt["commits"], prs=tt["prs"], cur=st["current"], best=st["longest"], active=d["active_days"])


def pl(n, one, many=None):
    return one if n == 1 else (many or one + "s")


@variant("GitHub activity", 384)
def v6(d):
    g, T = grade(d), totals(d)
    gc = RAMP[g["i"]]
    ys = list(d["years"])
    cum, a_ = [], 0
    for y in ys:
        a_ += y["contributions"]
        cum.append(a_)
    tot = max(cum[-1] if cum else 1, 1)
    cx, base, hmax, slope = 420, 296, 196, .86
    out = [card(384), t(cx, 42, "GitHub activity", 22, weight=700), t(cx, 64, "Each layer of the mountain is a year", 13, C["sub"]), '<g transform="translate(0 46)">']
    snow = "#d6e2f0"

    def shape(h):
        hw = h * slope
        pts = [(cx - hw, base), (cx - hw * .6, base - h * .52), (cx - hw * .34, base - h * .6), (cx - hw * .12, base - h * .86), (cx, base - h),
               (cx + hw * .12, base - h * .86), (cx + hw * .34, base - h * .6), (cx + hw * .6, base - h * .52), (cx + hw, base)]
        return pts
    n = len(ys)
    hs = [hmax * math.sqrt(c / tot) for c in cum]
    for k in range(n - 1, -1, -1):
        if hs[k] < 5:
            continue
        col = mix("#1c2a3f", "#46658f", k / max(n - 1, 1))
        out.append(f'<polygon points="{" ".join("%.1f,%.1f" % p for p in shape(hs[k]))}" fill="{col}" stroke="{C["panel"]}" stroke-width="2" stroke-linejoin="round"/>')
    top = shape(hmax)
    out.append(f'<clipPath id="v6-cp"><polygon points="{" ".join("%.1f,%.1f" % p for p in top)}"/></clipPath>'
               f'<rect x="{cx - 160}" y="{base - hmax}" width="320" height="{hmax * .2:.1f}" fill="{snow}" clip-path="url(#v6-cp)"/>')
    out.append(f'<line x1="{cx - 190}" x2="{cx + 190}" y1="{base}" y2="{base}" stroke="{C["line"]}"/>')
    py = base - hmax
    out.append(f'<line x1="{cx}" x2="{cx}" y1="{py + 2}" y2="{py - 56}" stroke="{C["fg"]}" stroke-width="2.4" stroke-linecap="round"/>')
    out.append(f'<path d="M{cx},{py - 56} L{cx + 92},{py - 56} L{cx + 78},{py - 33} L{cx + 92},{py - 10} L{cx},{py - 10} Z" fill="{gc}"/>')
    out.append(t(cx + 40, py - 21, gl(g["level"]), 30, INK, "middle", 800, "big"))
    out.append(t(cx, base + 26, f"contributions {ys[0]['year']} to {ys[-1]['year']}" if ys else "", 13, C["sub"]))
    left = [("chart", "Contributions", num(T["contrib"]), ""), ("commit", "Commits", num(T["commits"]), ""), ("pr", "Pull requests", num(T["prs"]), "")]
    right = [("flame", "Current streak", num(T["cur"]), pl(T["cur"], "day")), ("trophy", "Longest streak", num(T["best"]), pl(T["best"], "day")),
             ("calendar", "Active days", num(T["active"]), "")]
    for k in range(3):
        yy = 112 + k * 78
        for side, (ic, lab, v, u) in ((-1, left[k]), (1, right[k])):
            ax = 28 if side < 0 else W - 28
            an = "start" if side < 0 else "end"
            out.append(unit_num(ax, yy, v, u, 38, anchor=an))
            if side < 0:
                out.append(icon(ic, ax, yy + 9, 16, gc, 1.6))
                out.append(t(ax + 24, yy + 23, lab, 13, C["sub"], "start"))
            else:
                out.append(icon(ic, ax - 16, yy + 9, 16, gc, 1.6))
                out.append(t(ax - 24, yy + 23, lab, 13, C["sub"], "end"))
    return "".join(out) + "</g>"
