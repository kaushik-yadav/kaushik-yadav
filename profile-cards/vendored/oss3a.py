"""Open source cards that show every project (vendored from widget-gallery/variants). The README uses "Collector cards"
(v2); its height grows with the number of projects and is carried in data-h on the outer group."""
import json
import math
import re
from pathlib import Path

from lib import *

_STATS = Path(__file__).resolve().parent / "stats.json"
D = json.loads(_STATS.read_text(encoding="utf8")) if _STATS.exists() else None  # only the design workspace has saved stats

PURPLE, BLUE, AMBER, GREEN = "#a371f7", "#58a6ff", "#e3b341", "#3fb950"


# ---- shared -------------------------------------------------------------------------------------------------------------
def tw(s, size):
    return text_w(s, size) * 1.07


def wrap(s, w, size, measure=tw):
    """Break at - _ . into as many lines as needed; nothing is ever cut."""
    out, cur = [], ""
    for tok in re.findall(r"[^-_. ]*[-_. ]|[^-_. ]+", s):
        if measure(cur + tok, size) <= w:
            cur += tok
            continue
        if cur:
            out.append(cur)
        cur = tok
        while measure(cur, size) > w and len(cur) > 1:
            k = len(cur) - 1
            while k > 1 and measure(cur[:k], size) > w:
                k -= 1
            out.append(cur[:k])
            cur = cur[k:]
    if cur:
        out.append(cur)
    return out


def names(r):
    return r["name"].split("/", 1) if "/" in r["name"] else ["", r["name"]]


def one(s, w, size):
    """One line, shortened only when it cannot fit (used for owners, which are secondary)."""
    if tw(s, size) <= w:
        return s
    while s and tw(s + "…", size) > w:
        s = s[:-1]
    return s.rstrip("-_.") + "…"


def name_lines(repos, w, size):
    return max([len(wrap(names(r)[1], w, size)) for r in repos] or [1])


def pl(n, word):
    return f"{num(n)} {word if n == 1 else word + 's'}"


def parts(r, tones):
    """What was done, as (icon, colour, text)."""
    m, out = r.get("merged") or 0, []
    if m:
        out.append(("merge", tones[0], f"{num(m)} merged"))
    if (r.get("prs") or 0) - m > 0:
        out.append(("pr", tones[1], pl(r["prs"] - m, "PR")))
    if r.get("issues"):
        out.append(("issue", tones[2], pl(r["issues"], "issue")))
    if r.get("reviews"):
        out.append(("review", tones[3], pl(r["reviews"], "review")))
    if not out and r.get("commits"):
        out.append(("commit", tones[1], pl(r["commits"], "commit")))
    return out


DARK = (PURPLE, BLUE, AMBER, GREEN)
INK = ("#6f42c1", "#0b62c4", "#8a5a00", "#1a7f37")


def pw(p, size):
    return 18 + tw(p[2], size)


def pack(ps, w, size=13, gap=10):
    """Greedy rows of contribution parts that fit width w."""
    rows = []
    for p in ps:
        if rows and sum(pw(q, size) for q in rows[-1]) + gap * len(rows[-1]) + pw(p, size) <= w:
            rows[-1].append(p)
        else:
            rows.append([p])
    return rows


def did_rows(repos, w, size=13):
    return max([len(pack(parts(r, DARK), w, size)) for r in repos] or [1])


def did(x, y, r, w, fill, tones=DARK, anchor="middle", size=13, lead=19):
    out = []
    for j, row in enumerate(pack(parts(r, tones), w, size)):
        total = sum(pw(p, size) for p in row) + 10 * (len(row) - 1)
        xx = x - total / 2 if anchor == "middle" else x - total if anchor == "end" else x
        yy = y + j * lead
        for ic, col, s in row:
            out.append(icon(ic, xx, yy - 11.5, 13, col, 1.5) + t(xx + 18, yy, s, size, fill, "start"))
            xx += pw((ic, col, s), size) + 10
    return "".join(out)


def stars(x, y, r, fill, star=AMBER, anchor="middle", size=14):
    s = short(r.get("stars") or 0)
    total = 19 + tw(s, size)
    xx = x - total / 2 if anchor == "middle" else x - total if anchor == "end" else x
    return icon("star", xx, y - 12, 14, star, 1.4) + t(xx + 19, y, s, size, fill, "start")


