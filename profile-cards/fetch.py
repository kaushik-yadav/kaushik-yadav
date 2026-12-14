"""Collects the token owner's GitHub activity, private work included, and reduces it to aggregate stats.

Private repositories only ever contribute counts and dates. No private repo names, owners or
descriptions are kept, so every card generated from this data is safe to publish.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone

API = "https://api.github.com"
TZ = timezone(timedelta(hours=float(os.environ.get("CARDS_UTC_OFFSET", "5.5"))))
# Notebook byte counts are mostly stored cell outputs, so they swamp real code unless damped.
LANGUAGE_WEIGHTS = {"Jupyter Notebook": 0.1}

TIERS = ["C", "B", "A", "AA", "AAA", "S", "SS", "SSS"]
TROPHIES = [  # thresholds for C, B, A, AA, AAA, S, SS, SSS; S and above stay rare even for very active developers
    ("contributions", "Shipper", "Contributions", [100, 300, 1000, 2500, 5000, 10000, 20000, 40000]),
    ("commits", "Committer", "Commits", [100, 250, 500, 1000, 2500, 5000, 10000, 25000]),
    ("prs", "PR Machine", "Pull requests", [10, 50, 150, 300, 600, 1200, 2500, 5000]),
    ("merged", "Closer", "Merged PRs", [5, 25, 100, 250, 500, 1000, 2000, 4000]),
    ("reviews", "Reviewer", "Reviews", [5, 25, 100, 250, 500, 1000, 2500, 5000]),
    ("issues", "Bug Hunter", "Issues", [5, 20, 50, 150, 400, 1000, 2500, 5000]),
    ("stars", "Stargazer", "Stars earned", [10, 50, 200, 500, 1000, 5000, 10000, 50000]),
    ("followers", "Magnet", "Followers", [10, 50, 100, 250, 500, 1000, 5000, 10000]),
    ("repos", "Builder", "Repositories", [10, 25, 50, 100, 200, 400, 800, 1500]),
    ("streak", "Marathoner", "Longest streak (days)", [7, 14, 30, 60, 100, 200, 365, 730]),
    ("languages", "Polyglot", "Languages", [2, 3, 5, 8, 12, 16, 20, 25]),
    ("years", "Veteran", "Years on GitHub", [1, 2, 3, 5, 7, 10, 12, 15]),
    ("private", "Stealth Mode", "Private contributions", [50, 200, 500, 1000, 2500, 5000, 10000, 20000]),
]


class GitHub:
    def __init__(self, token):
        self.token = token

    def _open(self, url, body=None, raw=False):
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json", "User-Agent": "profile-cards"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        for attempt in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=90) as r:
                    payload = r.read()
                    return (payload, r.headers.get("content-type", "")) if raw else json.loads(payload)
            except urllib.error.HTTPError as e:
                text = e.read().decode("utf8", "replace")
                retry = e.code in (502, 503, 504) or (e.code in (403, 429) and "rate limit" in text.lower())
                if not retry or attempt == 5:
                    raise RuntimeError(f"GitHub API {e.code} for {url}: {text[:300]}") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if attempt == 5:
                    raise RuntimeError(f"GitHub API unreachable for {url}: {e}") from None
            time.sleep(min(60, 3 * 2 ** attempt))

    def rest(self, path):
        return self._open(f"{API}{path}")

    def gql(self, query, **variables):
        out = self._open(f"{API}/graphql", {"query": query, "variables": variables})
        if out.get("errors"):
            msg = "; ".join(e.get("message", "") for e in out["errors"])[:400]
            if not out.get("data"):
                raise RuntimeError(f"GraphQL failed: {msg}")
            print(f"warning: partial GraphQL result: {msg}", file=sys.stderr)
        return out["data"]

    def pages(self, query, path, **variables):
        cursor = None
        while True:
            conn = self.gql(query, cursor=cursor, **variables)
            for key in path:
                conn = conn[key]
            yield from (n for n in conn["nodes"] if n)
            if not conn["pageInfo"]["hasNextPage"]:
                return
            cursor = conn["pageInfo"]["endCursor"]


VIEWER = """query { viewer { id login name bio createdAt avatarUrl(size: 240)
  followers { totalCount } following { totalCount } organizations { totalCount }
  starredRepositories { totalCount } gists { totalCount } pullRequests { totalCount } issues { totalCount }
  repositoriesContributedTo(includeUserRepositories: false, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, PULL_REQUEST_REVIEW]) { totalCount } } }"""

YEAR_FIELDS = """restrictedContributionsCount totalCommitContributions totalIssueContributions
  totalPullRequestContributions totalPullRequestReviewContributions totalRepositoryContributions
  contributionCalendar { weeks { contributionDays { date contributionCount } } }"""

PRS = """query($cursor: String) { viewer { pullRequests(first: 100, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
  pageInfo { hasNextPage endCursor } nodes { createdAt mergedAt merged state additions deletions title number repository { isPrivate nameWithOwner stargazerCount owner { login } primaryLanguage { name color } } } } } }"""

ISSUES = """query($cursor: String) { viewer { issues(first: 100, after: $cursor) {
  pageInfo { hasNextPage endCursor } nodes { createdAt closed title number repository { isPrivate nameWithOwner stargazerCount owner { login } primaryLanguage { name color } } } } } }"""

REVIEWS = """query($cursor: String, $q: String!, $login: String!) { search(query: $q, type: ISSUE, first: 50, after: $cursor) {
  pageInfo { hasNextPage endCursor } nodes { ... on PullRequest { repository { isPrivate nameWithOwner stargazerCount owner { login } primaryLanguage { name color } } reviews(author: $login, first: 30) { nodes { submittedAt } } } } } }"""

REPOS = """query($cursor: String, $uid: ID!) { viewer { repositories(first: 50, after: $cursor,
  ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], affiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]) {
  pageInfo { hasNextPage endCursor } nodes { name description isPrivate isFork isArchived owner { login } stargazerCount forkCount pushedAt createdAt homepageUrl
  repositoryTopics(first: 8) { nodes { topic { name } } }
  primaryLanguage { name color } languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
  defaultBranchRef { target { ... on Commit { mine: history(author: {id: $uid}) { totalCount } all: history { totalCount } } } } } } } }"""


def public_bits(item, login, titled=True):
    """Repo name, owner, stars and title are kept only for public repos; private ones are reduced to a flag."""
    repo = item.get("repository") or {}
    if repo.get("isPrivate", True):
        return {"private": True}
    out = {"private": False, "repo": repo["nameWithOwner"], "own": repo["owner"]["login"].lower() == login.lower(),
           "stars": repo["stargazerCount"], "lang": (repo.get("primaryLanguage") or {}).get("name"),
           "color": (repo.get("primaryLanguage") or {}).get("color")}
    if titled:
        out.update(title=item.get("title"), number=item.get("number"))
    return out


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(TZ)


def collect(token):
    """Raw pull from the API. Returns plain dicts; private repos are reduced to flags here."""
    gh = GitHub(token)
    viewer = gh.gql(VIEWER)["viewer"]
    login = viewer["login"]
    now = datetime.now(timezone.utc)
    created = parse_ts(viewer["createdAt"])

    windows = [(y, datetime(y, 1, 1, tzinfo=timezone.utc), min(datetime(y, 12, 31, 23, 59, 59, tzinfo=timezone.utc), now))
               for y in range(created.year, now.year + 1)]
    fields = " ".join(f'y{y}: contributionsCollection(from: "{s:%Y-%m-%dT%H:%M:%SZ}", to: "{e:%Y-%m-%dT%H:%M:%SZ}") {{ {YEAR_FIELDS} }}'
                      for y, s, e in windows)
    years = gh.gql(f"query {{ viewer {{ {fields} }} }}")["viewer"]
    print(f"calendar: {len(years)} years", file=sys.stderr)

    prs = list(gh.pages(PRS, ["viewer", "pullRequests"]))
    issues = list(gh.pages(ISSUES, ["viewer", "issues"]))
    reviewed = list(gh.pages(REVIEWS, ["search"], q=f"is:pr reviewed-by:{login} -author:{login}", login=login))
    print(f"prs: {len(prs)}, issues: {len(issues)}, reviewed prs: {len(reviewed)}", file=sys.stderr)

    repos = list(gh.pages(REPOS, ["viewer", "repositories"], uid=viewer["id"]))
    print(f"repos visible: {len(repos)}", file=sys.stderr)

    commit_total, commits, seen = 0, [], set()
    for page in range(1, 11):  # the search API returns at most 1000 results
        res = gh.rest(f"/search/commits?q=author:{login}&sort=author-date&order=desc&per_page=100&page={page}")
        commit_total = res["total_count"]
        for it in res["items"]:
            if it["sha"] not in seen:
                seen.add(it["sha"])
                repo = it["repository"]
                row = {"at": it["commit"]["author"]["date"], "private": repo["private"]}
                if not repo["private"]:
                    row.update(repo=repo["full_name"], own=repo["owner"]["login"].lower() == login.lower())
                commits.append(row)
        if len(res["items"]) < 100:
            break
        time.sleep(2.2)  # search allows 30 requests a minute
    print(f"commits: {commit_total} total, {len(commits)} with timestamps", file=sys.stderr)

    # Stars and language for outside public repos you committed to (commit search doesn't return them).
    outside = sorted({c["repo"] for c in commits if c.get("repo") and not c.get("own")})[:40]
    repo_info = {}
    if outside:
        parts = []
        for i, full in enumerate(outside):
            owner, name = full.split("/", 1)
            parts.append(f'r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) '
                         '{ nameWithOwner stargazerCount primaryLanguage { name color } }')
        try:
            for v in gh.gql("query { " + " ".join(parts) + " }").values():
                if v:
                    repo_info[v["nameWithOwner"]] = {"stars": v["stargazerCount"], "lang": (v["primaryLanguage"] or {}).get("name"),
                                                     "color": (v["primaryLanguage"] or {}).get("color")}
        except RuntimeError as e:
            print(f"warning: outside repo details skipped: {e}", file=sys.stderr)

    avatar = None
    try:
        blob, ctype = gh._open(viewer["avatarUrl"], raw=True)
        avatar = f"data:{ctype.split(';')[0] or 'image/png'};base64,{base64.b64encode(blob).decode()}"
    except RuntimeError as e:
        print(f"warning: avatar skipped: {e}", file=sys.stderr)

    repo_rows = []
    for r in repos:
        hist = ((r.get("defaultBranchRef") or {}).get("target") or {})
        own = r["owner"]["login"].lower() == login.lower()
        row = {
            "own": own, "private": r["isPrivate"], "fork": r["isFork"], "stars": r["stargazerCount"], "forks": r["forkCount"],
            "mine": (hist.get("mine") or {}).get("totalCount", 0), "all": (hist.get("all") or {}).get("totalCount", 0),
            "languages": [(e["node"]["name"], e["node"]["color"], e["size"]) for e in r["languages"]["edges"]],
        }
        if own and not r["isPrivate"]:  # public metadata is fine to keep
            row.update(name=r["name"], description=r["description"], pushed=r["pushedAt"], created=r["createdAt"],
                       homepage=r["homepageUrl"] or None, archived=r["isArchived"],
                       topics=[t["topic"]["name"] for t in r["repositoryTopics"]["nodes"]],
                       language=(r["primaryLanguage"] or {}).get("name"), color=(r["primaryLanguage"] or {}).get("color"))
        repo_rows.append(row)

    return {
        "viewer": {k: viewer[k] for k in ("login", "name", "bio", "createdAt")},
        "counts": {
            "followers": viewer["followers"]["totalCount"], "following": viewer["following"]["totalCount"],
            "orgs": viewer["organizations"]["totalCount"], "starred": viewer["starredRepositories"]["totalCount"],
            "gists": viewer["gists"]["totalCount"], "prs": viewer["pullRequests"]["totalCount"],
            "issues": viewer["issues"]["totalCount"], "contributed_to": viewer["repositoriesContributedTo"]["totalCount"],
            "commits": commit_total,
        },
        "avatar": avatar,
        "years": {k[1:]: {
            "restricted": v["restrictedContributionsCount"], "commits": v["totalCommitContributions"],
            "issues": v["totalIssueContributions"], "prs": v["totalPullRequestContributions"],
            "reviews": v["totalPullRequestReviewContributions"], "repos": v["totalRepositoryContributions"],
            "days": [[d["date"], d["contributionCount"]] for w in v["contributionCalendar"]["weeks"] for d in w["contributionDays"]],
        } for k, v in years.items()},
        "prs": [{"at": p["createdAt"], "merged_at": p["mergedAt"], "state": p["state"], "add": p["additions"],
                 "del": p["deletions"], **public_bits(p, login)} for p in prs],
        "issues": [{"at": i["createdAt"], "closed": i["closed"], **public_bits(i, login)} for i in issues],
        "reviews": [{"at": r["submittedAt"], **public_bits(pr, login, titled=False)}
                    for pr in reviewed for r in (pr.get("reviews") or {}).get("nodes", []) if r.get("submittedAt")],
        "reviewed_prs": len(reviewed),
        "repos": repo_rows,
        "commits": commits,
        "repo_info": repo_info,
        "generated": now.isoformat(),
    }


def oss_summary(raw):
    """Contributions to other people's public repositories: pull requests, commits, issues and reviews."""
    info = raw.get("repo_info") or {}
    repos, events = {}, []

    def slot(r):
        meta = info.get(r["repo"], {})
        s = repos.setdefault(r["repo"], {"name": r["repo"], "stars": r.get("stars", meta.get("stars", 0)),
                                         "language": r.get("lang") or meta.get("lang"), "color": r.get("color") or meta.get("color"),
                                         "prs": 0, "merged": 0, "commits": 0, "issues": 0, "reviews": 0, "last": ""})
        s["last"] = max(s["last"], r["at"])
        return s

    outside = (lambda r: r.get("repo") and not r.get("own"))
    for p in filter(outside, raw["prs"]):
        s = slot(p)
        s["prs"] += 1
        s["merged"] += bool(p["merged_at"])
        events.append({"kind": "pr", "repo": p["repo"], "title": p.get("title"), "number": p.get("number"), "at": p["at"],
                       "state": "merged" if p["merged_at"] else p["state"].lower(), "add": p["add"], "del": p["del"]})
    for i in filter(outside, raw["issues"]):
        slot(i)["issues"] += 1
        events.append({"kind": "issue", "repo": i["repo"], "title": i.get("title"), "number": i.get("number"), "at": i["at"],
                       "state": "closed" if i["closed"] else "open"})
    for r in filter(outside, raw["reviews"]):
        slot(r)["reviews"] += 1
    for c in filter(outside, raw["commits"]):
        slot(c)["commits"] += 1
    rows = sorted(repos.values(), key=lambda r: (r["prs"] * 3 + r["merged"] * 2 + r["commits"] + r["issues"] + r["reviews"], r["stars"]),
                  reverse=True)
    for r in rows:
        r["total"] = r["prs"] + r["commits"] + r["issues"] + r["reviews"]
    stamps = sorted([e["at"] for e in events] + [c["at"] for c in filter(outside, raw["commits"])] +
                    [r["at"] for r in filter(outside, raw["reviews"])])
    months = {}
    for t in stamps:
        dt = parse_ts(t)
        k = f"{dt.year:04d}-{dt.month:02d}"
        months[k] = months.get(k, 0) + 1
    prs = [e for e in events if e["kind"] == "pr"]
    return {
        "prs": len(prs), "merged": sum(e["state"] == "merged" for e in prs), "open": sum(e["state"] == "open" for e in prs),
        "closed": sum(e["state"] == "closed" for e in prs),
        "commits": sum(r["commits"] for r in rows), "issues": sum(r["issues"] for r in rows), "reviews": sum(r["reviews"] for r in rows),
        "contributions": sum(r["total"] for r in rows), "repo_count": len(rows),
        "owners": sorted({r["name"].split("/")[0] for r in rows}), "stars_reached": sum(r["stars"] or 0 for r in rows),
        "lines_added": sum(e["add"] for e in prs if e["state"] == "merged"),
        "lines_deleted": sum(e["del"] for e in prs if e["state"] == "merged"),
        "first": stamps[0][:10] if stamps else None, "last": stamps[-1][:10] if stamps else None,
        "months": [{"month": k, "count": v} for k, v in sorted(months.items())],
        "repos": rows[:10],
        "recent": sorted(events, key=lambda e: e["at"], reverse=True)[:8],
    }


