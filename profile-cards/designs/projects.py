"""Featured projects: the public repositories listed under "featured" in config.json (or your best public ones),
with description, language, stars and last update. What recruiters open first. Ten layouts of the same card."""
from datetime import date

from . import design
from .common import MONTHS
from .kit import SURF, YELLOW, card, chip, clip, header, icon, num, panel, text, text_w


def projects(d, n=4):
    pub = {r["name"]: r for r in d.get("public_repos") or []}
    picked = [pub[name] for name in d.get("featured") or [] if name in pub]
    if len(picked) < n:
        rest = sorted((r for r in pub.values() if r not in picked and not r.get("archived")),
                      key=lambda r: (bool(r.get("description")), r.get("stars") or 0, r.get("pushed") or ""), reverse=True)
        picked += rest[: n - len(picked)]
    if not picked:
        raise ValueError("no public repositories to feature")
    return picked[:n]


def updated(r):
    if not r.get("pushed"):
        return ""
    dt = date.fromisoformat(r["pushed"][:10])
    return f"updated {MONTHS[dt.month - 1]} {dt.year}"


def wrap(s, width, size, lines):
    """Greedy word wrap into at most `lines` lines; the last one gets an ellipsis if text remains."""
    words, out, cur = (s or "").split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, size) <= width:
            cur = trial
            continue
        out.append(cur)
        cur = wd
        if len(out) == lines:
            break
    if cur and len(out) < lines:
        out.append(cur)
    used = sum(len(x.split()) for x in out)
    if used < len(words) and out:
        out[-1] = clip(out[-1] + " …", width, size) if text_w(out[-1] + " …", size) > width else out[-1] + " …"
    return out


def desc_lines(x, y, s, r, width, size=12, lines=2, gap=17):
    text_ = r.get("description") or "No description yet"
    col = s["sub"] if r.get("description") else s["faint"]
    return "".join(text(x, y + i * gap, ln, size, col) for i, ln in enumerate(wrap(text_, width, size, lines)))


def meta(x, y, s, r, size=11):
    out, cx = [], x
    if r.get("language"):
        out.append(f'<circle cx="{cx + 5}" cy="{y - 4}" r="5" fill="{r.get("color") or s["faint"]}"/>' + text(cx + 14, y, r["language"], size, s["sub"]))
        cx += 14 + text_w(r["language"], size) + 14
    out.append(icon("star", cx, y - 11, 12, YELLOW, 1.4) + text(cx + 16, y, num(r.get("stars") or 0), size, s["sub"]))
    cx += 16 + text_w(num(r.get("stars") or 0), size) + 14
    if r.get("forks"):
        out.append(icon("fork", cx, y - 11, 12, s["sub"], 1.4) + text(cx + 16, y, num(r["forks"]), size, s["sub"]))
        cx += 16 + text_w(num(r["forks"]), size) + 14
    return "".join(out), cx


def meta_right(x_end, y, s, r, size=10.5):
    """meta() laid out so it ends at x_end; drops the language name if it would not fit beside the stars."""
    m, end = meta(0, y, s, r, size)
    width = end - 14
    return f'<g transform="translate({x_end - width:.1f} 0)">{m}</g>', width


def pin(x, y, w, h, s, r, lines=2):
    """A GitHub-style pinned repository card."""
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{s["panel"] if s["bg"] else "none"}" stroke="{s["border"] or s["grid"]}"/>']
    out.append(icon("repo", x + 14, y + 13, 15, s["sub"], 1.5) + text(x + 36, y + 26, clip(r["name"], w - 60, 14), 14, s["link"], weight="700"))
    out.append(desc_lines(x + 14, y + 50, s, r, w - 28, 12, lines))
    m, _ = meta(x + 14, y + h - 14, s, r)
    out.append(m + text(x + w - 14, y + h - 14, updated(r), 10.5, s["faint"], "end"))
    return "".join(out)


def _desc(ps):
    return "Featured projects: " + ", ".join(r["name"] for r in ps)


