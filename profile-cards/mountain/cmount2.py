"""The GitHub activity card (dusk-range mountains). Vendored from widget-gallery/variants; the README uses cmount2 variant "Final: toothed coin"."""
"""Dusk range, round two: crisp grade badges, iconed summit markers. Section cmount2."""
from lib import *
import cmount as M0
from cmount import info, sc, centre_out, peak, ridge, zig, lang_bar, lang_legend, pct
VARIANTS.clear()

IC = dict(contrib="commit", prs="pr", total="calendar", issues="issue", stars="star", repos="repo", longest="flame", current="flame")


def poly(pts, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" {extra}/>'


def ng(cx, cy, r, n, rot=-90, rin=None, rot_off=0):
    out = []
    for i in range(n):
        a = math.radians(rot + 360 * i / n + rot_off)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def star_pts(cx, cy, ro, ri, n, rot=-90):
    out = []
    for i in range(2 * n):
        a = math.radians(rot + 180 * i / n)
        r = ro if i % 2 == 0 else ri
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def ic(name, cx, cy, size, color, w=1.6):
    return icon(name, cx - size / 2, cy - size / 2, size, color, w)


# ---------------------------------------------------------------- badges: (svg, text_bottom)
def lv(d):
    return d["rank"]["level"], f"Top {d['rank']['top_percent']:.0f}%"


def bt(cx, cy, R, d, ink, sub, inside=False, big=None, ty=None):
    L, T = lv(d)
    big = big or R * .82
    s = t(cx, cy + big * .34, L, big, ink, weight=500)
    if inside:
        return s
    return s + t(cx, (ty if ty is not None else cy + R + 22), T, 15, sub)


def b_seal(cx, cy, R, d, P):
    s = poly(star_pts(cx, cy, R * 1.12, R * .93, 14), P["acc"])
    s += f'<circle cx="{cx}" cy="{cy}" r="{R * .76:.1f}" fill="none" stroke="{P["ink"]}" stroke-width="2"/>'
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.12 + 20)


def b_shield(cx, cy, R, d, P):
    pts = [(cx - R * .86, cy - R), (cx + R * .86, cy - R), (cx + R * .86, cy + R * .1), (cx, cy + R * 1.15), (cx - R * .86, cy + R * .1)]
    s = poly(pts, P["acc"])
    inner = [(cx - R * .7, cy - R * .84), (cx + R * .7, cy - R * .84), (cx + R * .7, cy + R * .04), (cx, cy + R * .94), (cx - R * .7, cy + R * .04)]
    s += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in inner)}" fill="none" stroke="{P["ink"]}" stroke-width="2"/>'
    return s + bt(cx, cy - R * .12, R, d, P["ink"], P["txt"], ty=cy + R * 1.15 + 22)


def b_hex(cx, cy, R, d, P):
    s = poly(ng(cx, cy, R * 1.1, 6, 0), P["acc"]) + poly(ng(cx, cy, R * .88, 6, 0), "none", f'stroke="{P["ink"]}" stroke-width="2"')
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.0 + 24)


def b_octrib(cx, cy, R, d, P):
    w = R * .5
    s = ""
    for sg in (-1, 1):
        x0 = cx + sg * R * .5
        s += poly([(x0 - w * .5, cy + R * .5), (x0 + w * .5, cy + R * .5), (x0 + w * .5, cy + R * 1.55), (x0, cy + R * 1.3), (x0 - w * .5, cy + R * 1.55)], P["acc2"])
    s += poly(ng(cx, cy, R * 1.04, 8, -67.5), P["acc"]) + poly(ng(cx, cy, R * .84, 8, -67.5), "none", f'stroke="{P["ink"]}" stroke-width="2"')
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.55 + 22)


def b_compass(cx, cy, R, d, P):
    s = poly(star_pts(cx, cy, R * 1.25, R * .6, 8), P["acc"])
    s += f'<circle cx="{cx}" cy="{cy}" r="{R * .76:.1f}" fill="{P["sky"]}"/>'
    return s + bt(cx, cy, R, d, P["acc"], P["txt"], ty=cy + R * 1.25 + 20, big=R * .76)


def b_diamond(cx, cy, R, d, P):
    q = R * 1.25
    s = poly([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)], P["acc"])
    q2 = q * .82
    s += poly([(cx, cy - q2), (cx + q2, cy), (cx, cy + q2), (cx - q2, cy)], "none", f'stroke="{P["ink"]}" stroke-width="2"')
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + q + 22)


def b_banner(cx, cy, R, d, P):
    w, top, h = R * 2.1, cy - R * 1.05, R * 2.7
    s = f'<rect x="{cx - w / 2 - 6:.1f}" y="{top - 6:.1f}" width="{w + 12:.1f}" height="6" fill="{P["acc2"]}"/>'
    s += poly([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h), (cx, top + h - R * .5), (cx - w / 2, top + h)], P["acc"])
    s += t(cx, top + R * .95, lv(d)[0], R * .84, P["ink"], weight=500) + t(cx, top + R * 1.55 + 4, lv(d)[1], 14, P["ink"])
    return s


def b_hexplate(cx, cy, R, d, P):
    s = poly(ng(cx, cy - 8, R * 1.1, 6, -90), P["acc"]) + poly(ng(cx, cy - 8, R * .9, 6, -90), "none", f'stroke="{P["ink"]}" stroke-width="2"')
    s += t(cx, cy - 8 + R * .3, lv(d)[0], R * .82, P["ink"], weight=500)
    pw = 98
    s += f'<rect x="{cx - pw / 2}" y="{cy + R * .85:.1f}" width="{pw}" height="26" fill="{P["acc2"]}"/>' + t(cx, cy + R * .85 + 18.5, lv(d)[1], 15, P["ink"])
    return s


