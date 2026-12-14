"""Public competitive-programming profiles: LeetCode (GraphQL), Codeforces (official API), CodeChef (profile page).

None of these need a login. Each fetcher returns None instead of raising, so one site being down
never blocks the weekly run; cards for that site are simply skipped.
"""
import json
import re
import sys
import time
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def _get(url, body=None, headers=None, raw=False):
    hdrs = {"User-Agent": UA, **(headers or {})}
    data = json.dumps(body).encode() if body is not None else None
    if data:
        hdrs["Content-Type"] = "application/json"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=hdrs), timeout=60) as r:
                payload = r.read().decode("utf8", "replace")
                return payload if raw else json.loads(payload)
        except Exception as e:  # network blips and rate limits are retried, then given up on
            if attempt == 3:
                raise
            print(f"retrying {url}: {e}", file=sys.stderr)
            time.sleep(4 * (attempt + 1))


def _safe(name, fn, handle):
    if not handle:
        return None
    try:
        return fn(handle)
    except Exception as e:
        print(f"::warning::{name} profile '{handle}' could not be fetched: {e}", file=sys.stderr)
        return None


LEETCODE_QUERY = """query($u: String!) {
  matchedUser(username: $u) {
    username profile { ranking realName }
    submitStatsGlobal { acSubmissionNum { difficulty count submissions } }
    badges { name }
    languageProblemCount { languageName problemsSolved }
    tagProblemCounts { advanced { tagName problemsSolved } intermediate { tagName problemsSolved } fundamental { tagName problemsSolved } }
    userCalendar { streak totalActiveDays submissionCalendar }
  }
  allQuestionsCount { difficulty count }
  userContestRanking(username: $u) { attendedContestsCount rating globalRanking totalParticipants topPercentage badge { name } }
  userContestRankingHistory(username: $u) { attended rating ranking contest { title startTime } }
  recentAcSubmissionList(username: $u, limit: 8) { title timestamp }
}"""


def leetcode(username):
    out = _get("https://leetcode.com/graphql", {"query": LEETCODE_QUERY, "variables": {"u": username}},
               {"Referer": f"https://leetcode.com/{username}/"})["data"]
    u = out["matchedUser"]
    if not u:
        raise ValueError("user not found")
    solved = {s["difficulty"].lower(): s["count"] for s in u["submitStatsGlobal"]["acSubmissionNum"]}
    attempts = {s["difficulty"].lower(): s["submissions"] for s in u["submitStatsGlobal"]["acSubmissionNum"]}
    totals = {q["difficulty"].lower(): q["count"] for q in out["allQuestionsCount"]}
    cal = json.loads(u["userCalendar"]["submissionCalendar"] or "{}")
    days = Counter()
    for ts, n in cal.items():
        days[datetime.fromtimestamp(int(ts), timezone.utc).date().isoformat()] += n
    tags = []
    for level in ("advanced", "intermediate", "fundamental"):
        tags += [{"name": t["tagName"], "solved": t["problemsSolved"], "level": level} for t in u["tagProblemCounts"][level]]
    contest = out["userContestRanking"] or {}
    history = [{"date": datetime.fromtimestamp(h["contest"]["startTime"], timezone.utc).date().isoformat(),
                "rating": round(h["rating"]), "rank": h["ranking"], "title": h["contest"]["title"]}
               for h in (out["userContestRankingHistory"] or []) if h["attended"]]
    return {
        "username": u["username"], "ranking": u["profile"]["ranking"],
        "solved": {k: solved.get(k, 0) for k in ("all", "easy", "medium", "hard")},
        "total": {k: totals.get(k, 0) for k in ("all", "easy", "medium", "hard")},
        "acceptance": round(solved.get("all", 0) / max(1, attempts.get("all", 0)) * 100, 1),
        "badges": [b["name"] for b in u["badges"]],
        "languages": sorted(({"name": l["languageName"], "solved": l["problemsSolved"]} for l in u["languageProblemCount"]),
                            key=lambda x: -x["solved"]),
        "tags": sorted(tags, key=lambda t: -t["solved"]),
        "streak": u["userCalendar"]["streak"], "active_days": u["userCalendar"]["totalActiveDays"],
        "days": sorted(days.items()),
        "contest": {"rating": round(contest.get("rating") or 0), "attended": contest.get("attendedContestsCount") or 0,
                    "global_rank": contest.get("globalRanking"), "participants": contest.get("totalParticipants"),
                    "top_percent": contest.get("topPercentage"), "badge": (contest.get("badge") or {}).get("name")},
        "contest_history": history,
        "recent": [{"title": r["title"], "date": datetime.fromtimestamp(int(r["timestamp"]), timezone.utc).date().isoformat()}
                   for r in out["recentAcSubmissionList"] or []],
    }


CF_RANKS = [(0, "newbie", "#808080"), (1200, "pupil", "#008000"), (1400, "specialist", "#03a89e"), (1600, "expert", "#0000ff"),
            (1900, "candidate master", "#aa00aa"), (2100, "master", "#ff8c00"), (2300, "international master", "#ff8c00"),
            (2400, "grandmaster", "#ff0000"), (2600, "international grandmaster", "#ff0000"), (3000, "legendary grandmaster", "#ff0000")]


