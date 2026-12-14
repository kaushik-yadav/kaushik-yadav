from .lib import *


tw = width


def wrap(s, maxw, size, font="sans", weight=500):
    """Split a label over at most two lines so that each fits maxw."""
    if tw(s, size, font, weight) <= maxw:
        return [s]
    words, best = s.split(), None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        m = max(tw(a, size, font, weight), tw(b, size, font, weight))
        if best is None or m < best[0]:
            best = (m, [a, b])
    if best and best[0] <= maxw:
        return best[1]
    lines = best[1] if best else [s]
    return [fit(x, maxw, size) for x in lines]


def pts(lst):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in lst)


def poly(lst, fill, extra=""):
    return f'<polygon points="{pts(lst)}" fill="{fill}" {extra}/>'


def starp(cx, cy, ro, ri, n, rot=-90):
    return [(cx + (ro if i % 2 == 0 else ri) * math.cos(math.radians(rot + 180 * i / n)),
             cy + (ro if i % 2 == 0 else ri) * math.sin(math.radians(rot + 180 * i / n))) for i in range(2 * n)]


def glint(x, y, s, c="#fff", o=.95):
    return (f'<path d="M{x:.1f},{y - s:.1f} Q{x:.1f},{y:.1f} {x + s:.1f},{y:.1f} Q{x:.1f},{y:.1f} {x:.1f},{y + s:.1f} '
            f'Q{x:.1f},{y:.1f} {x - s:.1f},{y:.1f} Q{x:.1f},{y:.1f} {x:.1f},{y - s:.1f}Z" fill="{c}" opacity="{o}"/>')


