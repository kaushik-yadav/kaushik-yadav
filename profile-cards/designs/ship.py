"""Shipping velocity: how much and how steadily you ship (pull requests merged, merge rate, time to merge,
code volume, weekly consistency). What startups look for first. Ten layouts of the same card."""
from datetime import date, timedelta

from . import design
from .common import MONTHS
from .kit import (BLUE, GREEN, PURPLE, RED, SURF, YELLOW, bar, card, chips, columns, header, icon, num, short, stat, text, text_w,
                  tile)
from .theme import GH_LEVELS, ring


def merge_time(h):
    if h is None:
        return "-"
    if h < 1:
        return "< 1 hour"
    if h < 36:
        return f"{h:.0f} hours"
    return f"{h / 24:.1f} days"


def metrics(d):
    p, t = d["prs"], d["totals"]
    months = d["months"][-12:]
    today = date.fromisoformat(d["today"])
    last_year = today - timedelta(364)
    weeks = [w for w in d["weeks"] if len(w["days"]) == 7][-52:]
    prs_12 = sum(m["prs"] for m in months)
    best = max(months, key=lambda m: m["prs"]) if months else {"month": d["today"][:7], "prs": 0}
    return {
        "merged": p["merged"], "opened": p["total"], "rate": p["merge_rate"], "open": p["open"], "closed": p["closed_unmerged"],
        "merge_time": merge_time(p.get("median_merge_hours")), "added": t["lines_added"], "deleted": t["lines_deleted"],
        "avg_size": (t["lines_added"] + t["lines_deleted"]) / max(1, p["merged"]), "biggest": p["biggest_lines"],
        "prs_12": prs_12, "per_week": prs_12 / 52, "commits_12": d["last_year"]["commits"],
        "active_weeks": sum(1 for w in weeks if w["total"]), "weeks": weeks,
        "active_days": sum(1 for iso, c in d["days"] if c and date.fromisoformat(iso) >= last_year),
        "months": months, "best": best,
    }


def month_axis(months, every=2):
    return {i: MONTHS[int(m["month"][5:]) - 1] for i, m in enumerate(months) if i % every == 0}


def _desc(m):
    return (f"{num(m['merged'])} pull requests merged at {m['rate']:g}%, median time to merge {m['merge_time']}, "
            f"{num(m['prs_12'])} pull requests in the last 12 months")


