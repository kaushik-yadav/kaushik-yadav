"""The shared card look, matched to the lowlighter/metrics "classic" card already on the README: transparent
background, mid-grey text that reads on both GitHub themes, blue titles, small grey icons, simple charts."""
import math
from datetime import date

from .common import MONTHS, SANS, esc, mix, num, polar, smooth, svg, text

# Cards are transparent, so surfaces and lines are translucent greys that sit well on white and on dark pages.
BG = "none"
PANEL, BORDER, GRID = "rgba(127,127,127,.07)", "rgba(127,127,127,.3)", "rgba(127,127,127,.22)"
FG, MUTED, FAINT = "#777777", "#777777", "#959da5"
HEAD = "#0366d6"
NEUTRAL = "#808080"  # blend target when dimming a colour, so it works on both themes
GREEN, BLUE, PURPLE, ORANGE, YELLOW, RED, PINK, TEAL = "#2ea043", "#388bfd", "#8957e5", "#db6d28", "#d4a72c", "#e5534b", "#db61a2", "#1f9fa8"
GH_LEVELS = ["rgba(127,127,127,.16)", "rgba(46,160,67,.38)", "rgba(46,160,67,.6)", "rgba(46,160,67,.8)", "#2ea043"]
LC = {"accent": "#ffa116", "easy": "#1cbaba", "medium": "#ffb700", "hard": "#f63737"}
CF_ACCENT, CC_ACCENT = "#4493f8", "#c69c6d"
# C bronze, B silver, A..AAA golds, then the S ranks get their own colours so they stand apart.
TIER = {"SSS": "#ff7ad9", "SS": "#bc8cff", "S": "#56d4dd", "AAA": "#ffcf3d", "AA": "#f0c35a", "A": "#ddb46f", "B": "#a9b4bf", "C": "#c08457", None: "#959da5"}


def bright(color, t=0.3):
    """Rank colours from the coding sites are tuned for white pages; lift them for a dark card."""
    return mix(color, "#ffffff", t)