def b_ribstar(cx, cy, R, d, P):
    s = ""
    for sg in (-1, 1):
        x0 = cx + sg * R * .42
        s += poly([(x0 - R * .22, cy + R * .6), (x0 + R * .22, cy + R * .6), (x0 + R * .22, cy + R * 1.5), (x0, cy + R * 1.26), (x0 - R * .22, cy + R * 1.5)], P["acc2"])
    s += poly(star_pts(cx, cy, R * 1.1, R * .84, 10), P["acc"])
    s += f'<circle cx="{cx}" cy="{cy}" r="{R * .66:.1f}" fill="none" stroke="{P["ink"]}" stroke-width="2"/>'
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.5 + 22, big=R * .74)


def b_cut(cx, cy, R, d, P):
    a, c = R * 1.32, R * .46
    sq = lambda a_: [(cx - a_ + c, cy - a_), (cx + a_ - c, cy - a_), (cx + a_, cy - a_ + c), (cx + a_, cy + a_ - c), (cx + a_ - c, cy + a_), (cx - a_ + c, cy + a_), (cx - a_, cy + a_ - c), (cx - a_, cy - a_ + c)]
    s = poly(sq(a), P["acc"]) + poly(sq(a * .86), "none", f'stroke="{P["ink"]}" stroke-width="2"')
    s += t(cx, cy - R * .06, lv(d)[0], R * .8, P["ink"], weight=500)
    s += f'<path d="M{cx - a * .6:.1f} {cy + R * .3:.1f}H{cx + a * .6:.1f}" stroke="{P["ink"]}" stroke-width="1.5"/>' + t(cx, cy + R * .2 + 21, lv(d)[1], 14, P["ink"])
    return s


# ---------------------------------------------------------------- icon treatments
def ib(tr, cx, cy, r, k, P):
    n = IC[k]
    if tr == "disc":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{P["acc"]}"/>' + ic(n, cx, cy, r * 1.25, P["ink"], 1.8)
    if tr == "ring":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{P["plate"]}" stroke="{P["acc"]}" stroke-width="2"/>' + ic(n, cx, cy, r * 1.1, P["acc"], 1.7)
    if tr == "sq":
        return f'<rect x="{cx - r:.1f}" y="{cy - r:.1f}" width="{2 * r}" height="{2 * r}" fill="{P["acc"]}"/>' + ic(n, cx, cy, r * 1.25, P["ink"], 1.8)
    return ic(n, cx, cy, r * 1.8, P["acc"], 2)


def above(x, yt, v, nm, P):
    return t(x, yt - 30, num(v), 24, P["txt"], font="serif") + t(x, yt - 9, nm, 13, P["sub"])


# ---------------------------------------------------------------- markers: return svg
def m_flag(x, top, k, nm, v, P, tr, side):
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 46:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    fl = [(x, top - 46), (x + 40, top - 46), (x + 33, top - 35), (x + 40, top - 24), (x, top - 24)]
    if tr == "ring":
        s += poly(fl, P["plate"], f'stroke="{P["acc"]}" stroke-width="2"') + ic(IC[k], x + 17, top - 35, 15, P["acc"], 1.7)
    else:
        s += poly(fl, P["acc"]) + ic(IC[k], x + 17, top - 35, 15, P["ink"], 1.8)
    return s + above(x + 8, top - 46, v, nm, P)


