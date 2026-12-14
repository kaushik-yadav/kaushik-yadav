"""The profile README as one continuous sheet: full-width bands that stack with no gap and share hairline borders.
Every band is mirror-balanced around the centre and comes in a dark and a light version.

Font: Bricolage Grotesque (OFL), subset and embedded. Tech icons: skillicons.dev (MIT). Brand icons: Simple Icons (CC0)."""
import json
import math
from datetime import date
from pathlib import Path

from . import design
from .common import MONTHS, esc, num, svg
from .theme import TIER, fit, monotone, ring, text_w

ASSETS = json.loads((Path(__file__).resolve().parent.parent / "assets" / "sheet.json").read_text(encoding="utf8"))
W, MID, PAD = 840, 420, 32
THEMES = {
    "dark": dict(fg="#f0f6fc", sub="#9198a1", line="#30363d", track="#262c36", iris="#8b9cff", amber="#f0b35e"),
    "light": dict(fg="#1f2328", sub="#59636e", line="#d1d9e0", track="#e4e8ed", iris="#4f5fd6", amber="#b26a00"),
}
CSS = ("@font-face{font-family:BG;font-weight:400 700;src:url(data:font/woff2;base64," + ASSETS["font"] + ") format('woff2')}"
       "text{font-family:BG,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}")


