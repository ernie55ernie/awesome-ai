"""Check generated README edits and new submissions against the PR base."""

import argparse
import datetime as dt
import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests

if __package__:
    from . import update_readme
else:
    import update_readme

SEEDS = "data/seed_sources.txt"
CURATION = "data/curated.json"
GENERATOR = "scripts/update_readme.py"


def check_readme_source(changed: set[str]) -> None:
    if "README.md" in changed and GENERATOR not in changed:
        raise SystemExit(
            "The daily refresh will overwrite manual README.md edits. "
            f"Revert them and nominate projects in {SEEDS} or correct listings in {CURATION}. "
            f"README layout changes must also update {GENERATOR}. See CONTRIBUTING.md."
        )


@dataclass
class Submissions:
    sources: list[tuple[str, str]]
    reviewed: dict[str, dict[str, Any]]
    exclusions: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def seeds(self) -> set[str]:
        return {name for name, _ in self.sources}

    @classmethod
    def parse(cls, seeds: str, curation: str) -> "Submissions":
        sources = []
        for line in seeds.splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            url, _, category = line.partition("|")
            match = update_readme.GITHUB_REPO_RE.fullmatch(url.strip().removesuffix("/"))
            if not match:
                raise SystemExit(f"Expected a GitHub repository URL in {SEEDS}.")
            sources.append(("/".join(match.groups()).casefold(), category.strip()))

        reviewed, exclusions = {}, {}
        for name, rule in json.loads(curation).items():
            target = reviewed if "category" in rule else exclusions
            target[name.casefold()] = rule
        return cls(sources, reviewed, exclusions)


def check_repository(name: str, *, reviewed: bool) -> dict[str, Any]:
    if not update_readme.is_valid_repo_name(name):
        raise SystemExit(f"Invalid GitHub repository name {name!r}.")
    if name.casefold().endswith(".git"):
        raise SystemExit(f"Use the GitHub owner/repository name without a .git suffix for {name}.")
    try:
        repo = update_readme.github_get(f"/repos/{name}")
    except update_readme.GitHubRequestError as exc:
        raise SystemExit(f"Could not verify repository {name} ({exc}).") from exc
    if not update_readme.is_public_repo(repo):
        raise SystemExit(f"Expected a public GitHub repository for {name}.")

    # The updater follows seed redirects but stops on a renamed reviewed project.
    if reviewed and repo["full_name"].casefold() != name.casefold():
        raise SystemExit(f"Update {name} in {CURATION} to its current name, {repo['full_name']}.")
    return update_readme.catalog_record(repo)


def check_license(name: str, url: str) -> None:
    if not update_readme.is_license_url(name, url):
        raise SystemExit(f"Expected a link to a license file in {name}.")
    # Check the literal blob URL. GitHub redirects directories to /tree/ and
    # refs may themselves contain slashes, so don't guess where the ref ends.
    try:
        response = requests.head(
            url, allow_redirects=False, timeout=update_readme.GITHUB_REQUEST_TIMEOUT
        )
    except requests.RequestException as exc:
        raise SystemExit(f"Could not check license URL {url} ({exc}).") from exc
    if response.status_code != 200:
        raise SystemExit(
            f"Expected a direct license file link for {name}. "
            f"GitHub returned HTTP {response.status_code} for {url!r}."
        )


def check_additions(before: Submissions, after: Submissions) -> dict[str, dict[str, Any]]:
    # A broken link in an unrelated listing shouldn't block a new submission.
    new_seeds = after.seeds - before.seeds
    new_reviews = after.reviewed.keys() - before.reviewed.keys()
    verified = {
        name: check_repository(name, reviewed=name in after.reviewed)
        for name in sorted(new_seeds | new_reviews)
    }
    for name, rule in after.reviewed.items():
        url = rule.get("license_url")
        if url and url != before.reviewed.get(name, {}).get("license_url"):
            check_license(name, url)
    return verified


def rank_reviews(
    submissions: Submissions, verified: dict[str, dict[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    """Estimate the next ranking from the latest public snapshot and new lookups."""
    records = {name.casefold(): repo for name, repo in update_readme.load_local_data().items()}
    targets = {name: repo["full_name"].casefold() for name, repo in records.items()}
    cached_names = targets.keys() | set(targets.values())
    cached = {name: target for name, target in targets.items() if name != target}
    cached.update(update_readme.load_seed_redirects())

    # Match load_seed_candidates in source order. An earlier lookup can fill the
    # cache for a later URL-only seed. Categorized and reviewed lookups still run.
    reviews = [(name, rule["category"]) for name, rule in submissions.reviewed.items()]
    fresh = {}
    for name, category in submissions.sources + reviews:
        if name not in verified or (not category and name in cached_names):
            continue
        repo = verified[name]
        target = repo["full_name"].casefold()
        cached_names.update((name, target))
        if name == target:
            cached.pop(name, None)
            records[name] = repo
        else:
            fresh[name] = target
    active = submissions.seeds | submissions.reviewed.keys()
    resolved = update_readme.merge_seed_redirects(cached, fresh, active)
    redirects = {name: target for name, target in resolved.items() if target is not None}

    # Reviews always precede search results. Even reviews without a comparison
    # compete for the same ten slots. Never substitute an alias for a direct lookup.
    candidates = [
        records[name] for name in submissions.reviewed
        if name in records and name not in resolved
    ]
    rules = submissions.reviewed | submissions.exclusions
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=update_readme.ACTIVITY_WINDOW_DAYS)
    return {
        category: update_readme.rank_category(category, candidates, rules, cutoff, redirects)
        for category in update_readme.CATEGORIES
    }


def render_preview(
    submissions: Submissions, published: str, verified: dict[str, dict[str, Any]] | None = None
) -> str:
    """Exercise all proposed descriptions, even when outside the current top ten."""
    categories = rank_reviews(submissions, verified or {})
    ranked = {repo["full_name"].casefold() for repos in categories.values() for repo in repos}
    for name, rule in submissions.reviewed.items():
        if name in ranked:
            continue
        # Validate the description without creating an unpublished table or anchor.
        entry = dict(rule, full_name=name, html_url=f"https://github.com/{name}")
        entry.pop("comparison", None)
        categories[rule["category"]].append(entry)

    # Preserve weekly anchors. Old rows can link to comparisons removed by this PR.
    weekly = []
    for line in published.splitlines():
        if line == "## Contents":
            break
        if line == "## Weekly discovery" or (weekly and line.startswith("### ")):
            weekly.extend([line, ""])
    return update_readme.generate_markdown(categories, weekly=weekly)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Base commit of the pull request")
    parser.add_argument("--preview", type=Path, help="Write a temporary catalog for Markdown checks")
    args = parser.parse_args()
    changes = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", "-z", args.base, "--"], text=True
    )
    changed = set(changes.split("\0"))
    check_readme_source(changed)

    current = Submissions.parse(
        Path(SEEDS).read_text(encoding="utf-8"), Path(CURATION).read_text(encoding="utf-8")
    )
    verified = {}
    if changed.intersection({SEEDS, CURATION}):
        def previous(path: str) -> str:
            return subprocess.check_output(["git", "show", f"{args.base}:{path}"], text=True)

        verified = check_additions(Submissions.parse(previous(SEEDS), previous(CURATION)), current)

    if args.preview:
        published = update_readme.README_PATH.read_text(encoding="utf-8")
        with args.preview.open("x", encoding="utf-8") as preview:
            preview.write(render_preview(current, published, verified))


if __name__ == "__main__":
    main()
