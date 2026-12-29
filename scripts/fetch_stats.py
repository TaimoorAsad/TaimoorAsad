#!/usr/bin/env python3
"""Refresh data/stats.json for TaimoorAsad's Illuminated Scientific Codex profile.

Uses only the Python standard library and the GitHub GraphQL API.
Never emits private repository names, private descriptions, or tokens.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "stats.json"
USERNAME = os.environ.get("GH_USERNAME", "TaimoorAsad")

# Languages excluded from the primary code-language breakdown
EXCLUDED_LANGS = {
    "Jupyter Notebook", "HTML", "CSS", "SCSS", "Less",
    "ANTLR", "Dockerfile", "Procfile", "Shell", "Makefile",
    "Batchfile", "PowerShell", "TeX", "Typst", "Markdown",
}

# Repositories omitted from the public "Recently Updated" feed
# (profile repo itself and coursework/lab exercises)
EXCLUDE_RECENT = {
    USERNAME.lower(),
    "taimoorasad",
    "dsa-labs", "oop-labs", "db-labs", "web-labs", "cn-labs", "os-labs",
    "se-labs", "lab", "labs", "assignment", "assignments", "homework",
    "coursework", "practice", "test", "hello-world",
}

# Curated human-readable labels for known research repositories
CURATED_NOTES = {
    "TaimoorAsad/Smart-Irrigation-IOT": "ESP32 · LoRa · INT8 MLP",
    "dmunish/deep-learning": "OptimusKG polarity audit · collab",
    "TaimoorAsad/FreqScout": "3.0T bSSFP SSE studio",
    "TaimoorAsad/Solar-PV-Panel-Fault-Classification-Using-Panel-Focused-Preprocessing-and-EfficientNetV2": "EfficientNetV2B0 · TFLite",
    "moazzam71005/Agentic_Document_Reasoning_for_evidence-grounded_chest_X-ray_report_generation": "Evidence-grounded CXR agent",
}

SHORT_NAMES = {
    "TaimoorAsad/Solar-PV-Panel-Fault-Classification-Using-Panel-Focused-Preprocessing-and-EfficientNetV2": "Solar-PV-Fault-Class.",
    "moazzam71005/Agentic_Document_Reasoning_for_evidence-grounded_chest_X-ray_report_generation": "ADRE-CXR",
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    ownPublic: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      totalCount
    }
    contribPublic: repositoriesContributedTo(
      privacy: PUBLIC,
      contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]
    ) {
      totalCount
    }
    contribAll: repositoriesContributedTo(
      contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]
    ) {
      totalCount
    }
    reposForLangs: repositories(
      first: 100,
      privacy: PUBLIC,
      ownerAffiliations: OWNER,
      isFork: false,
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        nameWithOwner
        url
        pushedAt
        isPrivate
        isArchived
        description
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contribNodes: repositoriesContributedTo(
      first: 20,
      privacy: PUBLIC,
      contributionTypes: [COMMIT, PULL_REQUEST],
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        nameWithOwner
        url
        pushedAt
        isPrivate
        isArchived
        description
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          firstDay
          contributionDays { contributionCount }
        }
      }
    }
  }
}
"""


def fmt_joined(iso_ts: str) -> str:
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    return dt.strftime("%b '%y")


def fmt_short_date(iso_ts: str) -> str:
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    return dt.strftime("%b %d").replace(" 0", " ")


def is_coursework_or_self(name_with_owner: str) -> bool:
    owner, _, repo = name_with_owner.partition("/")
    rl = repo.lower()
    if rl in EXCLUDE_RECENT:
        return True
    if name_with_owner.lower() in {f"{USERNAME.lower()}/{USERNAME.lower()}"}:
        return True
    for tok in ("-lab", "_lab", "assignment", "homework", "quiz", "midterm", "lab-", "lab_", "cs-", "se-"):
        if tok in rl and name_with_owner not in CURATED_NOTES:
            return True
    return False


def graphql(query: str, variables: dict, token: str) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "TaimoorAsad-Codex-Builder",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {body}") from exc
    if "errors" in data and not data.get("data"):
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]


