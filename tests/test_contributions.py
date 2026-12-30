import json
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts import check_contributions as checks
from scripts import check_description_links as links
from scripts import update_readme


def public_repo(name, stars=500):
    return {
        "full_name": name, "name": name.split("/")[-1], "html_url": f"https://github.com/{name}",
        "stargazers_count": stars, "pushed_at": datetime.now(timezone.utc).isoformat(),
        "archived": False, "license": {"spdx_id": "MIT"}, "private": False, "visibility": "public",
    }


def vector_reviews():
    return {
        f"org/{tool}": {
            "category": "RAG & Vector Systems",
            "description": f"Try {tool} [here](#vector-databases).",
            "comparison": {"name": tool, "use_case": f"Use {tool}", "first_test": "Run it."},
        }
        for tool in ("alpha", "beta")
    }


class ContributionTests(unittest.TestCase):
    def test_readme_edits_require_a_generator_change_even_with_catalog_edits(self):
        for companions in (
            set(), {"CONTRIBUTING.md"}, {"data/github_repos.json"},
            {"data/seed_sources.txt"}, {"data/curated.json"},
            {"data/seed_sources.txt", "data/curated.json"},
        ):
            with self.subTest(companions=companions):
                checks.check_readme_source(companions)
                with self.assertRaisesRegex(SystemExit, "scripts/update_readme.py"):
                    checks.check_readme_source({"README.md"} | companions)
                checks.check_readme_source({"README.md", "scripts/update_readme.py"} | companions)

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
        self.assertEqual(
            submissions.sources, [("example/cache", ""), ("example/project", "Computer Vision")]
        )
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
            [("example/seed", "")], {"example/old": {"description": "Before", "license_url": terms}}
        )
        new = checks.Submissions(
            [("example/seed", "")], {"example/old": {"description": "After", "license_url": terms}}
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
        published = update_readme.generate_markdown({})
        preview = checks.render_preview(checks.Submissions([], reviewed), published)
        self.assertEqual(preview.count(description), len(reviewed))
        self.assertNotIn("## Weekly discovery", preview)
        for category in update_readme.CATEGORIES:
            self.assertIn(f"## {category}\n", preview)

    def test_preview_preserves_only_the_published_weekly_headings(self):
        headings = ["## Weekly discovery", "", "### Biggest star gains", ""]
        published = update_readme.generate_markdown({}, weekly=[*headings, "Two projects.", ""])
        description = "See [this week’s gains](#biggest-star-gains)."
        reviewed = {"example/project": {"category": "Computer Vision", "description": description}}
        preview = checks.render_preview(checks.Submissions([], reviewed), published)
        self.assertIn(description, preview)
        self.assertIn("\n".join([*headings, "## Contents"]), preview)
        self.assertNotIn("### New to the list", preview)
        self.assertEqual(preview.count("## Weekly discovery"), 1)

    @patch("scripts.update_readme.load_local_data")
    def test_preview_drops_weekly_links_to_a_removed_comparison(self, cache):
        rules = vector_reviews()
        rules["org/alpha"]["description"] = "Search documents."
        category = "RAG & Vector Systems"
        cache.return_value = {name: public_repo(name) for name in rules}
        entries = [cache.return_value[name] | rule for name, rule in rules.items()]
        history = {"2026-01-01": {"org/alpha": 499}}
        weekly = update_readme.weekly_discovery({category: entries}, history, date(2026, 1, 8))
        published = update_readme.generate_markdown({category: entries}, weekly=weekly)
        self.assertIn("### Vector databases", published)
        self.assertIn("#vector-databases", "\n".join(weekly))

        del rules["org/beta"]["comparison"]
        rules["org/beta"]["description"] = "See [new entries](#new-to-the-list)."
        preview = checks.render_preview(checks.Submissions([], rules), published)
        self.assertIn("### Biggest star gains", preview)
        self.assertIn("### New to the list", preview)
        self.assertIn(rules["org/beta"]["description"], preview)
        self.assertNotIn("### Vector databases", preview)
        self.assertNotIn("#vector-databases", preview)

    @patch("scripts.update_readme.load_local_data")
    def test_preview_regenerates_comparisons_without_copying_stale_rows(self, cache):
        reviewed = {}
        for category in update_readme.COMPARISON_TITLES:
            for name in ("alpha", "beta"):
                key = f"owner/tool{len(reviewed)}"
                reviewed[key] = {
                    "category": category, "description": "Example tool.", "tags": ["Local"],
                    "comparison": {
                        "name": f"_{name}_", "use_case": "Original goal", "first_test": "Try it.",
                    },
                }
                if category == update_readme.MCP_CATEGORY:
                    reviewed[key]["comparison"]["connection"] = "Local stdio"
        submissions = checks.Submissions.parse("", json.dumps(reviewed))
        cache.return_value = {name: public_repo(name) for name in reviewed}
        published = checks.render_preview(submissions, "## Weekly discovery\n\n## Contents\n")
        for rule in submissions.reviewed.values():
            rule["comparison"]["use_case"] = "New goal"
        preview = checks.render_preview(submissions, published)
        self.assertNotIn("Original goal", preview)
        self.assertEqual(preview.count("| New goal |"), len(reviewed))
        self.assertIn(r"[\_alpha\_](https://github.com/owner/tool0)", preview)
        for title in update_readme.COMPARISON_TITLES.values():
            self.assertEqual(preview.count(f"### {title}\n"), 1)
            self.assertIn(update_readme.category_link(title), preview)
        self.assertEqual(preview.count("```mermaid"), 1)
        self.assertEqual(preview.count("## Weekly discovery"), 1)
        self.assertIn("[Weekly discovery](#weekly-discovery)", preview)

    @patch("scripts.update_readme.CATEGORY_LIMIT", 2)
    @patch("scripts.update_readme.load_local_data")
    def test_preview_ranks_all_reviews_but_checks_even_unranked_descriptions(self, cache):
        rules = vector_reviews()
        rules["org/other"] = {
            "category": "RAG & Vector Systems", "description": "Retrieve documents.",
        }
        submissions = checks.Submissions.parse("", json.dumps(rules))
        cache.return_value = {
            "Org/Alpha": public_repo("Org/Alpha", 500),
            "Org/Beta": public_repo("Org/Beta", 600),
            "Org/Other": public_repo("Org/Other", 700),
        }
        preview = checks.render_preview(submissions, "")
        self.assertNotIn("### Vector databases", preview)
        self.assertNotIn("#compare-tools", preview)
        for rule in rules.values():
            self.assertEqual(preview.count(rule["description"]), 1)

        cache.return_value["Org/Other"]["archived"] = True
        published = checks.render_preview(submissions, "")
        self.assertIn("### Vector databases", published)
        self.assertLess(published.index("| Use beta |"), published.index("| Use alpha |"))

    @patch("scripts.update_readme.load_local_data")
    @patch("scripts.update_readme.github_get")
    def test_preview_reuses_new_review_lookup_over_missing_or_stale_data(self, get, cache):
        rules = vector_reviews()
        before = checks.Submissions([], {"org/alpha": rules["org/alpha"]})
        submissions = checks.Submissions([], rules)
        get.return_value = public_repo("Org/Beta", 400)
        verified = checks.check_additions(before, submissions)
        for extra in ({}, {"Org/Beta": public_repo("Org/Beta") | {"archived": True}}):
            with self.subTest(extra=extra):
                cache.return_value = {"Org/Alpha": public_repo("Org/Alpha")} | extra
                self.assertNotIn("### Vector databases", checks.render_preview(submissions, ""))
                refreshed = checks.render_preview(submissions, "", verified)
                self.assertLess(refreshed.index("| Use alpha |"), refreshed.index("| Use beta |"))
        get.assert_called_once_with("/repos/org/beta")

    @patch("scripts.update_readme.load_local_data")
    @patch("scripts.update_readme.github_get")
    def test_preview_ignores_fresh_redirect_for_cached_url_only_seed(self, get, cache):
        rules = vector_reviews()
        records = {name: public_repo(name) for name in rules}
        rules["old/tool"] = {"exclude_from": ["RAG & Vector Systems"]}
        curated = json.dumps(rules)
        before = checks.Submissions.parse("", curated)
        url = "https://github.com/Old/Tool"
        categorized = url + " | RAG & Vector Systems"
        get.return_value = records["org/beta"]
        for seeds, stored, has_table in (
            (url, {}, False),
            (url, {"Old/Tool": public_repo("Old/Tool")}, True),
            (url, {"legacy/name": public_repo("Old/Tool")}, True),
            (categorized, {"Old/Tool": public_repo("Old/Tool")}, False),
            (f"{url}\n{categorized}", {"Old/Tool": public_repo("Old/Tool")}, False),
        ):
            with self.subTest(seeds=seeds, cached=list(stored)):
                get.reset_mock()
                cache.return_value = records | stored
                current = checks.Submissions.parse(seeds, curated)
                verified = checks.check_additions(before, current)
                preview = checks.render_preview(current, "", verified)
                get.assert_called_once_with("/repos/old/tool")
                self.assertEqual("### Vector databases" in preview, has_table)

    @patch("scripts.update_readme.load_local_data")
    def test_preview_reuses_redirect_destinations_in_seed_order(self, cache):
        rules = vector_reviews()
        cache.return_value = {name: public_repo(name) for name in rules}
        rules["a/middle"] = {"exclude_from": ["RAG & Vector Systems"]}
        first = "https://github.com/z/start"
        second = "https://github.com/a/middle"
        verified = {"a/middle": public_repo("org/beta"), "z/start": public_repo("a/middle")}
        for seeds, has_table in (([first, second], True), ([second, first], False)):
            with self.subTest(seeds=seeds):
                current = checks.Submissions.parse("\n".join(seeds), json.dumps(rules))
                preview = checks.render_preview(current, "", verified)
                self.assertEqual("### Vector databases" in preview, has_table)

    @patch("scripts.update_readme.load_seed_redirects", return_value={"old/tool": "org/beta"})
    @patch("scripts.update_readme.load_local_data")
    def test_preview_applies_exclusions_only_through_active_redirects(self, cache, _redirects):
        rules = vector_reviews()
        cache.return_value = {name: public_repo(name) for name in rules}
        rules["old/tool"] = {"exclude_from": ["RAG & Vector Systems"]}
        submissions = checks.Submissions.parse("https://github.com/old/tool", json.dumps(rules))
        preview = checks.render_preview(submissions, "")
        self.assertIn(rules["org/beta"]["description"], preview)
        self.assertNotIn("### Vector databases", preview)
        direct = {"old/tool": public_repo("Old/Tool")}
        self.assertIn("### Vector databases", checks.render_preview(submissions, "", direct))
        cache.return_value["old/tool"] = public_repo("old/tool")
        self.assertNotIn("### Vector databases", checks.render_preview(submissions, "", direct))
        submissions.sources.clear()
        self.assertIn("### Vector databases", checks.render_preview(submissions, ""))

    @patch("scripts.check_description_links.subprocess.run")
    def test_extracts_only_reviewed_description_links_from_rendered_html(self, run):
        run.return_value.stdout = "https://github.com/example/project\n"
        curated = """{
          "example/project": {
            "category": "Computer Vision",
            "description": "Follow [the guide](https://github.com/example/project).",
            "license_url": "https://github.com/example/project/blob/main/LICENSE"
          },
          "example/other": {"exclude_from": ["Computer Vision"]}
        }"""
        self.assertEqual(links.description_urls(curated), {"https://github.com/example/project"})
        command = run.call_args.args[0]
        self.assertIn("--dump", command)
        self.assertEqual(command[command.index("--default-extension") + 1], "html")
        html = run.call_args.kwargs["input"]
        self.assertIn('<a href="https://github.com/example/project">the guide</a>', html)
        self.assertNotIn("LICENSE", html)

    @patch("scripts.check_description_links.subprocess.run")
    def test_markdown_distinguishes_url_punctuation_from_sentence_punctuation(self, run):
        run.return_value.stdout = ""
        url = "https://github.com/ollama/ollama/blob/main/README.md"
        for description, destination in (
            (f"Follow <{url}.> for installation.", url + "."),
            (f"Follow <{url}>.", url),
            (f"Follow {url}.", url),
            (f"Follow [the guide]({url}.).", url + "."),
            (f'Follow <a href="{url}.">the guide</a>.', url + "."),
        ):
            with self.subTest(description=description):
                rule = {"category": "Computer Vision", "description": f"{description} `{url}`"}
                links.description_urls(json.dumps({"example/project": rule}))
                html = run.call_args.kwargs["input"]
                self.assertEqual(html.count("href="), 1)
                self.assertIn(f'href="{destination}"', html)

    @patch("scripts.check_description_links.subprocess.run")
    @patch("scripts.check_description_links.description_urls")
    def test_checks_only_new_description_urls_and_reports_failures(self, extract, run):
        page = "https://github.com/ernie55ernie/awesome-ai"
        existing = page + "#contents"
        missing = page + "#missing-description-heading-8312"
        dotted = "https://github.com/ollama/ollama/blob/main/README.md."
        extract.side_effect = [{existing}, {existing}, {existing, missing, dotted}, {existing}]
        links.check_new_links("old", "edited")
        run.assert_not_called()

        run.return_value.returncode = 2
        with self.assertRaisesRegex(SystemExit, "data/curated.json"):
            links.check_new_links("old", "new")
        run.assert_called_once()
        self.assertIn("--exclude-all-private", run.call_args.args[0])
        self.assertIn("--include-fragments", run.call_args.args[0])
        self.assertEqual(
            run.call_args.kwargs["input"],
            f'<a href="{missing}">link</a>\n<a href="{dotted}">link</a>',
        )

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
        self.assertFalse(fields["tags"].get("validations", {}).get("required", False))
        self.assertIn(fields["tags"]["attributes"]["label"], template)
        checklist = fields["checks"]["attributes"]["options"]
        self.assertTrue(checklist)
        for item in checklist:
            self.assertIs(item["required"], True)

    def test_readme_points_to_guide_and_guide_opens_suggestion_form(self):
        guide = Path("CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertIn("issues/new?template=suggest_repo.yml", guide)
        self.assertIn("](CONTRIBUTING.md)", update_readme.generate_markdown({}))
        self.assertIn("](CONTRIBUTING.md)", update_readme.README_PATH.read_text(encoding="utf-8"))
