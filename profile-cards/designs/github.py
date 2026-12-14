from . import design
from .common import MONTHS, SANS, esc, initials, nice_date, wedge
from .theme import (BLUE, BORDER, FAINT, FG, GREEN, GRID, ICONS, MUTED, PANEL, PURPLE, RED, frame, hbar, icon, legend_dot,
                    line_chart, month_ticks, num, ring, text, updated)


def _kv(x, y, icon_name, label, value, sub=None, color=FG, sub_color=FAINT):
    out = icon(icon_name, x, y - 11, 13, MUTED) + text(x + 19, y, label, 12, MUTED)
    out += text(x, y + 27, value, 23, color, weight="700")
    if sub:
        out += text(x, y + 45, sub, 11, sub_color)
    return out


@design("gh-overview", "GitHub stats", "github",
        "Headline GitHub numbers with private work included, plus an overall grade.", 820, 210)
def gh_overview(d):
    t, W, H = d["totals"], 820, 210
    cells = [
        ("chart", "Contributions", num(t["contributions"]), f"{num(t['private'])} private", GREEN),
        ("commit", "Commits", num(t["commits"]), f"{t['private_commit_share']:.0f}% in private repos", FG),
        ("pr", "Pull requests", num(t["prs"]), f"{num(t['prs_merged'])} merged", FG),
        ("review", "Code reviews", num(t["reviews"]), f"on {num(t['reviewed_prs'])} pull requests", FG),
        ("issue", "Issues opened", num(t["issues"]), None, FG),
        ("repo", "Repositories", num(t["repos"]), f"{num(t['repos_private'])} private", FG),
        ("star", "Stars earned", num(t["stars"]), None, FG),
        ("flame", "Longest streak", f"{d['streak']['longest']} days", f"current {d['streak']['current']}", FG),
    ]
    body = []
    for i, (ic, label, value, sub, color) in enumerate(cells):
        body.append(_kv(26 + (i % 4) * 146, 78 + (i // 4) * 70, ic, label, value, sub, color))
    rk = d["rank"]
    cx, cy = W - 98, 116
    body.append(f'<line x1="{W - 196}" x2="{W - 196}" y1="64" y2="186" stroke="{GRID}"/>')
    body.append(ring(cx, cy, 46, 1 - rk["top_percent"] / 100, BLUE, 9))
    body.append(text(cx, cy + 11, rk["level"], 32, FG, "middle", "700"))
    body.append(text(cx, cy + 74, f"Top {rk['top_percent']:g}%", 12, MUTED, "middle"))
    return frame(W, H, f"{d['name']}'s GitHub stats", "".join(body), icon_name="code",
                 right=f"since {nice_date(d['joined'])}",
                 desc=f"{num(t['contributions'])} contributions, {num(t['commits'])} commits, {num(t['prs'])} pull requests, grade {rk['level']}")


# ---------------------------------------------------------------------------------------------------------------------
# Compact GitHub and repository cards. Shared helpers first.

ICONS.setdefault("fork", '<circle cx="4" cy="3.2" r="1.8"/><circle cx="12" cy="3.2" r="1.8"/><circle cx="8" cy="12.8" r="1.8"/>'
                         '<path d="M4 5v.8a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V5M8 7.8V11"/>')

# Rough glyph widths in em, taken from Arial/Helvetica (the widest common fallback in SANS) so measured text
# never overflows; Segoe UI on Windows is slightly narrower.
_CW = {}
for _chars, _w in (("ijl.,:;!|'", .24), ("ftI/ ·", .28), ("r-()[]\"", .34), ("ckvxyzsJ*", .5),
                   ("ABEKPSVXY", .67), ("FTZL", .61), ("CDGHNORUQw&", .72), ("mM", .84), ("W%@…", .95)):
    _CW.update(dict.fromkeys(_chars, _w))


def _tw(s, size, bold=False):
    """Estimated rendered width of s in px."""
    return sum(_CW.get(c, .56 if (c.islower() or c.isdigit()) else .7) for c in str(s)) * size * (1.07 if bold else 1)


def _fit(s, size, maxw, bold=False):
    """Collapse whitespace and truncate with an ellipsis so s fits in maxw px."""
    s = " ".join(str(s or "").split())
    if _tw(s, size, bold) <= maxw:
        return s
    while s and _tw(s + "…", size, bold) > maxw:
        s = s[:-1]
    return s.rstrip(" ,.;:-|&/") + "…"


def _wrap(s, size, maxw, lines=2):
    """Greedy word wrap into at most `lines` lines; the last line is truncated."""
    words, out = str(s or "").split(), []
    while words and len(out) < lines - 1:
        line = words.pop(0)
        while words and _tw(line + " " + words[0], size) <= maxw:
            line += " " + words.pop(0)
        out.append(_fit(line, size, maxw))
    if words:
        out.append(_fit(" ".join(words), size, maxw))
    return out


def _rich(x, y, parts, size=12, anchor="start"):
    """One text line made of differently styled pieces: parts = [(text, color, weight, size), ...]."""
    spans = []
    for p in parts:
        attrs = f' font-weight="{p[2]}"' if len(p) > 2 and p[2] else ""
        attrs += f' font-size="{p[3]}"' if len(p) > 3 and p[3] else ""
        spans.append(f'<tspan fill="{p[1]}"{attrs}>{esc(p[0])}</tspan>')
    inner = "".join(spans)
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{esc(SANS)}" font-size="{size}" text-anchor="{anchor}">{inner}</text>'


def _spread(widths, x0, x1):
    """Left edges for items of the given widths, justified between x0 and x1."""
    gap = (x1 - x0 - sum(widths)) / max(1, len(widths) - 1)
    xs, x = [], x0
    for w in widths:
        xs.append(x)
        x += w + gap
    return xs


def _donut(cx, cy, r, width, parts, gap=1.6):
    """Flat-ended donut: parts = [(value, color), ...] drawn clockwise from 12 o'clock with thin gaps."""
    live = [(v, c) for v, c in parts if v > 0]
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="{width}"/>']
    if len(live) == 1:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{live[0][1]}" stroke-width="{width}"/>')
    elif live:
        total, a = sum(v for v, _ in live), 0.0
        for v, c in live:
            span = 360 * v / total
            a0 = a + gap / 2
            a1 = max(a + span - gap / 2, a0 + .8)
            out.append(f'<path d="{wedge(cx, cy, r - width / 2, r + width / 2, a0, a1)}" fill="{c}"/>')
            a += span
    return "".join(out)


def _row(x, xr, y, icon_name, label, value, icon_color=MUTED, value_color=FG):
    """List row: icon + muted label on the left, bold value right-aligned at xr."""
    return (icon(icon_name, x, y - 10.5, 13, icon_color) + text(x + 20, y, label, 12.5, MUTED)
            + text(xr, y, value, 13, value_color, "end", "700"))


def _empty(x, y, msg="No data yet", anchor="middle"):
    return text(x, y, msg, 12.5, MUTED, anchor)


def _since(d):
    j = d["joined"]
    return f"{MONTHS[int(j[5:7]) - 1]} {j[:4]}"


def _hours(h):
    if h is None:
        return "-"
    if h < 1:
        return "under 1 hour"
    if h < 1.5:
        return "1 hour"
    if h < 48:
        return f"{round(h)} hours"
    return f"{round(h / 24)} days"


def _signed(n):
    return ("+" if n >= 0 else "−") + num(abs(n))


def _grade_parts(d):
    """The six inputs of rank() in fetch.py: (icon, label, raw value, weight, score 0..1)."""
    t, recent = d["totals"], d["last_year"]["commits"]
    exp_cdf = lambda x: 1 - 2 ** -x  # noqa: E731
    ln_cdf = lambda x: x / (1 + x)  # noqa: E731
    return [("commit", "Commits (12 mo)", recent, 2, exp_cdf(recent / 250)),
            ("pr", "Pull requests", t["prs"], 3, exp_cdf(t["prs"] / 50)),
            ("review", "Code reviews", t["reviews"], 1, exp_cdf(t["reviews"] / 2)),
            ("issue", "Issues", t["issues"], 1, exp_cdf(t["issues"] / 25)),
            ("star", "Stars", t["stars"], 1, ln_cdf(t["stars"] / 50)),
            ("people", "Followers", t["followers"], 1, ln_cdf(t["followers"] / 10))]


def _lang_items(d, top=5):
    """Top languages plus an 'Other' slice for the rest (when it is big enough to see)."""
    langs = d["languages"][:top]
    rest = max(0.0, 100 - sum(l["pct"] for l in langs))
    return [(l["name"], l["color"] or FAINT, l["pct"]) for l in langs] + ([("Other", "#484f58", rest)] if rest >= 0.95 else [])


# ---------------------------------------------------------------------------------------------------------------------
# GitHub stats


@design("gh-compact", "GitHub stats", "github",
        "The classic compact stats card: six headline numbers with private work included, and your grade.", 400, 200)
def gh_compact(d):
    t, rk, W, H = d["totals"], d["rank"], 400, 200
    rows = [("chart", "Contributions", t["contributions"], FG), ("commit", "Commits", t["commits"], FG),
            ("pr", "Pull requests", t["prs"], FG), ("review", "Code reviews", t["reviews"], FG),
            ("issue", "Issues opened", t["issues"], FG), ("repo", "Repos contributed to", t["contributed_to"], FG)]
    body = [_row(22, 234, 66 + i * 22, ic, label, num(v), value_color=col) for i, (ic, label, v, col) in enumerate(rows)]
    cx, cy = 318, 108
    body.append(f'<line x1="258" x2="258" y1="56" y2="180" stroke="{GRID}"/>')
    body.append(ring(cx, cy, 42, 1 - rk["top_percent"] / 100, BLUE, 9))
    body.append(text(cx, cy + 11, rk["level"], 30, FG, "middle", "700"))
    body.append(text(cx, cy + 68, f"Top {rk['top_percent']:g}%", 12, MUTED, "middle"))
    return frame(W, H, "GitHub stats", "".join(body), icon_name="code",
                 desc=f"{num(t['contributions'])} contributions, {num(t['commits'])} commits, {num(t['prs'])} pull requests, "
                      f"{num(t['reviews'])} reviews, {num(t['issues'])} issues, grade {rk['level']}")


@design("gh-private", "Public vs private", "github",
        "How much of your work happens in private repositories, as a public and private split.", 400, 200)
def gh_private(d):
    t, W, H = d["totals"], 400, 200
    total, priv, pub = t["contributions"], t["private"], t["public"]
    share = priv / total * 100 if total else 0
    cx, cy = 80, 106
    body = [_donut(cx, cy, 44, 12, [(priv, PURPLE), (pub, GREEN)]),
            text(cx, cy + 6, f"{share:.0f}%", 22, FG, "middle", "700"), text(cx, cy + 22, "private", 11, MUTED, "middle"),
            legend_dot(26, 180, PURPLE, "Private"), legend_dot(90, 180, GREEN, "Public")]
    rows = [("Private contributions", priv, total), ("Private pull requests", t["private_prs"], t["prs"]),
            ("Private commit share", None, None), ("Private repositories", t["repos_private"], t["repos"])]
    x, xr = 164, 378
    for i, (label, a, b) in enumerate(rows):
        y = 66 + i * 32
        body.append(icon("lock", x, y - 10.5, 13, PURPLE) + text(x + 19, y, label, 12, MUTED))
        room = xr - (x + 19 + _tw(label, 12)) - 10
        if a is None:
            share_c = t["private_commit_share"]
            body.append(text(xr, y, f"{share_c:.0f}%", 12.5, FG, "end", "700"))
            frac = share_c / 100
        else:
            tail = f" / {num(b)}"
            fits = _tw(num(a), 12.5, True) + _tw(tail, 11.5) <= room
            body.append(_rich(xr, y, [(num(a), FG, "700")] + ([(tail, MUTED, None, 11.5)] if fits else []), 12.5, "end"))
            frac = a / b if b else 0
        body.append(hbar(x, y + 7, xr - x, 5, frac, PURPLE))
    return frame(W, H, "Public vs private", "".join(body), accent=PURPLE, icon_name="lock", right=f"{num(total)} contributions",
                 desc=f"{share:.0f}% of {num(total)} contributions are private: {num(priv)} private, {num(pub)} public")


@design("gh-prs", "Pull requests", "github",
        "Pull requests opened, merged, open and closed, with merge rate, typical time to merge and the biggest one.", 400, 200)
def gh_prs(d):
    p, W, H = d["prs"], 400, 200
    rate = p["merge_rate"] or 0
    cx, cy = 80, 112
    body = [ring(cx, cy, 46, rate / 100, PURPLE, 9),
            text(cx, cy + 6, f"{rate:.0f}%", 24, FG, "middle", "700"), text(cx, cy + 23, "merge rate", 11, MUTED, "middle")]
    rows = [("pr", MUTED, "Total opened", p["total"]), ("merge", PURPLE, "Merged", p["merged"]),
            ("pr", GREEN, "Still open", p["open"]), ("pr", RED, "Closed without merge", p["closed_unmerged"])]
    x, xr = 164, 378
    body += [_row(x, xr, 66 + i * 22, ic, label, num(v), col) for i, (ic, col, label, v) in enumerate(rows)]
    body.append(f'<line x1="{x}" x2="{xr}" y1="146" y2="146" stroke="{GRID}"/>')
    foot = [(_hours(p["median_merge_hours"]), "median time to merge"), (num(p["biggest_lines"]), "lines in biggest PR")]
    for (v, l), fx, anchor in zip(foot, (x, xr), ("start", "end")):
        body.append(text(fx, 171, v, 15, FG, anchor, "700") + text(fx, 186, l, 10.5, FAINT, anchor))
    return frame(W, H, "Pull requests", "".join(body), accent=PURPLE, icon_name="pr",
                 desc=f"{num(p['total'])} pull requests, {num(p['merged'])} merged ({rate:.0f}%), {num(p['open'])} open")


@design("gh-collab", "Collaboration", "github",
        "Reviews, issues, repositories contributed to, organizations and your followers at a glance.", 400, 200)
def gh_collab(d):
    t, W, H = d["totals"], 400, 200
    cells = [("review", "Code reviews", t["reviews"], f"on {num(t['reviewed_prs'])} pull requests" if t["reviewed_prs"] else None),
             ("issue", "Issues opened", t["issues"], None),
             ("repo", "Contributed to", t["contributed_to"], "repositories"),
             ("globe", "Organizations", t["orgs"], None),
             ("people", "Followers", t["followers"], None),
             ("people", "Following", t["following"], None)]
    body = [_kv(22 + (i % 3) * 126, 74 + (i // 3) * 68, ic, label, num(v), sub) for i, (ic, label, v, sub) in enumerate(cells)]
    return frame(W, H, "Collaboration", "".join(body), accent=BLUE, icon_name="people",
                 desc=", ".join(f"{num(v)} {label.lower()}" for _, label, v, _ in cells))


@design("gh-lines", "Code volume", "github",
        "Lines of code added and removed through your merged pull requests, private ones included.", 400, 200)
def gh_lines(d):
    t, p, W, H = d["totals"], d["prs"], 400, 200
    add, rem, merged = t["lines_added"], t["lines_deleted"], t["prs_merged"]
    top = max(add, rem, 1)
    body = []
    for i, (v, sign, label, col, ic) in enumerate([(add, "+", "lines added", GREEN, "plus"), (rem, "−", "lines removed", RED, "minus")]):
        y = 74 + i * 44
        body.append(text(22, y, sign + num(v), 22, col, weight="700"))
        body.append(icon(ic, 378 - _tw(label, 12) - 17, y - 10.5, 13, col) + text(378, y, label, 12, MUTED, "end"))
        body.append(hbar(22, y + 9, 356, 8, v / top, col))
    foot = [(_signed(add - rem), "net change"), (num((add + rem) / merged) if merged else "-", "lines per merged PR"),
            (num(p["biggest_lines"]), "lines in biggest PR")]
    for x, (v, l) in zip((22, 142, 262), foot):
        body.append(text(x, 168, v, 15, FG, weight="700") + text(x, 183, l, 10.5, FAINT))
    return frame(W, H, "Code volume", "".join(body), accent=GREEN, icon_name="code", right="via merged pull requests",
                 desc=f"{num(add)} lines added and {num(rem)} removed across {num(merged)} merged pull requests")


@design("gh-banner", "Profile banner", "github",
        "A wide header with your avatar, name, bio and four headline numbers.", 820, 150)
def gh_banner(d):
    t, rk, W, H = d["totals"], d["rank"], 820, 150
    cx, cy, r = 60, 94, 34
    if d.get("avatar"):
        href = esc(d["avatar"])
        body = [f'<clipPath id="avatar"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
                f'<image href="{href}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" '
                f'preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar)"/>',
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BORDER}" stroke-width="1.5"/>']
    else:
        body = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GRID}" stroke="{BORDER}" stroke-width="1.5"/>',
                text(cx, cy + 9, initials(d), 24, MUTED, "middle", "700")]
    x, maxw = 114, 336
    name = d.get("name") or d["login"]
    since = f"  ·  on GitHub since {_since(d)}"
    login = _fit("@" + d["login"], 12.5, maxw - _tw(since, 12.5))
    bio = _fit(d.get("bio"), 12, maxw) if d.get("bio") else ""
    y0 = 82 if bio else 90
    body.append(text(x, y0, _fit(name, 21, maxw, True), 21, FG, weight="700"))
    body.append(_rich(x, y0 + 21, [(login, MUTED), (since, FAINT)], 12.5))
    if bio:
        body.append(text(x, y0 + 41, bio, 12, MUTED))
    body.append(f'<line x1="468" x2="468" y1="60" y2="128" stroke="{GRID}"/>')
    stats = [(num(t["contributions"]), "Contributions", f"{num(t['private'])} private", GREEN),
             (num(t["commits"]), "Commits", f"{t['private_commit_share']:.0f}% private", FG),
             (num(t["prs"]), "Pull requests", f"{num(t['prs_merged'])} merged", FG),
             (rk["level"], "Grade", f"Top {rk['top_percent']:g}%", BLUE)]
    widths = [max(_tw(v, 22, True), _tw(l, 12), _tw(s, 11)) for v, l, s, _ in stats]
    for sx, (v, l, s, col) in zip(_spread(widths, 494, 798), stats):
        body.append(text(sx, 92, v, 22, col, weight="700") + text(sx, 110, l, 12, MUTED) + text(sx, 125, s, 11, FAINT))
    return frame(W, H, "GitHub profile", "".join(body), icon_name="people",
                 desc=f"{name} (@{d['login']}), on GitHub since {_since(d)}: {num(t['contributions'])} contributions, "
                      f"{num(t['commits'])} commits, {num(t['prs'])} pull requests, grade {rk['level']}")


@design("gh-grade", "GitHub grade", "github",
        "Your GitHub grade and the six things that drive it, each scored from 0 to 100%.", 400, 230)
def gh_grade(d):
    t, rk, W, H = d["totals"], d["rank"], 400, 230
    parts = _grade_parts(d)
    cx, cy = 80, 112
    body = [ring(cx, cy, 48, 1 - rk["top_percent"] / 100, BLUE, 10),
            text(cx, cy + 12, rk["level"], 34, FG, "middle", "700"),
            text(cx, cy + 82, f"Top {rk['top_percent']:g}%", 13, FG, "middle", "600"),
            text(cx, cy + 98, f"score {rk['score']:g} / 100", 11, FAINT, "middle")]
    x, xr = 166, 378
    for i, (_, label, raw, weight, score) in enumerate(parts):
        y = 66 + i * 26
        body.append(_rich(x, y, [(label, MUTED), (f"  {num(raw)}", FAINT, None, 11)], 12))
        body.append(text(xr - 40, y, f"weight {weight}", 10.5, FAINT, "end"))
        body.append(text(xr, y, f"{score * 100:.0f}%", 12, FG, "end", "600"))
        body.append(hbar(x, y + 6, xr - x, 5, score, BLUE))
    return frame(W, H, "GitHub grade", "".join(body), accent=BLUE, icon_name="target", right="github-readme-stats formula",
                 desc=f"Grade {rk['level']}, top {rk['top_percent']:g}%: "
                      + ", ".join(f"{label} {score * 100:.0f}%" for _, label, _, _, score in parts))


# ---------------------------------------------------------------------------------------------------------------------
# Languages and repositories
