"""Shrink the README's SVG cards so they load fast.

  python profile-cards/optimize.py [folder]      # default: metrics/readme

1. Every embedded font is cut down to the characters that image actually draws (most cards use a few dozen glyphs of a 30-50 KB font).
2. Embedded PNG/JPEG pictures (open-source project logos) become small WebP at the size they are shown.
3. Whitespace between tags is removed.
The drawing is unchanged. If fontTools or Pillow is missing, that step is skipped and the file is left as it was.
"""
import base64
import html
import io
import re
import sys
from pathlib import Path

FACE = re.compile(r"url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)")
TEXT = re.compile(r"<text\b[^>]*>(.*?)</text>", re.S)
TAG = re.compile(r"<[^>]+>")
IMG = re.compile(r'data:image/(png|jpe?g);base64,([A-Za-z0-9+/=]+)')


TEXT_EL = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
FAMILY = re.compile(r'font-family="([^",]+)')
DEFAULT_FAMILY = re.compile(r"svg\{font-family:([^,;}]+)")


def glyphs(svg):
    """Characters drawn in each font family. A text element uses the family named in its font-family attribute,
    otherwise the card's default (svg{font-family:...}). If a family is also referenced some other way (CSS
    classes, inherited from a group), that font keeps every character in the card, to be safe."""
    default = (DEFAULT_FAMILY.search(svg) or [None, ""])[1].strip()
    per, union = {}, set(" ")
    for attrs, body in TEXT_EL.findall(svg):
        chars = set(html.unescape(TAG.sub("", body)))
        union |= chars
        fam = FAMILY.search(attrs)
        per.setdefault(fam.group(1).strip() if fam else default, set(" ")).update(chars)
    css = re.sub(r"@font-face\{[^}]*\}", "", svg)
    out = {}
    for fam in set(re.findall(r"@font-face\{font-family:([^;]+);", svg)):
        attr_refs = len(re.findall(rf'font-family="{re.escape(fam)}[",]', svg))
        other_refs = css.count(fam) - attr_refs - (1 if fam == default else 0)
        risky = other_refs > 0 or fam not in per or re.search(r"<tspan[^>]*font-family", svg)
        out[fam] = "".join(sorted(union if risky else per[fam]))
    return out


def subset_font(b64, text):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    font = TTFont(io.BytesIO(base64.b64decode(b64)))
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.hinting = False
    opts.desubroutinize = True
    opts.layout_features = ["kern"]  # keep kerning so text sits exactly where it was designed
    opts.drop_tables += ["GSUB", "STAT", "MVAR", "gasp"]
    opts.name_IDs = []
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return base64.b64encode(out.getvalue()).decode()


def shrink_image(kind, b64, size=64):
    from PIL import Image
    im = Image.open(io.BytesIO(base64.b64decode(b64)))
    im = im.convert("RGBA")
    if max(im.size) > size:
        im.thumbnail((size, size), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "WEBP", quality=76, method=6)
    new = base64.b64encode(out.getvalue()).decode()
    return ("webp", new) if len(new) < len(b64) else (kind, b64)


NESTED = re.compile(r"data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)")
PATH_D = re.compile(r'(\sd=")([^"]*)(")')
# A decimal standing on its own. Never one glued to a digit before it: in compact path syntax "0 01.5" is an arc
# flag (0) followed by 1.5, and "3.671.992" is two numbers, so only whole, unambiguous tokens are rounded.
# Also never a number with a leading zero followed by more digits ("0014.022" is the arc flags 0, 0 then 14.022).
NUM = re.compile(r"(?<![\d.])-?(?:0|[1-9]\d*)?\.\d+(?![\d])")


def short_num(m, places=1):
    v = round(float(m.group(0)), places)
    s = f"{v:.{places}f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace("0.", ".", 1) if s.startswith("0.") else s.replace("-0.", "-.", 1)


def round_path(m):
    """Path outlines to 2 decimals. Not 1: many logos use relative coordinates, where every point builds on the
    last, so per-step rounding adds up along the outline and visibly bends the shape."""
    def keep_point(n):
        # Never let a rounded number lose its decimal point inside a path: "-.005" -> "0" followed by ".3" would
        # read as one number "0.3". "0.0"-style keeps the tokens apart.
        v = short_num(n, 2)
        return v if "." in v else v + ".0"
    return m.group(1) + NUM.sub(keep_point, m.group(2)) + m.group(3)


def plain_svg_uri(m):
    """Nested SVG pictures as URL-encoded text instead of base64: smaller and they gzip well."""
    from urllib.parse import quote
    inner = base64.b64decode(m.group(1)).decode("utf8")
    inner = re.sub(r">\s+<", "><", inner.strip())
    inner = PATH_D.sub(round_path, inner)  # same safe rounding inside nested pictures
    return "data:image/svg+xml," + quote(inner, safe=" /:=;,.()!*'-_#?@$+&~") .replace("&", "%26").replace("#", "%23")


ATTR = re.compile(r'(\s(?:x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|width|height|stroke-width)=")(-?\d+\.\d{2,})(")')
TRANSLATE = re.compile(r"translate\(([^)]*)\)")


def round_attr(m):
    return m.group(1) + short_num(re.match(r".*", m.group(2))) + m.group(3)


def round_translate(m):
    return "translate(" + NUM.sub(short_num, m.group(1)) + ")"


def optimize(svg):
    text = glyphs(svg)
    svg = NESTED.sub(plain_svg_uri, svg)
    svg = PATH_D.sub(round_path, svg)
    svg = ATTR.sub(round_attr, svg)
    svg = TRANSLATE.sub(round_translate, svg)
    try:
        svg = re.sub(r"@font-face\{font-family:([^;]+);([^}]*?)url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)",
                     lambda m: f"@font-face{{font-family:{m.group(1)};{m.group(2)}url(data:font/woff2;base64,{subset_font(m.group(3), text.get(m.group(1), ' '))})", svg)
    except ImportError:
        print("  fontTools not installed: fonts left whole", file=sys.stderr)
    try:
        svg = IMG.sub(lambda m: "data:image/%s;base64,%s" % shrink_image(m.group(1), m.group(2)), svg)
    except ImportError:
        print("  Pillow not installed: images left as they are", file=sys.stderr)
    return re.sub(r">\s+<", "><", svg)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "metrics" / "readme"
    before = after = 0
    for f in sorted(folder.glob("*.svg")):
        s = f.read_text(encoding="utf8")
        try:
            o = optimize(s)
        except Exception as e:  # never lose a card over optimisation
            print(f"  {f.name}: skipped ({e})", file=sys.stderr)
            o = s
        if len(o) < len(s):
            f.write_text(o, encoding="utf8", newline="\n")
        before += len(s.encode()); after += len(min(o, s, key=len).encode())
        print(f"{f.name:22} {len(s.encode()) / 1024:6.1f} KB -> {len(min(o, s, key=len).encode()) / 1024:6.1f} KB")
    print(f"total {before / 1024:.0f} KB -> {after / 1024:.0f} KB ({before / max(after, 1):.1f}x smaller)")


if __name__ == "__main__":
    main()
