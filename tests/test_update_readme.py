import json
import tempfile
import unittest
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from scripts import update_readme


def github_response(status, payload, headers=None):
    response = requests.Response()
    response.status_code = status
    response.encoding = "utf-8"
    response._content = json.dumps(payload).encode("utf-8")
    response.headers.update(headers or {})
    return response


def search_response(*items, incomplete=False):
    return github_response(
        200, {"incomplete_results": incomplete, "items": list(items)}
    )


def repository(name, *, visibility="public", private=False):
    return {
        "full_name": name,
        "name": name.split("/")[-1],
        "html_url": f"https://github.com/{name}",
        "stargazers_count": 500,
        "pushed_at": datetime.now(timezone.utc).isoformat(),
        "license": {"spdx_id": "MIT"},
        "archived": False,
        "visibility": visibility,
        "private": private,
    }


class UpdateReadmeTests(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        root = Path(temporary_directory.name)
        self.readme_path = root / "README.md"
        self.data_path = root / "data" / "github_repos.json"
        self.seed_sources_path = root / "data" / "seed_sources.txt"
        self.data_path.parent.mkdir()
        self.existing_readme = b"# Last good catalog\n\nKeep this on failures.\n"
        self.existing_data = json.dumps(
            {"previous/repo": repository("previous/repo")}
        ).encode() + b"\n"
        self.readme_path.write_bytes(self.existing_readme)
        self.data_path.write_bytes(self.existing_data)
        patches = ExitStack()
        self.addCleanup(patches.close)
        patches.enter_context(
            patch.multiple(
                update_readme,
                README_PATH=self.readme_path,
                DATA_DIR=self.data_path.parent,
                DATA_PATH=self.data_path,
                SEED_SOURCES_PATH=self.seed_sources_path,
                CATEGORIES={"Test category": ["first query", "second query"]},
            )
        )
        patches.enter_context(patch.object(update_readme, "get_api_key", return_value=None))
        self.get = patches.enter_context(patch.object(update_readme.requests, "get"))
        self.sleep = patches.enter_context(patch.object(update_readme.time, "sleep"))

    def assert_catalog_unchanged(self):
        self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
        self.assertEqual(self.data_path.read_bytes(), self.existing_data)

    def test_exhausted_search_preserves_catalog_after_a_success(self):
        failure = github_response(503, {"message": "Service unavailable"})
        self.get.side_effect = [search_response(repository("new/repo"))] + [failure] * 3

        status = update_readme.main()

        self.assert_catalog_unchanged()
        self.assertEqual(status, 1)
        queries = [call.kwargs["params"]["q"] for call in self.get.call_args_list]
        self.assertEqual(
            queries, ["first query is:public"] + ["second query is:public"] * 3
        )

    def test_incomplete_search_retries_without_publishing_partial_results(self):
        partial = search_response(repository("partial/repo"), incomplete=True)
        self.get.return_value = partial

        status = update_readme.main()

        self.assert_catalog_unchanged()
        self.assertEqual(status, 1)
        self.assertEqual(self.get.call_count, 3)

    def test_complete_empty_search_updates_catalog(self):
        self.get.side_effect = [search_response(), search_response()]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(self.get.call_count, 2)
        self.assertIn(
            "## Test category\n\n_No repositories found in this update._",
            self.readme_path.read_text(encoding="utf-8"),
        )
        self.assertEqual(
            json.loads(self.data_path.read_bytes()), json.loads(self.existing_data)
        )

    def test_category_ranks_all_unique_results_before_applying_limit(self):
        first_query = [
            repository(f"owner/tool-{index}") | {"stargazers_count": 1_000 + index}
            for index in range(9, 1, -1)
        ] + [
            repository("owner/Zulu") | {"stargazers_count": 1_001},
            repository("owner/alpha") | {"stargazers_count": 1_001},
        ]
        later_top_result = repository("owner/top") | {"stargazers_count": 50_000}
        self.get.side_effect = [
            search_response(*first_query),
            search_response(later_top_result, first_query[0]),
        ]

        self.assertEqual(update_readme.main(), 0)

        readme = self.readme_path.read_text(encoding="utf-8")
        ranked_names = [
            line.removeprefix("- [").split("](", 1)[0]
            for line in readme.splitlines()
            if line.startswith("- [") and "](https://github.com/" in line
        ]
        self.assertEqual(
            ranked_names,
            ["owner/top"]
            + [f"owner/tool-{index}" for index in range(9, 1, -1)]
            + ["owner/alpha"],
        )

    def test_refresh_filters_candidates_by_activity_and_license(self):
        now = datetime(2026, 12, 3, 12, 30, tzinfo=timezone.utc)
        cutoff = now - timedelta(days=365)
        at_cutoff = {"pushed_at": cutoff.isoformat().replace("+00:00", "Z")}
        eligible = repository("owner/eligible") | at_cutoff
        missing_push = repository("owner/missing-push")
        del missing_push["pushed_at"]
        rejected_activity = [
            repository("owner/older")
            | {"pushed_at": (cutoff - timedelta(seconds=1)).isoformat()},
            missing_push,
            repository("owner/malformed-push") | {"pushed_at": "not-a-date"},
            repository("owner/naive-push")
            | {"pushed_at": cutoff.replace(tzinfo=None).isoformat()},
        ]
        rejected_licenses = [
            repository(f"owner/unverified-{index}") | at_cutoff | {"license": license_info}
            for index, license_info in enumerate(
                [
                    None,
                    {"spdx_id": None},
                    {"spdx_id": " "},
                    {"spdx_id": " noassertion "},
                    {"spdx_id": "n/a"},
                    {"spdx_id": "none"},
                    {"spdx_id": "other"},
                    {"spdx_id": "unknown"},
                ]
            )
        ]
        self.get.side_effect = [
            search_response(eligible, *rejected_activity),
            search_response(*rejected_licenses),
        ]

        with (
            patch.object(update_readme, "CATEGORY_LIMIT", 20),
            patch.object(update_readme.dt, "datetime", wraps=datetime) as clock,
        ):
            clock.now.return_value = now
            self.assertEqual(update_readme.main(), 0)

        readme = self.readme_path.read_text(encoding="utf-8")
        self.assertIn("[owner/eligible](https://github.com/owner/eligible)", readme)
        for rejected in rejected_activity + rejected_licenses:
            with self.subTest(repository=rejected["full_name"]):
                self.assertNotIn(f'[{rejected["full_name"]}]', readme)

    def test_refresh_publishes_only_public_repositories(self):
        def repositories(source):
            missing_visibility = repository(f"{source}/missing-visibility")
            del missing_visibility["visibility"]
            missing_private = repository(f"{source}/missing-private")
            del missing_private["private"]
            return [
                repository(f"{source}/public"),
                repository(f"{source}/private", visibility="private", private=True),
                repository(f"{source}/internal", visibility="internal"),
                repository(f"{source}/conflicting", private=True),
                missing_visibility,
                missing_private,
            ]

        cached = repositories("cached")
        seeds = repositories("seed")
        search_results = repositories("search")
        self.data_path.write_text(
            json.dumps({repo["full_name"]: repo for repo in cached}), encoding="utf-8"
        )
        self.seed_sources_path.write_text(
            "\n".join(repo["html_url"] for repo in seeds), encoding="utf-8"
        )
        self.get.side_effect = [github_response(200, repo) for repo in seeds] + [
            search_response(*search_results),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        public_names = {"cached/public", "seed/public", "search/public"}
        cache = json.loads(self.data_path.read_bytes())
        self.assertEqual(set(cache), public_names)
        readme = self.readme_path.read_text(encoding="utf-8")
        self.assertIn("[search/public](https://github.com/search/public)", readme)
        for repo in cached + seeds + search_results:
            if repo["full_name"] not in public_names:
                self.assertNotIn(repo["full_name"], readme)

    def test_refresh_saves_only_catalog_fields_from_all_sources(self):
        pushed_at = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
        expected = {
            name: repository(name)
            | {
                "description": "Catalog summary",
                "language": "Python",
                "forks_count": 12,
                "pushed_at": pushed_at,
                "license": {"spdx_id": "MIT"},
            }
            for name in ("cached/public", "seed/public", "search/public")
        }
        raw = {
            name: record
            | {
                "temp_clone_token": "synthetic-token",
                "template_repository": repository(
                    "template/nonpublic", visibility="private", private=True
                ),
                "license": {
                    "spdx_id": "MIT",
                    "url": "https://example.invalid/license",
                    "node_id": "synthetic-license-node",
                },
            }
            for name, record in expected.items()
        }
        self.data_path.write_text(
            json.dumps({"cached/public": raw["cached/public"]}), encoding="utf-8"
        )
        self.seed_sources_path.write_text(
            raw["seed/public"]["html_url"] + "\n", encoding="utf-8"
        )
        self.get.side_effect = [
            github_response(200, raw["seed/public"]),
            search_response(raw["search/public"]),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
        readme = self.readme_path.read_text(encoding="utf-8")
        self.assertIn(
            "[search/public](https://github.com/search/public) — Catalog summary "
            f"`Python` · ⭐ 500 · forks 12 · updated {pushed_at[:10]} · license MIT",
            readme,
        )

    def test_seed_lookup_retries_timeouts_and_uses_request_timeout(self):
        self.seed_sources_path.write_text(
            "https://github.com/seed/repo\n", encoding="utf-8"
        )
        seed = repository("seed/repo")
        self.get.side_effect = [
            requests.exceptions.Timeout(),
            github_response(200, seed),
            search_response(),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        calls = self.get.call_args_list
        seed_url = f"{update_readme.GITHUB_API}/repos/seed/repo"
        self.assertEqual([call.args[0] for call in calls[:2]], [seed_url, seed_url])
        self.assertEqual(
            [call.kwargs["timeout"] for call in calls],
            [update_readme.GITHUB_REQUEST_TIMEOUT] * len(calls),
        )
        self.assertEqual(json.loads(self.data_path.read_bytes())["seed/repo"], seed)

    def test_categorized_seeds_compete_with_search_results(self):
        curated = repository("seed/curated") | {"stargazers_count": 900}
        previous = curated | {
            "pushed_at": (datetime.now(timezone.utc) - timedelta(days=366)).isoformat()
        }
        self.data_path.write_text(
            json.dumps({"seed/curated": previous}), encoding="utf-8"
        )
        seeds = [
            curated,
            repository("seed/shared") | {"stargazers_count": 1_000},
            repository("seed/unlicensed") | {"stargazers_count": 1_100, "license": None},
            repository("seed/cache-only") | {"stargazers_count": 1_200},
        ]
        self.seed_sources_path.write_text(
            "\n".join(
                [f'{repo["html_url"]} | Test category' for repo in seeds[:-1]]
                + [seeds[-1]["html_url"]]
            ),
            encoding="utf-8",
        )
        api = update_readme.GITHUB_API
        seed_responses = {
            f'{api}/repos/{repo["full_name"]}': github_response(200, repo)
            for repo in seeds
        }
        search_responses = {
            "first query is:public": search_response(
                repository("Seed/shared") | {"stargazers_count": 850},
                repository("search/lower-ranked") | {"stargazers_count": 750},
            ),
            "second query is:public": search_response(),
            "other query is:public": search_response(repository("search/other")),
        }

        def respond(url, *, params, **kwargs):
            if params is None:
                return seed_responses[url]
            return search_responses[params["q"]]

        self.get.side_effect = respond
        with patch.multiple(
            update_readme,
            CATEGORIES={
                "Test category": ["first query", "second query"],
                "Other category": ["other query"],
            },
            CATEGORY_LIMIT=2,
        ):
            self.assertEqual(update_readme.main(), 0)

        readme = self.readme_path.read_text(encoding="utf-8")
        assigned, other = readme.split("## Test category\n", 1)[1].split(
            "## Other category\n", 1
        )
        ranked_names = [
            [
                line.removeprefix("- [").split("](", 1)[0]
                for line in section.splitlines()
                if line.startswith("- [")
            ]
            for section in (assigned, other)
        ]
        self.assertEqual(ranked_names, [["seed/curated", "Seed/shared"], ["search/other"]])
        catalog = json.loads(self.data_path.read_bytes())
        self.assertEqual(catalog["seed/curated"], curated)
        self.assertIn("seed/cache-only", catalog)

    def test_seeds_must_be_explicitly_unarchived_to_rank(self):
        archived = repository("seed/archived") | {
            "archived": True,
            "stargazers_count": 1_000,
        }
        missing_archive_state = repository("seed/unknown") | {"stargazers_count": 900}
        del missing_archive_state["archived"]
        self.seed_sources_path.write_text(
            f'{archived["html_url"]} | Test category\n'
            f'{missing_archive_state["html_url"]} | Test category\n',
            encoding="utf-8",
        )
        self.get.side_effect = [
            github_response(200, archived),
            github_response(200, missing_archive_state),
            search_response(repository("search/active")),
            search_response(),
        ]

        with patch.object(update_readme, "CATEGORY_LIMIT", 1):
            self.assertEqual(update_readme.main(), 0)

        readme = self.readme_path.read_text(encoding="utf-8")
        entries = [line for line in readme.splitlines() if "](https://github.com/" in line]
        self.assertEqual(len(entries), 1)
        self.assertIn("[search/active](https://github.com/search/active)", entries[0])

    def test_unresolved_seed_rate_limit_stops_the_refresh(self):
        self.seed_sources_path.write_text(
            "https://github.com/seed/first\nhttps://github.com/seed/second\n",
            encoding="utf-8",
        )
        seed_url = f"{update_readme.GITHUB_API}/repos/seed/first"
        for retry_after, attempts, waits in [("180", 1, []), ("7", 3, [7, 7])]:
            with self.subTest(retry_after=retry_after):
                self.get.reset_mock()
                self.sleep.reset_mock()
                self.get.return_value = github_response(
                    429,
                    {"message": "You have exceeded a secondary rate limit"},
                    {"Retry-After": retry_after},
                )

                self.assertEqual(update_readme.main(), 1)

                self.assert_catalog_unchanged()
                self.assertEqual(
                    [call.args[0] for call in self.get.call_args_list],
                    [seed_url] * attempts,
                )
                self.assertEqual([call.args[0] for call in self.sleep.call_args_list], waits)

    def test_missing_optional_seed_still_allows_catalog_update(self):
        self.seed_sources_path.write_text(
            "https://github.com/seed/missing\n", encoding="utf-8"
        )
        self.get.side_effect = [
            github_response(404, {"message": "Not Found"}),
            search_response(),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(self.get.call_count, 3)
        self.assertIn(
            "_No repositories found in this update._",
            self.readme_path.read_text(encoding="utf-8"),
        )
        self.assertEqual(
            json.loads(self.data_path.read_bytes()), json.loads(self.existing_data)
        )

    def test_rate_limited_search_honors_retry_after(self):
        repo = repository("new/repo")
        self.get.side_effect = [
            github_response(
                429, {"message": "Rate limit exceeded"}, {"Retry-After": "7"}
            ),
            search_response(repo),
        ]

        self.assertEqual(update_readme.search_github("query"), [repo])

        self.assertEqual(self.get.call_count, 2)
        self.assertTrue(any(call.args[0] >= 7 for call in self.sleep.call_args_list))

    def test_primary_rate_limit_waits_for_reset(self):
        self.get.side_effect = [
            github_response(
                403,
                {"message": "API rate limit exceeded"},
                {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1045"},
            ),
            search_response(),
        ]

        with patch.object(update_readme.time, "time", return_value=1000):
            self.assertEqual(update_readme.search_github("query"), [])

        self.assertEqual(self.get.call_count, 2)
        self.sleep.assert_called_once_with(45)

    def test_forbidden_search_without_rate_limit_is_not_retried(self):
        self.get.return_value = github_response(403, {"message": "Forbidden"})

        with self.assertRaisesRegex(update_readme.GitHubRequestError, "HTTP 403"):
            update_readme.search_github("query")

        self.get.assert_called_once()
        self.sleep.assert_not_called()

    def test_anonymous_pacing_applies_between_retries_and_queries(self):
        calls = Mock()
        calls.attach_mock(self.get, "request")
        calls.attach_mock(self.sleep, "wait")
        self.get.side_effect = [
            github_response(503, {"message": "Service unavailable"}),
            search_response(),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(
            [call[0] for call in calls.mock_calls],
            ["request", "wait", "request", "wait", "request"],
        )
        for wait in self.sleep.call_args_list:
            self.assertGreater(wait.args[0], 6)


class GenerateMarkdownTests(unittest.TestCase):
    def test_contents_uses_github_heading_fragments(self):
        expected_fragments = {
            "Large Language Models (LLMs)": "large-language-models-llms",
            "Computer Vision": "computer-vision",
            "Audio & Speech Processing": "audio--speech-processing",
            "Generative Art & Video": "generative-art--video",
            "AI Agents & Frameworks": "ai-agents--frameworks",
            "MLOps & Data Engineering": "mlops--data-engineering",
            "Datasets & Training Data": "datasets--training-data",
            "Reinforcement Learning": "reinforcement-learning",
            "Machine Learning Frameworks": "machine-learning-frameworks",
            "Ethics, Safety & Alignment": "ethics-safety--alignment",
            "Edge AI & Quantization": "edge-ai--quantization",
        }
        categories = {category: [] for category in update_readme.CATEGORIES}
        lines = update_readme.generate_markdown(categories).splitlines()
        contents_start = lines.index("## Contents") + 2
        contents_end = lines.index("", contents_start)

        self.assertEqual(
            lines[contents_start:contents_end],
            [
                f"- [{category}](#{fragment})"
                for category, fragment in expected_fragments.items()
            ],
        )
        self.assertEqual(
            [line for line in lines[contents_end:] if line.startswith("## ")],
            [f"## {category}" for category in expected_fragments],
        )


if __name__ == "__main__":
    unittest.main()