def tier_for(value, thresholds):
    idx = sum(1 for t in thresholds if value >= t) - 1
    if idx < 0:
        return {"tier": None, "tier_index": -1, "next_tier": TIERS[0], "next_at": thresholds[0],
                "progress": round(value / thresholds[0], 3) if thresholds[0] else 0}
    nxt = thresholds[idx + 1] if idx + 1 < len(thresholds) else None
    progress = 1.0 if nxt is None else (value - thresholds[idx]) / (nxt - thresholds[idx])
    return {"tier": TIERS[idx], "tier_index": idx, "next_tier": TIERS[idx + 1] if nxt else None, "next_at": nxt, "progress": round(progress, 3)}


def rank(commits, prs, issues, reviews, stars, followers):
    """github-readme-stats' formula (commits = last 12 months), with one change: stars weigh 1 like followers,
    not 4. Stars measure how popular public repos are, not how much someone builds, so at 4 they swamped the rest."""
    exp_cdf = lambda x: 1 - 2 ** -x  # noqa: E731
    ln_cdf = lambda x: x / (1 + x)  # noqa: E731
    parts = [(2, exp_cdf(commits / 250)), (3, exp_cdf(prs / 50)), (1, exp_cdf(issues / 25)),
             (1, exp_cdf(reviews / 2)), (1, ln_cdf(stars / 50)), (1, ln_cdf(followers / 10))]
    pct = (1 - sum(w * v for w, v in parts) / sum(w for w, _ in parts)) * 100
    levels = [(1, "S"), (12.5, "A+"), (25, "A"), (37.5, "A-"), (50, "B+"), (62.5, "B"), (75, "B-"), (87.5, "C+"), (100, "C")]
    level = next(lv for t, lv in levels if pct <= t)
    return {"level": level, "top_percent": round(pct, 1), "score": round(100 - pct, 1)}


