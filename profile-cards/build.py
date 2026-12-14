"""Fetch stats (private work included) and render every card design to SVG.

  python profile-cards/build.py                         # fetch with $GH_TOKEN, write metrics/cards/*.svg
  python profile-cards/build.py --data stats.json       # re-render from saved stats, no API calls
  python profile-cards/build.py --save-data stats.json  # also keep the stats (aggregates only; still keep it out of git)
"""
import argparse
import json
import os
import sys
import traceback
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from designs import load_all  # noqa: E402
from fetch import collect, summarize  # noqa: E402
from platforms import collect_platforms  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="render from this saved stats JSON instead of calling the API")
    ap.add_argument("--save-data", help="write the fetched stats JSON here")
    ap.add_argument("--out", default=str(HERE.parent / "metrics" / "cards"))
    ap.add_argument("--only", help="comma-separated design ids to render")
    ap.add_argument("--catalog", help="write the list of designs (id, title, group, size) as JSON here")
    ap.add_argument("--refresh-platforms", action="store_true", help="with --data, re-fetch LeetCode/Codeforces/CodeChef")
    args = ap.parse_args()

    config = json.loads((HERE / "config.json").read_text(encoding="utf8"))
    if args.data:
        data = json.loads(Path(args.data).read_text(encoding="utf8"))
        if args.refresh_platforms or "platforms" not in data:
            data["platforms"] = collect_platforms(config)
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("Set GH_TOKEN to a token for your own account (classic PAT with repo + read:user).")
        data = summarize(collect(token))
        data["platforms"] = collect_platforms(config)
    data["featured"] = config.get("featured") or []
    if args.save_data:
        Path(args.save_data).parent.mkdir(parents=True, exist_ok=True)
        Path(args.save_data).write_text(json.dumps(data, indent=1), encoding="utf8")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    wanted = set(args.only.split(",")) if args.only else None
    designs = [d for d in load_all() if not wanted or d["id"] in wanted]
    ok, failed = 0, []
    for d in designs:
        try:
            doc = d["render"](data)
            ET.fromstring(doc)  # GitHub refuses malformed SVG, so fail here instead
            (out / f"{d['id']}.svg").write_text(doc, encoding="utf8")
            ok += 1
        except Exception as e:  # one broken design must not stop the weekly run
            failed.append(d["id"])
            print(f"::warning::card '{d['id']}' failed: {e}", file=sys.stderr)
            traceback.print_exc()
    if args.catalog:
        meta = [{k: d[k] for k in ("id", "title", "group", "desc", "width", "height")} for d in designs]
        Path(args.catalog).write_text(json.dumps(meta, indent=1), encoding="utf8")
    print(f"rendered {ok}/{len(designs)} cards to {out}" + (f"; failed: {', '.join(failed)}" if failed else ""))
    if designs and not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
