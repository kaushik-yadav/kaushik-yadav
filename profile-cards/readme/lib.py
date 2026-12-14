"""Shared drawing kit for the profile README cards.
Font: Bricolage Grotesque and Big Shoulders Display (OFL), subset and embedded. Tech icons: skillicons.dev (MIT). Brand icons: Simple Icons (CC0)."""
import colorsys
import json
import math
import random
import re
import zlib
from pathlib import Path

from designs.common import clamp, esc, mix, num
from designs.kit import short
from designs.theme import fit, icon, monotone, text_w

A = json.loads((Path(__file__).resolve().parent / "assets.json").read_text(encoding="utf8"))
W, MID = 840, 420
C = dict(fg="#f0f6fc", sub="#9198a1", line="#30363d", track="#262c36", iris="#8b9cff", amber="#f0b35e", bg="#0d1117", panel="#0d1117",
         green="#3fb950", red="#f85149", purple="#a371f7", blue="#4493f8")
FONTS = {"sans": ("BG", A["fonts"]["sans"], "400 700"), "big": ("BSD", A["fonts"]["big"], "800")}
STACKS = {"sans": "BG,-apple-system,'Segoe UI',sans-serif", "big": "BSD,Impact,sans-serif"}
LOGOS = {}  # owner -> data URI, filled by build_readme.py on every run


def width(s, size, font="sans", weight=400):
    """Rendered width of s in px, from the embedded fonts' own metrics."""
    m = A["widths"]["big" if font == "big" else "sans700" if weight >= 550 else "sans400"]
    return sum(m.get(ch, .6) for ch in str(s)) * size


def t(x, y, s, size, fill=C["fg"], anchor="middle", weight=400, font="sans", extra=""):
    """Text. font: sans (Bricolage Grotesque), mono (JetBrains Mono), big (Big Shoulders Display 800), serif (Instrument Serif)."""
    f = f' font-family="{STACKS[font]}"' if font != "sans" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{f} {extra}>{esc(s)}</text>'


def tech(name, x, y, size):
    """Tech logo tile."""
    if name in A["si"]:
        k, o = size / 24 * .62, size * .19
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{size * .234:.1f}" fill="#242938"/>'
                f'<path transform="translate({x + o:.1f} {y + o:.1f}) scale({k:.4f})" d="{A["si"][name]}" fill="#7fc8ff"/>')
    return f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{A["tech"][name]}"/>'


TECH_NAMES = dict(python="Python", cpp="C++", js="JavaScript", ts="TypeScript", pytorch="PyTorch", sklearn="scikit-learn", tensorflow="TensorFlow",
                  langchain="LangChain", langgraph="LangGraph", fastapi="FastAPI", postgresql="PostgreSQL", mysql="MySQL", mongodb="MongoDB", redis="Redis",
                  rabbitmq="RabbitMQ", docker="Docker", aws="AWS", git="Git", github="GitHub", vscode="VS Code", postman="Postman", figma="Figma", linux="Linux")
STACK = [("Languages", "python js ts cpp".split()), ("AI", "pytorch tensorflow sklearn langchain langgraph".split()),
         ("Backend and data", "fastapi postgresql mysql mongodb redis rabbitmq".split()),
         ("Cloud and tools", "aws docker git github linux vscode postman figma".split())]


def logo(repo, x, y, size, rx=None, uid=""):
    """Owner logo of an open-source repo row (repo = d['oss']['repos'][i]), clipped to a rounded square (rx=size/2 gives a circle)."""
    owner = repo["name"].split("/")[0]
    rx = size * .22 if rx is None else rx
    cid = "lg%s%d" % (uid, zlib.crc32(("%s %.0f %.0f" % (owner, x, y)).encode()))
    src = LOGOS.get(owner)
    if not src:  # a repo we have no logo for still gets a mark
        return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{rx}" fill="#30363d"/>' + t(x + size / 2, y + size * .66, owner[0].upper(), size * .5, weight=700)
    return (f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{rx}"/></clipPath>'
            f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" clip-path="url(#{cid})" href="{src}"/>')


# Six honest grades on a B..A+ scale (A+ is meant to be very hard).
LEVELS = ["B", "B+", "A-", "A", "A+"]


def trophies(d):
    p = d["platforms"]
    solved = p["leetcode"]["solved"]["all"] + p["codeforces"]["solved"] + p["codechef"]["solved"]
    rows = [("Merged PRs", d["prs"]["merged"], [25, 100, 250, 500, 1500], "merge"), ("Problems solved", solved, [100, 250, 500, 900, 2000], "code"),
            ("LeetCode rating", p["leetcode"]["contest"]["rating"], [1500, 1600, 1750, 1900, 2150], "chart"),
            ("Commits", d["totals"]["commits"], [250, 750, 1500, 3000, 6000], "commit"),
            ("Day streak", d["streak"]["longest"], [7, 14, 30, 60, 120], "flame"), ("Open-source projects", d["oss"]["repo_count"], [2, 5, 10, 20, 50], "globe")]
    out = []
    for label, v, th, ic in rows:
        i = sum(v >= x for x in th) - 1
        if i < 0:
            continue
        nxt = th[i + 1] if i < 4 else th[4]
        out.append({"label": label, "value": v, "level": LEVELS[i], "icon": ic, "next": nxt, "progress": clamp((v - th[i]) / ((nxt - th[i]) or 1), 0, 1) if i < 4 else 1})
    return out


CARDS = []


def variant(name, h):
    """@variant("Short name", height) on fn(d) -> SVG markup for an 840 x height canvas. css may be included via <style>."""
    def deco(fn):
        CARDS.append((name, h, fn))
        return fn
    return deco


def document(name, h, body, w=W):
    used = [k for k in FONTS if k == "sans" or STACKS[k].split(",")[0] + "," in body]
    css = "".join(f"@font-face{{font-family:{FONTS[k][0]};font-weight:{FONTS[k][2]};src:url(data:font/woff2;base64,{FONTS[k][1]}) format('woff2')}}" for k in used)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(name)}">'
            f"<style>{css}svg{{font-family:{STACKS['sans']}}}</style>{body}</svg>")