def m_plaque(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    w = min(100, max(16 + 8 + text_w(vt, 21) * 1.05, text_w(nm, 13) + 14) + 14)
    y0 = top - 16 - 48
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 16:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    s += f'<rect x="{x - w / 2:.1f}" y="{y0}" width="{w:.1f}" height="48" fill="{P["plate"]}" stroke="{P["acc"]}" stroke-width="2"/>'
    gw = 16 + 7 + text_w(vt, 21)
    gx = x - gw / 2
    s += ic(IC[k], gx + 8, y0 + 18, 16, P["acc"], 1.8) + t(gx + 23, y0 + 25, vt, 21, P["txt"], "start", font="serif")
    s += t(x, y0 + 41, nm, 13, P["sub"])
    return s


def m_sign(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    w = min(102, max(16 + 8 + text_w(vt, 21), text_w(nm, 13)) + 30)
    y0 = top - 22 - 46
    d_ = -1 if x > 420 else 1
    xa, xb = x - w / 2, x + w / 2
    if d_ > 0:
        pts = [(xa, y0), (xb - 12, y0), (xb, y0 + 23), (xb - 12, y0 + 46), (xa, y0 + 46)]
        cx = x - 6
    else:
        pts = [(xa + 12, y0), (xb, y0), (xb, y0 + 46), (xa + 12, y0 + 46), (xa, y0 + 23)]
        cx = x + 6
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 22:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>' + poly(pts, P["acc"])
    gw = 16 + 7 + text_w(vt, 21)
    gx = cx - gw / 2
    s += ic(IC[k], gx + 8, y0 + 18, 16, P["ink"], 1.9) + t(gx + 23, y0 + 25, vt, 21, P["ink"], "start", font="serif")
    return s + t(cx, y0 + 40, nm, 13, P["ink"])


def m_pin(x, top, k, nm, v, P, tr, side):
    cy = top - 30
    pts = [(x, top - 2), (x - 13, cy + 8), (x + 13, cy + 8)]
    s = poly(pts, P["acc"]) + f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="16" fill="{P["acc"]}"/>'
    s += f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="12" fill="{P["plate"]}"/>' + ic(IC[k], x, cy, 15, P["acc"], 1.8)
    return s + above(x, cy - 16, v, nm, P)


def m_pill(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    w = 14 + 24 + text_w(vt, 21) + 6
    y0 = top - 14 - 32
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 14:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    s += f'<rect x="{x - w / 2:.1f}" y="{y0}" width="{w:.1f}" height="32" rx="16" fill="{P["plate"]}" stroke="{P["acc"]}" stroke-width="2"/>'
    s += ib("disc", x - w / 2 + 16, y0 + 16, 11, k, P) + t(x - w / 2 + 33, y0 + 23.5, vt, 21, P["txt"], "start", font="serif")
    return s + t(x, y0 - 9, nm, 13, P["sub"])


def m_banner(x, top, k, nm, v, P, tr, side):
    yb = top - 62
    s = f'<path d="M{x:.1f} {top:.1f}V{yb:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/><path d="M{x - 24:.1f} {yb}H{x + 24:.1f}" stroke="{P["pole"]}" stroke-width="3"/>'
    s += poly([(x - 19, yb), (x + 19, yb), (x + 19, yb + 38), (x, yb + 30), (x - 19, yb + 38)], P["acc"])
    s += ic(IC[k], x, yb + 15, 17, P["ink"], 1.9)
    return s + above(x, yb - 2, v, nm, P)


def m_diamond(x, top, k, nm, v, P, tr, side):
    cy = top - 38
    s = f'<path d="M{x:.1f} {top:.1f}V{cy + 14:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    s += poly([(x, cy - 20), (x + 20, cy), (x, cy + 20), (x - 20, cy)], P["acc"]) + ic(IC[k], x, cy, 16, P["ink"], 1.9)
    return s + above(x, cy - 20, v, nm, P)


def m_disc(x, top, k, nm, v, P, tr, side):
    cy = top - 40
    s = f'<path d="M{x:.1f} {top:.1f}V{cy + 14:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>' + ib(tr, x, cy, 14, k, P)
    return s + above(x, cy - 16, v, nm, P)


def mpill(x, y, d, P, side):
    txt = f"{d['prs']['merge_rate']:.1f}% merged"
    w = 40 + text_w(txt, 13) + 8
    x0 = x if side == "L" else x - w
    s = f'<rect x="{x0:.1f}" y="{y}" width="{w:.1f}" height="30" rx="15" fill="{P["plate"]}" stroke="{P["acc"]}" stroke-width="2"/>'
    s += ic("merge", x0 + 20, y + 15, 15, P["acc"], 1.8) + t(x0 + 34, y + 20, txt, 13, P["txt"], "start")
    return s


# ---------------------------------------------------------------- scene
def scene(d, P, badge, side, marker, tr, H=450, hmax=172, cen=False):
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    mx = max(x[2] for x in items)
    base = H - 102
    s = f'<rect width="840" height="{H}" rx="10" fill="{P["sky"]}"/>'
    s += ridge(zig(P["seed"], base - 38, 82, 52), base + 0, P["far1"])
    s += ridge(zig(P["seed"] + 5, base - 22, 54, 40), base + 4, P["far2"])
    order = centre_out(items)
    xs = [420 + (i - 3.5) * 102 for i in range(8)]
    hs = [sc(o[2], mx, 40, hmax) for o in order]
    for i in sorted(range(8), key=lambda i: -hs[i]):
        h = hs[i]
        hw = h * .43 + 22
        kk = 1 - h / 200
        s += peak(xs[i], base, h, hw, mix(P["f1"], P["f1d"], kk * .6), mix(P["f2"], P["f2d"], kk * .6), cap=.3 if h > 80 else .26, cap1=P["cap1"], cap2=P["cap2"])
    s += f'<rect y="{base}" width="840" height="{H - base}" fill="{P["ground"]}"/>'
    s += f'<path d="M0 {base}H840V{H - 10}a10 10 0 0 1-10 10H10A10 10 0 0 1 0 {H - 10}Z" fill="{P["ground"]}"/>'
    for i in range(8):
        k, nm, v = order[i]
        s += marker(xs[i], base - hs[i], k, nm, v, P, tr, side)
    s += lang_bar(d, 150, 690, base + 22, 12, "")
    s += lang_legend(d, 420, base + 64, P["txt"], P["sub"])
    if cen:
        cx, cy, R = 420, 52, 34
        s += badge(cx, cy, R, d, P)
        s += mpill(40, 34, d, P, "L")
    else:
        bx = 88 if side == "L" else 752
        s += badge(bx, 76, 38, d, P)
        s += mpill(40, 34, d, P, "L") if side == "R" else mpill(800, 34, d, P, "R")
    return s


def pal(**k):
    return k


DUSK = pal(seed=3, sky="#1a2233", far1="#233049", far2="#2a3a58", f1="#5f7fa8", f1d="#37506f", f2="#47658c", f2d="#263c58", cap1="#e9eef5", cap2="#c4cedd",
           ground="#121a29", acc="#f2c36b", acc2="#d9553f", ink="#1a2233", txt="#f1f4f9", sub="#a9b8cf", plate="#202a40", pole="#c9d3e2")
TWI = pal(seed=7, sky="#221f2b", far1="#2c2838", far2="#363147", f1="#8c829f", f1d="#5a5170", f2="#6e6584", f2d="#463f59", cap1="#f1ecf2", cap2="#cdc4d3",
          ground="#17151e", acc="#f0a87a", acc2="#c9674a", ink="#221f2b", txt="#f4f0f2", sub="#b8afc2", plate="#2d2939", pole="#d3cbdb")
NIGHT = pal(seed=11, sky="#0d1920", far1="#14272f", far2="#1b3540", f1="#4f8895", f1d="#2e5a66", f2="#3a6f7c", f2d="#224650", cap1="#e8f3f3", cap2="#b9d2d4",
            ground="#081217", acc="#6fd3b5", acc2="#2f9d86", ink="#0d1920", txt="#eaf3f3", sub="#93b4b8", plate="#122832", pole="#bfd7d8")
WARM = pal(seed=14, sky="#2e2323", far1="#3b2b28", far2="#48332d", f1="#b3745c", f1d="#7a4a42", f2="#935c4c", f2d="#5e3b3b", cap1="#f8e8d2", cap2="#dfc2a8",
           ground="#1f1617", acc="#f2a65a", acc2="#c9442f", ink="#2e2323", txt="#fbeedd", sub="#d9b99f", plate="#3a2a27", pole="#e8c9ae")
MONO = pal(seed=19, sky="#14171c", far1="#1d2128", far2="#262b34", f1="#79818e", f1d="#4a515d", f2="#5b6270", f2d="#383e49", cap1="#f2f4f7", cap2="#c5cad2",
           ground="#0c0e12", acc="#ff7a59", acc2="#d9553f", ink="#14171c", txt="#f2f4f7", sub="#a3aab5", plate="#1d2128", pole="#c5cad2")
FOREST = pal(seed=23, sky="#17231f", far1="#1f3029", far2="#283d34", f1="#6a9b83", f1d="#40695a", f2="#527e69", f2d="#315044", cap1="#eef3e8", cap2="#c9d5c4",
             ground="#0f1815", acc="#f0cf65", acc2="#c98b3d", ink="#17231f", txt="#eef3e8", sub="#9db8ac", plate="#1e2e28", pole="#cfdcca")
SLATE = pal(seed=27, sky="#1d2a3a", far1="#26374a", far2="#2f4359", f1="#7fa0b0", f1d="#48677a", f2="#5f8196", f2d="#3a566a", cap1="#f0f5f6", cap2="#c7d6db",
            ground="#131c28", acc="#ffb25c", acc2="#e0763a", ink="#1d2a3a", txt="#f0f5f6", sub="#a6bcc6", plate="#26374a", pole="#cfdde2")
PLUM = pal(seed=31, sky="#2a2029", far1="#352a35", far2="#42333f", f1="#b38297", f1d="#7a5368", f2="#966a7e", f2d="#5f4152", cap1="#f8eef0", cap2="#dcc6cd",
           ground="#1d151c", acc="#f4c273", acc2="#d0607a", ink="#2a2029", txt="#f8eef0", sub="#d0b3bf", plate="#392c37", pole="#e3cdd5")
NAVY = pal(seed=35, sky="#0f1626", far1="#18213a", far2="#202b4a", f1="#6b86b8", f1d="#3b4f7e", f2="#4f69a0", f2d="#2c3d66", cap1="#eef2fa", cap2="#c3cde2",
           ground="#0a0f1b", acc="#f7d26b", acc2="#e0603f", ink="#0f1626", txt="#eef2fa", sub="#a3b0cc", plate="#18213a", pole="#cdd5e6")
ICE = pal(seed=39, sky="#16222e", far1="#1e3040", far2="#27404f", f1="#9bb9cf", f1d="#5f8099", f2="#7899b0", f2d="#46667d", cap1="#ffffff", cap2="#d3e0ea",
          ground="#0e1821", acc="#ff9f5a", acc2="#e0643a", ink="#16222e", txt="#f2f7fb", sub="#a9c0d0", plate="#1e3040", pole="#d5e2ec")


@variant("Gold seal, flags", 450)
def c1(d): return scene(d, DUSK, b_seal, "L", m_flag, "fill")


@variant("Shield, plaques", 450)
def c2(d): return scene(d, TWI, b_shield, "R", m_plaque, "ring")


@variant("Hex medal, pins", 450)
def c3(d): return scene(d, NIGHT, b_hex, "L", m_pin, "ring")


@variant("Ribbon octagon, signposts", 450)
def c4(d): return scene(d, WARM, b_octrib, "R", m_sign, "fill")


@variant("Diamond, pills", 450)
def c5(d): return scene(d, MONO, b_diamond, "L", m_pill, "disc")


@variant("Compass star, banners", 450)
def c6(d): return scene(d, FOREST, b_compass, "R", m_banner, "fill")


@variant("Pennant badge, tags", 450)
def c7(d): return scene(d, SLATE, b_banner, "L", m_diamond, "fill", hmax=165)


@variant("Hex plate, square signs", 450)
def c8(d): return scene(d, PLUM, b_hexplate, "R", m_disc, "sq")


@variant("Centred ribbon star, rings", 500)
def c9(d): return scene(d, NAVY, b_ribstar, "L", m_disc, "ring", H=500, hmax=128, cen=True)


@variant("Cut plaque, bare icons", 450)
def c10(d): return scene(d, ICE, b_cut, "R", m_disc, "bare")


# ================================================================ round 3: variants 11-20
def b_chevron(cx, cy, R, d, P):
    w = R * 1.0
    pts = [(cx - w, cy - R * 1.05), (cx + w, cy - R * 1.05), (cx + w, cy + R * .55), (cx, cy + R * 1.1), (cx - w, cy + R * .55)]
    s = poly(pts, P["acc"])
    for j in range(2):
        y = cy - R * .78 + j * R * .3
        s += poly([(cx - w * .62, y + R * .22), (cx, y - R * .05), (cx + w * .62, y + R * .22), (cx + w * .62, y + R * .34), (cx, y + R * .07), (cx - w * .62, y + R * .34)], P["ink"])
    s += t(cx, cy + R * .64, lv(d)[0], R * .7, P["ink"], weight=500)
    return s + t(cx, cy + R * 1.1 + 22, lv(d)[1], 15, P["txt"])


def b_coin(cx, cy, R, d, P):
    s = poly(star_pts(cx, cy, R * 1.12, R * .98, 22), P["acc"])
    s += f'<circle cx="{cx}" cy="{cy}" r="{R * .84:.1f}" fill="none" stroke="{P["ink"]}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="{R * .7:.1f}" fill="none" stroke="{P["ink"]}" stroke-width="1" stroke-dasharray="2 3"/>'
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.12 + 20, big=R * .78)


def b_key(cx, cy, R, d, P):
    pts = [(cx - R * .95, cy - R), (cx + R * .95, cy - R), (cx + R * .62, cy + R), (cx - R * .62, cy + R)]
    s = poly(pts, P["acc"]) + poly([(cx - R * .78, cy - R * .84), (cx + R * .78, cy - R * .84), (cx + R * .52, cy + R * .84), (cx - R * .52, cy + R * .84)], "none", f'stroke="{P["ink"]}" stroke-width="2"')
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R + 22, big=R * .8)


def b_sash(cx, cy, R, d, P):
    s = poly(ng(cx, cy - 4, R * 1.12, 6, 0), P["acc"]) + poly(ng(cx, cy - 4, R * .9, 6, 0), "none", f'stroke="{P["ink"]}" stroke-width="2"')
    s += t(cx, cy - 4 - R * .1, lv(d)[0], R * .8, P["ink"], weight=500)
    w, y = 108, cy + R * .52
    s += poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 - 9, y + 13), (cx + w / 2, y + 26), (cx - w / 2, y + 26), (cx - w / 2 + 9, y + 13)], P["acc2"])
    return s + t(cx, y + 19, lv(d)[1], 15, P["ink"])


