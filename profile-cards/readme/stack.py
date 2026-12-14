from .lib import *


GC = ["#e3b341", "#3fb950", "#58a6ff", "#ff8a65"]  # group colours: languages, AI, backend, cloud


N_TECH = sum(len(g) for _, g in STACK)


def tw(s, size, bold=False):
    return text_w(s, size) * (1.1 if bold else 1.04)


def card(h, fill="#0d1117", stroke="#30363d"):
    return f'<rect x=".5" y=".5" width="839" height="{h - 1}" rx="14" fill="{fill}" stroke="{stroke}"/>'


def head(y, size=22, color=None, sub=True, sy=None):
    o = t(MID, y, "Tech stack", size, color or C["fg"], weight=700)
    if sub:
        o += t(MID, sy or y + 22, f"{N_TECH} tools in {len(STACK)} groups", 13, C["sub"])
    return o


def dark(c, t_=.72):
    return mix(c, "#0d1117", t_)


def wrap_names(names, maxw, size=13):
    out, cur = [], ""
    for s in names:
        nxt = (cur + " " if cur else "") + s
        if cur and tw(nxt, size) > maxw:
            out.append(cur)
            cur = s
        else:
            cur = nxt
    return out + [cur]


@variant("Honeycomb", 416)
def v6(d):
    h = 416
    o = [card(h), head(42)]
    r = 40
    hw = math.sqrt(3) * r
    rows = [(0, 4, None), (1, 5, None), (2, 6, None), (3, 5, 0), (3, 3, 5)]  # (group, count, first item)
    cells = {}
    cy = 124
    for ri, (gi, n, first) in enumerate(rows):
        start = first if first is not None else 0
        items = STACK[gi][1][start:start + n]
        y = cy + ri * r * 1.5
        for j, tn in enumerate(items):
            x = MID + (j - (len(items) - 1) / 2) * hw
            cells.setdefault(gi, []).append(y)
            hexp = [(x + (r - 3) * math.cos(math.radians(60 * k - 30)), y + (r - 3) * math.sin(math.radians(60 * k - 30))) for k in range(6)]
            pts_ = " ".join(f"{a:.1f},{b:.1f}" for a, b in hexp)
            o.append(f'<polygon points="{pts_}" fill="{dark(GC[gi], .78)}" stroke="{GC[gi]}" stroke-width="2" stroke-linejoin="round"/>')
            o.append(tech(tn, x - 17, y - 17, 34))
    gm = [sum(v) / len(v) for _, v in sorted(cells.items())]
    ROWY = [(gm[0] + gm[1]) / 2, (gm[2] + gm[3]) / 2]
    # flanks: groups 0 and 2 on the left, 1 and 3 on the right
    for gi, side in ((0, "L"), (2, "L"), (1, "R"), (3, "R")):
        name, items = STACK[gi]
        ys = cells[gi]
        mid_y = ROWY[0 if gi in (0, 1) else 1]
        names = wrap_names([TECH_NAMES[i] + ("," if k < len(items) - 1 else "") for k, i in enumerate(items)], 160)
        block = 24 + len(names) * 19
        y0 = mid_y - block / 2 + 14
        x, anc = (34, "start") if side == "L" else (806, "end")
        o.append(f'<circle cx="{x + (5 if side == "L" else -5)}" cy="{y0 - 5}" r="5" fill="{GC[gi]}"/>')
        o.append(t(x + (16 if side == "L" else -16), y0, name, 15, GC[gi], anchor=anc, weight=700))
        for li, s in enumerate(names):
            o.append(t(x, y0 + 24 + li * 19, s, 13, C["sub"] if False else "#c9d1d9", anchor=anc))
    return "".join(o)
