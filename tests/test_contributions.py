import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts import check_contributions as checks
from scripts import update_readme


class ContributionTests(unittest.TestCase):
    def test_generated_readme_requires_a_catalog_or_layout_change(self):
        for unrelated in (set(), {"CONTRIBUTING.md"}, {"data/github_repos.json"}):
            with self.subTest(unrelated=unrelated), self.assertRaisesRegex(
                SystemExit, "data/seed_sources.txt"
            ):
                checks.check_readme_source({"README.md"} | unrelated)

        for source in ("data/curated.json", "data/seed_sources.txt", "scripts/update_readme.py"):
            checks.check_readme_source({"README.md", source})
        checks.check_readme_source({"CONTRIBUTING.md"})

    def test_seed_links_include_cache_only_urls_and_ignore_comments(self):
        seeds = """
            # https://github.com/example/comment
            https://github.com/example/cache/
            https://github.com/example/project | Computer Vision
        """
        self.assertEqual(
            checks.catalog_links(seeds, "{}"),
            (set(), {"https://github.com/example/cache", "https://github.com/example/project"}),
        )

    def test_reviewed_links_include_license_and_skip_exclusions(self):
        curated = """{
          "example/project": {
            "category": "Computer Vision",
            "description": "Detect objects.",
            "license_url": "https://github.com/example/project/blob/main/LICENSE"
          },
          "example/other": {"exclude_from": ["Computer Vision"]}
        }"""
        self.assertEqual(
            checks.catalog_links("", curated),
            (
                {"https://github.com/example/project"},
                {"https://github.com/example/project/blob/main/LICENSE"},
            ),
        )

    @patch("scripts.check_contributions.subprocess.run")
    def test_only_reviewed_projects_reject_redirects(self, run):
        url = "https://github.com/example/project"
        checks.check_links(set())
        run.assert_not_called()
        run.return_value.returncode = 0
        checks.check_links({url})
        self.assertNotIn("--max-redirects", run.call_args.args[0])
        run.return_value.returncode = 2
        with self.assertRaisesRegex(SystemExit, "current public repository name"):
            checks.check_links({url}, reviewed=True)
        command = run.call_args.args[0]
        self.assertEqual(command[command.index("--max-redirects") + 1], "0")
        self.assertEqual(run.call_args.kwargs["input"], url)
        with self.assertRaisesRegex(SystemExit, "seed or license"):
            checks.check_links({url})

    def test_suggestion_form_matches_catalog_and_pull_request(self):
        form = Path(".github/ISSUE_TEMPLATE/suggest_repo.yml")
        fields = {
            field["id"]: field
            for field in yaml.safe_load(form.read_text(encoding="utf-8"))["body"]
            if field["type"] != "markdown"
        }
        template = Path(".github/PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
        for key in ("repository", "category", "description", "license"):
            with self.subTest(field=key):
                self.assertIs(fields[key]["validations"]["required"], True)
                self.assertIn(fields[key]["attributes"]["label"], template)
        self.assertEqual(fields["category"]["type"], "dropdown")
        self.assertCountEqual(fields["category"]["attributes"]["options"], update_readme.CATEGORIES)
        checklist = fields["checks"]["attributes"]["options"]
        self.assertTrue(checklist)
        for item in checklist:
            self.assertIs(item["required"], True)

    def test_readme_points_to_guide_and_guide_opens_suggestion_form(self):
        guide = Path("CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertIn("issues/new?template=suggest_repo.yml", guide)
        self.assertIn("](CONTRIBUTING.md)", update_readme.generate_markdown({}))
        self.assertIn("](CONTRIBUTING.md)", update_readme.README_PATH.read_text(encoding="utf-8"))