def b_crest(cx, cy, R, d, P):
    pts = [(cx - R, cy - R * .85), (cx - R * .45, cy - R * .85), (cx, cy - R * 1.12), (cx + R * .45, cy - R * .85), (cx + R, cy - R * .85), (cx + R, cy + R * .2), (cx, cy + R * 1.15), (cx - R, cy + R * .2)]
    s = poly(pts, P["acc"])
    k = .82
    s += poly([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts], "none", f'stroke="{P["ink"]}" stroke-width="2"')
    return s + bt(cx, cy - R * .08, R, d, P["ink"], P["txt"], ty=cy + R * 1.15 + 22, big=R * .8)


def b_tag(cx, cy, R, d, P):
    w, h = R * 1.95, R * 2.4
    x0, y0 = cx - w / 2, cy - R * 1.2
    s = poly([(x0, y0 + 10), (cx - 12, y0 + 10), (cx, y0 + 22), (cx + 12, y0 + 10), (x0 + w, y0 + 10), (x0 + w, y0 + h), (x0, y0 + h)], P["acc"])
    s += poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + 10), (x0, y0 + 10)], P["acc2"])
    s += t(cx, cy + R * .15, lv(d)[0], R * .84, P["ink"], weight=500) + t(cx, cy + R * .15 + 24, lv(d)[1], 14, P["ink"])
    return s


