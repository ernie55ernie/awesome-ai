"""Check the committed inputs without fetching or regenerating the catalog."""

import json
import unittest
from datetime import date, datetime, timezone
from unittest.mock import patch

from scripts import update_readme


def validate_seed(line):
    # The refresh skips malformed nominations. Flag them during review instead.
    line = line.strip()
    if not line or line.startswith("#"):
        return
    source, separator, category = line.partition("|")
    match = update_readme.GITHUB_REPO_RE.fullmatch(source.strip().removesuffix("/"))
    if not match or not update_readme.is_valid_repo_name("/".join(match.groups())):
        raise ValueError("Expected a GitHub repository URL")
    if separator and category.strip() not in update_readme.CATEGORIES:
        raise ValueError(f"Unknown seed category: {category.strip()!r}")


class CatalogInputTests(unittest.TestCase):
    def test_curation(self):
        self.assertTrue((update_readme.DATA_DIR / "curated.json").is_file())
        update_readme.load_curation()

    def test_seed_sources(self):
        path = update_readme.SEED_SOURCES_PATH
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            with self.subTest(path=str(path), line=number, source=line):
                validate_seed(line)

    def test_malformed_seeds_are_rejected(self):
        for line in (
            "https://example.com/owner/repo",
            "https://github.com/owner/repo/issues",
            "https://github.com/owner/..",
            "https://github.com/owner/repo |",
            "https://github.com/owner/repo | Typo",
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                validate_seed(line)

    def test_seed_redirects(self):
        self.assertTrue((update_readme.DATA_DIR / "seed_redirects.json").is_file())
        redirects = update_readme.load_seed_redirects()
        resolved = update_readme.resolve_seed_redirects(redirects, set(redirects))
        self.assertNotIn(None, resolved.values(), "Seed redirects contain a cycle")

    def test_public_repository_cache(self):
        stored = json.loads(
            update_readme.DATA_PATH.read_text(encoding="utf-8"),
            object_pairs_hook=update_readme.unique_json_fields,
        )
        # The loader silently strips nonpublic entries and non-catalog fields.
        self.assertIsInstance(stored, dict)
        cached = update_readme.load_local_data()
        seen = set()
        for name, record in stored.items():
            with self.subTest(name=name):
                self.assertNotIn(name.casefold(), seen, "Duplicate repository key ignoring case")
                seen.add(name.casefold())
                self.assertTrue(update_readme.is_valid_repo_name(name))
                self.assertIsInstance(record, dict)
                self.assertTrue(
                    update_readme.is_valid_repo_name(record.get("full_name")),
                    "Missing or invalid canonical repository name",
                )
                self.assertTrue(name in cached and record == cached[name])

    def test_weekly_history(self):
        path = update_readme.DATA_DIR / "weekly_history.json"
        self.assertTrue(path.is_file())
        # Check even expired snapshots without accepting dates in the future.
        with patch.object(update_readme, "MAX_BASELINE_AGE", date.max.toordinal()):
            update_readme.load_history(path, today=datetime.now(timezone.utc).date())