def summarize(raw):
    now = parse_ts(raw["generated"])
    today = now.date()
    created = parse_ts(raw["viewer"]["createdAt"])
    joined = created.date()

    days = {}
    for y in raw["years"].values():
        for d, c in y["days"]:
            dd = date.fromisoformat(d)
            if joined <= dd <= today:
                days[dd] = c
    span = [joined + timedelta(n) for n in range((today - joined).days + 1)]
    series = [(d, days.get(d, 0)) for d in span]
    total_contrib = sum(c for _, c in series)
    private_total = sum(y["restricted"] for y in raw["years"].values())

    longest, run, start = (0, None, None), 0, None
    for d, c in series:
        if c:
            start = d if run == 0 else start
            run += 1
            if run > longest[0]:
                longest = (run, start, d)
        else:
            run = 0
    cur, d = 0, today if days.get(today, 0) else today - timedelta(1)
    while days.get(d, 0):
        cur, d = cur + 1, d - timedelta(1)

    commit_ts = sorted(parse_ts(c["at"]) for c in raw["commits"])
    pr_ts = sorted(parse_ts(p["at"]) for p in raw["prs"])
    issue_ts = sorted(parse_ts(i["at"]) for i in raw["issues"])
    review_ts = sorted(parse_ts(r["at"]) for r in raw["reviews"])
    merged = [p for p in raw["prs"] if p["merged_at"]]

    def ym(dt):
        return f"{dt.year:04d}-{dt.month:02d}"

    by_month = {k: Counter() for k in ("contributions", "commits", "prs", "issues", "reviews")}
    for d, c in series:
        by_month["contributions"][ym(d)] += c
    for key, stamps in (("commits", commit_ts), ("prs", pr_ts), ("issues", issue_ts), ("reviews", review_ts)):
        for t in stamps:
            by_month[key][ym(t)] += 1
    months, m = [], date(joined.year, joined.month, 1)
    while m <= today:
        k = ym(m)
        months.append({"month": k, **{key: by_month[key][k] for key in by_month}})
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)

    weeks = {}
    for d, c in series:
        weeks.setdefault(d - timedelta(d.weekday()), []).append(c)
    week_rows = [{"start": k.isoformat(), "total": sum(v), "days": v} for k, v in sorted(weeks.items())]

    year_rows = []
    for y, info in sorted(raw["years"].items()):
        yi = int(y)
        year_rows.append({
            "year": yi, "contributions": sum(c for d, c in series if d.year == yi), "private": info["restricted"],
            "commits": sum(1 for t in commit_ts if t.year == yi), "prs": sum(1 for t in pr_ts if t.year == yi),
            "issues": sum(1 for t in issue_ts if t.year == yi), "reviews": sum(1 for t in review_ts if t.year == yi),
        })

    hours, weekday_hours = [0] * 24, [[0] * 24 for _ in range(7)]
    for t in commit_ts:
        hours[t.hour] += 1
        weekday_hours[t.weekday()][t.hour] += 1
    weekday = [0] * 7
    for d, c in series:
        weekday[d.weekday()] += c
    n_commits_ts = len(commit_ts) or 1

    lang_bytes, lang_color = Counter(), {}
    own_nonfork = [r for r in raw["repos"] if r["own"] and not r["fork"]]
    for r in raw["repos"]:
        if r["fork"]:
            continue
        share = 1.0 if r["own"] else (r["mine"] / r["all"] if r["all"] else 0)
        for name, color, size in r["languages"]:
            lang_bytes[name] += size * share * LANGUAGE_WEIGHTS.get(name, 1.0)
            lang_color[name] = color or "#8b949e"
    lang_total = sum(lang_bytes.values()) or 1
    languages = [{"name": n, "color": lang_color[n], "pct": round(b / lang_total * 100, 2)} for n, b in lang_bytes.most_common()]
    languages = [lang for lang in languages if lang["pct"] >= 0.5]

    public_own = [r for r in own_nonfork if not r["private"]]
    top_repos = sorted(public_own, key=lambda r: (r["stars"], r["forks"], r.get("pushed") or ""), reverse=True)[:6]
    stars = sum(r["stars"] for r in public_own)

    last_year = today - timedelta(364)
    merge_hours = sorted((parse_ts(p["merged_at"]) - parse_ts(p["at"])).total_seconds() / 3600 for p in merged)

    def nth(stamps, n):
        return stamps[n - 1].date().isoformat() if len(stamps) >= n else None

    best_day = max(series, key=lambda x: x[1])
    best_week = max(week_rows, key=lambda w: w["total"])
    best_month = max(months, key=lambda m: m["contributions"])
    best_year = max(year_rows, key=lambda y: y["contributions"])
    commits_complete = raw["counts"]["commits"] <= 1000  # search caps at 1000, below that we have them all
    milestones = [{"date": joined.isoformat(), "label": "Joined GitHub", "kind": "join"}]
    first_active = next((d for d, c in series if c), None)
    if first_active:
        milestones.append({"date": first_active.isoformat(), "label": "First contribution", "kind": "first"})
    if pr_ts:
        milestones.append({"date": pr_ts[0].date().isoformat(), "label": "First pull request", "kind": "pr"})
    for n in (100, 250, 500, 1000):
        if nth(pr_ts, n):
            milestones.append({"date": nth(pr_ts, n), "label": f"{n}th pull request", "kind": "pr"})
    if commits_complete:
        for n in (100, 500, 1000, 2000):
            if nth(commit_ts, n):
                milestones.append({"date": nth(commit_ts, n), "label": f"{n}th commit", "kind": "commit"})
    if longest[0]:
        milestones.append({"date": longest[1].isoformat(), "label": f"{longest[0]}-day streak begins", "kind": "streak"})
    milestones.append({"date": best_day[0].isoformat(), "label": f"Best day: {best_day[1]} contributions", "kind": "peak"})
    milestones.sort(key=lambda m: m["date"])

    totals = {
        "contributions": total_contrib, "private": private_total, "public": total_contrib - private_total,
        "commits": raw["counts"]["commits"], "prs": raw["counts"]["prs"], "prs_merged": len(merged),
        "issues": raw["counts"]["issues"], "reviews": len(raw["reviews"]) or raw["reviewed_prs"], "reviewed_prs": raw["reviewed_prs"],
        "stars": stars, "forks": sum(r["forks"] for r in public_own), "followers": raw["counts"]["followers"],
        "following": raw["counts"]["following"], "repos": len(own_nonfork), "repos_public": len(public_own),
        "repos_private": len(own_nonfork) - len(public_own), "contributed_to": raw["counts"]["contributed_to"],
        "orgs": raw["counts"]["orgs"], "starred": raw["counts"]["starred"], "gists": raw["counts"]["gists"],
        "lines_added": sum(p["add"] for p in merged), "lines_deleted": sum(p["del"] for p in merged),
        "private_prs": sum(p["private"] for p in raw["prs"]),
        "private_commit_share": round(sum(c["private"] for c in raw["commits"]) / n_commits_ts * 100, 1),
    }
    values = {
        "contributions": total_contrib, "commits": totals["commits"], "prs": totals["prs"], "merged": totals["prs_merged"],
        "reviews": totals["reviews"], "issues": totals["issues"], "stars": stars, "followers": totals["followers"],
        "repos": totals["repos"], "streak": longest[0], "languages": len(languages),
        "years": round((today - joined).days / 365.25, 2), "private": private_total,
    }
    trophies = [{"id": tid, "title": title, "label": label, "value": values[tid], **tier_for(values[tid], th)} for tid, title, label, th in TROPHIES]

    return {
        "login": raw["viewer"]["login"], "name": raw["viewer"]["name"] or raw["viewer"]["login"], "bio": raw["viewer"]["bio"],
        "avatar": raw["avatar"], "joined": joined.isoformat(), "generated": now.strftime("%Y-%m-%d %H:%M"),
        "today": today.isoformat(), "utc_offset": TZ.utcoffset(None).total_seconds() / 3600,
        "account_days": (today - joined).days, "years_on_github": values["years"],
        "totals": totals,
        "last_year": {
            "contributions": sum(c for d, c in series if d >= last_year),
            "commits": sum(1 for t in commit_ts if t.date() >= last_year), "prs": sum(1 for t in pr_ts if t.date() >= last_year),
            "issues": sum(1 for t in issue_ts if t.date() >= last_year), "reviews": sum(1 for t in review_ts if t.date() >= last_year),
        },
        "streak": {"current": cur, "longest": longest[0], "longest_start": longest[1].isoformat() if longest[1] else None,
                   "longest_end": longest[2].isoformat() if longest[2] else None},
        "best": {"day": [best_day[0].isoformat(), best_day[1]], "week": [best_week["start"], best_week["total"]],
                 "month": [best_month["month"], best_month["contributions"]], "year": [best_year["year"], best_year["contributions"]]},
        "active_days": sum(1 for _, c in series if c),
        "avg_per_active_day": round(total_contrib / max(1, sum(1 for _, c in series if c)), 2),
        "days": [[d.isoformat(), c] for d, c in series],
        "weeks": week_rows, "months": months, "years": year_rows,
        "weekday": weekday, "hours": hours, "weekday_hours": weekday_hours,
        "habits": {
            "night_owl_pct": round(sum(hours[h] for h in (22, 23, 0, 1, 2, 3)) / n_commits_ts * 100, 1),
            "early_bird_pct": round(sum(hours[h] for h in range(5, 9)) / n_commits_ts * 100, 1),
            "weekend_pct": round(sum(sum(weekday_hours[w]) for w in (5, 6)) / n_commits_ts * 100, 1),
            "peak_hour": max(range(24), key=lambda h: hours[h]),
            "peak_weekday": max(range(7), key=lambda w: weekday[w]),
        },
        "prs": {"total": totals["prs"], "merged": len(merged), "open": sum(p["state"] == "OPEN" for p in raw["prs"]),
                "closed_unmerged": sum(p["state"] == "CLOSED" for p in raw["prs"]),
                "merge_rate": round(len(merged) / max(1, len(raw["prs"])) * 100, 1),
                "median_merge_hours": round(merge_hours[len(merge_hours) // 2], 1) if merge_hours else None,
                "biggest_lines": max((p["add"] + p["del"] for p in merged), default=0)},
        "languages": languages[:10],
        "top_repos": [{k: r.get(k) for k in ("name", "description", "stars", "forks", "language", "color")} for r in top_repos],
        "rank": rank(sum(1 for t in commit_ts if t.date() >= last_year), totals["prs"], totals["issues"], totals["reviews"], stars, totals["followers"]),
        "trophies": trophies,
        "milestones": milestones,
        "oss": oss_summary(raw),
        "public_repos": [{k: r.get(k) for k in ("name", "description", "stars", "forks", "language", "color", "topics", "homepage",
                                                  "pushed", "created", "archived")}
                         for r in sorted(public_own, key=lambda r: r.get("pushed") or "", reverse=True)],
    }


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GH_TOKEN to a token for your own account (classic PAT with repo + read:user).")
    print(json.dumps(summarize(collect(token)), indent=1))


if __name__ == "__main__":
    main()
