from . import design
from .common import mix
from .theme import fit, GRID, BORDER, FAINT, FG, MUTED, PANEL, TIER, YELLOW, frame, num, text


CUP = ('<path d="M12 7h24v9a12 12 0 0 1-24 0Z" fill="{c}"/>'
       '<path d="M12 9.5H7.5a5 5 0 0 0 5.5 8.5M36 9.5h4.5a5 5 0 0 1-5.5 8.5" fill="none" stroke="{c}" stroke-width="2.6"/>'
       '<rect x="21.5" y="27.5" width="5" height="6" fill="{c}"/>'
       '<rect x="15" y="33.5" width="18" height="5" rx="1.5" fill="{c}"/>')


def value_label(t):
    if t["id"] == "years":
        return f"{t['value']:.1f} yrs"
    if t["id"] == "streak":
        return f"{num(t['value'])} days"
    return num(t["value"])


@design("trophy-grid", "Trophy case", "trophies",
        "Thirteen trophies ranked C to SSS for commits, PRs, reviews, streaks and more, private work included.", 820, 312)
def trophy_grid(d):
    W, H = 820, 312
    trophies = sorted(d["trophies"], key=lambda t: (-t["tier_index"], -t["progress"]))
    body = []
    bw, bh, gap = 104, 112, 8
    rows = [trophies[:7], trophies[7:]]
    for r, row in enumerate(rows):
        x0 = (W - (len(row) * bw + (len(row) - 1) * gap)) / 2
        y = 58 + r * (bh + 12)
        for i, t in enumerate(row):
            x = x0 + i * (bw + gap)
            color = TIER[t["tier"]]
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="none" stroke="{BORDER}"/>')
            body.append(f'<g transform="translate({x + bw / 2 - 20.4:.1f} {y + 12}) scale(.85)">{CUP.format(c=TIER[t["tier"]])}</g>')
            body.append(text(x + 9, y + 19, t["tier"] or "-", 11, color, weight="700"))
            body.append(text(x + bw / 2, y + 70, t["title"], 12, FG, "middle", "600"))
            if t["tier"]:
                body.append(text(x + bw / 2, y + 87, value_label(t), 11, MUTED, "middle"))
            else:
                body.append(text(x + bw / 2, y + 87, f"next at {num(t['next_at'])}", 11, FAINT, "middle"))
            body.append(f'<rect x="{x + 12:.1f}" y="{y + 97}" width="{bw - 24}" height="4" rx="2" fill="{GRID}"/>')
            if t["progress"] > 0:
                body.append(f'<rect x="{x + 12:.1f}" y="{y + 97}" width="{max(4, (bw - 24) * min(1, t["progress"])):.1f}" height="4" rx="2" fill="{color}"/>')
    earned = sum(1 for t in trophies if t["tier"])
    return frame(W, H, "Trophies", "".join(body), accent=YELLOW, icon_name="trophy",
                 right=f"{earned} of {len(trophies)} earned",
                 desc=", ".join(f"{t['title']} {t['tier'] or 'locked'}" for t in trophies))



def ranked(d):
    return sorted(d["trophies"], key=lambda t: (-t["tier_index"], -t["progress"]))



def trophy_box(x, y, w, h, tier, title, value, progress, site=None, site_color=None, cup_scale=0.8):
    """One trophy tile: tier letter, cup in the tier's metal, optional site name, title, value and a progress bar."""
    color = TIER[tier]
    cw = 48 * cup_scale
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="8" fill="{PANEL}" stroke="{BORDER}"/>',
           f'<g transform="translate({x + w / 2 - cw / 2:.1f} {y + 8:.1f}) scale({cup_scale})">{CUP.format(c=TIER[tier])}</g>',
           text(x + 9, y + 19, tier or "-", 11, color, weight="700")]
    ty = y + 10 + 40 * cup_scale + 16
    if site:
        out.append(text(x + w / 2, ty, site, 10.5, site_color or MUTED, "middle"))
        ty += 14
    out.append(text(x + w / 2, ty, fit(title, w - 12, 12), 12, FG, "middle", "600"))
    out.append(text(x + w / 2, ty + 16, value, 11, MUTED if tier else FAINT, "middle"))
    out.append(f'<rect x="{x + 12:.1f}" y="{y + h - 12:.1f}" width="{w - 24}" height="4" rx="2" fill="{GRID}"/>')
    if progress > 0:
        out.append(f'<rect x="{x + 12:.1f}" y="{y + h - 12:.1f}" width="{max(4, (w - 24) * min(1, progress)):.1f}" height="4" rx="2" fill="{color}"/>')
    return "".join(out)


def box_row(items, W, y, h, cup_scale=0.8):
    bw, gap = 104, 8
    x0 = (W - (len(items) * bw + (len(items) - 1) * gap)) / 2
    return "".join(trophy_box(x0 + i * (bw + gap), y, bw, h, *it, cup_scale=cup_scale) for i, it in enumerate(items))


@design("trophy-row", "Top trophies", "trophies",
        "A single compact row of your seven highest trophies, private work included.", 820, 160)
