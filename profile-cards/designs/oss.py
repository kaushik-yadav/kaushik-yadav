"""Open-source contributions: pull requests, issues, commits and reviews in other people's public repositories.
Ten layouts of the same card, in the same surfaces as the coding-sites card."""
from datetime import date

from . import design
from .common import MONTHS, nice_date
from .kit import (STATE, SURF, YELLOW, card, chip, chips, clip, columns, header, icon, num, panel, short, stat, text, text_w,
                  tile)


def oss(d):
    o = d.get("oss")
    if o is None:
        raise ValueError("no open-source data this run; keeping the previous card")
    return o


def plural(n, word):
    return f"{num(n)} {word}{'' if n == 1 else 's'}"


def summary(r, top=4):
    parts = [(r["prs"], "PR"), (r["commits"], "commit"), (r["issues"], "issue"), (r["reviews"], "review")]
    done = [plural(n, w) for n, w in parts if n]
    return ", ".join(done[:top]) if done else "no activity"


def since(o):
    return f"since {nice_date(o['first'], year=True)}" if o.get("first") else ""


def repo_row(x, y, w, s, r, show_summary=True):
    owner, name = r["name"].split("/", 1)
    out = [icon("repo", x, y - 11, 14, s["sub"], 1.5)]
    room = w * (0.55 if show_summary else 0.62)
    owner_txt = clip(owner, room * 0.45, 12.5) + "/"
    ow = text_w(owner_txt, 12.5) * (1.0 if owner_txt.endswith("…/") else 0.9) + 1
    out.append(text(x + 21, y, owner_txt, 12.5, s["sub"]))
    out.append(text(x + 21 + ow, y, clip(name, room - ow, 12.5), 12.5, s["link"], weight="700"))
    meta = []
    if r.get("language"):
        meta.append((r["language"], r.get("color") or s["faint"]))
    out.append(icon("star", x + 21, y + 6, 11, YELLOW, 1.4) + text(x + 36, y + 16, short(r["stars"]), 11, s["sub"]))
    if meta:
        mx = x + 36 + text_w(short(r["stars"]), 11) + 14
        out.append(f'<circle cx="{mx + 4:.1f}" cy="{y + 12:.1f}" r="4" fill="{meta[0][1]}"/>' + text(mx + 12, y + 16, meta[0][0], 11, s["sub"]))
    if show_summary:
        out.append(text(x + w, y, summary(r, 2), 11.5, s["fg"], "end", "600"))
        out.append(text(x + w, y + 16, f"last {nice_date(r['last'][:10], year=True)}", 10.5, s["faint"], "end"))
    return "".join(out)


def event_row(x, y, w, s, e):
    if e["kind"] == "pr":
        ic, col = ("merge", STATE["merged"]) if e["state"] == "merged" else ("pr", STATE["open"] if e["state"] == "open" else STATE["closed"])
    else:
        ic, col = "issue", STATE["issue_open"] if e["state"] == "open" else STATE["issue_closed"]
    out = [icon(ic, x, y - 11, 14, col, 1.6)]
    out.append(text(x + 22, y, clip(e.get("title") or "(untitled)", w - 130, 12.5), 12.5, s["fg"], weight="600"))
    ref = f"{e['repo']}#{e['number']}" if e.get("number") else e["repo"]
    out.append(text(x + 22, y + 15, clip(ref, w - 130, 10.5), 10.5, s["sub"]))
    d = date.fromisoformat(e["at"][:10])
    out.append(text(x + w, y, f"{d.day} {MONTHS[d.month - 1]} {d.year}", 10.5, s["faint"], "end"))
    out.append(text(x + w, y + 15, e["state"], 10.5, col, "end", "600"))
    return "".join(out)