def compute_languages(repo_nodes: list[dict]) -> list[dict]:
    totals: dict[str, int] = {}
    for repo in repo_nodes:
        if repo.get("isPrivate"):
            continue
        edges = (repo.get("languages") or {}).get("edges") or []
        for edge in edges:
            name = (edge.get("node") or {}).get("name") or ""
            size = int(edge.get("size") or 0)
            if not name or name in EXCLUDED_LANGS or size <= 0:
                continue
            totals[name] = totals.get(name, 0) + size

    # Group C and C++ together if both are tiny
    c_bytes = totals.pop("C", 0)
    cpp_bytes = totals.pop("C++", 0)
    grand = sum(totals.values()) + c_bytes + cpp_bytes
    if grand <= 0:
        return []

    items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:4]
    out = [{"name": k, "bytes": v, "pct": round(v * 100.0 / grand, 1)} for k, v in items]
    if c_bytes + cpp_bytes > 0:
        out.append({
            "name": "C/C++",
            "bytes": c_bytes + cpp_bytes,
            "pct": round((c_bytes + cpp_bytes) * 100.0 / grand, 1),
        })
    return out


def compute_recent(own_nodes: list[dict], contrib_nodes: list[dict]) -> list[dict]:
    seen: set[str] = set()
    candidates: list[dict] = []
    for node in list(own_nodes) + list(contrib_nodes):
        if not node or node.get("isPrivate") or node.get("isArchived"):
            continue
        nwo = node.get("nameWithOwner") or ""
        if not nwo or nwo in seen:
            continue
        if is_coursework_or_self(nwo):
            continue
        seen.add(nwo)
        candidates.append(node)

    # Prioritize curated research repositories first only if recently active,
    # otherwise sort strictly by pushedAt descending.
    candidates.sort(key=lambda r: r.get("pushedAt") or "", reverse=True)
    # Keep top curated items if total list has noise — prefer known projects when dates match/close
    curated = [c for c in candidates if c["nameWithOwner"] in CURATED_NOTES]
    others = [c for c in candidates if c["nameWithOwner"] not in CURATED_NOTES]
    chosen = (curated + others)[:5]
    chosen.sort(key=lambda r: r.get("pushedAt") or "", reverse=True)
    chosen = chosen[:5]

    result = []
    for node in chosen:
        nwo = node["nameWithOwner"]
        display = SHORT_NAMES.get(nwo, nwo.split("/", 1)[1] if nwo.startswith(f"{USERNAME}/") else nwo)
        note = CURATED_NOTES.get(nwo) or (node.get("description") or "Updated repository")
        if len(note) > 46:
            note = note[:43].rstrip() + "..."
        result.append({
            "repo": nwo,
            "label": display,
            "url": node.get("url") or f"https://github.com/{nwo}",
            "pushed_at": node.get("pushedAt") or "",
            "date_short": fmt_short_date(node["pushedAt"]) if node.get("pushedAt") else "",
            "note": note,
        })
    return result


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if not token:
        print("No GITHUB_TOKEN/GH_TOKEN set; keeping existing data/stats.json.", file=sys.stderr)
        sys.exit(0 if OUT.exists() else 1)

    user = graphql(QUERY, {"login": USERNAME}, token)["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = [
        {
            "first_day": w["firstDay"],
            "count": sum(int(d["contributionCount"]) for d in w["contributionDays"]),
        }
        for w in cal["weeks"]
    ]

    # Prefer total contributed repos when token can see them, else preserve prior verified count or public count
    all_contrib = int((user.get("contribAll") or {}).get("totalCount") or 0)
    pub_contrib = int((user.get("contribPublic") or {}).get("totalCount") or 0)
    collab_count = all_contrib if all_contrib >= pub_contrib else pub_contrib

    own_nodes = (user.get("reposForLangs") or {}).get("nodes") or []
    contrib_nodes = (user.get("contribNodes") or {}).get("nodes") or []

    stats = {
        "username": USERNAME,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "joined": fmt_joined(user["createdAt"]),
        "public_repos": int((user.get("ownPublic") or {}).get("totalCount") or 0),
        "collab_repos": collab_count,
        "collab_public": pub_contrib,
        "contributions_total": int(cal["totalContributions"]),
        "public_commits": int(cc["totalCommitContributions"]),
        "restricted_contributions": int(cc["restrictedContributionsCount"]),
        "weekly_is_illustrative": False,
        "weekly": weeks,
        "languages": compute_languages(own_nodes),
        "recent": compute_recent(own_nodes, contrib_nodes),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(
        f"Updated {OUT}: {stats['public_repos']} repos, {stats['contributions_total']} contribs/yr, "
        f"{stats['collab_repos']} collab, {len(stats['weekly'])} weeks, {len(stats['recent'])} recent"
    )


if __name__ == "__main__":
    main()