ICONS = {
    "commit": '<circle cx="8" cy="8" r="3"/><path d="M1 8h4M11 8h4"/>',
    "pr": '<circle cx="4" cy="3.5" r="1.8"/><circle cx="4" cy="12.5" r="1.8"/><circle cx="12" cy="12.5" r="1.8"/><path d="M4 5.3v5.4M12 10.7V6.5a2 2 0 0 0-2-2H7"/><path d="M8.6 2.9 7 4.5l1.6 1.6"/>',
    "merge": '<circle cx="4" cy="3.5" r="1.8"/><circle cx="4" cy="12.5" r="1.8"/><circle cx="12" cy="9" r="1.8"/><path d="M4 5.3v5.4M4 5.5c0 2.6 2.4 3.5 6.2 3.5"/>',
    "review": '<path d="M1 8c2-3.8 12-3.8 14 0-2 3.8-12 3.8-14 0Z"/><circle cx="8" cy="8" r="2"/>',
    "issue": '<circle cx="8" cy="8" r="6.3"/><circle cx="8" cy="8" r="1.1" fill="currentColor"/>',
    "star": '<path d="m8 1.6 1.95 4.1 4.45.55-3.3 3.05.85 4.4L8 11.5l-3.95 2.2.85-4.4-3.3-3.05 4.45-.55Z"/>',
    "repo": '<path d="M3 2.5h8.5a1 1 0 0 1 1 1v9H4.2A1.2 1.2 0 0 0 3 13.7V2.5Z"/><path d="M3 13.7a1.2 1.2 0 0 1 1.2-1.2h8.3"/><path d="M5.5 2.5v6"/>',
    "flame": '<path d="M8 1.5c.5 2.6 4.3 4.3 4.3 8.1A4.3 4.3 0 0 1 8 14a4.3 4.3 0 0 1-4.3-4.4c0-2 1.2-3 1.8-3.8.2 1.4.9 2.2 1.7 2.4C6.9 6 7.3 3.5 8 1.5Z"/>',
    "lock": '<rect x="3" y="7" width="10" height="7.5" rx="1.5"/><path d="M5.2 7V5a2.8 2.8 0 0 1 5.6 0v2"/>',
    "calendar": '<rect x="2" y="3" width="12" height="11" rx="1.5"/><path d="M2 6.5h12M5.5 1.5v3M10.5 1.5v3"/>',
    "people": '<circle cx="6" cy="5.5" r="2.5"/><path d="M1.5 14c0-2.6 2-4.4 4.5-4.4s4.5 1.8 4.5 4.4"/><path d="M10.8 3.3a2.4 2.4 0 0 1 0 4.5M12.6 9.9c1.2.6 1.9 2 1.9 3.6"/>',
    "code": '<path d="m5.5 4-4 4 4 4M10.5 4l4 4-4 4"/>',
    "trophy": '<path d="M4.5 2h7v3.5a3.5 3.5 0 0 1-7 0Z"/><path d="M4.5 3H2.5a2 2 0 0 0 2 3M11.5 3h2a2 2 0 0 1-2 3M8 9v2.5M5.5 14h5M6.3 11.5h3.4"/>',
    "chart": '<path d="M2 14h12"/><path d="m2.5 11 3.5-4 3 2.5 4.5-6"/><path d="M10.5 3.5h3v3"/>',
    "flag": '<path d="M3 14.5V2M3 2.5h8.5l-1.6 3 1.6 3H3"/>',
    "check": '<circle cx="8" cy="8" r="6.3"/><path d="m5.3 8.2 1.9 1.9 3.6-3.8"/>',
    "globe": '<circle cx="8" cy="8" r="6.3"/><path d="M1.7 8h12.6M8 1.7c2 2 2 10.6 0 12.6M8 1.7c-2 2-2 10.6 0 12.6"/>',
    "clock": '<circle cx="8" cy="8" r="6.3"/><path d="M8 4.5V8l2.5 1.6"/>',
    "plus": '<path d="M8 3v10M3 8h10"/>',
    "minus": '<path d="M3 8h10"/>',
    "target": '<circle cx="8" cy="8" r="6.3"/><circle cx="8" cy="8" r="3.4"/><circle cx="8" cy="8" r="0.8" fill="currentColor"/>',
    "bolt": '<path d="M9 1.5 3.5 9H8l-1 5.5L12.5 7H8Z"/>',
    "fork": '<circle cx="4" cy="3.2" r="1.7"/><circle cx="12" cy="3.2" r="1.7"/><circle cx="8" cy="12.8" r="1.7"/><path d="M4 4.9v1.4a1.8 1.8 0 0 0 1.8 1.8h4.4A1.8 1.8 0 0 0 12 6.3V4.9M8 8.1v3"/>',
    "heart": '<path d="M8 13.5S2 10 2 5.9A3.2 3.2 0 0 1 8 4.3a3.2 3.2 0 0 1 6 1.6C14 10 8 13.5 8 13.5Z"/>',
    "rocket": '<path d="M9.5 2.5c2.5-.9 4-.6 4-.6s.3 1.5-.6 4L9 9.8 6.2 7l3.3-4.5Z"/><path d="M6.2 7 4 7.4 2.5 9.5l3 .4M9 9.8 8.6 12l-2.1 1.5-.4-3"/><circle cx="10.6" cy="5.4" r="1"/>',
    "link": '<path d="M6.6 9.4a2.6 2.6 0 0 0 3.7 0l2.4-2.4a2.6 2.6 0 0 0-3.7-3.7l-1 1"/><path d="M9.4 6.6a2.6 2.6 0 0 0-3.7 0L3.3 9a2.6 2.6 0 0 0 3.7 3.7l1-1"/>',
    "tag": '<path d="M2 2.5h5.5l6.5 6.5-5 5-6.5-6.5Z"/><circle cx="5" cy="5.5" r="1"/>',
}


def icon(name, x, y, size=16, color=FAINT, width=1.5):
    s = size / 16
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" fill="none" stroke="{color}" color="{color}" '
            f'stroke-width="{width / s:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def frame(W, H, title, body, *, accent=HEAD, icon_name="chart", right=None, footer=None, desc=""):
    """Card shell in the classic metrics style: no box, a blue title with its icon, grey notes.
    accent is accepted for older callers; titles are always the classic blue so cards match each other."""
    parts = [icon(icon_name, 22, 19, 18, HEAD, 1.6), text(48, 33, title, 17, HEAD)]
    if right:
        parts.append(text(W - 22, 33, right, 12, MUTED, "end"))
    parts.append(body)
    if footer:
        parts.append(text(22, H - 16, footer, 10.5, FAINT, extra='font-style="italic"'))
    return svg(W, H, "".join(parts), title, desc)


