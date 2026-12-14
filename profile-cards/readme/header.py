from .lib import *


ROLE = "AI engineer: LLM pipelines, agents and retrieval"


def frame(n, h, bg, edge="#30363d", rx=16):
    """Rounded full-bleed banner. Returns (open, close) markup to wrap the content in."""
    o = (f'<defs><clipPath id="v{n}-clip"><rect width="{W}" height="{h}" rx="{rx}"/></clipPath></defs>'
         f'<g clip-path="url(#v{n}-clip)"><rect width="{W}" height="{h}" fill="{bg}"/>')
    c = f'</g><rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" stroke="{edge}"/>'
    return o, c


def halo(color, w=6):
    return f'paint-order="stroke" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"'


NAME = lambda d: d["name"]


@variant("Circuit landscape", 290)
def v5(d):
    H, n = 290, 5
    bg = "#0a0e1c"
    o, c = frame(n, H, bg)
    rng = random.Random(11)
    body = ""
    for _ in range(70):
        x, y = rng.uniform(12, W - 12), rng.uniform(8, 190)
        body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.choice((.8, 1, 1.4))}" fill="#c9d1d9" opacity="{rng.uniform(.2, .6):.2f}"/>'
    # a moon behind the name
    body += (f'<circle cx="{MID}" cy="124" r="98" fill="#131b34"/><circle cx="{MID}" cy="124" r="98" fill="none" stroke="#2a3a66" stroke-width="1.5"/>'
             f'<circle cx="{MID}" cy="124" r="76" fill="none" stroke="#223055" stroke-dasharray="2 7"/>')
    # floating chips on both sides, wired down to the hills
    def chip(x, y, sz, col):
        k = sz / 2
        s_ = f'<rect x="{x - k}" y="{y - k}" width="{sz}" height="{sz}" rx="6" fill="#0f1730" stroke="{col}" stroke-width="1.6"/><rect x="{x - k * .45}" y="{y - k * .45}" width="{k * .9}" height="{k * .9}" rx="2.5" fill="{col}" opacity=".35"/>'
        for q in (-.55, 0, .55):
            s_ += f'<path d="M{x + q * k} {y - k} v-6 M{x + q * k} {y + k} v6 M{x - k} {y + q * k} h-6 M{x + k} {y + q * k} h6" stroke="{col}" stroke-width="1.6"/>'
        return s_
    for sg in (-1, 1):
        for dx, y, sz, col in ((318, 62, 46, "#56d4dd"), (372, 96, 30, "#f2cc60"), (372, 140, 26, "#7ee787")):
            body += chip(MID + sg * dx, y, sz, col)
    # hills in four depths, valley in the middle so the name stays clear
    layers = [(206, 62, "#111b33", "#1d3050", "#2f8f9d"), (234, 50, "#15233f", "#233a5e", "#3fb8c4"), (256, 38, "#1a2d4d", "#2b4670", "#56d4dd"), (276, 26, "#203757", "#33527f", "#7ee787")]
    for li, (base, amp, fill, rim, tr) in enumerate(layers):
        ph = li * 1.7 + .6
        ridge = lambda x: base - amp * (.12 + .88 * min(1, abs(x - MID) / 270)) * (1 + .32 * math.sin(abs(x - MID) / 21 + ph))
        pts = [(x, ridge(x)) for x in range(0, W + 1, 5)]
        poly = "M0 " + str(H) + " " + " ".join(f"L{x} {y:.1f}" for x, y in pts) + f" L{W} {H}z"
        body += f'<clipPath id="v5-c{li}"><path d="{poly}"/></clipPath><path d="{poly}" fill="{fill}"/>'
        body += '<path d="M' + " L".join(f"{x} {y:.1f}" for x, y in pts) + f'" fill="none" stroke="{rim}" stroke-width="1.5"/>'
        tr_ = ""
        for k, sd in enumerate((46, 118, 190, 262, 334, 396)):
            for sg in (-1, 1):
                x = MID + sg * (sd + li * 17 % 29)
                y0 = ridge(x) + 6
                a, b = 12 + (k + li) % 3 * 5, 8 + (k * 3 + li) % 3 * 5
                tr_ += (f'<path d="M{x:.1f} {y0:.1f} v{b} h{sg * a} v{b + 6} h{-sg * (a // 2)} v{b}" fill="none" stroke="{tr}" stroke-width="1.5" stroke-linejoin="round"/>'
                        f'<circle cx="{x:.1f}" cy="{y0:.1f}" r="2.6" fill="{tr}"/><circle cx="{x + sg * (a - a // 2):.1f}" cy="{y0 + 3 * b + 6:.1f}" r="2.6" fill="{bg}" stroke="{tr}" stroke-width="1.4"/>')
        body += f'<g clip-path="url(#v5-c{li})" opacity="{.5 + .15 * li:.2f}">{tr_}</g>'
    body += t(MID, 116, NAME(d), 74, "#f6f8fa", weight=700, extra=halo("#131b34", 5))
    body += t(MID, 160, ROLE, 20, "#c3ccd6", weight=500, extra=halo("#131b34", 6))
    return o + body + c