def circ(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" {extra}/>'


def flat(i, cols, cuts, x1=0, y1=0, x2=1, y2=0):
    st, prev = "", 0.0
    for k, c in enumerate(cols):
        end = cuts[k] if k < len(cuts) else 1.0
        st += f'<stop offset="{prev:.3f}" stop-color="{c}"/><stop offset="{end:.3f}" stop-color="{c}"/>'
        prev = end
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def metal(i, T):
    """Cylinder bands, light from the upper left."""
    return flat(i, [T["md"], T["lt"], T["hi"], T["lt"], T["md"], T["dk"], T["md"]], [.08, .17, .27, .48, .72, .9])


def lin(i, stops, x1=0, y1=0, x2=0, y2=1):
    return (f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>")


TIERS = [
    dict(n="bronze", hi="#f1c9a2", lt="#d99a64", md="#b0693a", dk="#7a4423", dp="#47260f"),
    dict(n="copper", hi="#ffdcbd", lt="#f6ae7e", md="#d57d4a", dk="#97522b", dp="#56301a"),
    dict(n="silver", hi="#ffffff", lt="#e1e7f0", md="#aeb8c8", dk="#727d8f", dp="#404959"),
    dict(n="gold", hi="#fff4c2", lt="#fbd86a", md="#e0a830", dk="#a6701a", dp="#65400b"),
    dict(n="platinum", hi="#ffffff", lt="#dff4ff", md="#97d3f0", dk="#5192bb", dp="#2b5878"),
]


def lv(level):
    return LEVELS.index(level) if level in LEVELS else (3 if str(level).startswith("A") else 0)


def tier(level):
    return TIERS[lv(level)]


def _node(x, y, a, b):
    return f'<circle cx="{x}" cy="{y}" r=".27" fill="{a}"/><circle cx="{x}" cy="{y}" r=".11" fill="{b}"/>'


def _merge(a, b):
    return (f'<path d="M-.5,-.34 V.34 M-.5,-.34 C-.5,.14 .06,.02 .3,.02" fill="none" stroke="{a}" stroke-width=".2" stroke-linecap="round"/>'
            + _node(-.5, -.6, a, b) + _node(-.5, .6, a, b) + _node(.58, .02, a, b))


def _code(a, b):
    return (f'<path d="M-.4,-.52 L-.92,0 L-.4,.52 M.4,-.52 L.92,0 L.4,.52" fill="none" stroke="{a}" stroke-width=".2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M.14,-.66 L-.14,.66" stroke="{a}" stroke-width=".15" stroke-linecap="round"/>')


def _chart(a, b):
    return "".join(f'<rect x="{x}" y="{y}" width=".42" height="{.78 - y:.2f}" rx=".08" fill="{a}"/>' for x, y in ((-.86, .12), (-.21, -.3), (.44, -.76)))


def _commit(a, b):
    return (f'<path d="M-1,0 H-.42 M.42,0 H1" stroke="{a}" stroke-width=".17" stroke-linecap="round"/>'
            f'<circle r=".44" fill="{a}"/><circle r=".2" fill="{b}"/>')


def _flame(a, b):
    return (f'<path d="M.04,-.98 C.2,-.56 .8,-.34 .8,.3 C.8,.74 .46,.98 0,.98 C-.46,.98 -.8,.72 -.8,.28 C-.8,-.06 -.56,-.3 -.4,-.52 C-.36,-.24 -.2,-.1 -.04,-.04 C-.1,-.4 -.12,-.7 .04,-.98Z" fill="{a}"/>'
            f'<path d="M.02,.14 C.3,.44 .4,.78 0,.9 C-.4,.8 -.3,.44 .02,.14Z" fill="{b}"/>')


def _globe(a, b):
    return (f'<circle r=".94" fill="{a}"/><g fill="none" stroke="{b}" stroke-width=".085" stroke-linecap="round">'
            f'<ellipse rx=".42" ry=".94"/><path d="M0,-.94 V.94 M-.94,0 H.94 M-.8,-.46 H.8 M-.8,.46 H.8"/></g>')


def _star(a, b):
    return f'<polygon points="{pts(starp(0, .04, 1, .44, 5))}" fill="{a}" stroke="{a}" stroke-width=".08" stroke-linejoin="round"/>'


EMB = {"merge": _merge, "code": _code, "chart": _chart, "commit": _commit, "flame": _flame, "globe": _globe}


def emblem(name, cx, cy, r, c1, c2, lip=None):
    g = EMB.get(name, _star)
    out = ""
    if lip:
        out += f'<g transform="translate({cx:.1f} {cy + r * .1:.1f}) scale({r:.2f})">{g(lip, lip)}</g>'
    return out + f'<g transform="translate({cx:.1f} {cy:.1f}) scale({r:.2f})">{g(c1, c2)}</g>'


def grade(cx, y, level, size, fill, lip=None, font="big", extra=""):
    ch = str(level)[0]
    mod = str(level)[1:]
    lw = tw(ch, size, font)
    mw = size * .34 if mod else 0
    gap = size * .07 if mod else 0
    x0 = cx - (lw + gap + mw) / 2
    th = max(1.2, size * .1)

    def draw(dx, dy, col):
        s = t(x0 + dx, y + dy, ch, size, col, "start", 800, font, extra)
        if mod:
            mx, my = x0 + lw + gap + mw / 2 + dx, y - size * .6 + dy
            if mod == "+":
                s += (f'<rect x="{mx - mw / 2:.1f}" y="{my - th / 2:.1f}" width="{mw:.1f}" height="{th:.1f}" rx="{th / 2:.1f}" fill="{col}"/>'
                      f'<rect x="{mx - th / 2:.1f}" y="{my - mw / 2:.1f}" width="{th:.1f}" height="{mw:.1f}" rx="{th / 2:.1f}" fill="{col}"/>')
            else:
                s += f'<rect x="{mx - mw / 2:.1f}" y="{my - th / 2:.1f}" width="{mw:.1f}" height="{th:.1f}" rx="{th / 2:.1f}" fill="{col}"/>'
        return s
    return (draw(0, size * .06, lip) if lip else "") + draw(0, 0, fill)


def slots(n, cap=150, margin=24):
    pitch = min(cap, (W - 2 * margin) / max(n, 1))
    return [MID + pitch * (i - (n - 1) / 2) for i in range(n)], pitch


def note(n):
    return f"{n} milestone{'s' if n != 1 else ''} so far, graded on a scale from B up to A+"


def head(title, n, y=36, deco="rule", col=None, sub=True):
    col = col or C["line"]
    o = [t(MID, y, title, 21, C["fg"], weight=700)]
    if sub:
        o.append(t(MID, y + 22, note(n), 13, C["sub"]))
    hw = tw(title, 21, "sans", 700) / 2
    for s in (-1, 1):
        a, b = MID + s * (hw + 18), MID + s * (hw + 18 + 70)
        if deco == "rule":
            o.append(f'<path d="M{a:.1f},{y - 7} H{b:.1f}" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>' + circ(a, y - 7, 2.6, col))
        elif deco == "dots":
            o += [circ(a + s * k * 11, y - 7, 2.2 - k * .3, col) for k in range(4)]
    return "".join(o)


def card(h, fill="#0d1117", stroke="#30363d", extra=""):
    return f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="14" fill="{fill}" stroke="{stroke}" {extra}/>'


def foot(x, y, it, w, vsize=26, vfill=None, lfill=None, lsize=13, gap=19):
    """Value then label (one or two lines), centred on x."""
    v = num(it["value"])
    vs = vsize
    while tw(v, vs, "big") > w and vs > 15:
        vs -= 1
    out = t(x, y, v, vs, vfill or C["fg"], weight=800, font="big")
    for j, ln in enumerate(wrap(it["label"], w, lsize)):
        out += t(x, y + gap + j * (lsize + 3), ln, lsize, lfill or C["sub"], weight=500)
    return out


def nothing(h):
    return card(h) + t(MID, h / 2, "Trophies appear once a milestone is reached", 14, C["sub"])


def cup(cx, y0, T, L, u, em, h):
    """A two handled cup standing on a plinth whose top is at y0. L is the grade index 0..4."""
    o = [f'<g transform="translate({cx:.1f} {y0})">']
    bt = -90 if L < 2 else -70
    mt = f"{u}-m"
    o.append(f"<defs>{metal(mt, T)}</defs>")
    # contact shadow
    o.append('<ellipse cx="0" cy="1" rx="27" ry="3.2" fill="#000" opacity=".4"/>')
    # foot, stem, knop
    o.append(f'<path d="M-22,0 L22,0 L21,-3 L18,-5 L14,-9 L-14,-9 L-18,-5 L-21,-3Z" fill="url(#{mt})"/><rect x="-22" y="-3" width="44" height="3" rx="1" fill="{T["dk"]}" opacity=".55"/>')
    o.append(f'<rect x="-4.2" y="-34" width="8.4" height="26" fill="url(#{mt})"/>')
    o.append(f'<ellipse cx="0" cy="-21" rx="9" ry="5.2" fill="url(#{mt})"/><ellipse cx="0" cy="-21" rx="9" ry="5.2" fill="none" stroke="{T["dk"]}" stroke-width=".8" opacity=".6"/>')
    o.append(f'<ellipse cx="0" cy="-33" rx="10.5" ry="3" fill="url(#{mt})"/>')
    if L >= 3:
        o.append(poly([(0, -25.4), (3.4, -21), (0, -16.6), (-3.4, -21)], "#e0284f") + poly([(0, -25.4), (3.4, -21), (0, -21)], "#ff9bb0"))
    # handles behind the bowl
    ya, yb = bt + 8, min(bt + 34, -48)
    for s in (-1, 1):
        d = f"M{s * 27},{ya} C{s * 48},{ya - 5} {s * 51},{yb + 5} {s * 26},{yb}"
        o.append(f'<path d="{d}" fill="none" stroke="{T["dp"]}" stroke-width="5.6" stroke-linecap="round"/>'
                 f'<path d="{d}" fill="none" stroke="{T["md"] if s > 0 else T["lt"]}" stroke-width="3.6" stroke-linecap="round"/>'
                 f'<path d="M{s * 28},{ya + .6} C{s * 46},{ya - 3.4} {s * 48.4},{yb + 3.4} {s * 26.4},{yb - .8}" fill="none" stroke="{T["hi"] if s < 0 else T["lt"]}" stroke-width="1" stroke-linecap="round" opacity=".9"/>')
    # bowl
    o.append(f'<path d="M-9,-32 C-10,-40 -27,-42 -27,-56 L-29,{bt - 1} L29,{bt - 1} L27,-56 C27,-42 10,-40 9,-32 Q0,-28 -9,-32Z" fill="url(#{mt})"/>')
    # banding ring on the bowl
    by = bt + 11
    o.append(f'<path d="M-28.3,{by} A28.3,4.2 0 0 0 28.3,{by}" fill="none" stroke="{T["dk"]}" stroke-width="2.4" opacity=".75"/>'
             f'<path d="M-28.3,{by - 1.3} A28.3,4.2 0 0 0 28.3,{by - 1.3}" fill="none" stroke="{T["hi"]}" stroke-width=".9" opacity=".8"/>')
    if L >= 1:
        for k in range(-4, 5):
            x = k * 5.8
            o.append(circ(x, by + 5.5 + 4.2 * math.sqrt(max(0, 1 - (x / 28.3) ** 2)) - 3.6, 1.25, T["hi"], f'stroke="{T["dk"]}" stroke-width=".4"'))
    # medallion with the emblem
    ym = bt + 29
    o.append(circ(0, ym, 12.4, T["hi"]) + circ(0, ym, 11.2, T["dk"]) + circ(0, ym, 9.6, T["dp"]))
    o.append(emblem(em, 0, ym, 6, T["lt"], T["dp"]))
    # rim or lid
    if L < 2:
        o.append(f'<ellipse cx="0" cy="{bt}" rx="29.6" ry="6.2" fill="{T["lt"]}"/><ellipse cx="0" cy="{bt}" rx="29.6" ry="6.2" fill="none" stroke="{T["hi"]}" stroke-width=".8"/>'
                 f'<ellipse cx="0" cy="{bt + .3}" rx="26.6" ry="4.5" fill="{T["dp"]}"/><ellipse cx="0" cy="{bt + 1.4}" rx="25.4" ry="3.2" fill="{T["dk"]}"/>')
    else:
        o.append(f'<ellipse cx="0" cy="{bt}" rx="29.6" ry="6" fill="{T["dk"]}"/>')
        o.append(f'<path d="M-28,{bt} C-28,{bt - 17} -11,{bt - 23} -3,{bt - 25} L3,{bt - 25} C11,{bt - 23} 28,{bt - 17} 28,{bt} A28,5.5 0 0 1 -28,{bt}Z" fill="url(#{mt})"/>')
        o.append(f'<path d="M-28,{bt} A28,5.5 0 0 0 28,{bt}" fill="none" stroke="{T["dp"]}" stroke-width="1" opacity=".5"/>')
        if L >= 3:
            o.append(f'<rect x="-3.6" y="{bt - 31}" width="7.2" height="8" fill="url(#{mt})"/>')
            o.append(poly(starp(0, bt - 35, 8, 3.6, 5), T["lt"], f'stroke="{T["hi"]}" stroke-width=".8" stroke-linejoin="round"') + poly(starp(0, bt - 35, 8, 3.6, 5)[:4] + [(0, bt - 35)], T["hi"], 'opacity=".9"'))
        else:
            o.append(f'<rect x="-3.2" y="{bt - 30}" width="6.4" height="6" fill="url(#{mt})"/>' + circ(0, bt - 31, 5, T["lt"]) + circ(-1.4, bt - 32.4, 1.7, T["hi"]))
    if L >= 3:
        o.append(glint(-17, bt + 12, 5) + glint(20, bt + 36, 3.2, T["hi"], .8))
    # plinth with name plate
    o.append(f'<defs>{flat(u + "-s", ["#2b323d", "#363e4b", "#2c333f", "#222831"], [.1, .5, .86])}{flat(u + "-p", [T["hi"], T["lt"], T["md"]], [.1, .52], 0, 0, 0, 1)}</defs>')
    o.append(f'<rect x="-36" y="0" width="72" height="30" fill="url(#{u}-s)"/><rect x="-36" y="0" width="72" height="1.8" fill="#6b7689"/><rect x="-36" y="28" width="72" height="2" fill="#171b22"/>')
    o.append(f'<rect x="-24" y="6" width="48" height="19" rx="2.4" fill="url(#{u}-p)"/><rect x="-24" y="6" width="48" height="19" rx="2.4" fill="none" stroke="{T["dp"]}" stroke-width=".8" opacity=".6"/>')
    for sx in (-20.5, 20.5):
        for sy in (9.5, 21.5):
            o.append(circ(sx, sy, 1, T["dk"]))
    o.append(grade(0, 21.3, h, 16, T["dp"], T["hi"]))
    o.append("</g>")
    return "".join(o)


@variant("Cup shelf", 308)
def v1(d):
    items = trophies(d)
    if not items:
        return nothing(308)
    n = len(items)
    xs, pitch = slots(n)
    y0, ys = 184, 214
    o = [card(308), '<g transform="translate(0 -22)">', t(MID, 58, note(n), 13, C["sub"])]
    o.append(f'<defs>{lin("v1-sh", [(0, "#000", .5), (1, "#000", 0)])}</defs>')
    for i, (x, it) in enumerate(zip(xs, items)):
        T = tier(it["level"])
        o.append(f'<defs><radialGradient id="v1-r{i}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{T["lt"]}" stop-opacity=".2"/><stop offset="1" stop-color="{T["lt"]}" stop-opacity="0"/></radialGradient></defs>')
        o.append(f'<ellipse cx="{x:.1f}" cy="{y0 - 52}" rx="66" ry="84" fill="url(#v1-r{i})"/>')
        o.append(f'<path d="M{x - 15:.1f},62 L{x + 15:.1f},62 L{x + 62:.1f},{ys} L{x - 62:.1f},{ys}Z" fill="#fff" opacity=".028"/>')
    o.append(f'<rect x="24" y="{ys}" width="792" height="13" rx="2" fill="url(#v1-w)"/>' + f'<defs>{flat("v1-w", ["#7a5b3e", "#523b27", "#3d2c1d"], [.16, .62], 0, 0, 0, 1)}</defs>')
    o.append(f'<rect x="24" y="{ys + 13}" width="792" height="22" fill="url(#v1-sh)"/>')
    for i, (x, it) in enumerate(zip(xs, items)):
        T = tier(it["level"])
        o.append(f'<ellipse cx="{x:.1f}" cy="{ys + 1.5}" rx="58" ry="3.6" fill="{T["lt"]}" opacity=".16"/>')
        o.append(cup(x, y0, T, lv(it["level"]), f"v1-{i}", it["icon"], it["level"]))
        o.append(foot(x, ys + 42, it, pitch - 14))
    return "".join(o) + "</g>"