def headline_tiles(x, y, s, m, w=126, h=58, gap=10):
    cells = [("merge", "PRs merged", num(m["merged"]), PURPLE), ("check", "Merge rate", f"{m['rate']:g}%", GREEN),
             ("clock", "Time to merge", m["merge_time"], None), ("code", "Lines shipped", "+" + short(m["added"]), GREEN)]
    return "".join(tile(x + (i % 2) * (w + gap), y + (i // 2) * (h + gap), w, h, s, v, l, c, ic, 20 if len(v) < 8 else 16)
                   for i, (ic, l, v, c) in enumerate(cells))


def overview(d, s, W=820, H=216):
    m = metrics(d)
    body = [header(18, 34, s, "rocket", "Shipping velocity", right="last 12 months", right_x=W - 18, accent=PURPLE)]
    body.append(headline_tiles(18, 54, s, m))
    best_i = max(range(len(m["months"])), key=lambda i: m["months"][i]["prs"]) if m["months"] else None
    body.append(f'<line x1="288" x2="288" y1="56" y2="{H - 22}" stroke="{s["grid"]}"/>')
    body.append(text(330, 66, "Pull requests per month", 11.5, s["sub"], weight="600"))
    body.append(text(W - 18, 66, f"~{m['per_week']:.1f} a week", 11.5, s["fg"], "end", "700"))
    body.append(columns(330, 80, W - 348, 96, s, [x["prs"] for x in m["months"]], PURPLE, month_axis(m["months"]), best_i))
    return body, _desc(m)


@design("ship-overview", "Shipping velocity, overview", "ship",
        "Pull requests merged, merge rate, time to merge and lines shipped, with pull requests per month.", 820, 216)
def ship_overview(d):
    body, desc = overview(d, SURF["dark"])
    return card(820, 216, SURF["dark"], body, "Shipping velocity", desc)


@design("ship-dim", "Shipping velocity, matches coding card", "ship",
        "The overview on the same charcoal surface as the coding-sites card.", 820, 216)
def ship_dim(d):
    body, desc = overview(d, SURF["dim"])
    return card(820, 216, SURF["dim"], body, "Shipping velocity", desc)


@design("ship-clear", "Shipping velocity, transparent", "ship",
        "The overview on a transparent card in the classic grey-and-blue style.", 820, 216)
def ship_clear(d):
    body, desc = overview(d, SURF["clear"])
    return card(820, 216, SURF["clear"], body, "Shipping velocity", desc)


@design("ship-strip", "Shipping velocity, compact strip", "ship",
        "One slim line of shipping numbers: PRs a week, merge rate, time to merge, lines shipped and active weeks.", 820, 104)
def ship_strip(d):
    m, s, W = metrics(d), SURF["dim"], 820
    body = [header(18, 34, s, "rocket", "Shipping velocity", right="last 12 months", right_x=W - 18, accent=PURPLE)]
    cells = [(f"~{m['per_week']:.1f}", "PRs a week", PURPLE), (f"{m['rate']:g}%", "merge rate", GREEN),
             (m["merge_time"], "to merge", None), ("+" + short(m["added"]), "lines shipped", GREEN),
             (f"{m['active_weeks']}/{len(m['weeks'])}", "weeks active", None), (num(m["commits_12"]), "commits", None)]
    x = 18
    for v, l, c in cells:
        body.append(stat(x, 74, s, v, l, c, 19))
        x += max(text_w(v, 19), text_w(l, 11)) + 34
    return card(W, 104, s, body, "Shipping velocity", _desc(m))


@design("ship-cadence", "Shipping velocity, monthly cadence", "ship",
        "Pull requests and commits for each of the last 12 months side by side, with the totals.", 820, 226)
def ship_cadence(d):
    m, s, W, H = metrics(d), SURF["dark"], 820, 226
    body = [header(18, 34, s, "rocket", "Shipping cadence", right="last 12 months", right_x=W - 18, accent=PURPLE)]
    months = m["months"]
    from .theme import nice_ticks
    hi = max([x["prs"] for x in months] + [x["commits"] for x in months] + [1])
    lo, top, step = nice_ticks(0, hi, 3)
    x0, y0, w, h = 52, 64, 560, 118
    pitch = w / max(1, len(months))
    for k in range(round(top / step) + 1):
        yy = y0 + h - k * step / top * h
        body.append(f'<line x1="{x0}" x2="{x0 + w}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{s["grid"]}" stroke-dasharray="{"" if k == 0 else "3 4"}"/>')
        body.append(text(x0 - 6, yy + 3.5, num(k * step), 10, s["faint"], "end"))
    bw = min(12, pitch * 0.3)
    for i, mo in enumerate(months):
        cx = x0 + i * pitch + pitch / 2
        for j, (v, col) in enumerate(((mo["prs"], PURPLE), (mo["commits"], BLUE))):
            if v:
                bh = max(2, v / top * h)
                body.append(f'<rect x="{cx - bw - 1 + j * (bw + 2):.1f}" y="{y0 + h - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')
        if i % 2 == 0:
            body.append(text(cx, y0 + h + 15, MONTHS[int(mo["month"][5:]) - 1], 10, s["faint"], "middle"))
    sx = 650
    body.append(f'<line x1="{sx - 18}" x2="{sx - 18}" y1="56" y2="{H - 20}" stroke="{s["grid"]}"/>')
    body.append(f'<rect x="{sx}" y="62" width="10" height="10" rx="2" fill="{PURPLE}"/>' + text(sx + 16, 71, "Pull requests", 11.5, s["sub"]))
    body.append(text(sx, 98, num(m["prs_12"]), 22, s["fg"], weight="700"))
    body.append(f'<rect x="{sx}" y="118" width="10" height="10" rx="2" fill="{BLUE}"/>' + text(sx + 16, 127, "Commits", 11.5, s["sub"]))
    body.append(text(sx, 154, num(sum(x["commits"] for x in months)), 22, s["fg"], weight="700"))
    bm = m["best"]
    body.append(text(sx, 186, f"Busiest: {MONTHS[int(bm['month'][5:]) - 1]} {bm['month'][:4]}", 11, s["faint"]))
    body.append(text(sx, 202, f"{num(bm['prs'])} pull requests", 11, s["faint"]))
    return card(W, H, s, body, "Shipping cadence", _desc(m))


@design("ship-consistency", "Shipping velocity, consistency", "ship",
        "A 52-week strip showing which weeks you shipped in, with active weeks, active days and daily average.", 400, 216)
def ship_consistency(d):
    m, s, W, H = metrics(d), SURF["dark"], 400, 216
    body = [header(16, 34, s, "calendar", "Consistency", right="last 52 weeks", right_x=W - 16, accent=GREEN)]
    weeks = m["weeks"]
    top = max((w["total"] for w in weeks), default=1) or 1
    cell, gap, cols = 12, 3, 26
    for i, w in enumerate(weeks):
        lvl = 0 if not w["total"] else min(4, 1 + int(3 * w["total"] / top + 0.5))
        x, y = 16 + (i % cols) * (cell + gap), 56 + (i // cols) * (cell + gap)
        body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{GH_LEVELS[lvl] if lvl else s["pill"]}"/>')
    body.append(stat(16, 120, s, f"{m['active_weeks']}/{len(weeks)}", "weeks with contributions", GREEN, 22))
    body.append(stat(210, 120, s, num(m["active_days"]), "active days", None, 22))
    body.append(stat(16, 172, s, f"{d['avg_per_active_day']:g}", "contributions per active day", None, 18))
    body.append(stat(210, 172, s, f"{d['streak']['longest']} days", "longest streak", None, 18))
    return card(W, H, s, body, "Shipping consistency", _desc(m))


@design("ship-hero", "Shipping velocity, big number", "ship",
        "Pull requests merged as the headline, with merge rate, time to merge, lines shipped and weekly pace.", 820, 190)
def ship_hero(d):
    m, s, W = metrics(d), SURF["dim"], 820
    body = [header(18, 34, s, "rocket", "Shipping velocity", right="all time", right_x=W - 18, accent=PURPLE)]
    big = num(m["merged"])
    body.append(icon("merge", 18, 56, 30, PURPLE, 2) + text(58, 86, big, 40, s["fg"], weight="700"))
    body.append(text(58 + text_w(big, 40) + 12, 84, "pull requests merged", 14, s["sub"]))
    items = [(f"{m['rate']:g}% merge rate", GREEN), (f"{m['merge_time']} median to merge", BLUE),
             (f"+{num(m['added'])} / -{num(m['deleted'])} lines", YELLOW), (f"~{m['per_week']:.1f} PRs a week", PURPLE),
             (f"{m['active_weeks']} of {len(m['weeks'])} weeks active", GREEN)]
    body.append(chips(18, 110, s, items, W - 36, size=12))
    body.append(text(18, 166, f"{num(m['opened'])} opened, {num(m['merged'])} merged, {num(m['closed'])} closed without merging, "
                              f"{num(m['open'])} still open", 11.5, s["faint"]))
    return card(W, 190, s, body, "Shipping velocity", _desc(m))


@design("ship-code", "Shipping velocity, code volume", "ship",
        "Lines added and removed through merged pull requests, net change, average PR size and the biggest PR.", 400, 216)
def ship_code(d):
    m, s, W, H = metrics(d), SURF["dark"], 400, 216
    body = [header(16, 34, s, "code", "Code shipped", right="via merged PRs", right_x=W - 16, accent=GREEN)]
    top = max(m["added"], m["deleted"], 1)
    for i, (label, v, col, sign) in enumerate((("Added", m["added"], GREEN, "+"), ("Removed", m["deleted"], RED, "-"))):
        y = 70 + i * 40
        body.append(text(16, y, label, 11.5, s["sub"]) + text(W - 16, y, sign + num(v), 15, col, "end", "700"))
        body.append(bar(16, y + 8, W - 32, 8, v / top, col, s["pill"]))
    cells = [(("+" if m["added"] >= m["deleted"] else "-") + short(abs(m["added"] - m["deleted"])), "net change"),
             (num(round(m["avg_size"])), "lines per PR"), (short(m["biggest"]), "biggest PR")]
    for i, (v, l) in enumerate(cells):
        body.append(stat(16 + i * 128, 172, s, v, l, None, 18))
    return card(W, H, s, body, "Code shipped", _desc(m))


@design("ship-funnel", "Shipping velocity, PR outcomes", "ship",
        "Every pull request you opened and how it ended: merged, closed without merging or still open, with the merge rate.", 400, 216)
def ship_funnel(d):
    m, s, W, H = metrics(d), SURF["dark"], 400, 216
    body = [header(16, 34, s, "pr", "Pull request outcomes", right="all time", right_x=W - 16, accent=PURPLE)]
    body.append(ring(76, 126, 44, m["rate"] / 100, PURPLE, 8, s["pill"]))
    body.append(text(76, 132, f"{m['rate']:.0f}%", 22, s["fg"], "middle", "700") + text(76, 150, "merged", 10.5, s["sub"], "middle"))
    rows = [("Opened", m["opened"], BLUE), ("Merged", m["merged"], PURPLE), ("Closed", m["closed"], RED), ("Open", m["open"], GREEN)]
    top = max(m["opened"], 1)
    for i, (label, v, col) in enumerate(rows):
        y = 70 + i * 34
        body.append(text(150, y, label, 11.5, s["sub"]) + text(W - 16, y, num(v), 12, s["fg"], "end", "700"))
        body.append(bar(150, y + 7, W - 166, 7, v / top, col, s["pill"]))
    body.append(text(16, H - 14, f"Median time to merge: {m['merge_time']}", 10.5, s["faint"]))
    return card(W, H, s, body, "Pull request outcomes", _desc(m))


@design("ship-minimal", "Shipping velocity, minimal", "ship",
        "One plain sentence about how you ship, on a transparent background.", 820, 96)
def ship_minimal(d):
    m, s = metrics(d), SURF["clear"]
    body = [icon("rocket", 12, 16, 18, s["link"], 1.6), text(38, 30, "Shipping velocity", 14, s["link"])]
    body.append(text(12, 60, f"About {m['per_week']:.0f} pull requests a week over the last year: {num(m['merged'])} merged at "
                             f"{m['rate']:g}%, median {m['merge_time']} to merge.", 13, s["fg"]))
    body.append(text(12, 82, f"+{num(m['added'])} lines shipped, active in {m['active_weeks']} of the last {len(m['weeks'])} weeks.",
                     12, s["sub"]))
    return card(820, 96, s, body, "Shipping velocity", _desc(m))



@design("ship-box", "Shipping velocity, half width", "ship",
        "Merged pull requests, merge rate, time to merge and lines changed as plain rows, with pull requests per month.", 400, 236)
def ship_box(d):
    from .theme import BLUE as LINE, FAINT, FG, GRID, MUTED, frame
    from .theme import GREEN as ADD, RED as DEL
    m, W, H = metrics(d), 400, 236
    rows = [("Pull requests merged", num(m["merged"]), FG), ("Merge rate", f"{m['rate']:g}%", FG),
            ("Median time to merge", m["merge_time"], FG)]
    body = []
    for i, (label, value, col) in enumerate(rows):
        y = 72 + i * 26
        body.append(text(18, y, label, 12.5, MUTED) + text(W - 18, y, value, 13, col, "end", "600"))
        body.append(f'<line x1="18" x2="{W - 18}" y1="{y + 9}" y2="{y + 9}" stroke="{GRID}"/>')
    y = 72 + 3 * 26
    body.append(text(18, y, "Lines added / removed", 12.5, MUTED))
    removed = "-" + num(m["deleted"])
    body.append(text(W - 18, y, removed, 13, DEL, "end", "600"))
    body.append(text(W - 18 - text_w(removed, 13) - 10, y, "+" + num(m["added"]), 13, ADD, "end", "600"))
    vals = [x["prs"] for x in m["months"]]
    top = max(vals) or 1
    body.append(text(18, 178, "Pull requests per month", 11, FAINT))
    bx, bw, base = 18, (W - 36) / max(1, len(vals)), 216
    for i, v in enumerate(vals):
        bh = max(1.5, 30 * v / top) if v else 1.5
        body.append(f'<rect x="{bx + i * bw + 2:.1f}" y="{base - bh:.1f}" width="{bw - 4:.1f}" height="{bh:.1f}" rx="1.5" '
                    f'fill="{LINE if v else GRID}"/>')
    if m["months"]:
        first, last = m["months"][0]["month"], m["months"][-1]["month"]
        body.append(text(18, 230, f"{MONTHS[int(first[5:]) - 1]} {first[:4]}", 10, FAINT) +
                    text(W - 18, 230, f"{MONTHS[int(last[5:]) - 1]} {last[:4]}", 10, FAINT, "end"))
    return frame(W, H, "Shipping velocity", "".join(body), icon_name="merge", right="all time", desc=_desc(m))
