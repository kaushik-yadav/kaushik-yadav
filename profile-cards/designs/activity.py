"""Activity and timeline cards: the contribution calendar, recent days, months, years, streaks, habits and milestones.
Every number comes from the stats dict (private work included); nothing about the user is hard-coded here."""
import math
from datetime import date, timedelta

from . import design
from .common import MONTHS, WEEKDAYS, arc, esc, mix, nice_date, svg
from .theme import (NEUTRAL, PANEL, BG, BLUE, BORDER, FAINT, FG, GH_LEVELS, GREEN, GRID, MUTED, ORANGE, PURPLE, TEAL, YELLOW,
                    frame, legend_dot, icon, monotone, nice_ticks, num, ring, text, updated)

DASH = "–"
KIND_COLOR = {"join": BLUE, "first": TEAL, "commit": GREEN, "pr": PURPLE, "streak": ORANGE, "peak": YELLOW}


# ---------------------------------------------------------------- small helpers

def _day(iso):
    return date.fromisoformat(iso)


def _dm(d, year=False):
    return f"{d.day} {MONTHS[d.month - 1]}" + (f" {d.year}" if year else "")


def _span(a, b, year=True):
    """'5 Jan - 17 Jan 2026'; a short year form when the range crosses New Year."""
    if a == b:
        return _dm(a, year)
    if a.year != b.year:
        return f"{_dm(a)} '{a.year % 100:02d} {DASH} {_dm(b)} '{b.year % 100:02d}"
    return f"{_dm(a)} {DASH} {_dm(b, year)}"


def _ampm(h):
    return f"{h % 12 or 12} {'am' if h < 12 else 'pm'}"


def _tw(s, size, bold=False):
    """Rough rendered width of a string in the card font."""
    return len(str(s)) * size * (0.56 if bold else 0.52)


def _ticks(vmax, n=3):
    """Round axis top and step from nice_ticks, kept to whole numbers (counts are never fractional)."""
    top = max(vmax, 1)
    _, hi, step = nice_ticks(0, top, n)
    if step != int(step):
        step = math.ceil(step)
        hi = math.ceil(top / step) * step
    return hi, int(step)


def _grid(x, y, w, h, hi, step):
    """Horizontal gridlines with round-number labels on the left, like GitHub's own graphs."""
    out = []
    for k in range(round(hi / step) + 1):
        v = step * k
        yy = y + h - v / hi * h
        dash = "" if k == 0 else ' stroke-dasharray="3 4"'
        out.append(f'<line x1="{x}" x2="{x + w}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRID}"{dash}/>')
        out.append(text(x - 8, yy + 4, num(v), 10.5, FAINT, "end"))
    return "".join(out)


def _bar(x, y, w, h, fill):
    """Vertical bar with rounded top corners, sitting on y + h."""
    if h <= 0:
        return ""
    r = min(2.5, w / 2, h)
    return (f'<path d="M{x:.1f},{y + h:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}H{x + w - r:.1f}'
            f'Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f}V{y + h:.1f}Z" fill="{fill}"/>')


def _vline(x, y0, y1, color=GRID):
    return f'<line x1="{x}" x2="{x}" y1="{y0}" y2="{y1}" stroke="{color}"/>'


def _row(x, x2, y, label, value, sub=None):
    """Side-panel row: muted label on the left, bold value on the right, optional faint line under it."""
    out = text(x, y, label, 12, MUTED) + text(x2, y, value, 12, FG, "end", "600")
    return out + (text(x, y + 16, sub, 11, FAINT) if sub else "")


# ---------------------------------------------------------------- 1. calendar heatmap

@design("act-heatmap", "Contribution calendar", "activity",
        "A GitHub-style calendar of daily contributions over the last year, private work included.", 820, 200)
