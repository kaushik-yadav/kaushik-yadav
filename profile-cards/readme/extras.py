"""Contact buttons and the competitive programming card."""
from .lib import *

LINKS = [("linkedin", "LinkedIn"), ("leetcode", "LeetCode"), ("gmail", "Email"), ("codeforces", "Codeforces"), ("codechef", "CodeChef")]
TINTS = ["#56d4dd", "#f2cc60", "#7ee787", "#f2cc60", "#56d4dd"]  # the header's circuit colours, mirrored


def button(i):
    """One fifth of the row. The gaps live inside the images, so five 20% images line up exactly with the cards."""
    key, label = LINKS[i]
    bw, x0 = 158.4, i * 2.4
    tw = width(label, 15, weight=600)
    x = x0 + (bw - tw - 27) / 2
    return (f'<rect x="{x0 + .6:.1f}" y=".6" width="{bw - 1.2:.1f}" height="46.8" rx="12" fill="#111b33" stroke="#2a3a66" stroke-width="1.2"/>'
            f'<path transform="translate({x:.1f} 15) scale(.75)" d="{A["brand"][key]}" fill="{TINTS[i]}"/>'
            + t(x + 27, 29.5, label, 15, C["fg"], "start", 600))


@variant("Competitive programming", 268)
def coding(d):
    p = d.get("platforms") or {}
    L, F, K = p.get("leetcode"), p.get("codeforces"), p.get("codechef")
    if not (L and F and K):
        raise ValueError("a coding site did not answer this run; keeping the previous card")
    solved = L["solved"]["all"] + F["solved"] + K["solved"]
    cols = [("codeforces", "Codeforces", F["rating"], F["rank"].title(), F["history"], F["solved"], "#58a6ff"),
            ("leetcode", "LeetCode", L["contest"]["rating"], f"Top {L['contest']['top_percent']:g}%", L["contest_history"], L["solved"]["all"], "#ffa116"),
            ("codechef", "CodeChef", K["rating"], f"{K['stars']} stars", K["history"], K["solved"], "#d2a679")]
    out = [f'<rect x=".5" y=".5" width="{W - 1}" height="267" rx="14" fill="{C["bg"]}" stroke="{C["line"]}"/>',
           '<g transform="translate(0 -28)">', t(MID, 64, f"{num(solved)} problems solved on three sites", 13, C["sub"])]
    for k, (key, name, rating, note, hist, n, col) in enumerate(cols):
        x0, x1 = 28 + k * 268, 28 + k * 268 + 248
        cx, base = (x0 + x1) / 2, 246
        tw = width(name, 15, weight=600)
        out.append(f'<path transform="translate({cx - (tw + 25) / 2:.1f} 88) scale(.72)" d="{A["brand"][key]}" fill="{col}"/>')
        out.append(t(cx - (tw + 25) / 2 + 25, 102, name, 15, anchor="start", weight=600))
        out.append(t(cx, 146, num(rating), 42, col, weight=800, font="big"))
        out.append(t(cx, 167, note, 13, C["sub"]))
        v = [e["rating"] for e in hist]
        if len(v) > 1:
            lo, hi = min(v), max(v)
            pts = [(x0 + i * (x1 - x0) / (len(v) - 1), base - 8 - (r - lo) / ((hi - lo) or 1) * 48) for i, r in enumerate(v)]
            line = monotone(pts)
            out.append(f'<path d="{line}L{x1},{base}L{x0},{base}Z" fill="{col}" fill-opacity=".16"/>'
                       f'<path d="{line}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(t(cx, 270, f"{num(n)} solved, {num(len(v))} contests", 13.5, "#c9d1d9"))
    return "".join(out) + "</g>"