def stat(x, y, value, label, *, icon_name=None, color=FG, sub=None, sub_color=FAINT, size=22, anchor="start"):
    """A big number with a small label underneath (and an optional icon before the label)."""
    out = [text(x, y, value, size, color, anchor, "700")]
    lx = x
    if icon_name and anchor == "start":
        out.append(icon(icon_name, x, y + 7, 13, MUTED, 1.5))
        lx = x + 18
    out.append(text(lx, y + 18, label, 12, MUTED, anchor))
    if sub:
        out.append(text(x, y + 33, sub, 11, sub_color, anchor))
    return "".join(out)


def ring(cx, cy, r, frac, color, width=8, track=GRID):
    frac = max(0.0, min(1.0, frac))
    out = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="{width}"/>'
    if frac >= 0.999:
        return out + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{width}"/>'
    if frac > 0:
        x0, y0 = polar(cx, cy, r, 0)
        x1, y1 = polar(cx, cy, r, 360 * frac)
        large = 1 if frac > 0.5 else 0
        out += (f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 1 {x1:.2f},{y1:.2f}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" stroke-linecap="round"/>')
    return out


def segments_ring(cx, cy, r, parts, width=8, gap_deg=4, track=GRID):
    """Ring split into coloured segments: parts = [(value, color), ...]."""
    total = sum(v for v, _ in parts) or 1
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="{width}"/>']
    a = 0.0
    live = [(v, c) for v, c in parts if v > 0]
    for v, c in live:
        span = 360 * v / total
        a0, a1 = a + gap_deg / 2, a + span - gap_deg / 2
        if len(live) == 1:
            a0, a1 = 0, 359.99
        if a1 > a0:
            x0, y0 = polar(cx, cy, r, a0)
            x1, y1 = polar(cx, cy, r, a1)
            out.append(f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.2f},{y1:.2f}" fill="none" '
                       f'stroke="{c}" stroke-width="{width}" stroke-linecap="round"/>')
        a += span
    return "".join(out)


def hbar(x, y, w, h, frac, color, track=GRID):
    frac = max(0.0, min(1.0, frac))
    fill = f'<rect x="{x}" y="{y}" width="{max(h, w * frac):.1f}" height="{h}" rx="{h / 2}" fill="{color}"/>' if frac > 0 else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{track}"/>' + fill


def nice_ticks(lo, hi, n=3):
    """Round axis bounds and a step so tick labels land on friendly numbers."""
    raw = max((hi - lo) / n, 1e-9)
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    step = max(step, 1)
    return math.floor(lo / step) * step, math.ceil(hi / step) * step, step


def monotone(pts):
    """Smooth path through points that never overshoots them (Fritsch-Carlson), so curves can't dip below zero."""
    n = len(pts)
    if n < 3:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    dx = [xs[i + 1] - xs[i] for i in range(n - 1)]
    m = [(ys[i + 1] - ys[i]) / dx[i] if dx[i] else 0 for i in range(n - 1)]
    t = [m[0]] + [0.0 if m[i - 1] * m[i] <= 0 else (m[i - 1] + m[i]) / 2 for i in range(1, n - 1)] + [m[-1]]
    for i in range(n - 1):
        if m[i] == 0:
            t[i] = t[i + 1] = 0.0
            continue
        a, b = t[i] / m[i], t[i + 1] / m[i]
        if a * a + b * b > 9:
            tau = 3 / math.sqrt(a * a + b * b)
            t[i], t[i + 1] = tau * a * m[i], tau * b * m[i]
    d = [f"M{xs[0]:.1f},{ys[0]:.1f}"]
    for i in range(n - 1):
        h = dx[i] / 3
        d.append(f"C{xs[i] + h:.1f},{ys[i] + t[i] * h:.1f} {xs[i + 1] - h:.1f},{ys[i + 1] - t[i + 1] * h:.1f} {xs[i + 1]:.1f},{ys[i + 1]:.1f}")
    return " ".join(d)