def act_heatmap(d):
    W, H = 820, 200
    counts = {iso: c for iso, c in d["days"]}
    end = _day(d["days"][-1][0]) if d["days"] else _day(d["today"])
    start = end - timedelta(364)
    sunday = start - timedelta((start.weekday() + 1) % 7)
    vals = {start + timedelta(i): counts.get((start + timedelta(i)).isoformat(), 0) for i in range(365)}
    nz = sorted(v for v in vals.values() if v > 0)
    qs = [nz[len(nz) * k // 4] for k in (1, 2, 3)] if nz else [0, 0, 0]

    P, S, gx, gy = 11, 9, 52, 74
    cells = {k: [] for k in range(5)}
    for day, v in vals.items():
        lvl = 0 if v <= 0 else 1 + sum(v > q for q in qs)
        c, r = (day - sunday).days // 7, (day.weekday() + 1) % 7
        cells[lvl].append(f'<rect x="{gx + c * P}" y="{gy + r * P}" width="{S}" height="{S}" rx="2"/>')
    body = [f'<g fill="{GH_LEVELS[k]}">{"".join(v)}</g>' for k, v in cells.items() if v]
    ncol = (end - sunday).days // 7 + 1
    gend = gx + (ncol - 1) * P + S

    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body.append(text(gx - 7, gy + r * P + 8, lab, 10.5, FAINT, "end"))
    marks, prev = [], None
    for c in range(ncol):
        d0 = max(sunday + timedelta(7 * c), start)
        if (d0.year, d0.month) != prev:
            prev = (d0.year, d0.month)
            marks.append((c, d0.month))
    marks = [m for i, m in enumerate(marks) if i + 1 == len(marks) or marks[i + 1][0] - m[0] >= 3]
    for c, m in marks:
        body.append(text(gx + c * P, gy - 9, MONTHS[m - 1], 10.5, FAINT))

    ly = 182
    sx = gend - 34 - (4 * P + S)
    body.append(text(sx - 6, ly, "Less", 10.5, FAINT, "end"))
    for k in range(5):
        body.append(f'<rect x="{sx + k * P}" y="{ly - 9}" width="{S}" height="{S}" rx="2" fill="{GH_LEVELS[k]}"/>')
    body.append(text(gend, ly, "More", 10.5, FAINT, "end"))
    body.append(text(22, ly, f"Updated {updated(d)}", 11, FAINT))

    total = sum(vals.values())
    active = sum(1 for v in vals.values() if v)
    bday, bn = max(vals.items(), key=lambda kv: (kv[1], kv[0]))
    sx2, ex = gend + 36, W - 22
    body.append(_vline(gend + 18, 60, 186))
    body += [text(sx2, 70, "Last 12 months", 12, MUTED), text(sx2, 98, num(total), 26, GREEN, weight="700"),
             text(sx2, 114, "contributions", 11, FAINT),
             _row(sx2, ex, 144, "Active days", num(active)),
             _row(sx2, ex, 168, "Best day", num(bn) if bn else "-", nice_date(bday.isoformat()) if bn else "no activity yet")]
    return frame(W, H, "Contribution calendar", "".join(body), icon_name="calendar",
                 right="last 12 months",
                 desc=f"{num(total)} contributions on {num(active)} days in the last 12 months")


# ---------------------------------------------------------------- 2. last 30 days


# ---------------------------------------------------------------- 3. monthly bars

@design("act-monthly", "Monthly contributions", "activity",
        "Contributions per month as bars, with the best month highlighted and the monthly average marked.", 820, 230)
def act_monthly(d):
    W, H = 820, 230
    months = d["months"][-24:]
    vals = [m["contributions"] for m in months]
    n = len(vals)
    x, y, w, h = 58, 64, 690, 116
    hi, step = _ticks(max(vals, default=0), 3)
    body = [_grid(x, y, w, h, hi, step)]
    pitch = w / max(1, n)
    bw = min(pitch * 0.62, 30)
    best = max(range(n), key=lambda i: (vals[i], i)) if n else None
    dim = mix(GREEN, NEUTRAL, 0.45)
    jan = [i for i, m in enumerate(months) if m["month"].endswith("-01")]
    for i, m in enumerate(months):
        cx = x + pitch * (i + 0.5)
        bh = vals[i] / hi * h
        body.append(_bar(cx - bw / 2, y + h - bh, bw, bh, GREEN if i == best and vals[i] else dim))
        yr, mo = int(m["month"][:4]), int(m["month"][5:])
        body.append(text(cx, y + h + 16, MONTHS[mo - 1], 10.5, FG if i == best else FAINT, "middle"))
        if mo == 1 or (i == 0 and not any(j < 2 for j in jan)):
            body.append(text(cx, y + h + 32, str(yr), 11, MUTED, "middle", "600"))
    if best is not None and vals[best]:
        cx = x + pitch * (best + 0.5)
        body.append(text(cx, y + h - vals[best] / hi * h - 7, num(vals[best]), 11, FG, "middle", "600"))
    total = sum(vals)
    if n and total:
        avg = total / n
        ay = y + h - avg / hi * h
        body.append(f'<line x1="{x}" x2="{x + w}" y1="{ay:.1f}" y2="{ay:.1f}" stroke="{MUTED}" stroke-dasharray="5 4" opacity=".8"/>')
        body.append(text(x + w + 6, ay - 2, "avg", 10.5, MUTED))
        body.append(text(x + w + 6, ay + 11, num(avg), 10.5, MUTED, weight="600"))
    span = "month" if n == 1 else f"{n} months"
    return frame(W, H, "Monthly contributions", "".join(body), icon_name="chart",
                 right=f"{num(total)} in the last {span}",
                 desc=f"{num(total)} contributions in the last {span}" + (f", best {months[best]['month']} with {vals[best]}" if n else ""))


# ---------------------------------------------------------------- 4. year by year

@design("act-yearly", "Year by year", "activity",
        "Contributions per calendar year, split into private and public work.", 400, 220)
def act_yearly(d):
    W, H = 400, 220
    years = d["years"][-6:]
    top = max((y["contributions"] for y in years), default=0) or 1
    n = max(1, len(years))
    pitch = min(27, 124 / n)
    bx, bw = 68, 246
    body = []
    for i, yr in enumerate(years):
        cy = 58 + pitch * (i + 0.5) + (124 - pitch * n) / 2
        tot = yr["contributions"]
        priv = min(tot, yr.get("private", 0))
        body.append(text(22, cy + 4.5, str(yr["year"]), 12.5, FG, weight="600"))
        body.append(f'<rect x="{bx}" y="{cy - 5:.1f}" width="{bw}" height="10" rx="5" fill="{GRID}"/>')
        full = max(10, bw * tot / top) if tot else 0
        if full:
            pw = full * priv / tot
            body.append(f'<clipPath id="yr{i}"><rect x="{bx}" y="{cy - 5:.1f}" width="{full:.1f}" height="10" rx="5"/></clipPath>'
                        f'<g clip-path="url(#yr{i})">'
                        f'<rect x="{bx}" y="{cy - 5:.1f}" width="{pw:.1f}" height="10" fill="{PURPLE}"/>'
                        f'<rect x="{bx + pw:.1f}" y="{cy - 5:.1f}" width="{full - pw:.1f}" height="10" fill="{GREEN}"/></g>')
        body.append(text(W - 22, cy + 4.5, num(tot), 12.5, FG, "end", "600"))
    t = d["totals"]
    body.append(legend_dot(22, 199, PURPLE, "Private", num(t["private"])))
    body.append(legend_dot(22 + 64 + _tw(num(t["private"]), 11.5) + 22, 199, GREEN, "Public", num(t["public"])))
    pct = t["private"] / max(1, t["contributions"]) * 100
    return frame(W, H, "Year by year", "".join(body), icon_name="calendar", accent=PURPLE,
                 right=f"{pct:.0f}% private",
                 desc=", ".join(f"{y['year']}: {y['contributions']}" for y in years))


# ---------------------------------------------------------------- 5. streaks

@design("act-streak", "Streaks", "activity",
        "Total contributions, current streak and longest streak in three ruled columns, each with its dates.", 400, 200)
def act_streak(d):
    W, H = 400, 200
    s, t = d["streak"], d["totals"]
    cur, longest = s["current"], s["longest"]
    days = d["days"]
    if cur > 0 and days:
        last = _day(days[-1][0])
        end = last if days[-1][1] else last - timedelta(1)
        cur_range = _span(end - timedelta(cur - 1), end, year=False)
    else:
        cur_range = "no active streak"
    if longest and s.get("longest_start") and s.get("longest_end"):
        long_range = _span(_day(s["longest_start"]), _day(s["longest_end"]))
    else:
        long_range = "no streak yet"
    cols = [("Total", num(t["contributions"]), "contributions", f"since {_dm(_day(d['joined']), year=True)}", FG),
            ("Current streak", num(cur), "day" if cur == 1 else "days", cur_range, ORANGE if cur > 0 else FG),
            ("Longest streak", num(longest), "day" if longest == 1 else "days", long_range, FG)]
    x0, x1 = 18, W - 18
    cw = (x1 - x0) / 3
    body = [f'<line x1="{x0}" x2="{x1}" y1="52" y2="52" stroke="{GRID}"/>', f'<line x1="{x0}" x2="{x1}" y1="182" y2="182" stroke="{GRID}"/>']
    for i in (1, 2):
        body.append(f'<line x1="{x0 + i * cw:.1f}" x2="{x0 + i * cw:.1f}" y1="64" y2="170" stroke="{GRID}"/>')
    for i, (label, value, unit, sub, col) in enumerate(cols):
        cx = x0 + cw * i + cw / 2
        body.append(text(cx, 78, label, 12, MUTED, "middle"))
        body.append(text(cx, 118, value, 28, col, "middle", "600"))
        body.append(text(cx, 137, unit, 12, MUTED, "middle"))
        body.append(text(cx, 162, sub, 10.5, FAINT, "middle"))
    return frame(W, H, "Streaks", "".join(body), icon_name="flame",
                 desc=f"{num(t['contributions'])} contributions, current streak {cur} days, longest {longest} days")


# ---------------------------------------------------------------- 6. weekdays

@design("act-weekday", "Busiest days", "activity",
        "Contributions by day of the week with the busiest day highlighted and the weekend share.", 400, 210)
def act_weekday(d):
    W, H = 400, 210
    vals = list(d["weekday"])[:7]
    x, y, w, h = 52, 62, 326, 108
    hi, step = _ticks(max(vals, default=0), 3)
    body = [_grid(x, y, w, h, hi, step)]
    pitch = w / 7
    bw = 26
    best = max(range(7), key=lambda i: vals[i]) if any(vals) else None
    dim = mix(GREEN, NEUTRAL, 0.45)
    for i, v in enumerate(vals):
        cx = x + pitch * (i + 0.5)
        bh = v / hi * h
        body.append(_bar(cx - bw / 2, y + h - bh, bw, bh, GREEN if i == best else dim))
        body.append(text(cx, y + h + 18, WEEKDAYS[i], 11, FG if i == best else MUTED, "middle", "600" if i == best else None))
        if i == best:
            body.append(text(cx, y + h - bh - 7, num(v), 11, FG, "middle", "600"))
    wk = d.get("habits", {}).get("weekend_pct", 0)
    return frame(W, H, "Busiest days", "".join(body), icon_name="calendar",
                 right=f"{wk:g}% of commits on weekends",
                 desc=(f"Busiest day {WEEKDAYS[best]} with {vals[best]} contributions; " if best is not None else "")
                 + f"{wk:g}% of commits on weekends")


# ---------------------------------------------------------------- 7. hours

NIGHT = (22, 23, 0, 1, 2, 3)  # the hours habits.night_owl_pct counts


@design("act-hours", "Commit hours", "activity",
        "Commits by hour of the day in your time zone, with night hours shaded and the peak hour marked.", 400, 210)
def act_hours(d):
    W, H = 400, 210
    vals = list(d["hours"])[:24]
    x, y, w, h = 48, 66, 330, 90
    hi, step = _ticks(max(vals, default=0), 2)
    body = [_grid(x, y, w, h, hi, step)]
    pitch = w / 24
    bw = pitch * 0.64
    hb = d.get("habits", {})
    peak = hb.get("peak_hour", max(range(24), key=lambda i: vals[i])) if any(vals) else None
    day_c, night_c = mix(BLUE, NEUTRAL, 0.2), mix(BLUE, NEUTRAL, 0.6)
    for i, v in enumerate(vals):
        cx = x + pitch * (i + 0.5)
        bh = v / hi * h
        col = BLUE if i == peak else (night_c if i in NIGHT else day_c)
        body.append(_bar(cx - bw / 2, y + h - bh, bw, bh, col))
        if i % 6 == 0:
            body.append(text(cx, y + h + 17, _ampm(i), 10.5, FAINT, "middle"))
    if peak is not None:
        cx = x + pitch * (peak + 0.5)
        lab = _ampm(peak)
        half = _tw(lab, 11, True) / 2
        tx = min(max(cx, x + half), W - 22 - half)
        body.append(text(tx, y + h - vals[peak] / hi * h - 7, lab, 11, FG, "middle", "600"))
    off = d.get("utc_offset", 0)
    tz = "IST" if off == 5.5 else (f"UTC{off:+g}" if off else "UTC")
    body.append(f'<rect x="22" y="{H - 25}" width="10" height="10" rx="2" fill="{night_c}"/>')
    body.append(text(38, H - 16, f"10 pm {DASH} 4 am: {hb.get('night_owl_pct', 0):g}% of commits", 11, MUTED))
    return frame(W, H, "Commit hours", "".join(body), icon_name="clock", accent=BLUE,
                 right=f"peak {_ampm(peak)} {tz}" if peak is not None else f"times in {tz}",
                 desc=f"Most commits at {_ampm(peak) if peak is not None else '-'} {tz}; "
                      f"{hb.get('night_owl_pct', 0):g}% of commits between 10 pm and 4 am")


# ---------------------------------------------------------------- 8. milestones

@design("act-milestones", "Milestones", "activity",
        "A timeline of firsts and records from the day you joined GitHub until today.", 820, 200)
def act_milestones(d):
    W, H = 820, 200
    t0, t1 = _day(d["joined"]), _day(d["today"])
    X0, X1, L = 34, 748, 118
    span = max(1, (t1 - t0).days)
    px = (lambda day: X0 + (X1 - X0) * min(max((day - t0).days, 0), span) / span)

    ms, seen = [], set()
    for m in sorted(d.get("milestones", []), key=lambda m: m["date"]):
        if m["date"] not in seen:  # one dot per day (joining and the first contribution often share a date)
            seen.add(m["date"])
            ms.append(m)

    # Label blocks sit in four bands: near/far above the line and near/far below it.
    BANDS = {"an": L - 36, "af": L - 66, "bn": L + 10, "bf": L + 40}
    placed = {k: [] for k in BANDS}  # band -> [(x0, x1, stem_x)]

    def fits(band, x0, x1, sx):
        if any(x0 < b1 + 14 and x1 > b0 - 14 for b0, b1, _ in placed[band]):
            return False
        side, tier = band[0], band[1]
        other = placed[side + ("f" if tier == "n" else "n")]
        if tier == "n":
            return not any(x0 - 6 <= s <= x1 + 6 for _, _, s in other)
        return not any(b0 - 6 <= sx <= b1 + 6 for b0, b1, _ in other)

    shown = []
    for i, m in enumerate(ms):
        day = _day(m["date"])
        x = px(day)
        dl = nice_date(m["date"])
        bwid = max(_tw(m["label"], 11.5), _tw(dl, 10.5))
        x0 = min(max(x - bwid / 2, 22), W - 22 - bwid)
        order = ["an", "af", "bn", "bf"] if len(shown) % 2 == 0 else ["bn", "bf", "an", "af"]
        band = next((b for b in order if fits(b, x0, x0 + bwid, x)), None)
        if band is None:
            continue  # thinned: no free slot without overlapping a neighbour
        placed[band].append((x0, x0 + bwid, x))
        shown.append((m, x, x0, bwid, band))

    body = [f'<line x1="{X0}" x2="{X1}" y1="{L}" y2="{L}" stroke="{BORDER}" stroke-width="2" stroke-linecap="round"/>']
    for yr in range(t0.year + 1, t1.year + 1):
        x = px(date(yr, 1, 1))
        half = _tw(yr, 10.5) / 2 + 3
        if all(abs(x - s[1]) > half + 9 for s in shown) and X0 + half < x < X1 - half:
            body.append(f'<rect x="{x - half:.1f}" y="{L - 7}" width="{2 * half:.1f}" height="14" fill="{BG}"/>')
            body.append(text(x, L + 4, str(yr), 10.5, FAINT, "middle"))
    body.append(f'<circle cx="{X1}" cy="{L}" r="4" fill="{MUTED}"/>')
    body.append(text(X1 + 10, L + 4, "Today", 11, MUTED))
    for m, x, x0, bwid, band in shown:
        top = BANDS[band]
        col = KIND_COLOR.get(m["kind"], MUTED)
        if band[0] == "a":
            body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top + 30}" y2="{L - 6}" stroke="{BORDER}"/>')
        else:
            body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{L + 6}" y2="{top - 2}" stroke="{BORDER}"/>')
        cx = x0 + bwid / 2
        body.append(text(cx, top + 11, m["label"], 11.5, FG, "middle"))
        body.append(text(cx, top + 25, nice_date(m["date"]), 10.5, FAINT, "middle"))
    for m, x, *_ in shown:
        body.append(f'<circle cx="{x:.1f}" cy="{L}" r="5.5" fill="{KIND_COLOR.get(m["kind"], MUTED)}" stroke="{BG}" stroke-width="2.5"/>')
    return frame(W, H, "Milestones", "".join(body), icon_name="flag", accent=YELLOW,
                 right=f"since {nice_date(d['joined'])}",
                 desc="; ".join(f"{m['label']} ({nice_date(m['date'])})" for m, *_ in shown))


# ---------------------------------------------------------------- 9. contribution types per month

TYPES = [("commits", "Commits", GREEN), ("prs", "Pull requests", PURPLE), ("reviews", "Code reviews", BLUE),
         ("issues", "Issues", ORANGE), ("other", "Other", FAINT)]


def _split(row):
    parts = {k: row.get(k, 0) for k, _, _ in TYPES[:-1]}
    parts["other"] = max(0, row.get("contributions", 0) - sum(parts.values()))
    return parts


@design("act-types", "What you ship each month", "activity",
        "The last 12 months as stacked bars of commits, pull requests, reviews, issues and other contributions.", 820, 230)
def act_types(d):
    W, H = 820, 230
    months = d["months"][-12:]
    rows = [_split(m) for m in months]
    sums = [sum(r.values()) for r in rows]
    n = len(rows)
    x, y, w, h = 58, 66, 520, 110
    hi, step = _ticks(max(sums, default=0), 3)
    body = [_grid(x, y, w, h, hi, step)]
    pitch = w / max(1, n)
    bw = min(pitch * 0.6, 30)
    for i, (m, r) in enumerate(zip(months, rows)):
        cx = x + pitch * (i + 0.5)
        base = y + h
        segs = [(r[k] / hi * h, c) for k, _, c in TYPES if r[k] > 0]
        for j, (sh, c) in enumerate(segs):
            if j == len(segs) - 1:
                body.append(_bar(cx - bw / 2, base - sh, bw, sh, c))
            else:
                body.append(f'<rect x="{cx - bw / 2:.1f}" y="{base - sh:.1f}" width="{bw:.1f}" height="{sh:.1f}" fill="{c}"/>')
            base -= sh
        if sums[i]:
            body.append(text(cx, base - 6, num(sums[i]), 10.5, MUTED, "middle"))
        yr, mo = int(m["month"][:4]), int(m["month"][5:])
        body.append(text(cx, y + h + 17, MONTHS[mo - 1], 10.5, FAINT, "middle"))
        if mo == 1 or i == 0:
            body.append(text(cx, y + h + 33, str(yr), 11, MUTED, "middle", "600"))

    t = d["totals"]
    alltime = _split(t)
    sx, ex = 624, W - 22
    body.append(_vline(604, 66, 212))
    body.append(text(sx, 80, "All time", 12, MUTED))
    body.append(text(ex, 80, num(t["contributions"]), 12, FG, "end", "600"))
    for j, (k, label, c) in enumerate(TYPES):
        ry = 108 + j * 23
        body.append(f'<rect x="{sx}" y="{ry - 9}" width="10" height="10" rx="2" fill="{c}"/>')
        body.append(text(sx + 18, ry, label, 12, FG))
        body.append(text(ex, ry, num(alltime[k]), 12, MUTED, "end", "600"))
    return frame(W, H, "What you ship each month", "".join(body), icon_name="commit",
                 right="last 12 months",
                 desc=", ".join(f"{label} {num(alltime[k])}" for k, label, _ in TYPES) + " all time")


# ---- the activity graph in the design of github-readme-activity-graph (theme react-dark, hide_border) ----
AG = {"bg": "#0d1117", "color": "#5bcdec", "line": "#5bcdec", "point": "#ffffff", "area": "#5bcdec"}
AG_FONT = "'Segoe UI', Ubuntu, sans-serif"


def activity_graph(d, labels, values, *, area=False, x_title="Days", W=820, H=300):
    """Line chart laid out like the original Chartist card: centred title, dashed grid, labelled axes."""
    from .theme import monotone, nice_ticks
    c = AG["color"]
    x0, x1, y0, y1 = 78, W - 36, 64, H - 62
    lo, hi, step = nice_ticks(0, max(values) or 1, 5)
    if step != int(step):  # whole-number ticks only, like the original card's onlyInteger axis
        step = math.ceil(step)
        hi = math.ceil((max(values) or 1) / step) * step
    n = len(values)
    px = (lambda i: x0 + (x1 - x0) * i / max(1, n - 1))
    py = (lambda v: y1 - (v - lo) / ((hi - lo) or 1) * (y1 - y0))
    out = [f'<rect width="{W}" height="{H}" rx="6" fill="{AG["bg"]}"/>',
           f'<text x="{W / 2}" y="38" text-anchor="middle" font-family="{AG_FONT}" font-size="19" font-weight="600" fill="{c}">'
           f"{esc(d['name'])}&#39;s Contribution Graph</text>"]
    grid = f'stroke="{c}" stroke-opacity=".3" stroke-dasharray="2" stroke-width="1"'
    for k in range(round((hi - lo) / step) + 1):
        v = lo + k * step
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{py(v):.1f}" y2="{py(v):.1f}" {grid}/>')
        out.append(f'<text x="{x0 - 10}" y="{py(v) + 4:.1f}" text-anchor="end" font-family="{AG_FONT}" font-size="12" font-weight="600" fill="{c}">{num(v)}</text>')
    for i, lab in enumerate(labels):
        if lab is None:
            continue
        out.append(f'<line x1="{px(i):.1f}" x2="{px(i):.1f}" y1="{y0}" y2="{y1}" {grid}/>')
        out.append(f'<text x="{px(i):.1f}" y="{y1 + 18}" text-anchor="middle" font-family="{AG_FONT}" font-size="12" font-weight="600" fill="{c}">{esc(lab)}</text>')
    pts = [(px(i), py(v)) for i, v in enumerate(values)]
    line = monotone(pts)
    if area:
        out.append(f'<path d="{line} L{pts[-1][0]:.1f},{y1} L{pts[0][0]:.1f},{y1} Z" fill="{AG["area"]}" fill-opacity=".1"/>')
    out.append(f'<path d="{line}" fill="none" stroke="{AG["line"]}" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append(f'<g fill="{AG["point"]}">' + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3.6"/>' for a, b in pts) + "</g>")
    out.append(f'<text x="18" y="{(y0 + y1) / 2:.1f}" transform="rotate(-90 18 {(y0 + y1) / 2:.1f})" text-anchor="middle" '
               f'font-family="{AG_FONT}" font-size="13" font-weight="600" fill="{c}">Contributions</text>')
    out.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{H - 16}" text-anchor="middle" font-family="{AG_FONT}" font-size="13" '
               f'font-weight="600" fill="{c}">{x_title}</text>')
    return out


