"""Small helpers shared by every card design. Cards are standalone SVGs shown through GitHub's image proxy,
so they cannot load fonts, images or scripts: use these font stacks and inline everything."""
import math
from datetime import date

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Mono', Consolas, 'Liberation Mono', Menlo, monospace"
SERIF = "Georgia, 'Times New Roman', Times, serif"
CONDENSED = "'Arial Narrow', 'Roboto Condensed', 'Helvetica Neue', Arial, sans-serif"

TIER_COLORS = {
    "SSS": "#ff5bd1", "SS": "#b47cff", "S": "#ffcc33", "AAA": "#f0b429",
    "AA": "#d9a441", "A": "#c8c8d0", "B": "#d08c5b", "C": "#9a7b5f", None: "#5c636e",
}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def esc(s):
    return (str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def num(n):
    """1234 -> '1,234'."""
    return f"{int(round(n)):,}"


def short(n):
    """1234 -> '1.2k', 999 -> '999'."""
    n = float(n)
    for div, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(n) >= div:
            v = n / div
            return f"{v:.1f}".rstrip("0").rstrip(".") + suffix
    return str(int(round(n)))


def svg(width, height, body, title, desc="", style="", bg=None, radius=0):
    """Wrap body in a complete, accessible SVG document. bg paints a full-size background rect."""
    back = f'<rect width="{width}" height="{height}" rx="{radius}" fill="{bg}"/>' if bg else ""
    css = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
            f"{css}{back}{body}</svg>")


def text(x, y, s, size=12, fill="#000", anchor="start", weight=None, family=SANS, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{esc(family)}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{w} {extra}>{esc(s)}</text>')


def scale(v, d0, d1, r0, r1):
    if d1 == d0:
        return r0
    return r0 + (v - d0) * (r1 - r0) / (d1 - d0)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def polar(cx, cy, r, deg):
    """Point on a circle; 0 degrees is 12 o'clock, angles grow clockwise."""
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def arc(cx, cy, r, a0, a1):
    """Open arc path from a0 to a1 degrees (clockwise)."""
    x0, y0 = polar(cx, cy, r, a0)
    x1, y1 = polar(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f},{y0:.2f} A{r:.2f},{r:.2f} 0 {large} 1 {x1:.2f},{y1:.2f}"


def wedge(cx, cy, r0, r1, a0, a1):
    """Closed annular sector between radii r0<r1 and angles a0<a1."""
    large = 1 if (a1 - a0) % 360 > 180 else 0
    p = [polar(cx, cy, r1, a0), polar(cx, cy, r1, a1), polar(cx, cy, r0, a1), polar(cx, cy, r0, a0)]
    return (f"M{p[0][0]:.2f},{p[0][1]:.2f} A{r1:.2f},{r1:.2f} 0 {large} 1 {p[1][0]:.2f},{p[1][1]:.2f} "
            f"L{p[2][0]:.2f},{p[2][1]:.2f} A{r0:.2f},{r0:.2f} 0 {large} 0 {p[3][0]:.2f},{p[3][1]:.2f} Z")


def smooth(points, closed=False, tension=1.0):
    """Catmull-Rom spline through points as a cubic Bezier path."""
    if len(points) < 2:
        return ""
    pts = list(points)
    d = [f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"]
    n = len(pts)
    for i in range(n - 1 + (1 if closed else 0)):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i % n], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * tension, p1[1] + (p2[1] - p0[1]) / 6 * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * tension, p2[1] - (p3[1] - p1[1]) / 6 * tension)
        d.append(f"C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}")
    return " ".join(d) + (" Z" if closed else "")


def mix(c1, c2, t):
    """Blend two #rrggbb colours; t=0 gives c1, t=1 gives c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def month_label(ym, year=False):
    """'2025-11' -> 'Nov' (or "Nov '25")."""
    y, m = ym.split("-")
    return f"{MONTHS[int(m) - 1]} '{y[2:]}" if year else MONTHS[int(m) - 1]


def nice_date(iso, year=True):
    """'2025-11-03' -> '3 Nov 2025'."""
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}" if year else f"{d.day} {MONTHS[d.month - 1]}"


def hour_label(h):
    return f"{h % 12 or 12}{'am' if h < 12 else 'pm'}"


def first_name(data):
    return (data.get("name") or data["login"]).split()[0]


def initials(data):
    parts = (data.get("name") or data["login"]).replace("-", " ").split()
    return "".join(p[0] for p in parts[:2]).upper()
