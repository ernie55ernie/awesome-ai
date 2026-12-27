"""Check generated README edits and new submissions against the PR base."""

import argparse
import json
import subprocess
from pathlib import Path

SEEDS = "data/seed_sources.txt"
CURATION = "data/curated.json"
GENERATOR = "scripts/update_readme.py"


def check_readme_source(changed: set[str]) -> None:
    if "README.md" in changed and not changed.intersection({SEEDS, CURATION, GENERATOR}):
        raise SystemExit(
            "The daily refresh will overwrite README.md edits. "
            f"Nominate a project in {SEEDS}, correct a listing in {CURATION}, "
            f"or change the layout in {GENERATOR}. See CONTRIBUTING.md."
        )


def catalog_links(seeds: str, curation: str) -> tuple[set[str], set[str]]:
    """Separate reviewed projects, whose names must be current, from other links."""
    reviewed = set()
    other = {
        line.partition("|")[0].strip().removesuffix("/")
        for line in seeds.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    for name, rule in json.loads(curation).items():
        if "category" in rule:
            reviewed.add(f"https://github.com/{name}")
            if "license_url" in rule:
                other.add(rule["license_url"])
    return reviewed, other


def check_links(links: set[str], *, reviewed: bool = False) -> None:
    if not links:
        return
    command = [
        "lychee", "--no-progress", "--exclude-all-private",
        "--max-retries", "2", "--timeout", "15",
    ]
    if reviewed:
        # The updater follows seed redirects but stops on a renamed reviewed project.
        command.extend(["--max-redirects", "0"])
    result = subprocess.run([*command, "-"], input="\n".join(sorted(links)), text=True)
    if result.returncode:
        if reviewed:
            raise SystemExit(f"Use the current public repository name in {CURATION}.")
        raise SystemExit("Check the new seed or license links reported above.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Base commit of the pull request")
    base = parser.parse_args().base
    changes = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", "-z", base, "--"], text=True
    )
    changed = set(changes.split("\0"))
    check_readme_source(changed)
    if not changed.intersection({SEEDS, CURATION}):
        return

    def previous(path: str) -> str:
        return subprocess.check_output(["git", "show", f"{base}:{path}"], text=True)

    # A broken link in an unrelated listing shouldn't block a new submission.
    old_reviewed, old_other = catalog_links(previous(SEEDS), previous(CURATION))
    reviewed, other = catalog_links(
        Path(SEEDS).read_text(encoding="utf-8"), Path(CURATION).read_text(encoding="utf-8")
    )
    check_links(reviewed - old_reviewed, reviewed=True)
    check_links(other - old_other)


if __name__ == "__main__":
    main()
