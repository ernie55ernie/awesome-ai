"""Check generated README edits and new submissions against the PR base."""

import argparse
import json
import subprocess
from dataclasses import dataclass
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
    seeds: set[str]
    reviewed: dict[str, dict[str, Any]]

    @classmethod
    def parse(cls, seeds: str, curation: str) -> "Submissions":
        names = set()
        for line in seeds.splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            url = line.partition("|")[0].strip().removesuffix("/")
            match = update_readme.GITHUB_REPO_RE.fullmatch(url)
            if not match:
                raise SystemExit(f"Expected a GitHub repository URL in {SEEDS}.")
            names.add("/".join(match.groups()).casefold())

        reviewed = {
            name.casefold(): rule
            for name, rule in json.loads(curation).items()
            if "category" in rule
        }
        return cls(names, reviewed)


def check_repository(name: str, *, reviewed: bool) -> None:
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


def check_additions(before: Submissions, after: Submissions) -> None:
    # A broken link in an unrelated listing shouldn't block a new submission.
    new_seeds = after.seeds - before.seeds
    new_reviews = after.reviewed.keys() - before.reviewed.keys()
    for name in sorted(new_seeds | new_reviews):
        check_repository(name, reviewed=name in after.reviewed)
    for name, rule in after.reviewed.items():
        url = rule.get("license_url")
        if url and url != before.reviewed.get(name, {}).get("license_url"):
            check_license(name, url)


def render_preview(submissions: Submissions, published: str) -> str:
    """Exercise all proposed descriptions, even when outside the current top ten."""
    categories = {category: [] for category in update_readme.CATEGORIES}
    for name, rule in submissions.reviewed.items():
        categories[rule["category"]].append({
            **rule,
            "full_name": name,
            "html_url": f"https://github.com/{name}",
        })

    # The weekly section and its subheadings depend on the last refresh.
    # Reuse that section so fragment links see exactly the published headings.
    lines = published.splitlines()
    weekly = []
    if "## Weekly discovery" in lines:
        weekly = lines[lines.index("## Weekly discovery"):lines.index("## Contents")]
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
    if changed.intersection({SEEDS, CURATION}):
        def previous(path: str) -> str:
            return subprocess.check_output(["git", "show", f"{args.base}:{path}"], text=True)

        check_additions(Submissions.parse(previous(SEEDS), previous(CURATION)), current)

    if args.preview:
        published = update_readme.README_PATH.read_text(encoding="utf-8")
        with args.preview.open("x", encoding="utf-8") as preview:
            preview.write(render_preview(current, published))


if __name__ == "__main__":
    main()