def stat_tiles(x, y, s, o, w=126, h=58, gap=10, cols=2):
    cells = [("repo", "Projects", num(o["repo_count"]), None), ("pr", "Pull requests", num(o["prs"]), None),
             ("issue", "Issues", num(o["issues"]), None), ("star", "Stars reached", short(o["stars_reached"]), YELLOW)]
    if o["commits"]:
        cells[2] = ("commit", "Commits", num(o["commits"]), None)
    out = []
    for i, (ic, label, value, col) in enumerate(cells):
        out.append(tile(x + (i % cols) * (w + gap), y + (i // cols) * (h + gap), w, h, s, value, label, col, ic))
    return "".join(out)


def empty(x, y, s):
    return text(x, y, "No public open-source contributions yet", 12, s["faint"])


def _desc(o):
    names = ", ".join(r["name"] for r in o["repos"][:3]) or "no projects yet"
    return f"{plural(o['prs'], 'pull request')} and {plural(o['issues'], 'issue')} across {plural(o['repo_count'], 'project')}: {names}"


def overview(d, s, W=820, H=216):
    o = oss(d)
    body = [header(18, 34, s, "fork", "Open source", right=since(o), right_x=W - 18)]
    body.append(stat_tiles(18, 54, s, o))
    lx, lw = 302, W - 320
    body.append(f'<line x1="{lx - 14}" x2="{lx - 14}" y1="56" y2="{H - 22}" stroke="{s["grid"]}"/>')
    body.append(text(lx, 70, "Contributed to", 11.5, s["sub"], weight="600"))
    rows = o["repos"][:3]
    for i, r in enumerate(rows):
        body.append(repo_row(lx, 98 + i * 40, lw, s, r))
    if not rows:
        body.append(empty(lx, 104, s))
    return body, _desc(o)


@design("oss-overview", "Open source, overview", "oss",
        "Projects, pull requests, issues and combined stars of the open-source projects you contributed to, with the top projects.", 820, 216)
def oss_overview(d):
    body, desc = overview(d, SURF["dark"])
    return card(820, 216, SURF["dark"], body, "Open-source contributions", desc)


@design("oss-dim", "Open source, matches coding card", "oss",
        "The overview on the same charcoal surface as the coding-sites card, so the two sit together.", 820, 216)
def oss_dim(d):
    body, desc = overview(d, SURF["dim"])
    return card(820, 216, SURF["dim"], body, "Open-source contributions", desc)


@design("oss-clear", "Open source, transparent", "oss",
        "The overview on a transparent card in the classic grey-and-blue style.", 820, 216)
def oss_clear(d):
    body, desc = overview(d, SURF["clear"])
    return card(820, 216, SURF["clear"], body, "Open-source contributions", desc)


@design("oss-strip", "Open source, compact strip", "oss",
        "One slim line: the projects you contributed to with their stars, and your PR and issue counts.", 820, 104)
def oss_strip(d):
    o, s, W, H = oss(d), SURF["dim"], 820, 104
    body = [header(18, 34, s, "fork", "Open source", right=since(o), right_x=W - 18)]
    body.append(stat(18, 76, s, num(o["prs"]), "pull requests", size=20) + stat(118, 76, s, num(o["issues"]), "issues", size=20))
    body.append(stat(196, 76, s, short(o["stars_reached"]), "stars reached", YELLOW, 20))
    items = [(f"{r['name']}  ★ {short(r['stars'])}", r.get("color")) for r in o["repos"]]
    body.append(chips(320, 60, s, items, W - 340, size=11.5) if items else empty(320, 76, s))
    return card(W, H, s, body, "Open-source contributions", _desc(o))


@design("oss-repos", "Open source, project list", "oss",
        "A half-width list of the open-source projects you contributed to, with stars, language and what you did.", 400, 236)
def oss_repos(d):
    from .common import SANS, esc
    from .theme import BLUE, FAINT, FG, GRID, MUTED, frame
    o, W, H = oss(d), 400, 236
    rows = o["repos"][:3]
    body = []
    for i, r in enumerate(rows):
        y = 74 + i * 52
        if i:
            body.append(f'<line x1="18" x2="{W - 18}" y1="{y - 22}" y2="{y - 22}" stroke="{GRID}"/>')
        owner, name = r["name"].split("/", 1)
        right = summary(r, 2)
        room = W - 36 - text_w(right, 12) - 16
        owner_txt = clip(owner, room * 0.45, 13) + "/"
        name_txt = clip(name, room - text_w(owner_txt, 13), 13)
        body.append(f'<text x="18" y="{y}" font-family="{esc(SANS)}" font-size="13"><tspan fill="{MUTED}">{esc(owner_txt)}</tspan>'
                    f'<tspan fill="{BLUE}" font-weight="600">{esc(name_txt)}</tspan></text>')
        body.append(text(W - 18, y, right, 12, FG, "end", "600"))
        x = 18
        if r.get("language"):
            body.append(f'<circle cx="{x + 5}" cy="{y + 15}" r="5" fill="{r.get("color") or FAINT}"/>' + text(x + 14, y + 19, r["language"], 11.5, MUTED))
            x += 14 + text_w(r["language"], 11.5) + 14
        body.append(icon("star", x, y + 8, 12, MUTED, 1.4) + text(x + 16, y + 19, short(r["stars"]), 11.5, MUTED))
        body.append(text(W - 18, y + 19, f"last {nice_date(r['last'][:10], year=True)}", 10.5, FAINT, "end"))
    if not rows:
        body.append(empty(18, 80, SURF["clear"]))
    return frame(W, H, "Open source", "".join(body), icon_name="fork", right=plural(o["repo_count"], "project"),
                 footer=f"{short(o['stars_reached'])} combined stars, {since(o)}", desc=_desc(o))


@design("oss-activity", "Open source, recent activity", "oss",
        "Your latest open-source pull requests and issues with their state, next to the headline numbers.", 820, 236)
def oss_activity(d):
    o, s, W, H = oss(d), SURF["dark"], 820, 236
    body = [header(18, 34, s, "fork", "Open source", right=since(o), right_x=W - 18)]
    body.append(stat_tiles(18, 54, s, o, w=118, h=56, gap=8))
    lx = 280
    body.append(f'<line x1="{lx - 16}" x2="{lx - 16}" y1="56" y2="{H - 20}" stroke="{s["grid"]}"/>')
    body.append(text(lx, 68, "Recent activity", 11.5, s["sub"], weight="600"))
    ev = o["recent"][:4]
    for i, e in enumerate(ev):
        body.append(event_row(lx, 94 + i * 37, W - lx - 18, s, e))
    if not ev:
        body.append(empty(lx, 100, s))
    return card(W, H, s, body, "Open-source activity", _desc(o))


@design("oss-hero", "Open source, big number", "oss",
        "The combined stars of the projects you contributed to as the headline, with the projects and your counts.", 820, 196)
def oss_hero(d):
    o, s, W, H = oss(d), SURF["dim"], 820, 196
    body = [header(18, 34, s, "fork", "Open source", right=since(o), right_x=W - 18)]
    big = short(o["stars_reached"])
    body.append(icon("star", 18, 58, 30, YELLOW, 2) + text(58, 88, big, 40, s["fg"], weight="700"))
    body.append(text(58 + text_w(big, 40) + 12, 86, "combined stars of the projects I contribute to", 13, s["sub"]))
    items = [(f"{r['name']}  ★ {short(r['stars'])}", r.get("color")) for r in o["repos"]]
    body.append(chips(18, 112, s, items, W - 36, size=12) if items else empty(18, 126, s))
    cells = [(num(n), l) for n, l in ((o["prs"], "pull requests"), (o["issues"], "issues"), (o["commits"], "commits"),
                                       (o["reviews"], "reviews"), (o["repo_count"], "projects")) if n]
    for i, (v, l) in enumerate(cells):
        body.append(stat(18 + i * 120, 162, s, v, l, size=18))
    return card(W, H, s, body, "Open-source contributions", _desc(o))


@design("oss-bars", "Open source, per project", "oss",
        "Each open-source project as a row with a bar split into pull requests, issues, commits and reviews.", 820, 210)
def oss_bars(d):
    o, s, W, H = oss(d), SURF["dark"], 820, 210
    kinds = [("prs", "Pull requests", STATE["open"]), ("issues", "Issues", STATE["merged"]), ("commits", "Commits", "#4493f8"),
             ("reviews", "Reviews", "#f0883e")]
    body = [header(18, 34, s, "fork", "Open source", right=since(o), right_x=W - 18)]
    kinds = [k for k in kinds if o[k[0]]] or kinds[:1]
    lx = 18
    for key, label, col in kinds:
        part, w = chip(lx, 50, s, f"{label} {num(o[key])}", col, 11)
        body.append(part)
        lx += w + 8
    rows = o["repos"][:4]
    top = max((r["total"] for r in rows), default=1) or 1
    for i, r in enumerate(rows):
        y = 102 + i * 26
        body.append(text(18, y, clip(r["name"], 230, 12), 12, s["fg"], weight="600"))
        body.append(icon("star", 262, y - 10, 11, YELLOW, 1.4) + text(277, y, short(r["stars"]), 11, s["sub"]))
        bx, bw, cx = 330, W - 330 - 60, 330.0
        body.append(f'<rect x="{bx}" y="{y - 9}" width="{bw}" height="10" rx="5" fill="{s["pill"]}"/>')
        for key, _, col in kinds:
            seg = bw * r[key] / top
            if seg:
                body.append(f'<rect x="{cx:.1f}" y="{y - 9}" width="{max(3, seg - 2):.1f}" height="10" rx="3" fill="{col}"/>')
                cx += seg
        body.append(text(W - 18, y, num(r["total"]), 12, s["fg"], "end", "700"))
    if not rows:
        body.append(empty(18, 110, s))
    return card(W, H, s, body, "Open-source contributions by project", _desc(o))


@design("oss-graph", "Open source, over time", "oss",
        "Monthly open-source activity for the last 12 months, with your totals on the side.", 820, 216)
def oss_graph(d):
    o, s, W, H = oss(d), SURF["dark"], 820, 216
    body = [header(18, 34, s, "fork", "Open source", right="last 12 months", right_x=W - 18)]
    today = date.fromisoformat(d["today"])
    keys = []
    y, m = today.year, today.month
    for _ in range(12):
        keys.append(f"{y:04d}-{m:02d}")
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    keys.reverse()
    counts = {k["month"]: k["count"] for k in o["months"]}
    vals = [counts.get(k, 0) for k in keys]
    labels = {i: MONTHS[int(k[5:]) - 1] for i, k in enumerate(keys) if i % 2 == 0}
    body.append(columns(46, 62, 520, 112, s, vals, "#3fb950", labels))
    sx = 610
    body.append(f'<line x1="{sx - 18}" x2="{sx - 18}" y1="56" y2="{H - 20}" stroke="{s["grid"]}"/>')
    cells = [(num(o["contributions"]), "contributions"), (num(o["prs"]), "pull requests"), (num(o["issues"]), "issues"),
             (short(o["stars_reached"]), "stars reached")]
    for i, (v, l) in enumerate(cells):
        body.append(stat(sx + (i % 2) * 100, 84 + (i // 2) * 60, s, v, l, YELLOW if "stars" in l else None, 20))
    return card(W, H, s, body, "Open-source activity over time", _desc(o))


@design("oss-minimal", "Open source, minimal", "oss",
        "A quiet transparent line listing the projects you contributed to and your counts.", 820, 116)
def oss_minimal(d):
    o, s, W = oss(d), SURF["clear"], 820
    body = [icon("fork", 12, 16, 18, s["link"], 1.6), text(38, 30, "Open source", 14, s["link"])]
    did = [plural(n, w) for n, w in ((o["prs"], "pull request"), (o["issues"], "issue"), (o["commits"], "commit"),
                                       (o["reviews"], "review")) if n] or ["No contributions yet"]
    line = ", ".join(did[:-1]) + (" and " if len(did) > 1 else "") + did[-1]
    body.append(text(12, 62, f"{line} across {plural(o['repo_count'], 'project')}", 13, s["fg"]))
    x = 12
    for r in o["repos"][:4]:
        part = text(x, 92, r["name"], 12.5, s["link"], weight="600")
        w = text_w(r["name"], 12.5) + 6
        part += icon("star", x + w, 81, 11, YELLOW, 1.4) + text(x + w + 15, 92, short(r["stars"]), 11.5, s["sub"])
        body.append(part)
        x += w + 15 + text_w(short(r["stars"]), 11.5) + 22
        if x > W - 120:
            break
    return card(W, 116, s, body, "Open-source contributions", _desc(o))

