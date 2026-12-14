from .lib import *


MERGED, OPEN, PRC, ISSUE, COMMIT, GOLD = "#a371f7", "#3fb950", "#4493f8", "#e3b341", "#7d8590", "#e3b341"


BRANCH = ["#58a6ff", "#2dd4bf", "#f0b35e", "#f778ba", "#7ee787", "#ffa657", "#79c0ff", "#d2a8ff"]


def _tw(s, size, bold=False):
    return text_w(s, size) * (1.09 if bold else 1.0)


def _fit(s, w, size, bold=False):
    return fit(s, w / (1.09 if bold else 1.0), size)


def _wrap(s, w, size, bold=False, lines=2):
    """Break a name at - _ . / into up to `lines` lines, each fitted to w."""
    toks = re.findall(r"[^-_./ ]+[-_./ ]?|[-_./ ]", s)
    out, cur = [], ""
    for tk in toks:
        if not cur or _tw(cur + tk, size, bold) <= w:
            cur += tk
        else:
            out.append(cur.rstrip())
            cur = tk
    out.append(cur.rstrip())
    if len(out) > lines:
        out = out[:lines - 1] + ["".join(out[lines - 1:])]
    return [_fit(o, w, size, bold) for o in out]


def _rank(d):
    """Best first: merged work, then the size of the project."""
    return sorted(d["oss"]["repos"], key=lambda r: (-(r.get("merged") or 0), -(r.get("stars") or 0), r["name"]))


def _own(r):
    o, n = r["name"].split("/", 1) if "/" in r["name"] else ("", r["name"])
    return o, n


def _pl(n, word, plural=None):
    return f"{num(n)} {word if n == 1 else (plural or word + 's')}"


def _did(r):
    """What was done in a project as inline parts; unmerged pull requests are simply PRs."""
    out = []
    m = r.get("merged") or 0
    if m:
        out.append(("i", "merge", MERGED, f"{num(m)} merged"))
    other = (r.get("prs") or 0) - m
    if other > 0:
        out.append(("i", "pr", PRC, _pl(other, "PR")))
    if r.get("issues"):
        out.append(("i", "issue", ISSUE, _pl(r["issues"], "issue")))
    if r.get("reviews"):
        out.append(("i", "review", OPEN, _pl(r["reviews"], "review")))
    if not out and r.get("commits"):
        out.append(("i", "commit", COMMIT, _pl(r["commits"], "commit")))
    return out


def _line(x, y, parts, anchor="start", size=13, gap=11, weight=600):
    """Inline row. parts: ('i', icon, colour, text[, text colour]) or ('t', text, colour[, weight])."""
    ws = []
    for p in parts:
        ws.append(size + 4 + _tw(p[3], size, True) if p[0] == "i" else _tw(p[1], size, len(p) > 3 and p[3] >= 600))
    total = sum(ws) + gap * (len(parts) - 1)
    cx = x if anchor == "start" else (x - total if anchor == "end" else x - total / 2)
    out = []
    for p, w in zip(parts, ws):
        if p[0] == "i":
            out.append(icon(p[1], cx, y - size + 1.5, size, p[2], 1.6) + t(cx + size + 4, y, p[3], size, p[4] if len(p) > 4 else C["fg"], "start", weight))
        else:
            out.append(t(cx, y, p[1], size, p[2], "start", p[3] if len(p) > 3 else 400))
        cx += w + gap
    return "".join(out)


def _star(r, col=GOLD):
    return ("i", "star", col, short(r["stars"]), C["sub"])


def _frame(h, fill=None, stroke=None, rx=14):
    return f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="{rx}" fill="{fill or C["bg"]}" stroke="{stroke or C["line"]}"/>'


def _title(x, y, s, size=19, anchor="start", fill=None, weight=700, font="sans"):
    return t(x, y, s, size, fill or C["fg"], anchor, weight, font)


def _more(x, y, n, what="projects", anchor="middle", col=None, fill=None):
    """'+N more' pill."""
    s = f"+{num(n)} more {what}" if what else f"+{num(n)} more"
    w = _tw(s, 13, True) + 24
    x0 = x if anchor == "start" else (x - w if anchor == "end" else x - w / 2)
    return (f'<rect x="{x0:.1f}" y="{y - 12:.1f}" width="{w:.1f}" height="24" rx="12" fill="{fill or "#ffffff0d"}" stroke="{col or C["line"]}"/>'
            + t(x0 + w / 2, y + 4.5, s, 13, col or C["sub"], "middle", 600))