def lines(x, y, ls, size, fill, lead=17, anchor="middle", font="sans", weight=500):
    return "".join(t(x, y + i * lead, s, size, fill, anchor, weight, font) for i, s in enumerate(ls))


def rows_of(repos, per):
    """Split into balanced rows of at most `per`, order kept."""
    n = len(repos)
    k = math.ceil(n / per)
    out, i = [], 0
    for j in range(k):
        c = n // k + (1 if j < n % k else 0)
        out.append(repos[i:i + c])
        i += c
    return out


def summary(d):
    o = d["oss"]
    return f"{pl(o['prs'], 'pull request')} across {pl(o['repo_count'], 'project')}, {num(o['merged'])} merged"


def shell(h, body, bg="#0d1117", line="#30363d"):
    return (f'<g data-h="{h}"><rect x=".5" y=".5" width="839" height="{h - 1}" rx="14" fill="{bg}" stroke="{line}"/>{body}</g>')


def reg(name):
    def deco(layout):
        fn = lambda d: shell(*layout(d))
        if D is not None:  # the picker needs a fixed height; the nightly job reads data-h instead
            h = int(re.search(r'data-h="(\d+)"', fn(D)).group(1))
            variant(name, h)(fn)
        return layout
    return deco


def lang_col(r, fallback="#8b949e"):
    c = r.get("color") or {"Go": "#00add8", "Rust": "#dea584", "Python": "#3572A5", "TypeScript": "#3178c6"}.get(r.get("language")) or fallback
    return c


FOOT = "Stars shown belong to each project"