def trophy_row(d):
    W, H = 820, 160
    top = ranked(d)[:7]
    items = [(t["tier"], t["title"], value_label(t) if t["tier"] else f"next at {num(t['next_at'])}", t["progress"]) for t in top]
    earned = sum(1 for t in d["trophies"] if t["tier"])
    return frame(W, H, "Top trophies", box_row(items, W, 52, 96, 0.68), accent=YELLOW, icon_name="trophy",
                 right=f"{earned} of {len(d['trophies'])} earned",
                 desc=", ".join(f"{t['title']} {t['tier'] or 'locked'}" for t in top))


@design("trophy-progress", "Trophy progress", "trophies",
        "Every trophy with its current tier, the next tier and how close you are to it.", 820, 262)
def trophy_progress(d):
    W, H = 820, 262
    rows = ranked(d)
    half = (len(rows) + 1) // 2
    body = []
    for i, t in enumerate(rows):
        col, r = divmod(i, half)
        x, y = 22 + col * 400, 66 + r * 26
        color = TIER[t["tier"]]
        body.append(f'<g transform="translate({x:.1f} {y - 15:.1f}) scale(.42)">{CUP.format(c=TIER[t["tier"]])}</g>')
        body.append(text(x + 26, y, fit(t["title"], 110, 12.5), 12.5, FG, weight="600"))
        nxt = f" to {t['next_tier']}" if t["next_tier"] else ""
        body.append(text(x + 142, y, (t["tier"] or "locked") + nxt, 11.5, color if t["tier"] else FAINT, weight="600"))
        bx, bw = x + 216, 92
        body.append(f'<rect x="{bx}" y="{y - 7}" width="{bw}" height="6" rx="3" fill="{GRID}"/>')
        if t["progress"] > 0:
            body.append(f'<rect x="{bx}" y="{y - 7}" width="{max(6, bw * min(1, t["progress"])):.1f}" height="6" rx="3" fill="{color if t["tier"] else FAINT}"/>')
        goal = "max tier" if t["next_at"] is None else f"{value_label(t)} / {num(t['next_at'])}"
        body.append(text(x + 376, y, goal, 11, MUTED, "end"))
    body.append(f'<line x1="410" x2="410" y1="52" y2="{66 + (half - 1) * 26 + 6}" stroke="{GRID}"/>')
    earned = sum(1 for t in rows if t["tier"])
    return frame(W, H, "Trophy progress", "".join(body), accent=YELLOW, icon_name="trophy",
                 right=f"{earned} of {len(rows)} earned",
                 desc=", ".join(f"{t['title']} {t['tier'] or 'locked'}" for t in rows))


# Coding-site trophies, tiers C, B, A, AA, AAA, S, SS, SSS. Codeforces uses its own rank floors
# (pupil, specialist, expert, ...), LeetCode its contest badges (Knight ~1850, Guardian ~2200).
CP_TROPHIES = [
    ("lc_solved", "LeetCode", "Solver", [100, 250, 500, 750, 1000, 1500, 2000, 3000], "{} solved"),
    ("lc_rating", "LeetCode", "Contender", [1500, 1600, 1700, 1850, 2000, 2200, 2400, 2700], "{} rating"),
    ("cf_rating", "Codeforces", "Rated", [1200, 1400, 1600, 1900, 2100, 2300, 2400, 2600], "{} max rating"),
    ("cf_solved", "Codeforces", "Solver", [100, 250, 500, 750, 1000, 1500, 2000, 3000], "{} solved"),
    ("contests", "Both sites", "Contest veteran", [10, 25, 50, 100, 200, 300, 500, 800], "{} contests"),
    ("solved", "Both sites", "Polymath", [100, 300, 600, 1000, 1500, 2500, 4000, 6000], "{} solved"),
]


def _site(get, d):
    try:
        return get(d)
    except ValueError:
        return None


@design("cp-trophies", "Coding trophies", "trophies",
        "Trophies for LeetCode and Codeforces: problems solved, contest ratings and contests entered.", 820, 178)
def cp_trophies(d):
    from fetch import tier_for  # build.py puts profile-cards/ on sys.path
    from .cp import cf, lc
    lp, fp = _site(lc, d), _site(cf, d)
    if not (lp or fp):
        raise ValueError("no coding-site data this run; keeping the previous card")
    values = {
        "lc_solved": lp and lp["solved"]["all"], "lc_rating": lp and lp["contest"]["rating"],
        "cf_rating": fp and fp["max_rating"], "cf_solved": fp and fp["solved"],
        "contests": (lp["contest"]["attended"] if lp else 0) + (fp["contests"] if fp else 0),
        "solved": (lp["solved"]["all"] if lp else 0) + (fp["solved"] if fp else 0),
    }
    colors = {"LeetCode": "#ffa116", "Codeforces": "#1480c4", "Both sites": MUTED}
    items = []
    for key, site, title, th, fmt in CP_TROPHIES:
        v = values[key]
        if not v:
            continue
        t = tier_for(v, th)
        items.append((t["tier"], title, fmt.format(num(v)), t["progress"], site, colors[site]))
    return frame(820, 178, "Coding trophies", box_row(items, 820, 52, 112, 0.6), icon_name="trophy",
                 right=f"{sum(1 for i in items if i[0])} of {len(items)} earned",
                 desc=", ".join(f"{i[4]} {i[1]} {i[0] or 'locked'}" for i in items))
