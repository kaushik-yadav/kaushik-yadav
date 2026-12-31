"""Shared kit for the README design variants. Each section file does `from lib import *` and registers ten @variant functions."""
import base64, json, math, random, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # profile-cards, for designs.*
sys.dont_write_bytecode = True
from designs.common import MONTHS, arc, clamp, esc, mix, num, polar, scale, smooth, wedge  # noqa
from designs.theme import fit, icon, monotone, ring, text_w, ICONS  # noqa  icon(name,x,y,size,color,width); names = ICONS keys
from designs.kit import short  # noqa  124585 -> '125k'
from designs.github import _grade_parts as grade_parts  # noqa  grade_parts(d) -> [(icon, label, raw value, weight, score 0..1)] x6
from designs.sheet import ASSETS, THEMES  # noqa

X = json.loads((HERE / "assets.json").read_text(encoding="utf8"))
W, MID = 840, 420
C = dict(THEMES["dark"], bg="#0d1117", panel="#161b22", green="#3fb950", red="#f85149", purple="#a371f7", blue="#4493f8")
# C keys: fg sub line track iris amber bg panel green red purple blue

FONTS = {"sans": ("BG", ASSETS["font"], "400 700"), "mono": ("JBM", X["fonts"]["mono"], "400 700"),
         "big": ("BSD", X["fonts"]["big"], "800"), "serif": ("ISF", X["fonts"]["serif"], "400")}
STACKS = {"sans": "BG,-apple-system,'Segoe UI',sans-serif", "mono": "JBM,Consolas,monospace", "big": "BSD,Impact,sans-serif", "serif": "ISF,Georgia,serif"}


def t(x, y, s, size, fill=C["fg"], anchor="middle", weight=400, font="sans", extra=""):
    """Text. font: sans (Bricolage Grotesque), mono (JetBrains Mono), big (Big Shoulders Display 800), serif (Instrument Serif)."""
    f = f' font-family="{STACKS[font]}"' if font != "sans" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{f} {extra}>{esc(s)}</text>'


def tech(name, x, y, size):
    """Tech logo tile. python cpp js ts pytorch sklearn tensorflow langchain langgraph fastapi postgresql mysql mongodb redis rabbitmq
    docker aws git github vscode postman figma linux"""
    if name in X["si"]:
        k = size / 24 * .62
        o = size * .19
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{size * .234:.1f}" fill="#242938"/>'
                f'<path transform="translate({x + o:.1f} {y + o:.1f}) scale({k:.4f})" d="{X["si"][name]}" fill="#7fc8ff"/>')
    b64 = X["mysql"] if name == "mysql" else ASSETS["tech"]["dark"][name]
    return f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{b64}"/>'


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
    cid = f"lg{uid}{abs(hash((owner, round(x), round(y)))) % 10**8}"
    src = X["avatars"].get(owner)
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


VARIANTS = []


def variant(name, h):
    """@variant("Short name", height) on fn(d) -> SVG markup for an 840 x height canvas. css may be included via <style>."""
    def deco(fn):
        VARIANTS.append((name, h, fn))
        return fn
    return deco


def document(name, h, body):
    used = [k for k in FONTS if k == "sans" or STACKS[k].split(",")[0] + "," in body]
    css = "".join(f"@font-face{{font-family:{FONTS[k][0]};font-weight:{FONTS[k][2]};src:url(data:font/woff2;base64,{FONTS[k][1]}) format('woff2')}}" for k in used)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(name)}">'
            f"<style>{css}svg{{font-family:{STACKS['sans']}}}</style>{body}</svg>")


# ---- added for round 3 -------------------------------------------------------------------------------------------------
LOGOS = X["logos"]  # slug -> {"title", "hex", "path"} on a 24x24 grid (Simple Icons). Some hex colours are near black: lighten them on dark.
LINKS = [("linkedin", "LinkedIn", "https://www.linkedin.com/in/kaushik-yadav05"), ("leetcode", "LeetCode", "https://leetcode.com/kaushik-yadav/"),
         ("gmail", "Email", "mailto:kaushiky005@gmail.com"), ("codeforces", "Codeforces", "https://codeforces.com/profile/kaushik_yadav"),
         ("codechef", "CodeChef", "https://www.codechef.com/users/kaushik_yadav")]


def mark(slug, x, y, size, fill=None):
    """A single-colour logo path, size x size at (x, y). slug: any LOGOS key, or a contact key (linkedin leetcode gmail codeforces codechef)."""
    if slug in X["brand"]:
        return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{X["brand"][slug]}" fill="{fill or C["fg"]}"/>'
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{LOGOS[slug]["path"]}" fill="{fill or LOGOS[slug]["hex"]}"/>'


COLOR_LOGOS = X.get("color", {})  # full-colour logos: pinecone, chroma, langsmith (data URIs)


def colorlogo(name, x, y, size):
    """Full-colour logo image (pinecone, chroma, langsmith), size x size at (x, y)."""
    return f'<image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="{COLOR_LOGOS[name]}"/>'