# ---- 1. fanned rows ---------------------------------------------------------------------------------------------------
@reg("Fanned rows")
def v1(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 10
    per = 6 if small else 5
    cw = 116 if small else 134
    aw, ah = cw - 24, 62 if small else 88
    sz = 46 if small else 62
    inner = cw - 14
    nl, dl = name_lines(rs, inner, 13), did_rows(rs, inner)
    top_name = 12 + ah + 24
    lang_y = top_name + nl * 16 + 3
    star_y = lang_y + 34
    ch = star_y + 26 + (dl - 1) * 19 + 16
    body = [t(420, 38, summary(d), 14, C["sub"])]
    cols = [BLUE, "#2dd4bf", "#f0b35e", "#f778ba", "#7ee787", "#ffa657"]
    y, i = 66, 0
    for row in rows_of(rs, per):
        m = len(row)
        step = cw + 12
        drop = 0
        for j, r in enumerate(row):
            k = j - (m - 1) / 2
            cx, rot = 420 + k * step, k * 2.3
            cy = y + abs(k) ** 1.7 * 3.6
            drop = max(drop, abs(k) ** 1.7 * 3.6)
            x0 = cx - cw / 2
            merged = r.get("merged")
            col = PURPLE if merged else cols[i % len(cols)]
            owner, repo = names(r)
            g = [f'<rect x="{x0:.1f}" y="{cy:.1f}" width="{cw}" height="{ch}" rx="12" fill="#161b22" stroke="{col}" stroke-width="{2.6 if merged else 1.4}"/>',
                 f'<rect x="{x0 + 12:.1f}" y="{cy + 12:.1f}" width="{aw}" height="{ah}" rx="8" fill="{col}" fill-opacity=".15"/>',
                 logo(r, round(cx - sz / 2, 1), round(cy + 12 + (ah - sz) / 2, 1), sz, sz * .22, "v1"),
                 lines(cx, cy + top_name, wrap(repo, inner, 13), 13, C["fg"], 16)]
            if r.get("language"):
                g.append(t(cx, cy + lang_y, r["language"], 13, C["sub"]))
            g.append(f'<path d="M{x0 + 18:.1f} {cy + lang_y + 12:.1f}H{x0 + cw - 18:.1f}" stroke="{col}" stroke-opacity=".4"/>')
            g.append(stars(cx, cy + star_y, r, C["fg"]))
            g.append(did(cx, cy + star_y + 25, r, inner, C["sub"]))
            if merged:
                g.append(f'<circle cx="{x0 + cw - 13:.1f}" cy="{cy + 13:.1f}" r="12" fill="{PURPLE}"/>' + icon("merge", x0 + cw - 20, cy + 6, 14, "#0d1117", 1.8))
            body.append(f'<g transform="rotate({rot:.2f} {cx:.1f} {cy + ch / 2:.1f})">{"".join(g)}</g>')
            i += 1
        y += ch + drop + 22
    h = int(y + 30)
    body.append(t(420, h - 20, FOOT, 13, C["sub"]))
    return h, "".join(body)


# ---- 2. collector grid ------------------------------------------------------------------------------------------------
@reg("Collector cards")
def v2(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 12
    per = 6 if small else 5 if n > 4 else max(n, 1)
    cw = 122 if small else 144
    gap = 10 if small else 16
    ah = 80 if small else 128
    sz = 54 if small else 82
    inner = cw - 16
    nl, dl = name_lines(rs, inner, 14 if not small else 13), did_rows(rs, inner)
    fs = 13 if small else 14
    ny = ah + 30
    ch = ny + 14 + (nl - 1) * 17 + 18 + 25 + (dl - 1) * 19 + 14
    body = [t(420, 38, summary(d), 14, "#a8b3c1")]
    y = 60
    for row in rows_of(rs, per):
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for r in row:
            cx = x + cw / 2
            owner, repo = names(r)
            col = lang_col(r, "#768390")
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="#1b222c"/>')
            body.append(f'<rect x="{x + 6:.1f}" y="{y + 6}" width="{cw - 12}" height="{ah}" rx="6" fill="{col}" fill-opacity=".28"/>')
            body.append(f'<circle cx="{cx:.1f}" cy="{y + 6 + ah / 2}" r="{sz / 2 + (9 if small else 14)}" fill="#0d1117" fill-opacity=".45"/>')
            body.append(logo(r, round(cx - sz / 2, 1), round(y + 6 + (ah - sz) / 2, 1), sz, sz / 2, "v2"))
            # star plate sitting on the art window's lower edge
            s = short(r.get("stars") or 0)
            bw = 30 + tw(s, 13)
            body.append(f'<rect x="{cx - bw / 2:.1f}" y="{y + ah - 5}" width="{bw:.1f}" height="23" rx="11.5" fill="#0d1117" stroke="{AMBER}" stroke-opacity=".6"/>')
            body.append(stars(cx, y + ah + 11.5, r, C["fg"], size=13))
            ty = y + ny + 14
            body.append(lines(cx, ty, wrap(repo, inner, fs), fs, C["fg"], 17))
            ly = ty + (nl - 1) * 17 + 18
            body.append(t(cx, ly, r.get("language") or (owner if tw(owner, 13) <= inner else ""), 13, "#9aa5b1"))
            body.append(did(cx, ly + 25, r, inner, C["fg"]))
            if r.get("merged"):
                body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="none" stroke="{PURPLE}" stroke-width="2.4"/>')
            x += cw + gap
        y += ch + 16
    h = int(y + 30)
    body.append(t(420, h - 20, FOOT, 13, "#9aa5b1"))
    return h, "".join(body)


# ---- 3. display shelf ---------------------------------------------------------------------------------------------------
@reg("Display shelf")
def v3(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 10
    per = 6 if small else 5
    cw = 112 if small else 132
    gap = 12 if small else 18
    sz = 46 if small else 60
    inner = cw - 14
    nl, dl = name_lines(rs, inner, 13), did_rows(rs, inner)
    ny = 14 + sz + 24
    ch = ny + nl * 16 + 8 + dl * 19 + 8
    body = [t(420, 38, summary(d), 14, "#c9b79c")]
    y = 62
    for row in rows_of(rs, per):
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for r in row:
            cx = x + cw / 2
            owner, repo = names(r)
            col = "#b794f6" if r.get("merged") else "#d8a25e"
            body.append(f'<path d="M{x:.1f} {y + ch}V{y + 12}q0-12 12-12h{cw - 24}q12 0 12 12V{y + ch}z" fill="#211d19" stroke="{col}" stroke-opacity="{1 if r.get("merged") else .45}" stroke-width="{2.4 if r.get("merged") else 1.2}"/>')
            body.append(logo(r, round(cx - sz / 2, 1), y + 14, sz, sz * .2, "v3"))
            body.append(lines(cx, y + ny, wrap(repo, inner, 13), 13, "#f6efe4", 16))
            if r.get("language"):
                body.append(t(cx, y + ny + nl * 16 + 0, r["language"], 13, "#b3a390"))
            body.append(did(cx, y + ny + nl * 16 + 24, r, inner, "#e8ddcd", ("#c4a1ff", "#7fb8ff", "#f0c060", "#6fd58a")))
            x += cw + gap
        # plank with a price-tag of stars under each card
        sy = y + ch
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        body.append(f'<rect x="28" y="{sy}" width="784" height="9" rx="2" fill="#8a6440"/><rect x="28" y="{sy + 9}" width="784" height="25" fill="#4d3723"/>')
        for r in row:
            cx = x + cw / 2
            s = short(r.get("stars") or 0)
            bw = 36 + tw(s, 14)
            body.append(f'<rect x="{cx - bw / 2:.1f}" y="{sy + 10}" width="{bw:.1f}" height="23" rx="4" fill="#efe3cd"/>')
            body.append(stars(cx, sy + 26.5, r, "#2b2117", "#9a6700"))
            x += cw + gap
        y += ch + 34 + 24
    h = int(y + 22)
    body.append(t(420, h - 18, FOOT, 13, "#c9b79c"))
    return h, "".join(body)


# ---- 4. polaroid wall -------------------------------------------------------------------------------------------------
@reg("Polaroid wall")
def v4(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 10
    per = 6 if small else 5
    cw = 120 if small else 142
    gap = 11 if small else 15
    ah = 76 if small else 104
    sz = 52 if small else 68
    inner = cw - 12
    nl, dl = name_lines(rs, inner, 13), did_rows(rs, inner)
    ny = 8 + ah + 21
    ch = ny + (nl - 1) * 16 + 18 + 24 + 23 + (dl - 1) * 18 + 12
    mats = ["#24415c", "#2f4a3c", "#553b2e", "#43355a", "#4f3444", "#2c4a50"]
    tapes = ["#e7c873", "#9ec9e8", "#e9a6a6", "#a9d8b0"]
    tilt = [-2.6, 1.8, -1.2, 2.4, -1.9, 1.3, -2.2]
    body = [t(420, 36, summary(d), 14, C["sub"])]
    y, i = 62, 0
    for row in rows_of(rs, per):
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for j, r in enumerate(row):
            cx = x + cw / 2
            owner, repo = names(r)
            dy = (j % 2) * 8
            yy = y + dy
            g = [f'<rect x="{x:.1f}" y="{yy}" width="{cw}" height="{ch}" rx="3" fill="#f2efe8"/>',
                 f'<rect x="{x + 8:.1f}" y="{yy + 8}" width="{cw - 16}" height="{ah}" fill="{mats[i % 6]}"/>',
                 logo(r, round(cx - sz / 2, 1), round(yy + 8 + (ah - sz) / 2, 1), sz, sz * .18, "v4"),
                 f'<rect x="{cx - 24:.1f}" y="{yy - 8}" width="48" height="17" fill="{tapes[i % 4]}" fill-opacity=".88" transform="rotate({-tilt[i % 7] * 2} {cx:.1f} {yy})"/>',
                 lines(cx, yy + ny, wrap(repo, inner, 13), 13, "#16191d", 16)]
            if r.get("language"):
                g.append(t(cx, yy + ny + (nl - 1) * 16 + 18, r["language"], 13, "#5b6169"))
            ly = yy + ny + (nl - 1) * 16 + 42
            g.append(stars(cx, ly, r, "#33383f", "#9a6700", size=13))
            g.append(did(cx, ly + 23, r, inner, "#33383f", INK, lead=18))
            if r.get("merged"):
                g.append(f'<g transform="rotate(-12 {x + cw - 34:.1f} {yy + ah - 4})"><rect x="{x + cw - 68:.1f}" y="{yy + ah - 16}" width="66" height="23" rx="3" fill="#f2efe8" stroke="#6f42c1" stroke-width="2"/>'
                         + t(x + cw - 35, yy + ah + .5, "Merged", 13, "#6f42c1", weight=500) + "</g>")
            body.append(f'<g transform="rotate({tilt[i % 7]} {cx:.1f} {yy + ch / 2:.1f})">{"".join(g)}</g>')
            x += cw + gap
            i += 1
        y += ch + 34
    h = int(y + 26)
    body.append(t(420, h - 18, FOOT, 13, C["sub"]))
    return h, "".join(body)


# ---- 5. colour strips -------------------------------------------------------------------------------------------------
@reg("Colour strip cards")
def v5(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    per = 4 if n > 12 else 3 if n > 4 or n == 3 else 2
    cw = {4: 184, 3: 248, 2: 300}[per]
    gap = 12 if per == 4 else 18
    sz = 36 if per == 4 else 46
    tx = 14 + sz + 10
    fs = 13 if per == 4 else 15
    inner, nw = cw - 28, cw - tx - 10
    nl, dl = name_lines(rs, nw, fs), did_rows(rs, inner)
    head = max(sz, nl * 17 + 17)
    ch = 7 + 14 + head + 16 + 24 + dl * 19 + 14
    body = [t(420, 38, summary(d), 14, C["sub"])]
    strips = ["#f0883e", "#2dd4bf", "#f778ba", "#79c0ff", "#d2a8ff", "#7ee787"]
    y, i = 60, 0
    # fixed columns; a short last row is centred
    rows = [rs[k:k + per] for k in range(0, n, per)]
    for row in rows:
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for r in row:
            owner, repo = names(r)
            col = PURPLE if r.get("merged") else strips[i % 6]
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="#161b22"/>')
            body.append(f'<path d="M{x:.1f} {y + 8}v2h{cw}v-2q0-8-10-8h{-(cw - 20)}q-10 0-10 8z" fill="{col}"/>')
            top = y + 21
            body.append(logo(r, round(x + 14, 1), round(top + (head - sz) / 2, 1), sz, sz * .24, "v5"))
            ty = top + (head - (nl * 17 + 17)) / 2 + 13
            ls = wrap(repo, nw, fs)
            ty += (nl - len(ls)) * 8.5
            body.append(lines(x + tx, ty, ls, fs, C["fg"], 17, "start"))
            body.append(t(x + tx, ty + len(ls) * 17 + 1, owner if tw(owner, 13) <= nw else "", 13, C["sub"], "start"))
            my = top + head + 16
            body.append(f'<path d="M{x + 14:.1f} {my}h{cw - 28}" stroke="#30363d"/>')
            body.append(stars(x + 14, my + 23, r, C["fg"], anchor="start"))
            if r.get("language"):
                body.append(t(x + cw - 14, my + 23, r["language"], 13, C["sub"], "end"))
            body.append(did(x + 14, my + 46, r, inner, C["fg"], anchor="start"))
            x += cw + gap
            i += 1
        y += ch + 16
    h = int(y + 32)
    body.append(t(420, h - 20, FOOT, 13, C["sub"]))
    return h, "".join(body)


# ---- 6. cascade (solitaire columns) -------------------------------------------------------------------------------------
@reg("Cascade stacks")
def v6(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    cols = 3 if n > 2 else max(n, 1)
    cw, gap = 252, 18
    stacks = [rs[k::cols] for k in range(cols)]  # deal across, so reading left to right keeps the order
    nw = cw - 68
    nl, dl = name_lines(rs, nw, 14), did_rows(rs, cw - 24)
    strip = 14 + nl * 17 + 24 + dl * 19 + 8
    body = [t(420, 38, summary(d), 14, "#9fb3a8")]
    x0 = 420 - (cols * cw + (cols - 1) * gap) / 2
    deepest = 0
    for c, stack in enumerate(stacks):
        x = x0 + c * (cw + gap)
        y = 62
        for k, r in enumerate(stack):
            last = k == len(stack) - 1
            hh = strip + (4 if last else 16)
            x = x0 + c * (cw + gap) + (-4 if k % 2 == 0 else 4)
            owner, repo = names(r)
            col = PURPLE if r.get("merged") else "#4d8a70"
            body.append(f'<rect x="{x:.1f}" y="{y - 3}" width="{cw}" height="{hh}" rx="11" fill="#000" fill-opacity=".45"/>')
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{hh}" rx="11" fill="#14211c" stroke="{col}" stroke-width="{2.4 if r.get("merged") else 1.2}"/>')
            body.append(logo(r, round(x + 12, 1), y + 12, 36, 8, "v6"))
            body.append(lines(x + 58, y + 26, wrap(repo, nw, 14), 14, "#eef6f1", 17, "start"))
            my = y + 26 + (nl - 1) * 17 + 22
            body.append(stars(x + 58, my, r, "#eef6f1", anchor="start", size=13))
            if r.get("language"):
                body.append(t(x + cw - 12, my, r["language"], 13, "#9fb3a8", "end"))
            body.append(did(x + 12, my + 22, r, cw - 24, "#cfe0d7", anchor="start"))
            y += hh if last else strip
        deepest = max(deepest, y)
    h = int(deepest + 48)
    body.append(t(420, h - 20, FOOT, 13, "#9fb3a8"))
    return h, "".join(body)


# ---- 7. playing cards on felt ------------------------------------------------------------------------------------------
@reg("Card table")
def v7(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 10
    per = 6 if small else 5
    cw = 118 if small else 138
    gap = 10 if small else 16
    sz = 50 if small else 70
    inner = cw - 14
    nl, dl = name_lines(rs, inner, 13), did_rows(rs, inner)
    ly = 40
    ny = ly + sz + 24
    foot = ny + (nl - 1) * 16 + 32
    ch = foot + 8 + dl * 19 + 14
    body = [t(420, 40, summary(d), 18, "#e9e2cc", font="serif")]
    y = 62
    for ri, row in enumerate(rows_of(rs, per)):
        m = len(row)
        for j, r in enumerate(row):
            k = j - (m - 1) / 2
            cx = 420 + k * (cw + gap)
            x = cx - cw / 2
            yy = y + abs(k) * 5
            owner, repo = names(r)
            ink = "#6f42c1" if r.get("merged") else ["#b3261e", "#1f2328"][(j + ri) % 2]
            g = [f'<rect x="{x:.1f}" y="{yy:.1f}" width="{cw}" height="{ch}" rx="10" fill="#f6f1e3"/>',
                 f'<rect x="{x + 5:.1f}" y="{yy + 5:.1f}" width="{cw - 10}" height="{ch - 10}" rx="6" fill="none" stroke="{ink}" stroke-opacity=".45"/>',
                 # corner index: stars are the card's rank
                 t(x + 12, yy + 27, short(r.get("stars") or 0), 19, ink, "start", font="serif"),
                 icon("star", x + cw - 26, yy + 13, 14, ink, 1.5),
                 logo(r, round(cx - sz / 2, 1), round(yy + ly, 1), sz, sz / 2, "v7"),
                 lines(cx, yy + ny, wrap(repo, inner, 13), 13, "#1f2328", 16),
                 f'<path d="M{cx - 30:.1f} {yy + foot:.1f}h24m12 0h24" stroke="{ink}" stroke-opacity=".6"/><path d="M{cx:.1f} {yy + foot - 4:.1f}l4 4-4 4-4-4z" fill="{ink}"/>',
                 did(cx, yy + foot + 25, r, inner, "#1f2328", INK)]
            if r.get("language"):
                g.append(t(cx, yy + ny + (nl - 1) * 16 + 18, r["language"], 13, "#6a6256"))
            if r.get("merged"):
                g.append(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{cw}" height="{ch}" rx="10" fill="none" stroke="{PURPLE}" stroke-width="3.5"/>')
            body.append(f'<g transform="rotate({k * 2.2:.2f} {cx:.1f} {yy + ch / 2:.1f})">{"".join(g)}</g>')
        y += ch + (m - 1) / 2 * 5 + 22
    h = int(y + 30)
    body.append(t(420, h - 20, "The corner number is each project's stars", 13, "#b8c9bb"))
    return h, "".join(body), "#12261c", "#2a4a37"


# ---- 8. folder tabs ----------------------------------------------------------------------------------------------------
@reg("Folder tabs")
def v8(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    per = 4 if n > 9 else 3
    cw = 186 if per == 4 else 250
    gap = 12 if per == 4 else 18
    inner = cw - 24
    sz = 34 if per == 4 else 42
    nw = inner - sz - 10
    fs = 13 if per == 4 else 15
    nl, dl = name_lines(rs, nw, fs), did_rows(rs, inner)
    head = max(sz, nl * 17)
    ch = 14 + head + 25 + 29 + (dl - 1) * 19 + 14
    tabs = {"Python": "#8fbcf0", "TypeScript": "#7fd6e0", "Go": "#8ee0c4", "Rust": "#eeb08c", None: "#d9c58f"}
    body = [t(420, 38, summary(d), 14, C["sub"])]
    y = 56
    for k0 in range(0, n, per):
        row = rs[k0:k0 + per]
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for j, r in enumerate(row):
            owner, repo = names(r)
            col = "#c4a1ff" if r.get("merged") else tabs.get(r.get("language"), "#a9b6c6")
            label = r.get("language") or one(owner, cw - 28, 13)
            tabw = tw(label, 13) + 26
            tabx = x + [0, (cw - tabw) / 2, cw - tabw][j % 3]
            top = y + 22
            body.append(f'<path d="M{tabx:.1f} {top + 8}v-22q0-8 8-8h{tabw - 16:.1f}q8 0 8 8v22z" fill="{col}"/>')
            body.append(t(tabx + tabw / 2, top - 6, label, 13, "#0d1117", weight=500))
            body.append(f'<rect x="{x:.1f}" y="{top}" width="{cw}" height="{ch}" rx="9" fill="#1a2029" stroke="{col}" stroke-width="{2.4 if r.get("merged") else 1.2}"/>')
            body.append(logo(r, round(x + 12, 1), round(top + 14 + (head - sz) / 2, 1), sz, sz * .24, "v8"))
            ls = wrap(repo, nw, fs)
            body.append(lines(x + 22 + sz, top + 14 + (head - len(ls) * 17) / 2 + 13, ls, fs, C["fg"], 17, "start"))
            my = top + 14 + head + 25
            body.append(stars(x + 12, my, r, C["fg"], anchor="start"))
            body.append(f'<path d="M{x + 12:.1f} {my + 9}h{inner}" stroke="{col}" stroke-opacity=".3" stroke-dasharray="3 4"/>')
            body.append(did(x + 12, my + 29, r, inner, "#c9d1d9", anchor="start"))
            x += cw + gap
        y += 22 + ch + 14
    h = int(y + 36)
    body.append(t(420, h - 20, FOOT, 13, C["sub"]))
    return h, "".join(body)


# ---- 9. headliners and tiles --------------------------------------------------------------------------------------------
@reg("Three up front")
def v9(d):
    rs = d["oss"]["repos"]
    big, rest = rs[:3], rs[3:]
    cw, gap = 248, 18
    nl, dl = name_lines(big, cw - 28, 18), did_rows(big, cw - 28, 14)
    ny = 16 + 86 + 30
    ch = ny + (nl - 1) * 21 + 92 + (dl - 1) * 20 + 20
    body = [t(420, 38, summary(d), 14, C["sub"])]
    y = 60
    x = 420 - (len(big) * cw + max(len(big) - 1, 0) * gap) / 2
    accents = ["#ff9e7a", "#6ee7c8", "#f7a8d8"]
    for i, r in enumerate(big):
        owner, repo = names(r)
        cx = x + cw / 2
        col = PURPLE if r.get("merged") else accents[i]
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="#171c26"/>')
        body.append(f'<rect x="{x + 8:.1f}" y="{y + 8}" width="{cw - 16}" height="102" rx="10" fill="{col}" fill-opacity=".17"/>')
        body.append(logo(r, round(cx - 39, 1), y + 20, 78, 18, "v9"))
        body.append(lines(cx, y + ny + 4, wrap(repo, cw - 28, 18), 18, C["fg"], 21))
        ly = y + ny + 4 + (nl - 1) * 21 + 22
        body.append(t(cx, ly, one(owner, cw - 28, 13), 13, C["sub"]))
        lang = r.get("language")
        if lang:
            body.append(stars(x + 24, ly + 30, r, C["fg"], col, "start", 15) + t(x + cw - 24, ly + 30, lang, 14, C["sub"], "end"))
        else:
            body.append(stars(cx, ly + 30, r, C["fg"], col, size=15))
        body.append(f'<path d="M{x + 24:.1f} {ly + 42}h{cw - 48}" stroke="{col}" stroke-opacity=".4"/>')
        body.append(did(cx, ly + 66, r, cw - 28, C["fg"], size=14, lead=20))
        if r.get("merged"):
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="none" stroke="{PURPLE}" stroke-width="2.4"/>')
        x += cw + gap
    y += ch + 18
    if rest:
        per = 3 if len(rest) <= 9 else 4
        tww = 248 if per == 3 else 186
        g2 = 18 if per == 3 else 12
        nw, inner = tww - 60, tww - 24
        nl2, dl2 = name_lines(rest, nw, 13), did_rows(rest, inner)
        head = max(36, nl2 * 16 + 19)
        th = 12 + head + 10 + dl2 * 19 + 8
        for k0 in range(0, len(rest), per):
            row = rest[k0:k0 + per]
            x = 420 - (len(row) * tww + (len(row) - 1) * g2) / 2
            for r in row:
                owner, repo = names(r)
                m = r.get("merged")
                body.append(f'<rect x="{x:.1f}" y="{y}" width="{tww}" height="{th}" rx="10" fill="#141923" stroke="{PURPLE if m else "#2b3340"}" stroke-width="{2.4 if m else 1}"/>')
                body.append(logo(r, round(x + 12, 1), round(y + 12 + (head - 36) / 2, 1), 36, 9, "v9"))
                ls = wrap(repo, nw, 13)
                ty = y + 12 + (head - len(ls) * 16 - 19) / 2 + 12
                body.append(lines(x + 56, ty, ls, 13, C["fg"], 16, "start"))
                body.append(stars(x + 56, ty + len(ls) * 16 + 3, r, C["sub"], anchor="start", size=13))
                body.append(did(x + 12, y + 12 + head + 23, r, inner, "#c9d1d9", anchor="start"))
                x += tww + g2
            y += th + 12
        y += 6
    h = int(y + 28)
    body.append(t(420, h - 18, FOOT, 13, C["sub"]))
    return h, "".join(body)


# ---- 10. stamps ---------------------------------------------------------------------------------------------------------
def stamp(x, y, w, h, paper, hole):
    """Perforated edge: paper with page-coloured bites all round."""
    out = [f'<rect x="{x:.1f}" y="{y}" width="{w}" height="{h}" fill="{paper}"/>']
    nx, ny = max(1, round(w / 13)), max(1, round(h / 13))
    for i in range(nx + 1):
        px = x + w * i / nx
        out.append(f'<circle cx="{px:.1f}" cy="{y}" r="4" fill="{hole}"/><circle cx="{px:.1f}" cy="{y + h}" r="4" fill="{hole}"/>')
    for i in range(1, ny):
        py = y + h * i / ny
        out.append(f'<circle cx="{x:.1f}" cy="{py:.1f}" r="4" fill="{hole}"/><circle cx="{x + w:.1f}" cy="{py:.1f}" r="4" fill="{hole}"/>')
    return "".join(out)


@reg("Stamp sheet")
def v10(d):
    rs = d["oss"]["repos"]
    n = len(rs)
    small = n > 10
    per = 6 if small else 5
    cw = 118 if small else 138
    gap = 14 if small else 18
    ah = 76 if small else 100
    sz = 50 if small else 66
    inner = cw - 16
    nl, dl = name_lines(rs, inner, 13), did_rows(rs, inner)
    ny = 10 + ah + 21
    ch = ny + (nl - 1) * 16 + 18 + 24 + 23 + (dl - 1) * 19 + 16
    paper = ["#f3d9c6", "#cfe3d4", "#d3def2", "#f1e3b6", "#ead3e6"]
    frame = ["#8c3d1f", "#1f5c3a", "#26467d", "#6e5108", "#6d2a62"]
    body = [t(420, 40, summary(d), 18, "#e6edf3", font="serif")]
    y, i = 62, 0
    for row in rows_of(rs, per):
        x = 420 - (len(row) * cw + (len(row) - 1) * gap) / 2
        for r in row:
            cx = x + cw / 2
            owner, repo = names(r)
            p, f = paper[i % 5], frame[i % 5]
            body.append(stamp(x, y, cw, ch, p, "#0d1117"))
            body.append(f'<rect x="{x + 10:.1f}" y="{y + 10}" width="{cw - 20}" height="{ah}" fill="{f}"/>')
            body.append(logo(r, round(cx - sz / 2, 1), round(y + 10 + (ah - sz) / 2, 1), sz, sz * .16, "v10"))
            body.append(lines(cx, y + ny, wrap(repo, inner, 13), 13, "#17191c", 16))
            if r.get("language"):
                body.append(t(cx, y + ny + (nl - 1) * 16 + 18, r["language"], 13, "#555b63"))
            ly = y + ny + (nl - 1) * 16 + 42
            body.append(stars(cx, ly, r, f, f))
            body.append(did(cx, ly + 23, r, inner, "#17191c", INK))
            if r.get("merged"):
                # postmark
                mx, my = x + cw - 18, y + 16
                body.append(f'<g transform="rotate(-14 {mx} {my})"><circle cx="{mx}" cy="{my}" r="31" fill="#6f42c1" stroke="#f2ecff" stroke-width="2"/>'
                            f'<circle cx="{mx}" cy="{my}" r="26" fill="none" stroke="#f2ecff" stroke-dasharray="3 3"/>' + t(mx, my + 4.5, "Merged", 13, "#ffffff", weight=500) + "</g>")
            x += cw + gap
            i += 1
        y += ch + 20
    h = int(y + 30)
    body.append(t(420, h - 20, FOOT, 13, C["sub"]))
    return h, "".join(body)
