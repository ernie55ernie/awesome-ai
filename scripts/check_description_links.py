"""Check newly introduced web links in reviewed descriptions with Lychee."""

import argparse
import json
import subprocess
from html import escape
from pathlib import Path

from cmarkgfm import Options, github_flavored_markdown_to_html

CURATION = Path("data/curated.json")
LYCHEE = [
    "lychee", "--no-progress", "--default-extension", "html",
    "--scheme", "http", "--scheme", "https",
]


def description_urls(curation: str) -> set[str]:
    markdown = "\n\n".join(
        f"- Project — {rule['description']}"
        for rule in json.loads(curation).values()
        if "category" in rule
    )
    # Let GitHub Flavored Markdown decide which punctuation belongs to a URL.
    # Keep inline HTML links too. Only Lychee reads this unpublished HTML.
    html = github_flavored_markdown_to_html(markdown, options=Options.CMARK_OPT_UNSAFE)
    result = subprocess.run(
        [*LYCHEE, "--dump", "-"], input=html, text=True, stdout=subprocess.PIPE, check=True
    )
    return set(result.stdout.splitlines())


def check_new_links(before: str, after: str) -> None:
    current = description_urls(after)
    if not current or before == after:
        return
    added = current - description_urls(before)
    if not added:
        return

    links = "\n".join(f'<a href="{escape(url)}">link</a>' for url in sorted(added))
    result = subprocess.run(
        [
            *LYCHEE, "--exclude-all-private", "--include-fragments",
            "--max-retries", "2", "--timeout", "15", "-",
        ],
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