def b_tri(cx, cy, R, d, P):
    a = [(cx, cy - R * 1.15), (cx + R * 1.3, cy + R * .95), (cx - R * 1.3, cy + R * .95)]
    s = poly(a, P["acc"])
    k = .78
    ccx, ccy = cx, cy + R * .25
    s += poly([(ccx + (x - ccx) * k, ccy + (y - ccy) * k) for x, y in a], "none", f'stroke="{P["ink"]}" stroke-width="2"')
    s += t(cx, cy + R * .62, lv(d)[0], R * .66, P["ink"], weight=500)
    return s + t(cx, cy + R * .95 + 22, lv(d)[1], 15, P["txt"])


def b_ring2(cx, cy, R, d, P):
    s = f'<circle cx="{cx}" cy="{cy}" r="{R * 1.12:.1f}" fill="{P["acc"]}"/>'
    for i in range(36):
        a = math.radians(i * 10)
        s += f'<path d="M{cx + math.cos(a) * R * .96:.1f} {cy + math.sin(a) * R * .96:.1f}L{cx + math.cos(a) * R * 1.06:.1f} {cy + math.sin(a) * R * 1.06:.1f}" stroke="{P["ink"]}" stroke-width="1.5"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{R * .84:.1f}" fill="none" stroke="{P["ink"]}" stroke-width="2"/>'
    return s + bt(cx, cy, R, d, P["ink"], P["txt"], ty=cy + R * 1.12 + 22, big=R * .78)


def b_stamp(cx, cy, R, d, P):
    a = R * 1.1
    s = f'<g transform="rotate(-6 {cx} {cy})"><rect x="{cx - a * 1.15:.1f}" y="{cy - a:.1f}" width="{a * 2.3:.1f}" height="{a * 2:.1f}" fill="{P["plate"]}" stroke="{P["acc"]}" stroke-width="3"/>'
    s += f'<rect x="{cx - a * 1.15 + 6:.1f}" y="{cy - a + 6:.1f}" width="{a * 2.3 - 12:.1f}" height="{a * 2 - 12:.1f}" fill="none" stroke="{P["acc"]}" stroke-width="1.5"/>'
    s += t(cx, cy + R * .08, lv(d)[0], R * .86, P["acc"], weight=500) + t(cx, cy + R * .08 + 24, lv(d)[1], 14, P["txt"]) + '</g>'
    return s


def b_starshield(cx, cy, R, d, P):
    pts = [(cx - R * .9, cy - R), (cx + R * .9, cy - R), (cx + R * .9, cy + R * .15), (cx, cy + R * 1.2), (cx - R * .9, cy + R * .15)]
    s = poly(pts, P["acc"]) + poly(star_pts(cx, cy - R * .42, R * .34, R * .15, 5), P["ink"])
    s += t(cx, cy + R * .48, lv(d)[0], R * .62, P["ink"], weight=500)
    return s + t(cx, cy + R * 1.2 + 22, lv(d)[1], 15, P["txt"])


# ---- markers
def m_cairn(x, top, k, nm, v, P, tr, side):
    s = f'<rect x="{x - 18:.1f}" y="{top - 8:.1f}" width="36" height="9" rx="4" fill="{P["cap2"]}"/><rect x="{x - 13:.1f}" y="{top - 16:.1f}" width="26" height="9" rx="4" fill="{P["cap1"]}"/><rect x="{x - 8:.1f}" y="{top - 23:.1f}" width="16" height="8" rx="4" fill="{P["acc"]}"/>'
    cy = top - 44
    return s + ib(tr, x, cy, 13, k, P) + above(x, cy - 14, v, nm, P)