def line_chart(x, y, w, h, values, color, *, gid="area", labels=None, y_ticks=3, fmt=num, smooth_line=True,
               marker_max=True, baseline_zero=True, bands=None):
    """Area + line chart. labels = [(index, text)] for the x-axis. bands = [(lo, hi, color)] shaded behind."""
    if not values:
        return ""
    lo = 0 if baseline_zero else min(values)
    hi = max(values) or 1
    if not baseline_zero:
        pad = max(10, (hi - lo) * 0.08)
        lo, hi = lo - pad, hi + pad
    lo, hi, step = nice_ticks(lo, hi, y_ticks)
    y_ticks = max(1, round((hi - lo) / step))
    rng = (hi - lo) or 1
    n = len(values)
    px = (lambda i: x + (w * i / (n - 1) if n > 1 else w / 2))
    py = (lambda v: y + h - (v - lo) / rng * h)
    out = []
    for blo, bhi, bcol in bands or []:
        b0, b1 = max(lo, blo), min(hi, bhi)
        if b1 > b0:
            out.append(f'<rect x="{x}" y="{py(b1):.1f}" width="{w}" height="{py(b0) - py(b1):.1f}" fill="{bcol}" opacity=".13"/>')
    for k in range(y_ticks + 1):
        v = lo + rng * k / y_ticks
        yy = py(v)
        out.append(f'<line x1="{x}" x2="{x + w}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-dasharray="{"" if k == 0 else "3 4"}"/>')
        out.append(text(x - 8, yy + 4, fmt(v), 10, FAINT, "end"))
    pts = [(px(i), py(v)) for i, v in enumerate(values)]
    line = monotone(pts) if smooth_line else "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    out.append(f'<path d="{line} L{pts[-1][0]:.1f},{y + h} L{pts[0][0]:.1f},{y + h} Z" fill="{color}" fill-opacity=".1"/>')
    out.append(f'<path d="{line}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for i, lab in labels or []:
        out.append(text(px(i), y + h + 16, lab, 10, FAINT, "middle"))
    if marker_max:
        i = max(range(n), key=lambda k: values[k])
        mx, my = pts[i]
        out.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="3.8" fill="{color}"/>')
        out.append(text(mx, my - 9, fmt(values[i]), 10.5, FG, "middle", "600"))
    return "".join(out)


def month_ticks(dates, every=2):
    """x-axis labels at the first index of each month: dates are ISO strings in order."""
    out, seen = [], None
    for i, iso in enumerate(dates):
        m = iso[:7]
        if m != seen:
            seen = m
            mi = int(m[5:]) - 1
            if (mi % every == 0) and 0 < i < len(dates) - 2:
                out.append((i, MONTHS[mi]))
    return out


def legend_dot(x, y, color, label, value=None):
    v = text(x + 12 + len(label) * 6.6 + 6, y + 4, value, 11.5, MUTED) if value is not None else ""
    return f'<circle cx="{x + 4}" cy="{y}" r="4" fill="{color}"/>' + text(x + 12, y + 4, label, 11.5, FG) + v


def text_w(s, size):
    """Rough rendered width of s in px (sans-serif), good enough to decide where to cut."""
    w = 0.0
    for ch in str(s):
        if ch in "ijlI|!.,:;'`":
            w += 0.27
        elif ch in "frt()[]{}-/ ":
            w += 0.36
        elif ch in "mwMW@%":
            w += 0.85
        elif ch.isupper():
            w += 0.64
        elif ch.isdigit():
            w += 0.56
        else:
            w += 0.53
    return w * size


def fit(s, width, size=12):
    """Cut s with an ellipsis so it fits in about `width` px."""
    s = str(s)
    if text_w(s, size) <= width:
        return s
    while s and text_w(s + "…", size) > width:
        s = s[:-1]
    return s.rstrip(" ,(-:") + "…"


def updated(d):
    g = date.fromisoformat(d["generated"][:10])
    return f"{g.day} {MONTHS[g.month - 1]} {g.year}"


__all__ = [n for n in dir() if not n.startswith("_")] + ["esc", "num", "text", "SANS"]
