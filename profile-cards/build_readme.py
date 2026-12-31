"""Draw the profile README's live images from GitHub data (private work included).

  python profile-cards/build_readme.py                      # fetch with $GH_TOKEN, write metrics/readme/*.svg
  python profile-cards/build_readme.py --data stats.json    # redraw from saved stats (views taken from the file, or fetched)

Redrawn every run: grade.svg (GitHub activity mountains), views.svg, oss.svg (Collector cards, every project), coding.svg.
Fixed images, kept as committed: header.svg (animated banner), stack.svg, intro.svg, link-*.svg.
"""
import argparse
import base64
import importlib
import json
import os
import sys
import traceback
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE / "vendored"))
sys.dont_write_bytecode = True

from readme import extras, lib, views  # noqa: E402

CARDS = []  # readme/ package cards still drawn here (oss and trophies moved/removed)
VIEWS_USER = "kaushikyadav"  # the counter the profile has used since 2024 (the README loads it as a hidden image, so visits count)


def fetch_logos(repos, logos):
    """Owner pictures for every open-source project, so a new project brings its own logo."""
    for owner in {r["name"].split("/")[0] for r in repos}:
        try:
            with urllib.request.urlopen(f"https://github.com/{owner}.png?size=96", timeout=30) as r:
                logos[owner] = f"data:{r.headers.get_content_type()};base64,{base64.b64encode(r.read()).decode()}"
        except OSError as e:
            print(f"warning: no logo for {owner}: {e}", file=sys.stderr)  # the card shows its initial instead


def mountain(d):
    """The GitHub activity card: vendored variant code in profile-cards/vendored."""
    import lib as mlib  # the vendored helper module (not readme.lib)
    import cmount2
    name, h, fn = next(v for v in mlib.VARIANTS if v[0] == "Final: toothed coin")
    return mlib.document("GitHub activity", h, fn(d))


def open_source(d):
    """Open Source Contributions: Collector cards, one card per project however many there are."""
    import re
    import lib as mlib
    import oss3a
    mlib.X["avatars"].update(lib.LOGOS)  # tonight's owner logos, so a new project brings its own
    body = oss3a.shell(*oss3a.v2(d))
    h = int(re.search(r'data-h="(\d+)"', body).group(1))
    return mlib.document("Open source contributions", h, body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="draw from this saved stats JSON instead of calling the API")
    ap.add_argument("--out", default=str(HERE.parent / "metrics" / "readme"))
    args = ap.parse_args()
    if args.data:
        d = json.loads(Path(args.data).read_text(encoding="utf8"))
    else:
        from fetch import collect, summarize
        from platforms import collect_platforms
        token = os.environ.get("GH_TOKEN")
        if not token:
            sys.exit("Set GH_TOKEN to a classic token for your own account (repo + read:user).")
        d = summarize(collect(token))
        d["platforms"] = collect_platforms(json.loads((HERE / "config.json").read_text(encoding="utf8")))
    fetch_logos(d["oss"]["repos"], lib.LOGOS)

    jobs = []
    for name in CARDS:
        lib.CARDS.clear()
        sys.modules.pop(f"readme.{name}", None)
        importlib.import_module(f"readme.{name}")
        jobs.append((name, *lib.CARDS[0]))
    jobs.append(("coding", "Competitive programming", 268, extras.coding))
    out, failed = Path(args.out), []
    out.mkdir(parents=True, exist_ok=True)
    files = {n: (lambda title=title, h=h, fn=fn: lib.document(title, h, fn(d))) for n, title, h, fn in jobs}
    files["grade"] = lambda: mountain(d)
    files["oss"] = lambda: open_source(d)
    files["views"] = lambda: lib.document("Profile views", views.H, views.card(d.get("views") or views.fetch_views(VIEWS_USER)))
    for name, draw in files.items():
        try:
            svg = draw()
            ET.fromstring(svg)  # GitHub refuses malformed SVG
            (out / f"{name}.svg").write_text(svg, encoding="utf8", newline="\n")
        except Exception:  # keep the previous image rather than lose the whole run
            failed.append(name)
            traceback.print_exc()
    print(f"drew {len(files) - len(failed)} of {len(files)} images" + (f"; kept the old {', '.join(failed)}" if failed else ""))
    try:  # shrink what was just drawn (fonts cut to the glyphs used, logos to WebP): the README loads much faster
        import optimize
        for name in files:
            f = out / f"{name}.svg"
            if name not in failed and f.exists():
                f.write_text(optimize.optimize(f.read_text(encoding="utf8")), encoding="utf8", newline="\n")
    except Exception:
        traceback.print_exc()  # an unoptimised card is still a correct card
    if len(failed) == len(files):
        sys.exit(1)


if __name__ == "__main__":
    main()