def _last_days(d, n=31):
    return d["days"][-n:]


@design("act-graph", "Contribution graph (31 days)", "activity",
        "Daily contributions for the last 31 days, private work included, in the style of the classic activity-graph card.", 820, 300)
def act_graph(d):
    days = _last_days(d)
    body = activity_graph(d, [str(int(iso[8:])) for iso, _ in days], [c for _, c in days])
    return svg(820, 300, "".join(body), f"{d['name']}'s contribution graph", f"{sum(c for _, c in days)} contributions in the last 31 days")


@design("act-graph-area", "Contribution graph with area", "activity",
        "The same 31-day contribution graph with the area under the line filled, as the original card's area option did.", 820, 300)
def act_graph_area(d):
    days = _last_days(d)
    body = activity_graph(d, [str(int(iso[8:])) for iso, _ in days], [c for _, c in days], area=True)
    return svg(820, 300, "".join(body), f"{d['name']}'s contribution graph", f"{sum(c for _, c in days)} contributions in the last 31 days")


@design("act-graph-year", "Contribution graph (12 months)", "activity",
        "Weekly contributions for the last 12 months in the classic activity-graph style, private work included.", 820, 300)
def act_graph_year(d):
    weeks = d["weeks"]
    if weeks and len(weeks[-1]["days"]) < 7:
        weeks = weeks[:-1]
    weeks = weeks[-52:]
    labels, seen = [], None
    for w in weeks:
        m = w["start"][:7]
        labels.append(MONTHS[int(m[5:]) - 1] if m != seen else None)
        seen = m
    labels[0] = None
    body = activity_graph(d, labels, [w["total"] for w in weeks], area=True, x_title="Weeks")
    return svg(820, 300, "".join(body), f"{d['name']}'s contribution graph", f"{sum(w['total'] for w in weeks)} contributions in the last 12 months")
