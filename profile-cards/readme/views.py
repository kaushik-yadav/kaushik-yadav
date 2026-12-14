"""Profile-views capsule under the banner, with a hairline below it. The count comes from the komarev counter."""
import re
import urllib.request

from .lib import W, t, width

EYE = ("M8 2c1.981 0 3.671.992 4.933 2.078 1.27 1.091 2.187 2.345 2.637 3.023a1.62 1.62 0 0 1 0 1.798c-.45.678-1.367 1.932-2.637 3.023C11.67 13.008 "
       "9.981 14 8 14c-1.981 0-3.671-.992-4.933-2.078C1.797 10.83.88 9.576.43 8.898a1.62 1.62 0 0 1 0-1.798c.45-.677 1.367-1.931 2.637-3.022C4.33 2.992 "
       "6.019 2 8 2ZM1.679 7.932a.12.12 0 0 0 0 .136c.411.622 1.241 1.75 2.366 2.717C5.176 11.758 6.527 12.5 8 12.5c1.473 0 2.825-.742 3.955-1.715 "
       "1.124-.967 1.954-2.096 2.366-2.717a.12.12 0 0 0 0-.136c-.412-.621-1.242-1.75-2.366-2.717C10.824 4.242 9.473 3.5 8 3.5c-1.473 0-2.825.742-3.955 "
       "1.715-1.124.967-1.954 2.096-2.366 2.717ZM8 10a2 2 0 1 1-.001-3.999A2 2 0 0 1 8 10Z")
H = 55  # capsule 36 + gap 18 + 1px hairline


def fetch_views(username):
    """Read the current count from komarev's badge (each call adds one view, so the nightly run adds one a day)."""
    with urllib.request.urlopen(f"https://komarev.com/ghpvc/?username={username}&label=Profile%20views", timeout=30) as r:
        svg = r.read().decode("utf8", "replace")
    nums = re.findall(r">\s*([\d,]+)\s*</text>", svg)
    if not nums:
        raise ValueError("no count in the komarev badge")
    return int(nums[-1].replace(",", ""))


def card(views):
    s = f"{int(views):,}"
    nw, lw = width(s, 14, weight=700), width("views", 14)
    cw = 12 + 16 + 8 + nw + 6 + lw + 14
    x0 = (W - cw - 2) / 2
    return (f'<g transform="translate({x0:.1f} 0)">'
            f'<rect x="1" y="4" width="{cw:.1f}" height="28" rx="14" fill="#21262d"/>'
            f'<g transform="translate(13 10)"><path d="{EYE}" fill="#9198a1"/></g>'
            + t(37, 22.9, s, 14, "#f0f6fc", "start", 700, extra='style="font-variant-numeric:tabular-nums"')
            + t(37 + nw + 6, 22.9, "views", 14, "#9198a1", "start", 400)
            + "</g>"
            f'<rect x="0" y="{H - 1}" width="{W}" height="1" fill="#8b949e" fill-opacity=".35"/>')