def cf_rank(rating):
    return next((name, color) for floor, name, color in reversed(CF_RANKS) if rating >= floor)


def codeforces(handle):
    info = _get(f"https://codeforces.com/api/user.info?handles={handle}")["result"][0]
    rating = _get(f"https://codeforces.com/api/user.rating?handle={handle}")["result"]
    subs = _get(f"https://codeforces.com/api/user.status?handle={handle}")["result"]
    solved, tags, by_rating, langs, verdicts, days = {}, Counter(), Counter(), Counter(), Counter(), Counter()
    for s in subs:
        verdicts[s.get("verdict") or "TESTING"] += 1
        langs[re.sub(r"\s*\(.*\)|\s+\d.*$", "", s["programmingLanguage"]).strip()] += 1
        days[datetime.fromtimestamp(s["creationTimeSeconds"], timezone.utc).date().isoformat()] += 1
        p = s["problem"]
        key = (p.get("contestId"), p["index"])
        if s.get("verdict") == "OK" and key not in solved:
            solved[key] = p
            tags.update(p.get("tags", []))
            if p.get("rating"):
                by_rating[p["rating"]] += 1
    cur = info.get("rating", 0)
    return {
        "handle": info["handle"], "rating": cur, "max_rating": info.get("maxRating", 0),
        "rank": info.get("rank", "unrated"), "max_rank": info.get("maxRank", "unrated"),
        "rank_color": cf_rank(cur)[1], "max_rank_color": cf_rank(info.get("maxRating", 0))[1],
        "contribution": info.get("contribution", 0), "friends": info.get("friendOfCount", 0),
        "registered": datetime.fromtimestamp(info["registrationTimeSeconds"], timezone.utc).date().isoformat(),
        "contests": len(rating), "solved": len(solved), "submissions": len(subs),
        "accepted": verdicts.get("OK", 0),
        "verdicts": dict(verdicts.most_common()), "languages": dict(langs.most_common()),
        "tags": dict(tags.most_common()), "by_rating": dict(sorted(by_rating.items())),
        "history": [{"date": datetime.fromtimestamp(r["ratingUpdateTimeSeconds"], timezone.utc).date().isoformat(),
                     "rating": r["newRating"], "delta": r["newRating"] - r["oldRating"], "rank": r["rank"], "name": r["contestName"]}
                    for r in rating],
        "best_rank": min((r["rank"] for r in rating), default=None),
        "days": sorted(days.items()),
    }


CC_STARS = [(0, 1, "#666666"), (1400, 2, "#1e7d22"), (1600, 3, "#3366cc"), (1800, 4, "#684273"),
            (2000, 5, "#ffbf00"), (2200, 6, "#ff7f00"), (2500, 7, "#d0011b")]


def codechef(handle):
    page = _get(f"https://www.codechef.com/users/{handle}", raw=True)
    rating = re.search(r'class="rating-number">\s*(\d+)', page)
    if not rating:
        raise ValueError("profile layout not recognised")
    rating = int(rating.group(1))
    highest = re.search(r"Highest Rating\s*(\d+)", page)
    division = re.search(r'class="rating-number">\s*\d+\s*</div>\s*<div>\(([^)]+)\)', page)
    solved = re.search(r"Total Problems Solved:\s*(\d+)", page)
    hist = re.search(r'"date_versus_rating":\{"all":(\[.*?\])', page, re.S)
    history = []
    if hist:
        for h in json.loads(hist.group(1)):
            history.append({"date": h["end_date"][:10], "rating": int(h["rating"]), "rank": int(h["rank"]), "name": h["name"]})
    ranks = re.findall(r"<strong>\s*(\d+|Inactive)\s*</strong>\s*</a>\s*(Global|Country) Rank", page)
    stars, color = next((s, c) for floor, s, c in reversed(CC_STARS) if rating >= floor)
    return {
        "handle": handle, "rating": rating, "highest": int(highest.group(1)) if highest else rating,
        "stars": stars, "star_color": color, "division": division.group(1) if division else None,
        "solved": int(solved.group(1)) if solved else None, "contests": len(history),
        "global_rank": next((r for r, k in ranks if k == "Global"), None),
        "country_rank": next((r for r, k in ranks if k == "Country"), None),
        "history": history, "best_rank": min((h["rank"] for h in history), default=None),
    }


def collect_platforms(cfg):
    return {
        "leetcode": _safe("LeetCode", leetcode, cfg.get("leetcode")),
        "codeforces": _safe("Codeforces", codeforces, cfg.get("codeforces")),
        "codechef": _safe("CodeChef", codechef, cfg.get("codechef")),
    }


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {"leetcode": "kaushik-yadav", "codeforces": "kaushik_yadav", "codechef": "kaushik_yadav"}
    out = collect_platforms(cfg)
    print(json.dumps({k: (None if v is None else {kk: vv for kk, vv in v.items() if kk not in ("days", "history", "contest_history", "tags")})
                      for k, v in out.items()}, indent=1, default=str)[:3000])