def _badge(cx, cy, r=10, col=MERGED, ic="merge", stroke=None):
    """Round state badge with an icon in it."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}" stroke="{stroke or C["bg"]}" stroke-width="2"/>'
            + icon(ic, cx - r * .6, cy - r * .6, r * 1.2, "#fff", 1.7))


def _empty(h):
    return (_frame(h) + icon("fork", 420 - 14, h / 2 - 40, 28, C["sub"], 1.5) + t(420, h / 2 + 12, "Open-source contributions", 18, C["fg"], weight=700)
            + t(420, h / 2 + 36, "Pull requests to other people's projects will appear here", 13.5, C["sub"]))


def _safe(h):
    """Wrap a variant body fn(d, ranked_repos) so that having no projects shows a friendly empty state."""
    def deco(fn):
        def wrapped(d):
            rs = _rank(d)
            return fn(d, rs) if rs else _empty(h)
        wrapped.__name__ = fn.__name__
        return wrapped
    return deco


@variant("Project cards", 402)
@_safe(402)
def v7_cards(d, rs):
    o = d["oss"]
    cap = 7
    top, extra = rs[:cap], len(rs) - cap
    n = len(top)
    cw = min(132, (716 - (n - 1) * 8) / n)
    ch = 258
    gap = min(14, (716 - cw * n) / max(n - 1, 1)) if n > 1 else 0
    body = [_frame(402, "#0d1117", C["line"]), '<g transform="translate(0 -28)">']
    body.append(t(420, 64, f"{_pl(o['prs'], 'pull request')} in {_pl(o['repo_count'], 'project')}, one card each", 13, C["sub"]))
    for i, r in enumerate(top):
        k = i - (n - 1) / 2
        cx = 420 + k * (cw + gap)
        rot = k * (2.6 if n > 1 else 0)
        cy = 90 + abs(k) ** 1.6 * 4 + ch / 2
        m = r.get("merged")
        col = MERGED if m else BRANCH[i % len(BRANCH)]
        x0, y0 = cx - cw / 2, cy - ch / 2
        g = [f'<rect x="{x0 + 3:.1f}" y="{y0 + 6:.1f}" width="{cw:.1f}" height="{ch}" rx="12" fill="#000" opacity=".35"/>',
             f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch}" rx="12" fill="#161b22" stroke="{col}" stroke-width="{2.6 if m else 1.8}"/>',
             f'<rect x="{x0 + 7:.1f}" y="{y0 + 7:.1f}" width="{cw - 14:.1f}" height="{ch - 14}" rx="7" fill="none" stroke="{col}" stroke-opacity=".28"/>']
        # art window
        aw = cw - 28
        ah = 84
        g.append(f'<rect x="{x0 + 14:.1f}" y="{y0 + 14:.1f}" width="{aw:.1f}" height="{ah}" rx="7" fill="{col}" opacity=".14"/>')
        sz = min(60, aw - 10)
        g.append(logo(r, cx - sz / 2, y0 + 14 + (ah - sz) / 2, sz, sz * .22, "v7"))
        if m:
            g.append(_badge(x0 + cw - 22, y0 + 24, 10))
        lines = _wrap(_own(r)[1], cw - 12, 13, True, 2 if r.get("language") else 3)
        for j, ln in enumerate(lines):
            g.append(t(cx, y0 + 124 + j * 17, ln, 13, C["fg"], weight=700))
        if r.get("language"):
            g.append(t(cx, y0 + 124 + len(lines) * 17 + 2, r["language"], 13, C["sub"]))
        g.append(f'<line x1="{x0 + 16:.1f}" x2="{x0 + cw - 16:.1f}" y1="{y0 + 176}" y2="{y0 + 176}" stroke="{col}" stroke-opacity=".35"/>')
        g.append(_line(cx, y0 + 198, [_star(r)], "middle", 14))
        did = _did(r)
        yy = y0 + 220
        for p in did[:2]:
            g.append(_line(cx, yy, [p], "middle", 13))
            yy += 19
        body.append(f'<g transform="rotate({rot:.2f} {cx:.1f} {y0 + ch + 30:.1f})">{"".join(g)}</g>')
    body.append(t(420, 406, "Stars shown belong to each project", 13, C["sub"]))
    if extra > 0:
        body.append(_more(812, 64, extra, "projects", "end"))
    return "".join(body) + "</g>"
