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

    def test_parse_submissions_separates_seeds_from_reviews(self):
        seeds = """
            # https://github.com/example/comment
            https://github.com/example/cache/
            https://github.com/Example/Project | Computer Vision
        """
        curated = """{
          "Example/Project": {
            "category": "Computer Vision",
            "description": "Detect objects.",
            "license_url": "https://github.com/Example/Project/blob/main/LICENSE"
          },
          "example/other": {"exclude_from": ["Computer Vision"]}
        }"""
        submissions = checks.Submissions.parse(seeds, curated)
        self.assertEqual(submissions.seeds, {"example/cache", "example/project"})
        self.assertEqual(list(submissions.reviewed), ["example/project"])
        self.assertEqual(
            submissions.reviewed["example/project"]["license_url"],
            "https://github.com/Example/Project/blob/main/LICENSE",
        )

    @patch("requests.get")
    def test_rejects_non_repository_routes_and_clone_urls(self, get):
        get.return_value.status_code = 404
        get.return_value.headers = {}
        with self.assertRaisesRegex(SystemExit, "HTTP 404"):
            checks.check_repository("topics/machine-learning", reviewed=True)
        self.assertEqual(get.call_args.args[0], "https://api.github.com/repos/topics/machine-learning")
        with self.assertRaisesRegex(SystemExit, r"\.git suffix"):
            checks.check_repository("pytorch/pytorch.git", reviewed=False)
        get.assert_called_once()

    @patch("scripts.update_readme.github_get")
    def test_seed_moves_are_allowed_but_reviews_need_the_current_public_name(self, get):
        get.return_value = {"full_name": "New/Project", "private": False, "visibility": "public"}
        checks.check_repository("old/project", reviewed=False)
        checks.check_repository("new/project", reviewed=True)
        with self.assertRaisesRegex(SystemExit, "New/Project"):
            checks.check_repository("old/project", reviewed=True)
        get.return_value["private"] = True
        for reviewed in (True, False):
            with self.subTest(reviewed=reviewed), self.assertRaisesRegex(SystemExit, "public"):
                checks.check_repository("new/project", reviewed=reviewed)

    @patch("requests.head")
    def test_license_checks_the_exact_file_without_following_redirects(self, head):
        prefix = "https://github.com/Example/Project/blob/"
        for path, status in (("main/LICENSE.", 404), ("main/docs", 301)):
            head.return_value.status_code = status
            with self.subTest(path=path), self.assertRaisesRegex(SystemExit, f"HTTP {status}"):
                checks.check_license("example/project", prefix + path)
            head.assert_called_with(
                prefix + path, allow_redirects=False, timeout=update_readme.GITHUB_REQUEST_TIMEOUT
            )
        head.return_value.status_code = 200
        checks.check_license("example/project", prefix + "release/2.7/docs/LICENSE")
        head.reset_mock()
        with self.assertRaisesRegex(SystemExit, "license file"):
            checks.check_license("other/repo", prefix + "main/LICENSE")
        head.assert_not_called()

    @patch("scripts.check_contributions.check_repository")
    @patch("scripts.check_contributions.check_license")
    def test_checks_only_additions_and_promoted_seeds(self, license_check, repo_check):
        terms = "https://github.com/example/old/blob/main/LICENSE"
        old = checks.Submissions(
            {"example/seed"}, {"example/old": {"description": "Before", "license_url": terms}}
        )
        new = checks.Submissions(
            {"example/seed"}, {"example/old": {"description": "After", "license_url": terms}}
        )
        checks.check_additions(old, new)
        repo_check.assert_not_called()
        license_check.assert_not_called()

        new.reviewed["example/seed"] = {"category": "Computer Vision"}
        new.reviewed["example/old"]["license_url"] = terms + ".md"
        checks.check_additions(old, new)
        repo_check.assert_called_once_with("example/seed", reviewed=True)
        license_check.assert_called_once_with("example/old", terms + ".md")

    def test_preview_includes_unpublished_descriptions_and_all_category_anchors(self):
        description = "Classify ‘cat’ or ‘dog’ with [the quickstart](docs/quickstart.md)."
        reviewed = {
            f"example/project{i}": {"category": "Computer Vision", "description": description}
            for i in range(update_readme.CATEGORY_LIMIT + 1)
        }
        preview = checks.render_preview(checks.Submissions(set(), reviewed))
        self.assertEqual(preview.count(description), len(reviewed))
        for category in update_readme.CATEGORIES:
            self.assertIn(f"## {category}\n", preview)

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