def m_blaze(x, top, k, nm, v, P, tr, side):
    y0 = top - 14 - 38
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 14:.1f}" stroke="{P["pole"]}" stroke-width="3"/><rect x="{x - 16:.1f}" y="{y0}" width="32" height="38" fill="{P["acc"]}"/>'
    s += f'<rect x="{x - 12:.1f}" y="{y0 + 4}" width="24" height="30" fill="none" stroke="{P["ink"]}" stroke-width="1.5"/>' + ic(IC[k], x, y0 + 19, 17, P["ink"], 1.9)
    return s + above(x, y0, v, nm, P)


def m_lantern(x, top, k, nm, v, P, tr, side):
    y0 = top - 66
    s = f'<path d="M{x:.1f} {top:.1f}V{y0 + 6:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    s += poly([(x - 15, y0 + 10), (x, y0), (x + 15, y0 + 10)], P["pole"]) + f'<rect x="{x - 11:.1f}" y="{y0 + 10:.1f}" width="22" height="26" fill="{P["acc"]}"/>'
    s += f'<rect x="{x - 14:.1f}" y="{y0 + 36:.1f}" width="28" height="4" fill="{P["pole"]}"/>' + ic(IC[k], x, y0 + 23, 15, P["ink"], 1.9)
    return s + above(x, y0 - 2, v, nm, P)


