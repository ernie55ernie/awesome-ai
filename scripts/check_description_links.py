"""Check newly introduced web links in reviewed descriptions with Lychee."""

import argparse
import json
import subprocess
from pathlib import Path

CURATION = Path("data/curated.json")
LYCHEE = [
    "lychee", "--no-progress", "--default-extension", "md",
    "--scheme", "http", "--scheme", "https",
]


def description_urls(curation: str) -> set[str]:
    # Parse descriptions as Markdown, keeping inline code and relative links
    # out of the network check. The preview already covers local targets.
    markdown = "\n\n".join(
        f"- Project — {rule['description']}"
        for rule in json.loads(curation).values()
        if "category" in rule
    )
    result = subprocess.run(
        [*LYCHEE, "--dump", "-"], input=markdown, text=True, stdout=subprocess.PIPE, check=True
    )
    return set(result.stdout.splitlines())


def check_new_links(before: str, after: str) -> None:
    current = description_urls(after)
    if not current or before == after:
        return
    added = current - description_urls(before)
    if not added:
        return

    # A Markdown destination preserves trailing punctuation in the actual URL.
    links = "\n".join(f"- [link](<{url}>)" for url in sorted(added))
    result = subprocess.run(
        [*LYCHEE, "--exclude-all-private", "--max-retries", "2", "--timeout", "15", "-"],
        input=links, text=True,
    )
    if result.returncode:
        raise SystemExit(f"Check the new description links in {CURATION}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Base commit of the pull request")
    args = parser.parse_args()
    previous = subprocess.check_output(["git", "show", f"{args.base}:{CURATION}"], text=True)
    check_new_links(previous, CURATION.read_text(encoding="utf-8"))
