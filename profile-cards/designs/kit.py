"""Building blocks shared by the open-source, shipping and project cards, so their ten layouts look like one family
with the coding-sites card: the same four surfaces, headers, tiles, chips and bars."""
from .common import SANS, svg, text
from .theme import fit, icon, nice_ticks, num, text_w

SURF = {
    "dark": dict(bg="#0d1117", panel="#161b22", border="#30363d", fg="#e6edf3", sub="#9198a1", faint="#6e7681", pill="#21262d",
                 grid="#30363d", link="#4493f8"),
    "dim": dict(bg="#282828", panel="#303030", border=None, fg="#eff1f6", sub="#a3a3a3", faint="#737373", pill="#333333",
                grid="#3c3c3c", link="#5eb0ff"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d1d9e0", fg="#1f2328", sub="#59636e", faint="#818b98", pill="#f6f8fa",
                  grid="#d1d9e0", link="#0969da"),
    "clear": dict(bg=None, panel="rgba(127,127,127,.07)", border="rgba(127,127,127,.3)", fg="#777777", sub="#777777",
                  faint="#959da5", pill="rgba(127,127,127,.1)", grid="rgba(127,127,127,.25)", link="#0366d6"),
}
STATE = {"open": "#3fb950", "merged": "#a371f7", "closed": "#f85149", "issue_open": "#3fb950", "issue_closed": "#a371f7"}
GREEN, BLUE, PURPLE, ORANGE, YELLOW, RED = "#3fb950", "#4493f8", "#a371f7", "#f0883e", "#d29922", "#f85149"


def short(n):
    """111327 -> '111k', 23208 -> '23.2k', 950 -> '950'."""
    n = n or 0
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 100_000:
        return f"{n / 1000:.0f}k"
    if n >= 1000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)


def card(W, H, s, body, title, desc, rx=12):
    bg = ""
    if s["bg"]:
        stroke = f' stroke="{s["border"]}"' if s.get("border") else ""
        bg = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{rx}" fill="{s["bg"]}"{stroke}/>'
    return svg(W, H, bg + "".join(body), title, desc)


def header(x, y, s, icon_name, title, *, right=None, right_x=None, accent=None, size=15):
    out = [icon(icon_name, x, y - 13, 17, accent or s["link"], 1.6), text(x + 25, y, title, size, s["fg"], weight="700")]
    if right and right_x:
        out.append(text(right_x, y, right, 12, s["sub"], "end"))
    return "".join(out)


def panel(x, y, w, h, s, rx=8):
    stroke = f' stroke="{s["border"]}"' if s.get("border") and s["bg"] != s["panel"] else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{s["pill"]}"{stroke}/>'


def tile(x, y, w, h, s, value, label, color=None, icon_name=None, size=22):
    """A number with a label inside a rounded panel."""
    out = [panel(x, y, w, h, s)]
    lx = x + 12
    if icon_name:
        out.append(icon(icon_name, lx, y + 11, 13, color or s["sub"], 1.6))
        lx += 19
    out.append(text(lx, y + 22, label, 11, s["sub"], weight="600"))
    out.append(text(x + 12, y + h - 13, value, size, color or s["fg"], weight="700"))
    return "".join(out)


def stat(x, y, s, value, label, color=None, size=22, anchor="start"):
    return text(x, y, value, size, color or s["fg"], anchor, "700") + text(x, y + 17, label, 11, s["sub"], anchor)


def chip(x, y, s, label, color=None, size=11, h=20):
    """Pill with a coloured dot; returns (svg, width) so callers can lay chips in a row."""
    w = text_w(label, size) + (26 if color else 16)
    out = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{s["pill"]}"/>'
    tx = x + 8
    if color:
        out += f'<circle cx="{x + 11:.1f}" cy="{y + h / 2:.1f}" r="3.5" fill="{color}"/>'
        tx = x + 19
    return out + text(tx, y + h / 2 + 4, label, size, s["fg"]), w


def chips(x, y, s, items, max_w, gap=6, size=11):
    """Lay out (label, color) chips left to right, dropping any that would overflow max_w."""
    out, cx = [], x
    for label, color in items:
        part, w = chip(cx, y, s, label, color, size)
        if cx + w > x + max_w:
            break
        out.append(part)
        cx += w + gap
    return "".join(out)


def bar(x, y, w, h, frac, color, track):
    frac = max(0.0, min(1.0, frac))
    fill = f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(h, w * frac):.1f}" height="{h}" rx="{h / 2}" fill="{color}"/>' if frac > 0 else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{track}"/>' + fill


def columns(x, y, w, h, s, values, color, labels=None, highlight=None, ticks=3):
    """Vertical bars on round-number ticks. labels = {index: text} for the x-axis."""
    if not values:
        return ""
    lo, hi, step = nice_ticks(0, max(values) or 1, ticks)
    n = len(values)
    pitch = w / n
    bw = max(2, min(22, pitch * 0.64))
    out = []
    for k in range(round(hi / step) + 1):
        yy = y + h - (k * step) / (hi or 1) * h
        out.append(f'<line x1="{x}" x2="{x + w}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{s["grid"]}" stroke-dasharray="{"" if k == 0 else "3 4"}"/>')
        out.append(text(x - 6, yy + 3.5, num(k * step), 10, s["faint"], "end"))
    for i, v in enumerate(values):
        if v:
            bh = max(2, v / (hi or 1) * h)
            col = color if highlight is None or i == highlight else s["faint"]
            out.append(f'<rect x="{x + i * pitch + (pitch - bw) / 2:.1f}" y="{y + h - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')
    for i, lab in (labels or {}).items():
        out.append(text(x + i * pitch + pitch / 2, y + h + 15, lab, 10, s["faint"], "middle"))
    return "".join(out)


def clip(s_, width, size=12):
    return fit(s_ or "", width, size)


__all__ = ["SURF", "STATE", "GREEN", "BLUE", "PURPLE", "ORANGE", "YELLOW", "RED", "SANS", "short", "card", "header", "panel",
           "tile", "stat", "chip", "chips", "bar", "columns", "clip", "icon", "num", "text", "text_w"]