def t(x, y, s, size, fill, anchor="middle", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>'


def rule(x0, y0, x1, y1, c):
    return f'<path d="M{x0:.1f},{y0:.1f}L{x1:.1f},{y1:.1f}" stroke="{c["line"]}" stroke-width="1.2"/>'


def edges(w, h, c, left=True, right=True, top=False, bottom=False, r=12):
    """The band's part of the outer border. top/bottom round the corners where the sheet starts and ends;
    every other band opens with a plain hairline."""
    a, b, lo = 0.6, w - 0.6, h - 0.6
    out = []
    if top:
        out.append(f"M{a},{h}V{r}Q{a},.6 {r},.6H{w - r}Q{b},.6 {b},{r}V{h}")
    elif bottom:
        out.append(f"M{a},0V{h - r}Q{a},{lo} {r},{lo}" if left else f"M0,{lo}")
        out.append(f"H{w - r}Q{b},{lo} {b},{h - r}V0" if right else f"H{w}")
        out.append(f"M0,.6H{w}")
    else:
        out.append(f"M{a},0V{h}M{b},0V{h}M0,.6H{w}")
    return f'<path d="{"".join(out)}" fill="none" stroke="{c["line"]}" stroke-width="1.2"/>'


def band(name, title, h, *, w=W, **edge):
    """Register a band as sheet-<name>-dark and sheet-<name>-light. fn(data, colours) -> (svg parts, description)."""
    def deco(fn):
        for theme, c in THEMES.items():
            def render(d, c=c, theme=theme):
                parts, desc = fn(d, dict(c, theme=theme))
                return svg(w, h, edges(w, h, c, **edge) + "".join(parts), title, desc, CSS)
            design(f"sheet-{name}-{theme}", f"{title} ({theme})", "sheet", f"{title}, part of the one-piece profile sheet.", w, h)(render)
        return fn
    return deco


@band("hero", "Kaushik Yadav", 248, top=True)
def hero(d, c):
    """The last year of contributions as a voice waveform: one bar per two days, the current streak lit."""
    days = [n for _, n in d["days"][-364:]]
    bins = [days[i] + days[i + 1] for i in range(0, len(days) - 1, 2)]
    peak = max(bins) or 1
    lit = math.ceil(d["streak"]["current"] / 2)
    pitch, cy = (W - 2 * PAD) / len(bins), 166
    bars = []
    for i, v in enumerate(bins):
        hh = 1.2 + 40 * math.sqrt(v / peak)
        col = c["amber"] if i >= len(bins) - lit else c["iris"]
        bars.append(f'<rect class="b" style="animation-delay:{i * 5}ms" x="{PAD + i * pitch + pitch * .2:.2f}" y="{cy - hh:.1f}" '
                    f'width="{pitch * .6:.2f}" height="{2 * hh:.1f}" rx="{pitch * .3:.2f}" fill="{col}"/>')
    anim = ("<style>.b{transform-box:fill-box;transform-origin:center;animation:g .7s cubic-bezier(.2,.8,.2,1) both}"
            "@keyframes g{from{transform:scaleY(.04)}}@media(prefers-reduced-motion:reduce){.b{animation:none}}</style>")
    return [anim, t(MID, 66, d["name"], 50, c["fg"], weight=700),
            t(MID, 99, "AI engineer building LLM, multi-agent, RAG and voice systems", 18, c["sub"]), *bars,
            t(MID, 232, f"My last year on GitHub as a waveform: {num(sum(days))} contributions", 13.5, c["sub"])], \
        f"AI engineer. {num(sum(days))} contributions in the last year."


LINKS = [("linkedin", "LinkedIn"), ("leetcode", "LeetCode"), ("gmail", "Email"), ("codeforces", "Codeforces"), ("codechef", "CodeChef")]


def _link(i, key, label):
    @band(f"link-{key}", label, 50, w=W // 5, bottom=True, left=i == 0, right=i == 4)
    def link(d, c):
        tw = len(label) * 7.9
        x = (W / 5 - tw - 26) / 2
        parts = [f'<g transform="translate({x:.1f} 16) scale(.75)"><path d="{ASSETS["brand"][key]}" fill="{c["iris"]}"/></g>',
                 t(x + 26, 30.5, label, 15, c["fg"], "start", 600)]
        if i:
            parts.append(rule(0, 0, 0, 50, c))
        return parts, label


for _i, (_k, _l) in enumerate(LINKS):
    _link(_i, _k, _l)

STACK = [("Languages and AI", ["python", "cpp", "js", "ts"], ["pytorch", "sklearn", "tensorflow"]),
         ("Tools", ["git", "github", "vscode"], ["postman", "figma", "linux"]),
         ("Backend and cloud", ["fastapi", "postgresql", "mongodb", "redis"], ["docker", "rabbitmq", "aws"])]


@band("stack", "Tech stack", 182, top=True)
def stack(d, c):
    out, size, gap = [], 46, 12
    for k, (title, *rows) in enumerate(STACK):
        cx = W / 6 + k * W / 3
        out.append(t(cx, 35, title, 16, c["fg"], weight=600))
        if k:
            out.append(rule(k * W / 3, 0, k * W / 3, 182, c))
        for j, names in enumerate(rows):
            x0 = cx - (len(names) * (size + gap) - gap) / 2
            for i, n in enumerate(names):
                out.append(f'<image x="{x0 + i * (size + gap):.1f}" y="{54 + j * (size + gap)}" width="{size}" height="{size}" '
                           f'href="data:image/svg+xml;base64,{ASSETS["tech"][c["theme"]][n]}"/>')
    return out, "Python, C++, JavaScript, TypeScript, PyTorch, scikit-learn, TensorFlow, FastAPI, PostgreSQL, MongoDB, Redis, Docker, RabbitMQ, AWS, Git, GitHub, VS Code, Postman, Figma, Linux"


def rows(x0, x1, y, step, items, c):
    """Label on the left, value on the right."""
    return "".join(t(x0, y + i * step, lab, 15, c["sub"], "start") + t(x1, y + i * step, val, 17, col or c["fg"], "end", 600)
                   for i, (lab, val, col) in enumerate(items))


@band("overview", "GitHub stats", 176)
def overview(d, c):
    tt, s, rk = d["totals"], d["streak"], d["rank"]
    left = [("Contributions", num(tt["contributions"]), None), ("Commits", num(tt["commits"]), None), ("Pull requests", num(tt["prs"]), None)]
    right = [("Current streak", f"{s['current']} days", c["amber"] if s["current"] else None), ("Longest streak", f"{s['longest']} days", None),
             ("Active days", num(d["active_days"]), None)]
    return [rows(PAD, 300, 56, 38, left, c), rows(540, W - PAD, 56, 38, right, c),
            ring(MID, 78, 50, 1 - rk["top_percent"] / 100, c["iris"], 9, c["track"]),
            t(MID, 90, rk["level"], 34, c["fg"], weight=700), t(MID, 156, "Activity grade", 14, c["sub"])], \
        f"{num(tt['contributions'])} contributions, {num(tt['commits'])} commits, {num(tt['prs'])} pull requests, grade {rk['level']}"


@band("graph", "Contributions in the last 31 days", 216)
def graph(d, c):
    days = d["days"][-31:]
    vals = [n for _, n in days]
    y0, y1, top = 66, 176, max(vals) or 1
    pts = [(PAD + i * (W - 2 * PAD) / (len(vals) - 1), y1 - v / top * (y1 - y0)) for i, v in enumerate(vals)]
    line, k = monotone(pts), max(range(len(vals)), key=vals.__getitem__)
    out = [t(MID, 35, f"{num(sum(vals))} contributions in the last 31 days", 16, c["fg"], weight=600), rule(PAD, y1, W - PAD, y1, c),
           f'<path d="{line}L{pts[-1][0]},{y1}L{pts[0][0]},{y1}Z" fill="{c["iris"]}" fill-opacity=".14"/>',
           f'<path d="{line}" fill="none" stroke="{c["iris"]}" stroke-width="2.6" stroke-linecap="round"/>',
           f'<circle cx="{pts[k][0]:.1f}" cy="{pts[k][1]:.1f}" r="4.5" fill="{c["amber"]}"/>',
           t(pts[k][0] - 11, pts[k][1] + 5, num(vals[k]), 14, c["amber"], "end", 600)]
    for i in range(0, 31, 5):
        dd = date.fromisoformat(days[i][0])
        out.append(t(pts[i][0], 199, f"{dd.day} {MONTHS[dd.month - 1]}", 13, c["sub"], "start" if i == 0 else "end" if i == 30 else "middle"))
    return out, f"{sum(vals)} contributions, busiest day {vals[k]}"


@band("languages", "Languages I write", 104)
def languages(d, c):
    langs = d["languages"][:5]
    total, x, full = sum(x["pct"] for x in langs) or 1, PAD, W - 2 * PAD
    out = ['<clipPath id="r"><rect x="32" y="28" width="776" height="12" rx="6"/></clipPath><g clip-path="url(#r)">']
    for g in langs:
        w = full * g["pct"] / total
        out.append(f'<rect x="{x:.1f}" y="28" width="{max(1, w - 2):.1f}" height="12" fill="{g["color"] or c["sub"]}"/>')
        x += w
    out.append("</g>")
    labels = [f"{g['name']} {g['pct']:.0f}%" if g["pct"] >= 1 else f"{g['name']} <1%" for g in langs]
    widths = [text_w(s, 14.5) + 17 for s in labels]
    gap = 24
    x = MID - (sum(widths) + gap * (len(widths) - 1)) / 2
    for g, s, w in zip(langs, labels, widths):
        out.append(f'<circle cx="{x + 5:.1f}" cy="71" r="5" fill="{g["color"] or c["sub"]}"/>' + t(x + 17, 76, s, 14.5, c["fg"], "start"))
        x += w + gap
    return out, ", ".join(labels)


def _did(r):
    bits = [f"{n} {w}{'s' if n > 1 else ''}" for n, w in ((r["prs"], "PR"), (r["issues"], "issue")) if n]
    return "PR merged" if r["merged"] == 1 and r["prs"] == 1 else ", ".join(bits) or "contributed"


@band("work", "Open source and shipping", 206)
def work(d, c):
    o, p, tt = d["oss"], d["prs"], d["totals"]
    top = sorted(o["repos"], key=lambda r: (r["merged"], r["total"], r["stars"]), reverse=True)[:4]
    left = [(fit(r["name"].split("/")[1], 215, 15), _did(r), None) for r in top]
    right = [("Pull requests merged", num(p["merged"]), None), ("Merge rate", f"{p['merge_rate']:g}%", None),
             ("Lines added", num(tt["lines_added"]), None), ("Lines removed", num(tt["lines_deleted"]), None)]
    return [rule(MID, 0, MID, 206, c), t(MID / 2, 35, "Open source", 16, c["fg"], weight=600), t(MID * 1.5, 35, "Shipping", 16, c["fg"], weight=600),
            rows(PAD, MID - PAD, 74, 35, left, c), rows(MID + PAD, W - PAD, 74, 35, right, c)], \
        f"Contributed to {o['repo_count']} open-source projects; {p['merged']} pull requests merged"


SHORT = {"private": "private work", "streak": "day streak", "years": "years on GitHub", "stars": "stars"}
CUP = "M-13,-16H13V-6A13,13 0 0 1 -13,-6ZM-13,-12H-19A7,7 0 0 0 -11.5,-2M13,-12H19A7,7 0 0 1 11.5,-2M0,7V13M-8,14H8"


@band("trophies", "Trophies", 236)
def trophies(d, c):
    best = sorted(d["trophies"], key=lambda x: (x["tier_index"], x["progress"]), reverse=True)[:12]
    out, cw, ch = [], W / 6, 118
    out += [rule(i * cw, 0, i * cw, 2 * ch, c) for i in range(1, 6)] + [rule(0, ch, W, ch, c)]
    for i, x in enumerate(best):
        cx, y = cw * (i % 6 + .5), ch * (i // 6)
        col = TIER[x["tier"]]
        out.append(f'<path transform="translate({cx:.1f} {y + 36})" d="{CUP}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="1.8" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(t(cx, y + 36, x["tier"] or "", 12, c["fg"], weight=700))
        out.append(t(cx, y + 80, num(int(x["value"])), 19, c["fg"], weight=700))
        out.append(t(cx, y + 99, SHORT.get(x["id"], x["label"].lower().replace("prs", "PRs")), 13.5, c["sub"]))
    return out, ", ".join(f"{x['label']}: {x['tier']}" for x in best if x["tier"])


@band("coding", "Competitive programming", 222, bottom=True)
def coding(d, c):
    p = d.get("platforms") or {}
    L, F, C = p.get("leetcode"), p.get("codeforces"), p.get("codechef")
    if not (L and F and C):
        raise ValueError("a coding site did not answer this run; keeping the previous card")
    orange, blue, brown = ("#ffa116", "#4a9fe0", "#c69c6d") if c["theme"] == "dark" else ("#c77700", "#1480c4", "#8a6136")
    cols = [("Codeforces", F["rating"], F["rank"].title(), F["history"], F["solved"], blue),
            ("LeetCode", L["contest"]["rating"], f"Top {L['contest']['top_percent']:g}%", L["contest_history"], L["solved"]["all"], orange),
            ("CodeChef", C["rating"], f"{C['stars']} stars", C["history"], C["solved"], brown)]
    out = []
    for k, (name, rating, note, hist, solved, col) in enumerate(cols):
        x0, x1 = k * W / 3 + PAD, (k + 1) * W / 3 - PAD
        cx = (x0 + x1) / 2
        if k:
            out.append(rule(k * W / 3, 0, k * W / 3, 222, c))
        out += [t(cx, 35, name, 16, c["fg"], weight=600), t(cx, 78, num(rating), 34, col, weight=700), t(cx, 100, note, 14, c["sub"])]
        v = [e["rating"] for e in hist]
        if len(v) > 1:
            lo, hi = min(v), max(v)
            pts = [(x0 + i * (x1 - x0) / (len(v) - 1), 168 - (r - lo) / ((hi - lo) or 1) * 48) for i, r in enumerate(v)]
            out.append(f'<path d="{monotone(pts)}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(t(cx, 200, f"{num(solved)} problems solved", 14.5, c["fg"]))
    return out, ", ".join(f"{n} {r}, {s} solved" for n, r, _, _, s, _ in cols)