def m_elev(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    s = f'<path d="M{x:.1f} {top - 4:.1f}V{top - 34:.1f}" stroke="{P["acc"]}" stroke-width="2" stroke-dasharray="2 4"/><path d="M{x - 9:.1f} {top - 34:.1f}H{x + 9:.1f}" stroke="{P["acc"]}" stroke-width="2.5"/>'
    gw = 18 + 6 + text_w(vt, 22)
    gx = x - gw / 2
    s += ic(IC[k], gx + 9, top - 50, 18, P["acc"], 1.9) + t(gx + 24, top - 42, vt, 23, P["txt"], "start", font="serif")
    return s + t(x, top - 66, nm, 13, P["sub"])


def m_tent(x, top, k, nm, v, P, tr, side):
    s = poly([(x - 26, top + 4), (x, top - 34), (x + 26, top + 4)], P["acc"]) + f'<path d="M{x:.1f} {top - 34:.1f}V{top - 46:.1f}" stroke="{P["pole"]}" stroke-width="2"/>'
    s += poly([(x - 26, top + 4), (x - 20, top + 4), (x, top - 28), (x, top - 34)], P["acc2"])
    s += ic(IC[k], x + 2, top - 11, 15, P["ink"], 1.9)
    return s + above(x, top - 46, v, nm, P)


def m_wood(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    w = min(100, max(16 + 8 + text_w(vt, 21) * 1.05, text_w(nm, 13) + 14) + 14)
    y0 = top - 14 - 48
    wd, wt = P["wood"], P["woodt"]
    s = f'<path d="M{x:.1f} {top:.1f}V{top - 14:.1f}" stroke="{wd}" stroke-width="5"/>'
    s += f'<rect x="{x - w / 2:.1f}" y="{y0}" width="{w:.1f}" height="48" fill="{wd}" stroke="{mix(wd, "#000000", .45)}" stroke-width="2"/>'
    s += f'<path d="M{x - w / 2 + 3:.1f} {y0 + 24}H{x + w / 2 - 3:.1f}" stroke="{mix(wd, "#000000", .25)}" stroke-width="1"/>'
    for sx in (-1, 1):
        s += f'<circle cx="{x + sx * (w / 2 - 6):.1f}" cy="{y0 + 6}" r="2" fill="{mix(wd, "#000000", .5)}"/>'
    gw = 16 + 7 + text_w(vt, 21)
    gx = x - gw / 2
    s += ic(IC[k], gx + 8, y0 + 17, 16, wt, 1.8) + t(gx + 23, y0 + 24, vt, 21, wt, "start", font="serif") + t(x, y0 + 41, nm, 13, wt)
    return s


def m_wp(x, top, k, nm, v, P, tr, side):
    cy = top - 52
    s = f'<path d="M{x:.1f} {top:.1f}V{cy + 20:.1f}" stroke="{P["pole"]}" stroke-width="2.5"/>'
    s += poly([(x, cy - 22), (x + 22, cy), (x, cy + 22), (x - 22, cy)], P["plate"], f'stroke="{P["acc"]}" stroke-width="2.5"') + ic(IC[k], x, cy, 17, P["acc"], 1.9)
    return s + above(x, cy - 22, v, nm, P)


def m_reg(x, top, k, nm, v, P, tr, side):
    s = f'<rect x="{x - 16:.1f}" y="{top - 28:.1f}" width="32" height="24" fill="{P["acc"]}"/><rect x="{x - 18:.1f}" y="{top - 34:.1f}" width="36" height="7" fill="{P["acc2"]}"/><rect x="{x - 3:.1f}" y="{top - 8:.1f}" width="6" height="5" fill="{P["ink"]}"/>'
    s += ic(IC[k], x, top - 15, 15, P["ink"], 1.9)
    return s + above(x, top - 34, v, nm, P)


def m_call(x, top, k, nm, v, P, tr, side):
    vt = num(v)
    w = 14 + 22 + text_w(vt, 21) + 6
    y0 = top - 12 - 34
    s = poly([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + 34), (x + 7, y0 + 34), (x, top - 3), (x - 7, y0 + 34), (x - w / 2, y0 + 34)], P["acc"])
    gx = x - w / 2 + 10
    s += ic(IC[k], gx + 8, y0 + 17, 16, P["ink"], 1.9) + t(gx + 24, y0 + 25, vt, 21, P["ink"], "start", font="serif")
    return s + t(x, y0 - 9, nm, 13, P["sub"])


def scene2(d, P, badge, side, marker, tr, H=450, hmax=172, cen=False, fx=(), amp=82, step=52, pw=102, pill=True):
    import random as R
    I = info(d)
    items = [(k, I[k][0], I[k][1]) for k in I]
    mx = max(x[2] for x in items)
    base = H - 102
    s = f'<rect width="840" height="{H}" rx="10" fill="{P["sky"]}"/>'
    order = centre_out(items)
    xs = [420 + (i - 3.5) * pw for i in range(8)]
    hs = [sc(o[2], mx, 40, hmax) for o in order]
    rg = R.Random(P["seed"])

    def free(x, y):
        if (x < 200 or x > 640) and y < 150:
            return False
        if cen and 340 < x < 500 and y < 130:
            return False
        return all(not (abs(x - xs[i]) < 52 and base - hs[i] - 125 < y < base - hs[i] + 4) for i in range(8))
    if "stars" in fx or "snow" in fx:
        for _ in range(70 if "snow" in fx else 36):
            x, y = rg.randint(16, 824), rg.randint(12, base - 20)
            if free(x, y):
                s += f'<circle cx="{x}" cy="{y}" r="{rg.choice([1.2, 1.6, 2.2]) if "snow" in fx else rg.choice([1, 1.4])}" fill="{mix(P["sky"], P["cap1"], .55 if "snow" in fx else .7)}"/>'
    s += ridge(zig(P["seed"], base - 38, amp, step), base, P["far1"])
    s += ridge(zig(P["seed"] + 5, base - 22, amp * .66, step * .78), base + 4, P["far2"])
    for i in sorted(range(8), key=lambda i: -hs[i]):
        h = hs[i]
        hw = h * .43 + 22
        kk = 1 - h / 200
        s += peak(xs[i], base, h, hw, mix(P["f1"], P["f1d"], kk * .6), mix(P["f2"], P["f2d"], kk * .6), cap=.3 if h > 80 else .26, cap1=P["cap1"], cap2=P["cap2"])
    if "fog" in fx:
        for y, hh in ((base - 46, 12), (base - 20, 10)):
            s += f'<rect x="0" y="{y}" width="840" height="{hh}" fill="{P["cap2"]}" fill-opacity=".16"/>'
    if "flags" in fx:
        cols = [P["acc"], P["acc2"], P["cap1"], P["sub"]]
        for i in range(7):
            x1, y1, x2, y2 = xs[i], base - hs[i], xs[i + 1], base - hs[i + 1]
            mxp, myp = (x1 + x2) / 2, (y1 + y2) / 2 + 26
            s += f'<path d="M{x1:.1f} {y1:.1f}Q{mxp:.1f} {myp + 26:.1f} {x2:.1f} {y2:.1f}" fill="none" stroke="{P["pole"]}" stroke-width="1.5"/>'
            for j in range(1, 6):
                tt = j / 6
                px = (1 - tt) ** 2 * x1 + 2 * tt * (1 - tt) * mxp + tt * tt * x2
                py = (1 - tt) ** 2 * y1 + 2 * tt * (1 - tt) * (myp + 26) + tt * tt * y2
                py = (1 - tt) ** 2 * y1 + 2 * tt * (1 - tt) * (myp + 26) + tt * tt * y2
                s += poly([(px - 5, py), (px + 5, py), (px, py + 12)], cols[(i + j) % 4])
    s += f'<rect y="{base}" width="840" height="{H - base}" fill="{P["ground"]}"/>'
    s += f'<path d="M0 {base}H840V{H - 10}a10 10 0 0 1-10 10H10A10 10 0 0 1 0 {H - 10}Z" fill="{P["ground"]}"/>'
    if "pines" in fx:
        x = 6
        while x < 836:
            h = rg.randint(20, 34)
            s += poly([(x, base + 2), (x + 9, base - h * .55), (x + 5, base - h * .55), (x + 11, base - h), (x + 17, base - h * .55), (x + 13, base - h * .55), (x + 22, base + 2)], P["ground"])
            x += rg.randint(26, 40)
    for i in range(8):
        k, nm, v = order[i]
        s += marker(xs[i], base - hs[i], k, nm, v, P, tr, side)
    s += lang_bar(d, 150, 690, base + 22, 12, "")
    s += lang_legend(d, 420, base + 64, P["txt"], P["sub"])
    if cen:
        s += badge(420, 62, 36, d, P) + mpill(40, 34, d, P, "L")
    else:
        bx = 88 if side == "L" else 752
        s += badge(bx, 76, 38, d, P)
        if pill:
            s += mpill(40, 34, d, P, "L") if side == "R" else mpill(800, 34, d, P, "R")
    return s


MORN = pal(seed=41, sky="#2a4666", far1="#35577b", far2="#416a92", f1="#d3e1ee", f1d="#93aec7", f2="#aec4d8", f2d="#6f8dab", cap1="#ffffff", cap2="#dbe6f0",
           ground="#1b2f46", acc="#ffd27a", acc2="#f08a4b", ink="#1f3550", txt="#f5f9fc", sub="#b9cde0", plate="#2f4f73", pole="#e3edf6", wood="#8c5d37", woodt="#f6e7c8")
GLAC = pal(seed=43, sky="#17293a", far1="#203a4f", far2="#2a4b64", f1="#bfe0ee", f1d="#6fa6bd", f2="#93c3d6", f2d="#4f879f", cap1="#ffffff", cap2="#d6edf5",
           ground="#0f1e2b", acc="#8ad4f2", acc2="#3fa3cf", ink="#0f2535", txt="#f1fafe", sub="#a5cde0", plate="#1d3a50", pole="#d6edf5", wood="#8c5d37", woodt="#f6e7c8")
EMBER = pal(seed=47, sky="#2a1717", far1="#3a2120", far2="#4b2a26", f1="#c9694a", f1d="#8a3f33", f2="#a24e3c", f2d="#632d28", cap1="#fbe6cf", cap2="#e0b998",
            ground="#1b0f0f", acc="#ffb347", acc2="#d9553f", ink="#2a1717", txt="#fdeedd", sub="#dba98f", plate="#3a2120", pole="#e9c5a5", wood="#8c5d37", woodt="#f6e7c8")
MINT = pal(seed=51, sky="#1b2328", far1="#242f36", far2="#2e3c45", f1="#7f9ba5", f1d="#4b6670", f2="#617d88", f2d="#394f59", cap1="#f2f7f6", cap2="#c9d8d8",
           ground="#11171b", acc="#6fe0b5", acc2="#36a982", ink="#11171b", txt="#eef5f4", sub="#9fb6b8", plate="#25323a", pole="#c9d8d8", wood="#8c5d37", woodt="#f6e7c8")
GOLD = pal(seed=55, sky="#101216", far1="#191c22", far2="#22262e", f1="#6a707a", f1d="#40454e", f2="#525862", f2d="#31353d", cap1="#f6ecd4", cap2="#cfc4a8",
           ground="#0a0b0e", acc="#d9ae52", acc2="#a9802f", ink="#101216", txt="#f6ecd4", sub="#a8a290", plate="#1a1d23", pole="#cfc4a8", wood="#7a5a35", woodt="#f3e3bd")
SAND = pal(seed=59, sky="#1a2c30", far1="#22373b", far2="#2b4449", f1="#d0ad82", f1d="#9a7a54", f2="#b18d62", f2d="#7a5f40", cap1="#fbf3e2", cap2="#e3d3b5",
           ground="#101d20", acc="#5cc7c1", acc2="#2f918c", ink="#12292b", txt="#f6efe0", sub="#a9c3c0", plate="#244045", pole="#e3d3b5", wood="#8c5d37", woodt="#f6e7c8")
CORAL = pal(seed=63, sky="#0b1220", far1="#131c2f", far2="#1b2740", f1="#566a93", f1d="#32415f", f2="#415378", f2d="#26324b", cap1="#f1f4fa", cap2="#c3cce0",
            ground="#070c16", acc="#ff7a66", acc2="#d9503f", ink="#0b1220", txt="#f1f4fa", sub="#a1aecb", plate="#16213a", pole="#c3cce0", wood="#8c5d37", woodt="#f6e7c8")
FOG = pal(seed=67, sky="#2a2e33", far1="#343a40", far2="#3f464d", f1="#9da4ac", f1d="#69717a", f2="#7f878f", f2d="#51585f", cap1="#f4f6f8", cap2="#d0d5da",
          ground="#1d2024", acc="#e8c47e", acc2="#b88f45", ink="#23272b", txt="#f4f6f8", sub="#b0b7be", plate="#363c42", pole="#d0d5da", wood="#8c5d37", woodt="#f6e7c8")
GREEN = pal(seed=71, sky="#14261f", far1="#1c3329", far2="#254135", f1="#5f8f76", f1d="#38604d", f2="#497860", f2d="#2d4d3d", cap1="#f6efd9", cap2="#d4cdb4",
            ground="#0c1813", acc="#f1e6c8", acc2="#c9b57e", ink="#14261f", txt="#f6efd9", sub="#a3bcad", plate="#1d3329", pole="#d4cdb4", wood="#8c5d37", woodt="#f6e7c8")
INDIGO = pal(seed=75, sky="#1b2040", far1="#242a52", far2="#2d3563", f1="#6f78b8", f1d="#444d85", f2="#565f9d", f2d="#343c6b", cap1="#f2f3fb", cap2="#cbcee6",
             ground="#11142c", acc="#ffb84d", acc2="#e6892f", ink="#1b2040", txt="#f2f3fb", sub="#a9afd0", plate="#272e5a", pole="#cbcee6", wood="#8c5d37", woodt="#f6e7c8")


@variant("Chevron insignia, cairns", 450)
def d11(d): return scene2(d, MORN, b_chevron, "L", m_cairn, "ring", fx=("snow",))


@variant("Toothed coin, trail blazes", 450)
def d12(d): return scene2(d, GLAC, b_coin, "R", m_blaze, "fill", fx=("snow",))


@variant("Keystone, lanterns", 450)
def d13(d): return scene2(d, EMBER, b_key, "L", m_lantern, "fill", fx=("pines",), amp=70)


@variant("Sash hexagon, elevation marks", 450)
def d14(d): return scene2(d, MINT, b_sash, "R", m_elev, "bare", fx=("stars",), amp=96, step=64)


@variant("Straight-cut crest, wooden signs", 450)
def d15(d): return scene2(d, GOLD, b_crest, "L", m_wood, "fill", fx=("pines",))


@variant("Notched tag, tents", 450)
def d16(d): return scene2(d, SAND, b_tag, "R", m_tent, "fill", fx=("stars",), amp=60, step=38)


@variant("Summit triangle, prayer flags", 450)
def d17(d): return scene2(d, CORAL, b_tri, "L", m_disc, "ring", fx=("flags", "stars"))


@variant("Double-ring seal, registers", 450)
def d18(d): return scene2(d, FOG, b_ring2, "R", m_reg, "fill", fx=("fog",), amp=90)


@variant("Tilted stamp, waypoints", 450)
def d19(d): return scene2(d, GREEN, b_stamp, "L", m_wp, "ring", fx=("pines",), amp=64, step=34)


@variant("Star shield, callouts", 450)
def d20(d): return scene2(d, INDIGO, b_starshield, "R", m_call, "fill", fx=("stars",))


@variant("Final: toothed coin", 450)
def d21(d): return scene2(d, GLAC, b_coin, "L", m_blaze, "fill", fx=("snow",), pill=False)