def grid(d, s, W=820, H=276):
    ps = projects(d, 4)
    body = [header(18, 34, s, "repo", "Featured projects", right=f"{len(d.get('public_repos') or [])} public repositories", right_x=W - 18)]
    cw, ch = (W - 36 - 12) / 2, 98
    for i, r in enumerate(ps):
        body.append(pin(18 + (i % 2) * (cw + 12), 52 + (i // 2) * (ch + 12), cw, ch, s, r))
    return body, _desc(ps)


@design("proj-grid", "Projects, pinned grid", "projects",
        "Four featured repositories as GitHub-style pinned cards with description, language, stars and last update.", 820, 276)
def proj_grid(d):
    body, desc = grid(d, SURF["dark"])
    return card(820, 276, SURF["dark"], body, "Featured projects", desc)


@design("proj-dim", "Projects, matches coding card", "projects",
        "The pinned grid on the same charcoal surface as the coding-sites card.", 820, 276)
def proj_dim(d):
    body, desc = grid(d, SURF["dim"])
    return card(820, 276, SURF["dim"], body, "Featured projects", desc)


@design("proj-clear", "Projects, transparent", "projects",
        "The pinned grid on a transparent background in the classic style.", 820, 276)
def proj_clear(d):
    body, desc = grid(d, SURF["clear"])
    return card(820, 276, SURF["clear"], body, "Featured projects", desc)


@design("proj-list", "Projects, list", "projects",
        "Featured repositories as full-width rows: name, one-line description, language, stars and last update.", 820, 262)
def proj_list(d):
    s, W, H = SURF["dark"], 820, 262
    ps = projects(d, 4)
    body = [header(18, 34, s, "repo", "Featured projects", right=f"{len(d.get('public_repos') or [])} public repositories", right_x=W - 18)]
    for i, r in enumerate(ps):
        y = 74 + i * 48
        if i:
            body.append(f'<line x1="18" x2="{W - 18}" y1="{y - 24}" y2="{y - 24}" stroke="{s["grid"]}"/>')
        body.append(icon("repo", 18, y - 12, 15, s["sub"], 1.5) + text(40, y, clip(r["name"], 220, 14), 14, s["link"], weight="700"))
        body.append(desc_lines(40, y + 18, s, r, 470, 12, 1))
        m, _ = meta(560, y, s, r)
        body.append(m + text(W - 18, y + 18, updated(r), 10.5, s["faint"], "end"))
    return card(W, H, s, body, "Featured projects", _desc(ps))


@design("proj-spotlight", "Projects, spotlight", "projects",
        "One headline project with its full description, beside three more featured repositories.", 820, 262)
def proj_spotlight(d):
    s, W, H = SURF["dark"], 820, 262
    ps = projects(d, 4)
    body = [header(18, 34, s, "repo", "Featured projects", right=f"{len(d.get('public_repos') or [])} public repositories", right_x=W - 18)]
    lead = ps[0]
    body.append(f'<rect x="18" y="52" width="400" height="192" rx="10" fill="{s["panel"]}" stroke="{s["border"] or s["grid"]}"/>')
    body.append(text(34, 78, "Spotlight", 11, YELLOW, weight="700"))
    body.append(icon("repo", 34, 88, 18, s["sub"], 1.6) + text(60, 104, clip(lead["name"], 330, 18), 18, s["link"], weight="700"))
    body.append(desc_lines(34, 132, s, lead, 368, 12.5, 4, 18))
    m, _ = meta(34, 228, s, lead)
    body.append(m + text(402, 228, updated(lead), 10.5, s["faint"], "end"))
    for i, r in enumerate(ps[1:4]):
        y = 52 + i * 66
        body.append(f'<rect x="430" y="{y}" width="{W - 448}" height="58" rx="8" fill="{s["panel"]}" stroke="{s["border"] or s["grid"]}"/>')
        mm, mw = meta_right(W - 30, y + 22, s, r)
        body.append(text(446, y + 22, clip(r["name"], W - 476 - mw - 16, 13), 13, s["link"], weight="700"))
        body.append(desc_lines(446, y + 41, s, r, W - 480, 11, 1))
        body.append(mm)
    return card(W, H, s, body, "Featured projects", _desc(ps))


@design("proj-strip", "Projects, compact strip", "projects",
        "A slim strip of featured project names with their languages and stars.", 820, 104)
def proj_strip(d):
    s, W = SURF["dim"], 820
    ps = projects(d, 6)
    body = [header(18, 34, s, "repo", "Featured projects", right=f"{len(d.get('public_repos') or [])} public repositories", right_x=W - 18)]
    x, y = 18, 56
    for r in ps:
        label = f"{r['name']}  ★ {num(r.get('stars') or 0)}"
        part, w = chip(x, y, s, label, r.get("color"), 12, 26)
        if x + w > W - 18:
            x, y = 18, y + 32
            if y > 92:
                break
            part, w = chip(x, y, s, label, r.get("color"), 12, 26)
        body.append(part)
        x += w + 8
    return card(W, 104 if y == 56 else 136, s, body, "Featured projects", _desc(ps))


@design("proj-half", "Projects, half-width list", "projects",
        "A half-width stack of featured repositories with a one-line description each.", 400, 300)
def proj_half(d):
    s, W, H = SURF["dark"], 400, 300
    ps = projects(d, 4)
    body = [header(16, 34, s, "repo", "Featured projects")]
    for i, r in enumerate(ps):
        y = 54 + i * 60
        body.append(panel(14, y, W - 28, 52, s))
        mm, mw = meta_right(W - 26, y + 20, s, r)
        body.append(text(26, y + 20, clip(r["name"], W - 52 - mw - 14, 13), 13, s["link"], weight="700"))
        body.append(mm)
        body.append(desc_lines(26, y + 39, s, r, W - 52, 11, 1))
    return card(W, H, s, body, "Featured projects", _desc(ps))


@design("proj-three", "Projects, three columns", "projects",
        "Three featured repositories as tall cards with a longer description each.", 820, 236)
def proj_three(d):
    s, W, H = SURF["dark"], 820, 236
    ps = projects(d, 3)
    body = [header(18, 34, s, "repo", "Featured projects", right=f"{len(d.get('public_repos') or [])} public repositories", right_x=W - 18)]
    cw = (W - 36 - 24) / 3
    for i, r in enumerate(ps):
        body.append(pin(18 + i * (cw + 12), 52, cw, 166, s, r, lines=5))
    return card(W, H, s, body, "Featured projects", _desc(ps))


@design("proj-timeline", "Projects, timeline", "projects",
        "Featured repositories placed on a timeline by when you started them, each with its language and stars.", 820, 220)
def proj_timeline(d):
    s, W, H = SURF["dark"], 820, 220
    ps = sorted(projects(d, 6), key=lambda r: r.get("created") or "")
    body = [header(18, 34, s, "repo", "Project timeline", right="by start date", right_x=W - 18)]
    days = [date.fromisoformat((r.get("created") or d["today"])[:10]).toordinal() for r in ps]
    d0, d1 = min(days) - 20, max(days + [date.fromisoformat(d["today"]).toordinal()]) + 10
    px = (lambda o: 40 + (o - d0) / ((d1 - d0) or 1) * (W - 80))
    ly = 124
    body.append(f'<line x1="30" x2="{W - 30}" y1="{ly}" y2="{ly}" stroke="{s["grid"]}" stroke-width="2"/>')
    for yr in range(date.fromordinal(d0).year + 1, date.fromordinal(d1).year + 1):
        x = px(date(yr, 1, 1).toordinal())
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ly - 4}" y2="{ly + 4}" stroke="{s["faint"]}"/>' + text(x, ly + 18, str(yr), 10.5, s["faint"], "middle"))
    lanes = [ly - 48, ly + 42, ly - 22, ly + 68]  # label baselines: above, below, closer above, further below
    taken = {k: [] for k in range(len(lanes))}
    for r, o in zip(ps, days):
        x = px(o)
        name = clip(r["name"], 150, 12)
        sub = f"{r.get('language') or ''}  ★ {num(r.get('stars') or 0)}".strip()
        half = max(text_w(name, 12), text_w(sub, 10.5)) / 2 + 8
        x = min(max(x, 30 + half), W - 30 - half)
        lane = next((k for k in range(len(lanes)) if all(abs(x - a) > half + b for a, b in taken[k])), len(lanes) - 1)
        taken[lane].append((x, half))
        y = lanes[lane]
        up = y < ly
        body.append(f'<circle cx="{px(o):.1f}" cy="{ly}" r="5.5" fill="{r.get("color") or s["sub"]}"/>')
        body.append(f'<line x1="{px(o):.1f}" x2="{x:.1f}" y1="{ly - 6 if up else ly + 6}" y2="{y + 18 if up else y - 13}" stroke="{s["grid"]}"/>')
        body.append(text(x, y, name, 12, s["link"], "middle", "700"))
        body.append(text(x, y + 14, sub, 10.5, s["sub"], "middle"))
    return card(W, H, s, body, "Project timeline", _desc(ps))


@design("proj-minimal", "Projects, minimal", "projects",
        "A transparent list of featured projects, each with its one-line description.", 820, 156)
def proj_minimal(d):
    s, W = SURF["clear"], 820
    ps = projects(d, 4)
    body = [icon("repo", 12, 16, 18, s["link"], 1.6), text(38, 30, "Featured projects", 14, s["link"])]
    for i, r in enumerate(ps):
        y = 60 + i * 26
        body.append(text(12, y, r["name"], 13, s["link"], weight="600"))
        body.append(text(220, y, clip(r.get("description") or "No description yet", W - 340, 12), 12,
                         s["fg"] if r.get("description") else s["faint"]))
        body.append(text(W - 12, y, r.get("language") or "", 11, s["sub"], "end"))
    return card(W, 156, s, body, "Featured projects", _desc(ps))
