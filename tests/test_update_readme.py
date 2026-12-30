import json
import tempfile
import unittest
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

import requests
from cmarkgfm import github_flavored_markdown_to_html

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
        self.curated_path = root / "data" / "curated.json"
        self.redirects_path = root / "data" / "seed_redirects.json"
        self.history_path = root / "data" / "weekly_history.json"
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
        self.assertFalse(self.redirects_path.exists())
        self.assertFalse(self.history_path.exists())

    def test_editorial_decisions_survive_refreshes_and_keep_github_metadata_separate(self):
        license_url = "https://github.com/Owner/Pick/blob/main/LICENSE"
        editorial = {
            "Owner/Pick": {
                "category": "Test category",
                "description": "Run models locally.",
                "license_url": license_url,
            },
            "other/blocked": {"exclude_from": ["Test category"]},
        }
        self.curated_path.write_text(json.dumps(editorial), encoding="utf-8")
        self.seed_sources_path.write_text(
            "https://github.com/old/pick | Test category\n"
            "https://github.com/owner/pick | Test category\n", encoding="utf-8"
        )
        blocked = repository("Other/Blocked") | {"stargazers_count": 5000}
        popular = repository("other/popular") | {"stargazers_count": 4000}
        stale = repository("OWNER/pick") | {"stargazers_count": 9999}
        for stars in (150, 180):
            pick = repository("Owner/Pick") | {
                "stargazers_count": stars,
                "license": {"spdx_id": "NOASSERTION"},
                "description": f"Upstream description {stars}",
            }
            self.get.side_effect = [
                github_response(200, stale),  # Redirect from old/pick
                github_response(200, pick),
                search_response(stale, popular, blocked),
                search_response(stale, blocked),
            ]
            with patch.multiple(
                update_readme,
                CATEGORIES={"Test category": ["query"], "Other category": ["other"]},
                CATEGORY_LIMIT=2,
            ):
                self.assertEqual(update_readme.main(), 0)
            readme = self.readme_path.read_text(encoding="utf-8")
            first, second = readme.split("## Other category\n")
            self.assertIn("Run models locally.", first)
            self.assertIn(f"⭐ {stars}", first)
            self.assertIn(f"[terms]({license_url})", first)
            self.assertLess(first.index("Owner/Pick"), first.index("other/popular"))
            self.assertNotIn("Other/Blocked", first)
            self.assertIn("Other/Blocked", second)
            self.assertNotIn("owner/pick", second.casefold())
            self.assertEqual(json.loads(self.curated_path.read_bytes()), editorial)
            cache = json.loads(self.data_path.read_bytes())
            self.assertEqual(cache["Owner/Pick"], pick)
            self.assertNotIn("OWNER/pick", cache)
            snapshots = json.loads(self.history_path.read_bytes())
            self.assertEqual(len(snapshots), 1)
            self.assertEqual(next(iter(snapshots.values()))["Owner/Pick"], stars)

    def test_redirect_merges_category_exclusions_for_seeds_and_search(self):
        self.seed_sources_path.write_text("https://github.com/old/repo | Seed\n", encoding="utf-8")
        self.curated_path.write_text(json.dumps({
            "Old/Repo": {"exclude_from": ["Seed", "Search"]},
            "new/repo": {"exclude_from": ["Canonical"]},
        }), encoding="utf-8")
        current = repository("New/Repo")
        categories = {
            "Seed": [], "Search": ["first"], "Canonical": ["second"], "Allowed": ["third"],
        }
        self.get.side_effect = [
            github_response(200, current),
            search_response(current), search_response(current), search_response(current),
        ]

        with patch.object(update_readme, "CATEGORIES", categories):
            self.assertEqual(update_readme.main(), 0)

        excluded, allowed = self.readme_path.read_text(encoding="utf-8").split("## Allowed\n")
        self.assertNotIn("[New/Repo]", excluded)
        self.assertIn("[New/Repo]", allowed)

    def test_cached_url_alias_keeps_category_exclusions_without_another_lookup(self):
        self.seed_sources_path.write_text("https://github.com/old/repo\n", encoding="utf-8")
        self.curated_path.write_text(json.dumps({
            "old/repo": {"exclude_from": ["Test category"]},
        }), encoding="utf-8")
        current = repository("New/Repo")
        self.data_path.write_text(json.dumps({"Old/Repo": current}), encoding="utf-8")
        self.get.side_effect = [search_response(current), search_response()]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(self.get.call_count, 2)
        self.assertNotIn("[New/Repo]", self.readme_path.read_text(encoding="utf-8"))

    def test_cached_chain_preserves_exclusions_and_weekly_gain_after_seed_changes(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        current = repository("New/Project") | {"pushed_at": now.isoformat()}
        cache = {"old/project": repository("mid/project"), "mid/project": current}
        history = {"2026-06-08": {"old/project": 450}}
        self.curated_path.write_text(json.dumps({
            "old/project": {"exclude_from": ["Excluded"]},
        }), encoding="utf-8")
        categories = {"Excluded": ["first"], "Allowed": ["second"]}
        with patch.object(update_readme, "CATEGORIES", categories), patch.object(
            update_readme.dt, "datetime", wraps=datetime
        ) as clock:
            clock.now.return_value = now
            for order in (list(cache), list(reversed(cache)), ["old/project"]):
                with self.subTest(order=order):
                    sources = "".join(f"https://github.com/{name}\n" for name in order)
                    self.seed_sources_path.write_text(sources, encoding="utf-8")
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.redirects_path.unlink(missing_ok=True)
                    self.history_path.write_text(json.dumps(history), encoding="utf-8")
                    self.get.side_effect = [search_response(current), search_response(current)]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8")
                    weekly, catalog = readme.split("## Contents")
                    excluded, allowed = catalog.split("## Allowed\n")
                    self.assertNotIn("[New/Project]", excluded)
                    self.assertIn("[New/Project]", allowed)
                    self.assertIn("| [Allowed](#allowed) | 500 | +50 |", weekly)
                    redirects = dict.fromkeys(order, "new/project")
                    self.assertEqual(update_readme.load_seed_redirects(), redirects)
                    stored = json.loads(self.data_path.read_bytes())
                    self.assertEqual(stored, dict.fromkeys([*order, "New/Project"], current))

                    self.get.side_effect = [search_response(current), search_response(current)]
                    self.assertEqual(update_readme.main(), 0)
                    self.assertEqual(self.readme_path.read_text(encoding="utf-8"), readme)
                    self.assertEqual(update_readme.load_seed_redirects(), redirects)

    def test_retired_intermediate_alias_preserves_exclusion_and_weekly_gain(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        current = repository("New/Project") | {"pushed_at": now.isoformat()}
        middle = repository("Mid/Project") | {"pushed_at": now.isoformat()}
        final = repository("Final/Project") | {"pushed_at": now.isoformat()}
        cache = {"Old/Project": middle, "Mid/Project": current}
        old = "https://github.com/Old/Project"
        categorized = f"{old} | Excluded"
        extended = f"{categorized}\nhttps://github.com/New/Project | Allowed"
        self.curated_path.write_text(json.dumps({
            "Mid/Project": {"exclude_from": ["Excluded"]},
        }), encoding="utf-8")
        history = {"2026-06-08": {"Mid/Project": 450}}
        categories = {"Excluded": ["first"], "Allowed": ["second"]}
        with patch.object(update_readme, "CATEGORIES", categories), patch.object(
            update_readme.dt, "datetime", wraps=datetime
        ) as clock:
            clock.now.return_value = now
            for sources, lookups in (
                (old, []),
                (categorized, [current]),
                (extended, [current, final]),
                (extended, [current, final | {"visibility": "private", "private": True}]),
                (extended, [current, final | {"visibility": "internal"}]),
            ):
                target = lookups[-1] if lookups else current
                name = target["full_name"]
                with self.subTest(sources=sources, visibility=target["visibility"]):
                    self.seed_sources_path.write_text(f"{sources}\n", encoding="utf-8")
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.redirects_path.unlink(missing_ok=True)
                    self.history_path.write_text(json.dumps(history), encoding="utf-8")
                    self.get.side_effect = [github_response(200, repo) for repo in lookups] + [
                        search_response(middle, current), search_response(middle, current),
                    ]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8")
                    active = ["old/project"]
                    if sources == extended:
                        active.append("new/project")
                    for alias in [*active, "mid/project"]:
                        self.assertNotIn(alias, readme.casefold())
                    if target["visibility"] != "public":
                        self.assertNotIn("final/project", readme.casefold())
                        self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                        self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                        self.assertEqual(json.loads(self.history_path.read_bytes()), history | {
                            "2026-06-15": {},
                        })
                        continue

                    weekly, catalog = readme.split("## Contents")
                    excluded, allowed = catalog.split("## Allowed\n")
                    self.assertNotIn(f"[{name}]", excluded)
                    self.assertIn(f"[{name}]", allowed)
                    self.assertIn(
                        f"[{name}]({target['html_url']}) | [Allowed](#allowed) | 500 | +50 |", weekly
                    )
                    self.assertNotIn("### New to the list", weekly)
                    expected_cache = {name: target}
                    if not lookups:
                        expected_cache["Old/Project"] = current
                    self.assertEqual(json.loads(self.data_path.read_bytes()), expected_cache)
                    redirects = dict.fromkeys(active, name.casefold())
                    self.assertEqual(update_readme.load_seed_redirects(), redirects)
                    self.assertEqual(json.loads(self.history_path.read_bytes()), history | {
                        "2026-06-15": {name: 500},
                    })

    def test_fresh_destinations_override_conflicting_or_cyclic_cached_paths(self):
        chain = {"old/repo": "mid/repo", "mid/repo": "later/repo", "later/repo": "new/repo"}
        cycle = {"old/repo": "mid/repo", "mid/repo": "old/repo"}
        for cached, fresh in (
            (chain, {"old/repo": "different/repo"}),
            (chain, {"old/repo": "new/repo", "later/repo": "different/repo"}),
            (cycle, {"old/repo": "new/repo"}),
        ):
            with self.subTest(cached=cached, fresh=fresh):
                resolved = update_readme.merge_seed_redirects(cached, fresh, set(fresh))
                self.assertEqual(resolved, fresh)

    def test_separate_lookups_confirm_only_the_shared_part_of_a_cached_path(self):
        cached = {
            "old/repo": "mid/repo", "mid/repo": "later/repo",
            "later/repo": "last/repo", "last/repo": "new/repo",
        }
        fresh = {
            "old/repo": "new/repo", "later/repo": "new/repo", "last/repo": "different/repo",
        }
        resolved = update_readme.merge_seed_redirects(cached, fresh, set(fresh))
        self.assertEqual(resolved, fresh | {"mid/repo": "new/repo"})

    def test_confirmed_intermediates_cannot_override_fresh_destinations(self):
        cached = {"old/repo": "mid/repo", "mid/repo": "later/repo", "later/repo": "new/repo"}
        moved = {"old/repo": "new/repo", "new/repo": "final/repo"}
        confirmed = dict.fromkeys(cached.keys() | moved.keys(), "final/repo")
        for fresh, expected in (
            (moved | {"later/repo": "old/repo"}, confirmed),
            (moved | {"old/repo": "final/repo"}, confirmed),
            (moved | {"later/repo": "other/repo"}, {
                "old/repo": "final/repo", "new/repo": "final/repo", "later/repo": "other/repo",
            }),
            (moved | {"new/repo": "old/repo"}, dict.fromkeys(moved)),
        ):
            with self.subTest(fresh=fresh):
                resolved = update_readme.merge_seed_redirects(cached, fresh, set(fresh))
                self.assertEqual(resolved, expected)

    def test_only_retired_names_on_an_active_redirect_path_are_suppressed(self):
        self.seed_sources_path.write_text("https://github.com/old/project\n", encoding="utf-8")
        middle = repository("Mid/Project")
        current = repository("New/Project")
        independent = repository("Retired/Project")
        self.data_path.write_text(json.dumps({
            "old/project": middle, "New/Project": current,
        }), encoding="utf-8")
        self.redirects_path.write_text(json.dumps({
            "mid/project": "moved/project", "moved/project": "new/project",
            "retired/project": "another/project",
        }), encoding="utf-8")
        self.get.side_effect = [
            search_response(middle, repository("Moved/Project"), independent, current),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(update_readme.load_seed_redirects(), {"old/project": "new/project"})
        self.assertEqual(json.loads(self.data_path.read_bytes()), {
            "old/project": current, "New/Project": current, "Retired/Project": independent,
        })
        self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [
            {"New/Project": 500, "Retired/Project": 500},
        ])

    def test_cached_redirect_cycle_is_discarded_and_retried_on_next_refresh(self):
        cache = {
            "first/project": repository("second/project"),
            "second/project": repository("First/Project"),
            "other/project": repository("first/project"),
        }
        self.data_path.write_text(json.dumps(cache), encoding="utf-8")
        self.seed_sources_path.write_text(
            "".join(f"https://github.com/{key}\n" for key in cache), encoding="utf-8"
        )
        self.curated_path.write_text(json.dumps({
            "other/project": {"exclude_from": ["Excluded"]},
        }), encoding="utf-8")
        categories = {"Excluded": ["first"], "Allowed": ["second"]}
        stale = [repository(key.title()) for key in cache]
        self.get.side_effect = [search_response(*stale), search_response(*stale)]
        with patch.object(update_readme, "CATEGORIES", categories):
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(self.get.call_count, 2)
            self.assertEqual(update_readme.load_seed_redirects(), {})
            self.assertEqual(json.loads(self.data_path.read_bytes()), {})
            self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])
            readme = self.readme_path.read_text(encoding="utf-8").casefold()
            for key in cache:
                self.assertNotIn(key, readme)

            current = repository("First/Project")
            for lookups in (list(cache), []):
                self.get.reset_mock()
                self.get.side_effect = [github_response(200, current)] * len(lookups) + [
                    search_response(current), search_response(current),
                ]
                self.assertEqual(update_readme.main(), 0)
                self.assertCountEqual(
                    [call.args[0] for call in self.get.call_args_list],
                    [f"{update_readme.GITHUB_API}/repos/{key}" for key in lookups]
                    + [f"{update_readme.GITHUB_API}/search/repositories"] * 2,
                )
                self.assertEqual(update_readme.load_seed_redirects(), {
                    "second/project": "first/project", "other/project": "first/project",
                })
                catalog = self.readme_path.read_text(encoding="utf-8").split("## Contents")[1]
                excluded, allowed = catalog.split("## Allowed\n")
                self.assertNotIn("[First/Project]", excluded)
                self.assertIn("[First/Project]", allowed)

    def test_cached_redirect_chain_to_private_target_clears_every_alias(self):
        cache = {"old/project": repository("mid/project"), "mid/project": repository("New/Project")}
        self.data_path.write_text(json.dumps(cache), encoding="utf-8")
        self.seed_sources_path.write_text(
            "https://github.com/old/project\nhttps://github.com/mid/project\n"
            "https://github.com/new/project | Test category\n", encoding="utf-8"
        )
        private = repository("New/Project", visibility="private", private=True)
        self.get.side_effect = [
            github_response(200, private),
            search_response(repository("old/project"), *cache.values()), search_response(),
        ]
        self.assertEqual(update_readme.main(), 0)
        self.assertEqual(json.loads(self.data_path.read_bytes()), {})
        self.assertEqual(update_readme.load_seed_redirects(), {})
        self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_invalid_editorial_keys_stop_refresh_before_fetching(self):
        self.get.side_effect = AssertionError("Invalid curation must stop before GitHub requests")
        for entry in (
            '"owner/..": {"category": "Test category", "description": "Pick"}',
            '"./repo": {"exclude_from": ["Test category"]}',
            '"owner/tool": {"exclude_from": ["Test category"]}, '
            '"owner/tool": {"category": "Test category", "description": "Pick"}',
            '"owner/tool": {"exclude_from": ["Test category"]}, '
            '"Owner/Tool": {"exclude_from": ["Test category"]}',
            '"owner/tool": {"category": "Test category", "description": "First", '
            '"description": "Second"}',
        ):
            with self.subTest(entry=entry):
                self.curated_path.write_text("{" + entry + "}", encoding="utf-8")
                self.assertEqual(update_readme.main(), 1)
                self.assert_catalog_unchanged()

    def test_invalid_weekly_history_keys_stop_refresh_before_fetching(self):
        day = datetime.now(timezone.utc).date() - timedelta(days=7)
        redirects = b'{"old/repo": "previous/repo"}\n'
        self.redirects_path.write_bytes(redirects)
        self.get.side_effect = AssertionError("Invalid history must stop before GitHub requests")
        for history in (
            f'{{"{day}": {{"owner/.": 100}}}}',
            f'{{"{day}": {{"../repo": 100}}}}',
            f'{{"{day}": {{"owner/tool": 100}}, "{day}": {{"owner/tool": 200}}}}',
            f'{{"{day}": {{"owner/tool": 100, "owner/tool": 200}}}}',
            f'{{"{day}": {{"owner/tool": 100, "Owner/Tool": 200}}}}',
        ):
            with self.subTest(history=history):
                self.history_path.write_bytes(history.encode())
                self.assertEqual(update_readme.main(), 1)
                self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
                self.assertEqual(self.data_path.read_bytes(), self.existing_data)
                self.assertEqual(self.redirects_path.read_bytes(), redirects)
                self.assertEqual(self.history_path.read_bytes(), history.encode())

    def test_multiline_descriptions_cannot_add_sections_to_the_catalog(self):
        for separator in ("\n", "\r", "\r\n"):
            rule = {"category": "Test category", "description": f"Pick{separator}# Heading"}
            self.curated_path.write_text(json.dumps({"owner/pick": rule}), encoding="utf-8")
            with self.subTest(separator=separator), self.assertRaisesRegex(ValueError, "one-line"):
                update_readme.load_curation()

    def test_invalid_discovery_metadata_stops_refresh_before_network_or_publication(self):
        category = "Large Language Models (LLMs)"
        base = {"category": category, "description": "Run a model."}
        row = {"name": "Example", "use_case": "Run locally", "first_test": "Compare two prompts."}
        invalid = [
            {"tags": tags} for tags in (
                None, "Local", [], ["Local", "local"], [" GPU"], ["A", 1], ["a" * 25],
                ["a", "b", "c", "d", "e"], ["`code`"], ["two\nlines"],
            )
        ] + [
            {"comparison": value} for value in (
                None, [], {"name": "Missing fields"}, row | {"extra": True},
                row | {"name": " "}, row | {"name": "]("}, row | {"first_test": 5},
                row | {"use_case": "a" * 91}, row | {"first_test": "a" * 141},
                row | {"first_test": "Read A | B"}, row | {"use_case": "Test\n# Heading"},
                row | {"first_test": "See https://example.com"},
                row | {"first_test": "See WWW.example.com"},
                row | {"first_test": "Filter by source_www.example.com and repeat the query."},
                row | {"use_case": "Index source_WwW.example.com"},
                row | {"name": "_www.example.com"},
                row | {"first_test": "Read [this](docs.md)"},
                row | {"first_test": "Read <em>this</em>"},
                row | {"first_test": "Try\tthis."},
            )
        ] + [{"category": "Test category", "comparison": row}]
        with patch.dict(update_readme.CATEGORIES, {category: ["query"]}):
            for fields in invalid:
                with self.subTest(fields=fields):
                    self.curated_path.write_text(json.dumps({"org/tool": base | fields}))
                    self.assertEqual(update_readme.main(), 1)
                    self.get.assert_not_called()
                    self.assert_catalog_unchanged()

    def test_comparison_punctuation_renders_as_literal_cell_text(self):
        category = "Large Language Models (LLMs)"
        rows = [
            {
                "name": "CPU & GPU", "use_case": "Compare CPU & GPU memory use.",
                "first_test": "Test two settings: local and remote.",
            },
            {
                "name": "_Demo_ &copy;", "use_case": "Split source_id into “A” and “B” using &vert;.",
                "first_test": "Repeat the test — compare time to first token.",
            },
        ]
        entries = []
        for i, row in enumerate(rows):
            rule = {"category": category, "comparison": row}
            name = f"org/tool{i}"
            update_readme.validate_discovery_fields(name, rule)
            entries.append(repository(name) | rule)
        markdown = "\n".join(update_readme.tool_comparisons({category: entries}))
        table = github_flavored_markdown_to_html(markdown).split("<table>")[1].split("</table>")[0]
        self.assertEqual(table.count("<td>"), 6)
        self.assertEqual(table.count("<a href="), 2)
        self.assertIn("<td>Compare CPU &amp; GPU memory use.</td>", table)
        self.assertIn("<td>Test two settings: local and remote.</td>", table)
        self.assertIn(">_Demo_ &amp;copy;</a>", table)
        self.assertIn("<td>Split source_id into “A” and “B” using &amp;vert;.</td>", table)
        self.assertIn("<td>Repeat the test — compare time to first token.</td>", table)

    def test_connection_is_required_only_in_mcp_comparison_rows(self):
        row = {"name": "Example", "use_case": "Test a client", "first_test": "List tools."}
        rule = {"category": update_readme.MCP_CATEGORY}
        check = update_readme.validate_discovery_fields
        check("org/server", rule)
        valid = row | {"connection": "Local stdio or hosted Streamable HTTP"}
        check("org/server", rule | {"comparison": valid})
        with self.assertRaises(ValueError):
            check("org/server", rule | {"comparison": row})
        for value in (None, "", "x" * 81, "Local | Hosted", "Use [stdio](docs)", "Two\nlines"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check("org/server", rule | {"comparison": row | {"connection": value}})
        with self.assertRaises(ValueError):
            check("org/agent", {"category": "AI Agents & Frameworks", "comparison": valid})

    def test_comparisons_follow_ranked_eligible_entries_across_refreshes(self):
        category = "Large Language Models (LLMs)"
        tools = ["One", "Two", "Three"]
        rules = {
            f"org/{tool}": {
                "category": category,
                "description": f"Run {tool}.",
                "tags": ["Local", "Inference"],
                "comparison": {
                    "name": tool, "use_case": f"Try {tool}", "first_test": "Run two prompts.",
                },
            }
            for tool in tools
        }
        self.curated_path.write_text(json.dumps(rules))
        repos = [
            repository(f"Org/{tool}") | {"stargazers_count": 500 + i}
            for i, tool in enumerate(tools)
        ]
        with patch.multiple(update_readme, CATEGORIES={category: ["query"]}, CATEGORY_LIMIT=2):
            for archived in (False, True):
                with self.subTest(archived=archived):
                    responses = [
                        github_response(200, repo | {"archived": archived and i != 1})
                        for i, repo in enumerate(repos)
                    ]
                    self.get.side_effect = [*responses, search_response()]
                    self.assertEqual(update_readme.main(), 0)
                    guide, catalog = self.readme_path.read_text().split("## Contents")
                    self.assertNotIn("Org/One", guide + catalog)
                    self.assertIn("`Local` `Inference` — Run Two.", catalog)
                    self.assertNotIn("#weekly-discovery", guide)
                    if not archived:
                        self.assertIn("[Compare tools](#compare-tools)", guide)
                        self.assertLess(guide.index("Try Three"), guide.index("Try Two"))
                        self.assertIn("[Three](https://github.com/Org/Three)", guide)
                        self.assertIn("Run two prompts.", guide)
                        self.assertEqual(guide.count("```mermaid"), 1)
                    else:
                        self.assertNotIn("Three", guide + catalog)
                        self.assertNotIn("#compare-tools", guide)
                        self.assertNotIn("### Inference runtimes", guide)
                        self.assertNotIn("```mermaid", guide)
                    cache = json.loads(self.data_path.read_text())
                    self.assertEqual(cache["Org/Two"], repos[1])
                    snapshot = next(iter(json.loads(self.history_path.read_text()).values()))
                    expected = {"Org/Two": 501} if archived else {"Org/Two": 501, "Org/Three": 502}
                    self.assertEqual(snapshot, expected)

    def test_llm_comparison_links_follow_their_own_rankings_across_refreshes(self):
        titles = {
            "LLM Fine-Tuning & Post-Training": "Fine-tuning frameworks",
            "Synthetic Data & Annotation": "Synthetic data and annotation tools",
            "LLM Evaluation": "Evaluation tools",
            "LLM Observability": "Tracing and monitoring",
            "LLM Guardrails & Safety Testing": "Guardrails and safety tests",
        }
        categories = {category: [f"{category} query"] for category in titles}
        rules = {
            f"org/{i}-{tool}": {
                "category": category,
                "description": f"Run {tool} checks.",
                "comparison": {
                    "name": tool, "use_case": "Check a reply", "first_test": "Try two orders.",
                },
            }
            for i, category in enumerate(categories)
            for tool in ("one", "two")
        }
        self.curated_path.write_text(json.dumps(rules))
        with patch.object(update_readme, "CATEGORIES", categories):
            for archived in (None, *titles):
                with self.subTest(category_losing_a_tool=archived):
                    self.get.side_effect = [
                        github_response(
                            200, repository(name) | {
                                "archived": rule["category"] == archived and name.endswith("-two")
                            }
                        )
                        for name, rule in rules.items()
                    ] + [search_response() for _ in categories]
                    self.assertEqual(update_readme.main(), 0)
                    guide, catalog = self.readme_path.read_text().split("## Contents")
                    for i, (category, title) in enumerate(titles.items()):
                        visible = category != archived
                        self.assertEqual(update_readme.category_link(title) in guide, visible)
                        self.assertEqual(f"### {title}\n" in guide, visible)
                        self.assertIn(f"## {category}\n", catalog)
                        self.assertIn(update_readme.category_link(category), catalog)
                        self.assertIn(f"org/{i}-one", catalog)
                        self.assertEqual(f"org/{i}-two" in catalog, visible)
                    self.assertEqual(guide.count("```mermaid"), 1)

    def test_license_evidence_requires_a_file_inside_the_reviewed_repository(self):
        def load_with_url(url):
            rule = {"category": "Test category", "description": "Pick", "license_url": url}
            self.curated_path.write_text(json.dumps({"owner/pick": rule}), encoding="utf-8")
            return update_readme.load_curation()

        base = "https://github.com/owner/pick/blob/"
        for url in (
            base + "main",
            base + "main/",
            base + "/LICENSE",
            base + "main/./LICENSE",
            base + "../../../another/other/blob/main/LICENSE",
            base + "main/%2e%2e/LICENSE",
            "https://github.com/owner/other/blob/main/LICENSE",
            "https://github.com.example.org/owner/pick/blob/main/LICENSE",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                load_with_url(url)
        valid = base + "v1.2.0/docs/LICENSE.md"
        self.assertEqual(load_with_url(valid)["owner/pick"]["license_url"], valid)

    def test_invalid_inputs_and_failed_reviewed_fetch_preserve_previous_outputs(self):
        rule = {"category": "Test category", "description": "A reviewed project."}
        self.get.return_value = github_response(503, {})
        for editorial, history in [
            ({"owner/tool": {"exclude_from": ["Typo"]}}, "{}"),
            ({"owner/tool": rule | {"license_url": "https://example.org"}}, "{}"),
            ({"owner/tool": rule}, '{"2025-02-31": {}}'),
            ({"owner/tool": rule}, '{"2025-01-01": {"other/tool": 123}}'),
        ]:
            with self.subTest(editorial=editorial, history=history):
                self.curated_path.write_text(json.dumps(editorial), encoding="utf-8")
                self.history_path.write_text(history, encoding="utf-8")
                self.assertEqual(update_readme.main(), 1)
                self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
                self.assertEqual(self.data_path.read_bytes(), self.existing_data)
                self.assertEqual(self.history_path.read_text(encoding="utf-8"), history)

    def test_renamed_and_incomplete_reviewed_repositories_stop_the_refresh(self):
        self.curated_path.write_text(json.dumps({
            "owner/pick": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        partial = repository("owner/pick")
        del partial["full_name"]
        for response in (partial, repository("owner/renamed")):
            with self.subTest(response=response):
                self.get.reset_mock()
                self.get.return_value = github_response(200, response)
                self.assertEqual(update_readme.main(), 1)
                self.assert_catalog_unchanged()
                for call in self.get.call_args_list:
                    self.assertEqual(call.args[0], f"{update_readme.GITHUB_API}/repos/owner/pick")

    def test_reviewed_rename_reports_only_the_final_public_name(self):
        self.curated_path.write_text(json.dumps({
            "old/repo": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n"
            "https://github.com/mid/repo | Test category\n", encoding="utf-8"
        )
        self.get.side_effect = [
            github_response(200, repository("Mid/Repo")),
            github_response(200, repository("New/Project")),
        ]

        log = StringIO()
        with patch.multiple("sys", stdout=log, stderr=log):
            self.assertEqual(update_readme.main(), 1)

        self.assertIn("old/repo", log.getvalue())
        self.assertIn("update the reviewed name to New/Project", log.getvalue())
        self.assertNotIn("mid/repo", log.getvalue().casefold())
        self.assertEqual(self.get.call_count, 2)
        self.assert_catalog_unchanged()

    def test_reviewed_nonpublic_repo_removes_stale_names_without_logging_target(self):
        self.curated_path.write_text(json.dumps({
            "old/repo": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        public = repository("other/public")
        for name in ("OLD/Repo", "New/Project"):
            stale = {key: repository(key) for key in ("OLD/Repo", name)}
            cache = json.loads(self.existing_data) | stale
            for fields in (
                {"visibility": "private", "private": True},
                {"visibility": "internal", "private": False},
                {"visibility": "private"},
                {"visibility": "internal"},
                {"private": True},
            ):
                with self.subTest(name=name, fields=fields):
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    target = {"full_name": name.upper()} | fields
                    self.get.side_effect = [
                        github_response(200, target),
                        search_response(*stale.values()),
                        search_response(public),
                    ]
                    log = StringIO()
                    with patch.multiple("sys", stdout=log, stderr=log):
                        status = update_readme.main()

                    self.assertNotIn(name.casefold(), log.getvalue().casefold())
                    self.assertEqual(status, 0)
                    expected = json.loads(self.existing_data) | {"other/public": public}
                    self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                    history = json.loads(self.history_path.read_bytes())
                    self.assertEqual(list(history.values()), [{"other/public": 500}])
                    readme = self.readme_path.read_text(encoding="utf-8").casefold()
                    self.assertIn("[other/public]", readme)
                    for key in stale:
                        self.assertNotIn(key.casefold(), readme)

    def test_failed_seed_lookup_does_not_log_nonpublic_reviewed_redirect_target(self):
        self.curated_path.write_text(json.dumps({
            "old/repo": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        cache = {name: repository(name) for name in ("Old/Repo", "New/Project")}
        for visibility, code in (("private", 404), ("internal", 503)):
            target = repository("NEW/project", visibility=visibility, private=visibility == "private")
            attempts = 1 if code == 404 else update_readme.GITHUB_MAX_ATTEMPTS
            lookups = {
                "old/repo": [github_response(200, target)],
                "new/project": [github_response(code, {})] * attempts,
            }
            for order in (list(lookups), list(reversed(lookups))):
                with self.subTest(code=code, order=order):
                    self.seed_sources_path.write_text("".join(
                        f"https://github.com/{name} | Test category\n" for name in order
                    ), encoding="utf-8")
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.get.side_effect = [
                        *lookups[order[0]], *lookups[order[1]],
                        search_response(*cache.values()), search_response(),
                    ]
                    log = StringIO()
                    with patch.multiple("sys", stdout=log, stderr=log):
                        status = update_readme.main()

                    self.assertEqual(status, 0)
                    self.assertIn(f"HTTP {code}", log.getvalue())
                    self.assertIn("Skipping" if code == 404 else "Retrying", log.getvalue())
                    self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                    self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                    self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])
                    readme = self.readme_path.read_text(encoding="utf-8").casefold()
                    for name in order:
                        self.assertNotIn(name, readme)
                    self.assertNotIn("new/project", log.getvalue().casefold())

    def test_nonpublic_alias_overrides_stale_public_reviewed_redirect_in_either_order(self):
        self.curated_path.write_text(json.dumps({
            "old/repo": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        cache = {name: repository(name) for name in ("Old/Repo", "Other/Alias", "New/Project")}
        for visibility in ("private", "internal"):
            target = repository("NEW/project", visibility=visibility, private=visibility == "private")
            lookups = {"old/repo": cache["New/Project"], "other/alias": target}
            for order in (list(lookups), list(reversed(lookups))):
                with self.subTest(visibility=visibility, order=order):
                    self.seed_sources_path.write_text("".join(
                        f"https://github.com/{name} | Test category\n" for name in order
                    ), encoding="utf-8")
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.redirects_path.write_text(
                        json.dumps(dict.fromkeys(lookups, "new/project")), encoding="utf-8"
                    )
                    self.get.side_effect = [
                        *(github_response(200, lookups[name]) for name in order),
                        search_response(*cache.values()), search_response(),
                    ]
                    log = StringIO()
                    with patch.multiple("sys", stdout=log, stderr=log):
                        status = update_readme.main()

                    self.assertNotIn("new/project", log.getvalue().casefold())
                    self.assertEqual(status, 0)
                    readme = self.readme_path.read_text(encoding="utf-8").casefold()
                    for name in cache:
                        self.assertNotIn(name.casefold(), readme)
                    self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                    self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                    self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_reviewed_nonpublic_redirect_suppresses_cached_intermediate_alias(self):
        self.curated_path.write_text(json.dumps({
            "old/repo": {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        cache = {"old/repo": repository("Mid/Repo"), "mid/repo": repository("New/Repo")}
        for target in (
            repository("new/repo", visibility="private", private=True),
            repository("new/repo", visibility="internal"),
            {"private": True},
        ):
            with self.subTest(target=target):
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                self.get.side_effect = [
                    github_response(200, target),
                    search_response(repository("old/repo"), *cache.values()),
                    search_response(),
                ]

                self.assertEqual(update_readme.main(), 0)

                readme = self.readme_path.read_text(encoding="utf-8").casefold()
                for name in ("old/repo", "mid/repo", "new/repo"):
                    self.assertNotIn(name, readme)
                self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_incomplete_reviewed_metadata_preserves_existing_catalog(self):
        name = "previous/repo"
        self.curated_path.write_text(json.dumps({
            name: {"category": "Test category", "description": "Reviewed pick."}
        }), encoding="utf-8")
        history = b'{"2025-01-01": {"previous/repo": 500}}\n'
        self.history_path.write_bytes(history)
        repo = json.loads(self.existing_data)[name]
        responses = [
            {"full_name": name},
            repo | {"stargazers_count": -1},
            repo | {"pushed_at": "2025-01-01T00:00:00"},
        ]
        for field, invalid in (
            ("visibility", "unknown"),
            ("private", 0),
            ("archived", "false"),
            ("name", "another-repo"),
            ("stargazers_count", True),
            ("pushed_at", "not-a-date"),
            ("license", {}),
        ):
            partial = repo.copy()
            del partial[field]
            responses.extend([partial, repo | {field: invalid}])
        for response in responses:
            with self.subTest(response=response):
                self.get.side_effect = [
                    github_response(200, response), search_response(), search_response(),
                ]
                self.assertEqual(update_readme.main(), 1)
                self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
                self.assertEqual(self.data_path.read_bytes(), self.existing_data)
                self.assertEqual(self.history_path.read_bytes(), history)

    def test_reviewed_metadata_accepts_explicit_nulls(self):
        for fields in ({"license": None}, {"license": {"spdx_id": None}}, {"pushed_at": None}):
            with self.subTest(fields=fields):
                repo = repository("owner/pick") | fields
                self.get.return_value = github_response(200, repo)
                self.assertEqual(
                    update_readme.fetch_github_repo_info("owner", "pick", reviewed=True), repo
                )

    def test_refresh_compares_only_published_projects_and_preserves_baseline(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        history = {"2026-06-08": {"owner/growing": 200, "owner/removed": 500}}
        self.history_path.write_text(json.dumps(history), encoding="utf-8")
        results = [
            repository("owner/growing") | {"stargazers_count": 300},
            repository("owner/added") | {"stargazers_count": 250},
            repository("owner/unranked") | {"stargazers_count": 220},
            repository("owner/archived") | {"archived": True},
        ]
        for repo in results:
            repo["pushed_at"] = now.isoformat()
        self.get.side_effect = [search_response(*results), search_response()]
        with (
            patch.object(update_readme, "CATEGORY_LIMIT", 2),
            patch.object(update_readme.dt, "datetime", wraps=datetime) as clock,
        ):
            clock.now.return_value = now
            self.assertEqual(update_readme.main(), 0)
        readme = self.readme_path.read_text(encoding="utf-8")
        weekly = readme.split("## Contents")[0]
        self.assertIn("## Weekly discovery", weekly)
        self.assertIn("owner/growing", weekly)
        self.assertIn("+100", weekly)
        self.assertIn("owner/added", weekly)
        self.assertNotIn("owner/removed", readme)
        history["2026-06-15"] = {"owner/growing": 300, "owner/added": 250}
        self.assertEqual(json.loads(self.history_path.read_bytes()), history)

    def test_reviewed_license_evidence_never_bypasses_visibility_or_activity(self):
        repos = [
            repository("owner/private", visibility="private", private=True),
            repository("owner/archived") | {"archived": True},
            repository("owner/stale") | {"pushed_at": "2001-01-01T00:00:00Z"},
            repository("owner/unpopular") | {"stargazers_count": 10},
        ]
        editorial = {
            repo["full_name"]: {
                "category": "Test category",
                "description": "Reviewed description.",
                "license_url": repo["html_url"] + "/blob/main/LICENSE",
            }
            for repo in repos
        }
        self.curated_path.write_text(json.dumps(editorial), encoding="utf-8")
        stale_results = [repository(repo["full_name"].upper()) for repo in repos]
        self.data_path.write_text(
            json.dumps({repo["full_name"]: repo for repo in stale_results}), encoding="utf-8"
        )
        self.get.side_effect = [github_response(200, repo) for repo in repos] + [
            search_response(*stale_results), search_response(),
        ]
        self.assertEqual(update_readme.main(), 0)
        self.assertNotIn("Reviewed description.", self.readme_path.read_text(encoding="utf-8"))
        cache = json.loads(self.data_path.read_bytes())
        self.assertEqual(cache, {repo["full_name"]: repo for repo in repos[1:]})
        self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_failed_readme_replace_rolls_back_cache_redirects_and_history(self):
        replace = Path.replace
        staged = {}
        old_redirects = b'{"old/repo": "previous/repo"}\n'

        def fail_readme(source, target):
            staged.setdefault(target, source)
            if target == self.readme_path:
                raise OSError("Cannot replace README")
            return replace(source, target)

        self.get.return_value = search_response(repository("new/project"))
        for previous in (None, b'{"2025-01-01": {"previous/repo": 300}}\n'):
            with self.subTest(previous=previous):
                staged.clear()
                if previous is not None:
                    self.history_path.write_bytes(previous)
                    self.redirects_path.write_bytes(old_redirects)
                with patch.object(Path, "replace", fail_readme):
                    self.assertEqual(update_readme.main(), 1)
                self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
                self.assertEqual(self.data_path.read_bytes(), self.existing_data)
                if previous is None:
                    self.assertFalse(self.history_path.exists())
                    self.assertFalse(self.redirects_path.exists())
                else:
                    self.assertEqual(self.history_path.read_bytes(), previous)
                    self.assertEqual(self.redirects_path.read_bytes(), old_redirects)
                self.assertTrue(staged[self.readme_path].is_relative_to(self.readme_path.parent))
                self.assertFalse(staged[self.readme_path].is_relative_to(self.data_path.parent))
                for target in (self.data_path, self.redirects_path, self.history_path):
                    self.assertTrue(staged[target].is_relative_to(target.parent))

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

    def test_url_only_seed_reuses_github_spelling_across_refreshes(self):
        self.seed_sources_path.write_text("https://github.com/org/repo\n", encoding="utf-8")
        seed = repository("Org/Repo")
        self.get.return_value = github_response(200, seed)

        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(update_readme.main(), 0)

        self.get.assert_called_once()
        self.sleep.assert_called_once_with(1)
        cache = json.loads(self.data_path.read_bytes())
        self.assertEqual(cache["Org/Repo"], seed)
        self.assertNotIn("org/repo", cache)

    def test_redirected_url_only_seed_reuses_both_names_across_refreshes(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo\nhttps://github.com/new/project\n",
            encoding="utf-8",
        )
        seed = repository("New/Project")
        self.get.return_value = github_response(200, seed)

        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(update_readme.main(), 0)

        self.get.assert_called_once()
        self.assertEqual(self.get.call_args.args[0], f"{update_readme.GITHUB_API}/repos/old/repo")
        self.sleep.assert_called_once_with(1)
        cache = json.loads(self.data_path.read_bytes())
        self.assertEqual(cache["old/repo"], seed)

    def test_url_only_seed_reuses_target_cached_only_under_removed_alias(self):
        target = repository("New/Project")
        self.data_path.write_text(json.dumps({"old/project": target}), encoding="utf-8")
        self.seed_sources_path.write_text("https://github.com/new/project\n", encoding="utf-8")

        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            for _ in range(2):
                self.assertEqual(update_readme.main(), 0)
                self.assertEqual(json.loads(self.data_path.read_bytes()), {"New/Project": target})
                self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})

        self.get.assert_not_called()

    def test_legacy_alias_cannot_override_a_canonical_record_or_removal(self):
        stale = repository("NEW/project")
        current = repository("New/Project") | {"stargazers_count": 900}
        canonical = {"New/Project": current}
        for existing, updates, expected in (
            (canonical, {}, canonical),
            ({}, {"new/project": current}, canonical),
            ({}, {"new/project": None}, {}),
        ):
            with self.subTest(existing=existing, updates=updates):
                cache = {"old/project": stale} | existing
                update_readme.update_repository_cache(cache, updates, [("new/project", "")])
                self.assertEqual(cache, expected)

    def test_removed_url_only_alias_is_looked_up_again_when_readded(self):
        source = "https://github.com/old/repo\n"
        target = repository("New/Repo")
        standalone = repository("Old/Repo")
        retained = json.loads(self.existing_data) | {"New/Repo": target}
        self.get.side_effect = [github_response(200, target), github_response(200, standalone)]

        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            self.seed_sources_path.write_text(source, encoding="utf-8")
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(json.loads(self.data_path.read_bytes()), retained | {"old/repo": target})
            self.assertEqual(json.loads(self.redirects_path.read_bytes()), {"old/repo": "new/repo"})

            self.seed_sources_path.write_text("", encoding="utf-8")
            self.assertEqual(update_readme.main(), 0)
            self.get.assert_called_once()
            self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
            self.assertEqual(json.loads(self.data_path.read_bytes()), retained)

            self.seed_sources_path.write_text(source, encoding="utf-8")
            self.assertEqual(update_readme.main(), 0)

        url = f"{update_readme.GITHUB_API}/repos/old/repo"
        self.assertEqual([call.args[0] for call in self.get.call_args_list], [url, url])
        self.assertEqual(json.loads(self.data_path.read_bytes()), retained | {"Old/Repo": standalone})
        self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})

    def test_redirected_url_only_seed_tracks_reviewed_visibility_and_metadata(self):
        self.seed_sources_path.write_text("https://github.com/old/repo\n", encoding="utf-8")
        self.curated_path.write_text(json.dumps({
            "New/Project": {"category": "Test category", "description": "Reviewed project."}
        }), encoding="utf-8")
        stale = repository("New/Project")
        first = stale | {"stargazers_count": 600}
        second = stale | {"stargazers_count": 700}
        private = repository("New/Project", visibility="private", private=True)
        self.get.side_effect = [github_response(200, repo) for repo in (stale, first, second, private)]

        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            for expected in (first, second):
                self.assertEqual(update_readme.main(), 0)
                cache = json.loads(self.data_path.read_bytes())
                self.assertEqual(cache["old/repo"], expected)
                self.assertEqual(cache["New/Project"], expected)

            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(json.loads(self.data_path.read_bytes()), json.loads(self.existing_data))

        api = update_readme.GITHUB_API
        self.assertEqual(
            [call.args[0] for call in self.get.call_args_list],
            [f"{api}/repos/old/repo"] + [f"{api}/repos/new/project"] * 3,
        )

    def test_categorized_seed_replaces_old_and_case_variant_cache_keys(self):
        self.seed_sources_path.write_text(
            "https://github.com/org/project | Test category\n", encoding="utf-8"
        )
        for target in ("Org/Project", "new/project"):
            with self.subTest(target=target):
                stale = repository("org/project")
                cache = {
                    "org/project": stale,
                    "ORG/Project": stale,
                    target.upper(): repository(target),
                }
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                fresh = repository(target) | {"stargazers_count": 900}
                self.get.return_value = github_response(200, fresh)

                with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
                    self.assertEqual(update_readme.main(), 0)

                self.assertEqual(json.loads(self.data_path.read_bytes()), {target: fresh})

    def test_categorized_redirect_refreshes_url_only_aliases_in_either_order(self):
        categorized = "https://github.com/old/repo | Test category"
        url_only = "https://github.com/Old/Repo"
        aliases = ["https://github.com/other/alias", "https://github.com/uncached/alias"]
        for sources in ([url_only, categorized, *aliases], [categorized, *aliases, url_only]):
            with self.subTest(sources=sources):
                self.seed_sources_path.write_text("\n".join(sources), encoding="utf-8")
                stale = repository("new/project")
                cache = {"old/repo": repository("old/repo"), "other/alias": stale}
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                self.get.reset_mock()
                first = repository("New/Project") | {"stargazers_count": 900}
                second = first | {"stargazers_count": 950}
                self.get.side_effect = [github_response(200, repo) for repo in (first, stale, second)]
                keys = ["New/Project", "Old/Repo", "other/alias", "uncached/alias"]
                with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
                    for fresh in (first, second):
                        self.assertEqual(update_readme.main(), 0)
                        cache = json.loads(self.data_path.read_bytes())
                        self.assertEqual(cache, dict.fromkeys(keys, fresh))
                self.assertEqual(self.get.call_count, 3)

    def test_fresh_redirect_chain_preserves_original_category_in_either_order(self):
        old = "https://github.com/old/repo | First"
        middle = "https://github.com/mid/repo | Second"
        current = repository("New/Repo") | {"stargazers_count": 700}
        lookups = {old: repository("Mid/Repo"), middle: current}
        self.curated_path.write_text(json.dumps({
            "new/repo": {"exclude_from": ["Second"]},
        }), encoding="utf-8")
        with patch.object(update_readme, "CATEGORIES", {"First": [], "Second": []}):
            for order in ((old, middle), (middle, old)):
                with self.subTest(order=order):
                    self.seed_sources_path.write_text("\n".join(order), encoding="utf-8")
                    self.data_path.write_bytes(self.existing_data)
                    self.redirects_path.unlink(missing_ok=True)
                    self.history_path.unlink(missing_ok=True)
                    self.get.side_effect = [github_response(200, lookups[url]) for url in order]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8")
                    first, second = readme.split("## First\n")[1].split("## Second\n")
                    self.assertEqual(first.count("[New/Repo]"), 1)
                    self.assertNotIn("[New/Repo]", second)
                    self.assertNotIn("mid/repo", readme.casefold())
                    self.assertEqual(update_readme.load_seed_redirects(), {
                        "old/repo": "new/repo", "mid/repo": "new/repo",
                    })
                    expected = json.loads(self.existing_data) | {"New/Repo": current}
                    self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                    self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [
                        {"New/Repo": 700},
                    ])

    def test_categorized_alias_defers_to_direct_seed_metadata_in_either_order(self):
        direct = "https://github.com/new/repo | First"
        alias = "https://github.com/old/repo | Second"
        current = repository("New/Repo") | {"stargazers_count": 700}
        stale = repository("NEW/repo")
        incomplete = stale.copy()
        del incomplete["archived"]
        cases = {
            "stale star count": (current, stale, {"New/Repo": 700}),
            "incomplete alias": (current, incomplete, {"New/Repo": 700}),
            "archived direct": (current | {"archived": True}, stale, {}),
            "private alias": (current, stale | {"visibility": "private", "private": True}, {}),
            "internal alias": (current, stale | {"visibility": "internal"}, {}),
        }
        with patch.object(update_readme, "CATEGORIES", {"First": [], "Second": []}):
            for case, (record, redirected, snapshot) in cases.items():
                lookups = {direct: record, alias: redirected}
                for order in ((direct, alias), (alias, direct)):
                    with self.subTest(case=case, order=order):
                        self.seed_sources_path.write_text("\n".join(order), encoding="utf-8")
                        self.data_path.write_bytes(self.existing_data)
                        self.redirects_path.unlink(missing_ok=True)
                        self.history_path.unlink(missing_ok=True)
                        self.get.side_effect = [
                            github_response(200, lookups[source]) for source in order
                        ]

                        self.assertEqual(update_readme.main(), 0)

                        readme = self.readme_path.read_text(encoding="utf-8")
                        first, second = readme.split("## First\n")[1].split("## Second\n")
                        for section in (first, second):
                            self.assertEqual(section.casefold().count("[new/repo]"), len(snapshot))
                            if snapshot:
                                self.assertIn("⭐ 700", section)
                        expected = json.loads(self.existing_data)
                        redirects = {}
                        if redirected["visibility"] == "public":
                            expected["New/Repo"] = record
                            redirects["old/repo"] = "new/repo"
                        self.assertEqual(update_readme.load_seed_redirects(), redirects)
                        self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                        history = json.loads(self.history_path.read_bytes())
                        self.assertEqual(list(history.values()), [snapshot])

    def test_categorized_alias_overrides_cache_only_target_in_either_order(self):
        safety = "Ethics, Safety & Alignment"
        target = "https://github.com/new/repo"
        alias = f"https://github.com/old/repo | {safety}"
        current = repository("New/Repo") | {
            "description": "Tools for AI safety", "stargazers_count": 700,
        }
        lookups = {
            f"{update_readme.GITHUB_API}/repos/new/repo": repository("New/Repo"),
            f"{update_readme.GITHUB_API}/repos/old/repo": current,
        }
        self.get.side_effect = lambda url, **kwargs: github_response(200, lookups[url])
        with patch.object(update_readme, "CATEGORIES", {safety: []}):
            for order in ((target, alias), (alias, target)):
                with self.subTest(order=order):
                    self.seed_sources_path.write_text("\n".join(order), encoding="utf-8")
                    self.data_path.write_text("{}", encoding="utf-8")
                    self.redirects_path.unlink(missing_ok=True)
                    self.history_path.unlink(missing_ok=True)

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8")
                    self.assertEqual(readme.count("[New/Repo]"), 1)
                    self.assertIn("⭐ 700", readme)
                    self.assertEqual(json.loads(self.data_path.read_bytes()), {"New/Repo": current})
                    self.assertEqual(update_readme.load_seed_redirects(), {"old/repo": "new/repo"})
                    history = json.loads(self.history_path.read_bytes())
                    self.assertEqual(list(history.values()), [{"New/Repo": 700}])

    def test_categorized_aliases_share_complete_metadata_in_either_order(self):
        datasets = "Datasets & Training Data"
        safety = "Ethics, Safety & Alignment"
        old = f"https://github.com/old/repo | {datasets}"
        other = f"https://github.com/other/repo | {safety}"
        complete = repository("New/Repo") | {
            "stargazers_count": 700, "description": "Training dataset for AI safety",
        }
        partial = complete | {"stargazers_count": 900}
        cases = {
            "invalid push date": partial | {"pushed_at": "invalid"},
            "null description": partial | {"description": None},
            "blank description": partial | {"description": "   "},
        }
        for field in ("archived", "license", "description"):
            missing = partial.copy()
            del missing[field]
            cases[f"missing {field}"] = missing
        with patch.object(update_readme, "CATEGORIES", {datasets: [], safety: []}):
            for case, incomplete in cases.items():
                lookups = {old: complete, other: incomplete}
                for order in ((old, other), (other, old)):
                    with self.subTest(case=case, order=order):
                        self.seed_sources_path.write_text("\n".join(order), encoding="utf-8")
                        self.data_path.write_bytes(self.existing_data)
                        self.redirects_path.unlink(missing_ok=True)
                        self.history_path.unlink(missing_ok=True)
                        self.get.side_effect = [
                            github_response(200, lookups[source]) for source in order
                        ]

                        self.assertEqual(update_readme.main(), 0)

                        readme = self.readme_path.read_text(encoding="utf-8")
                        for category in (datasets, safety):
                            section = readme.split(f"## {category}\n")[1].split("## ")[0]
                            self.assertEqual(section.count("[New/Repo]"), 1)
                            self.assertIn("⭐ 700", section)
                        expected = json.loads(self.existing_data) | {"New/Repo": complete}
                        self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                        self.assertEqual(update_readme.load_seed_redirects(), {
                            "old/repo": "new/repo", "other/repo": "new/repo",
                        })
                        history = json.loads(self.history_path.read_bytes())
                        self.assertEqual(list(history.values()), [{"New/Repo": 700}])

    def test_cross_listed_projects_use_the_last_search_record_before_ranking(self):
        categories = {"Seed": [], "First": ["first"], "Second": ["second"]}
        self.seed_sources_path.write_text("https://github.com/comet-ml/opik | Seed\n")
        early = repository("COMET-ML/Opik") | {"stargazers_count": 23738}
        other = repository("zed/tool") | {"stargazers_count": 23739}
        for archived in (False, True):
            with self.subTest(archived=archived), patch.multiple(
                update_readme, CATEGORIES=categories, CATEGORY_LIMIT=1
            ):
                latest = repository("comet-ml/opik") | {
                    "stargazers_count": 23739, "archived": archived,
                }
                self.get.side_effect = [
                    github_response(200, early),
                    search_response(early, other),
                    search_response(latest),
                ]
                self.assertEqual(update_readme.main(), 0)
                catalog = self.readme_path.read_text().split("## Contents\n")[1]
                self.assertEqual(catalog.count("[comet-ml/opik]"), 0 if archived else 3)
                self.assertNotIn("COMET-ML/Opik", catalog)
                self.assertEqual(catalog.count("[zed/tool]"), int(archived))
                self.assertEqual(catalog.count("⭐ 23,739"), 1 if archived else 3)
                cache = json.loads(self.data_path.read_bytes())
                self.assertEqual(cache["comet-ml/opik"], latest)
                self.assertNotIn("COMET-ML/Opik", cache)
                history = json.loads(self.history_path.read_bytes())
                self.assertEqual(list(history.values()), [
                    {"zed/tool" if archived else "comet-ml/opik": 23739}
                ])

    def test_search_uses_direct_seed_metadata_across_categories_after_redirect(self):
        self.seed_sources_path.write_text(
            "https://github.com/new/repo | First\nhttps://github.com/old/repo | Second\n",
            encoding="utf-8",
        )
        categories = {"First": ["first"], "Second": ["second"], "Third": ["third"]}
        redirected = repository("New/Repo")
        stale = repository("NEW/repo")
        for archived in (False, True):
            with self.subTest(archived=archived), patch.object(
                update_readme, "CATEGORIES", categories
            ):
                direct = redirected | {"stargazers_count": 700, "archived": archived}
                self.data_path.write_bytes(self.existing_data)
                self.redirects_path.unlink(missing_ok=True)
                self.history_path.unlink(missing_ok=True)
                self.get.side_effect = [
                    github_response(200, direct), github_response(200, redirected),
                    search_response(stale), search_response(), search_response(stale),
                ]

                self.assertEqual(update_readme.main(), 0)

                readme = self.readme_path.read_text(encoding="utf-8")
                for category in categories:
                    section = readme.split(f"## {category}\n")[1].split("## ")[0]
                    self.assertEqual(section.count("- ["), 0 if archived else 1)
                    if not archived:
                        self.assertIn("[New/Repo](https://github.com/New/Repo)", section)
                        self.assertIn("⭐ 700", section)
                expected = json.loads(self.existing_data) | {"New/Repo": direct}
                self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                self.assertEqual(update_readme.load_seed_redirects(), {"old/repo": "new/repo"})
                history = json.loads(self.history_path.read_bytes())
                self.assertEqual(list(history.values()), [{} if archived else {"New/Repo": 700}])

    def test_categorized_redirect_defers_to_reviewed_lookup_even_when_private(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\nhttps://github.com/other/alias\n",
            encoding="utf-8",
        )
        self.curated_path.write_text(json.dumps({
            "New/Project": {"category": "Test category", "description": "Reviewed project."}
        }), encoding="utf-8")
        redirect = repository("NEW/PROJECT") | {"stargazers_count": 700}
        fresh = repository("New/Project") | {"stargazers_count": 900}
        private = repository("New/Project", visibility="private", private=True)
        public_cache = {"New/Project": fresh, "other/alias": fresh}
        for direct, expected in ((fresh, public_cache), (private, {})):
            with self.subTest(visibility=direct["visibility"]):
                stale = repository("old/repo")
                cache = {"OLD/Repo": stale, "other/alias": stale}
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                self.get.side_effect = [
                    github_response(200, redirect),
                    github_response(200, direct),
                    search_response(stale, repository("OTHER/alias"), redirect),
                    search_response(),
                ]
                self.assertEqual(update_readme.main(), 0)
                self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                snapshot = next(iter(json.loads(self.history_path.read_bytes()).values()))
                self.assertEqual(snapshot, {"New/Project": 900} if expected else {})

    def test_nonpublic_alias_suppresses_public_reviewed_target_in_either_order(self):
        self.curated_path.write_text(json.dumps({
            "new/project": {"category": "Test category", "description": "Reviewed project."}
        }), encoding="utf-8")
        current = repository("New/Project")
        cache = {"old/repo": repository("Old/Repo"), "new/project": current}
        for visibility in ("private", "internal"):
            target = repository("NEW/project", visibility=visibility, private=visibility == "private")
            lookups = {"old/repo": target, "new/project": current}
            for order in (("new/project", "old/repo"), ("old/repo", "new/project")):
                with self.subTest(visibility=visibility, order=order):
                    self.seed_sources_path.write_text("".join(
                        f"https://github.com/{name} | Test category\n" for name in order
                    ), encoding="utf-8")
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.redirects_path.write_text('{"old/repo": "new/project"}', encoding="utf-8")
                    self.get.side_effect = [
                        *(github_response(200, lookups[name]) for name in order),
                        search_response(*cache.values()), search_response(),
                    ]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8").casefold()
                    for name in order:
                        self.assertNotIn(name, readme)
                    self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                    self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                    self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_nonpublic_intermediate_suppresses_entire_fresh_redirect_chain(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n"
            "https://github.com/mid/repo | Test category\n"
            "https://github.com/extra/alias\n", encoding="utf-8"
        )
        cache = {name: repository(name) for name in ("Old/Repo", "Mid/Repo", "New/Repo")}
        cache["extra/alias"] = cache["New/Repo"]
        stale = [repository(name) for name in cache]
        rules = {"New/Repo": {"category": "Test category", "description": "Reviewed project."}}
        for visibility in ("private", "internal"):
            middle = repository("MID/Repo", visibility=visibility, private=visibility == "private")
            for reviewed in (False, True):
                with self.subTest(visibility=visibility, reviewed=reviewed):
                    self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                    self.redirects_path.write_text('{"extra/alias": "new/repo"}', encoding="utf-8")
                    self.history_path.unlink(missing_ok=True)
                    self.curated_path.write_text(json.dumps(rules if reviewed else {}), encoding="utf-8")
                    lookups = [middle, cache["New/Repo"]]
                    if reviewed:
                        lookups.append(cache["New/Repo"])
                    self.get.side_effect = [
                        *(github_response(200, repo) for repo in lookups),
                        search_response() if reviewed else search_response(*stale),
                        search_response(),
                    ]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8").casefold()
                    for name in cache:
                        self.assertNotIn(name.casefold(), readme)
                    self.assertEqual(json.loads(self.data_path.read_bytes()), {})
                    self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                    self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_private_redirect_clears_aliases_and_blocks_stale_search_results(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\nhttps://github.com/other/alias\n",
            encoding="utf-8",
        )
        old = repository("OLD/Repo")
        current = repository("New/Project")
        private = repository("NEW/project", visibility="private", private=True)
        private["description"] = "Private project details"
        for reviewed in (True, False):
            with self.subTest(reviewed=reviewed):
                self.redirects_path.write_text('{"old/repo": "earlier/project"}', encoding="utf-8")
                rules = {"new/project": {"category": "Test category", "description": "Pick."}}
                self.curated_path.write_text(json.dumps(rules if reviewed else {}), encoding="utf-8")
                cache = json.loads(self.existing_data) | {
                    "OLD/Repo": old, "New/Project": current, "Other/Alias": old,
                }
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                lookups = [github_response(200, private)] * (2 if reviewed else 1)
                self.get.side_effect = lookups + [
                    search_response(old, current, repository("other/alias")), search_response(),
                ]

                self.assertEqual(update_readme.main(), 0)

                self.assertEqual(json.loads(self.data_path.read_bytes()), json.loads(self.existing_data))
                self.assertEqual(json.loads(self.redirects_path.read_bytes()), {})
                self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])
                readme = self.readme_path.read_text(encoding="utf-8").casefold()
                for text in ("old/repo", "new/project", "other/alias", "private project details"):
                    self.assertNotIn(text, readme)

    def test_nonpublic_lookup_without_a_valid_name_blocks_stale_search_hits(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        old = repository("Old/Repo")
        current = repository("New/Project")
        public = repository("other/public")
        for fields, redirects in (
            ({"private": True}, {}),
            ({"visibility": "internal"}, {"old/repo": "new/project"}),
            ({"visibility": "private", "full_name": "invalid"}, {"old/repo": "new/project"}),
        ):
            with self.subTest(fields=fields):
                stale = [old, current] if redirects else [old]
                cache = {repo["full_name"]: repo for repo in stale}
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                self.redirects_path.write_text(json.dumps(redirects), encoding="utf-8")
                self.get.reset_mock()

                def respond(url, **kwargs):
                    if url.endswith("/repos/old/repo"):
                        return github_response(200, fields)
                    return search_response(*stale, public)

                self.get.side_effect = respond
                self.assertEqual(update_readme.main(), 0)

                self.assertEqual(json.loads(self.data_path.read_bytes()), {"other/public": public})
                self.assertEqual(update_readme.load_seed_redirects(), {})
                history = json.loads(self.history_path.read_bytes())
                self.assertEqual(list(history.values()), [{"other/public": 500}])
                readme = self.readme_path.read_text(encoding="utf-8").casefold()
                self.assertIn("[other/public]", readme)
                for name in cache:
                    self.assertNotIn(name.casefold(), readme)
                self.assertEqual(self.get.call_count, 3)

    def test_cache_requires_a_canonical_name_but_allows_aliases(self):
        target = repository("new/project")
        aliases = {"old/project": target, "other/project": target}
        cache = aliases | {"old/..": target}
        for i, name in enumerate((None, 42, "", "no-owner", "owner/repo/path", "owner/..")):
            cache[f"bad/repo-{i}"] = target | {"full_name": name}
        self.data_path.write_text(json.dumps(cache), encoding="utf-8")
        self.assertEqual(update_readme.load_local_data(), aliases)

    def test_conflicting_cache_keys_stop_refresh_before_fetching(self):
        self.get.return_value = search_response()
        first = json.dumps(repository("first/project"))
        second = json.dumps(repository("second/project"))
        for name in ("old/project", "Old/Project"):
            entries = [f'"old/project": {first}', f'"{name}": {second}']
            for index, order in enumerate((entries, entries[::-1])):
                with self.subTest(name=name, order=index):
                    self.existing_data = ("{" + ", ".join(order) + "}").encode()
                    self.data_path.write_bytes(self.existing_data)
                    self.assertEqual(update_readme.main(), 1)
                    self.get.assert_not_called()
                    self.assert_catalog_unchanged()

    def test_malformed_cache_still_falls_back_to_empty(self):
        for raw in (b'{"incomplete":', b'\xff'):
            with self.subTest(raw=raw):
                self.data_path.write_bytes(raw)
                self.assertEqual(update_readme.load_local_data(), {})

    def test_failed_seed_lookup_ignores_unnamed_cached_redirect_target(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        redirects = {"old/repo": "new/project"}
        self.redirects_path.write_text(json.dumps(redirects), encoding="utf-8")
        self.data_path.write_text(
            json.dumps({"new/project": {"visibility": "public", "private": False}}),
            encoding="utf-8",
        )
        self.get.side_effect = [
            github_response(404, {}), search_response(), search_response()
        ]

        self.assertEqual(update_readme.main(), 0)
        self.assertEqual(json.loads(self.data_path.read_bytes()), {})
        self.assertEqual(update_readme.load_seed_redirects(), redirects)

    def test_failed_categorized_lookup_keeps_cached_redirect_until_success(self):
        self.seed_sources_path.write_text("https://github.com/old/repo\n", encoding="utf-8")
        self.curated_path.write_text(json.dumps({
            "Old/Repo": {"exclude_from": ["Test category"]},
        }), encoding="utf-8")
        current = repository("New/Project")
        self.get.side_effect = [github_response(200, current), search_response(), search_response()]
        self.assertEqual(update_readme.main(), 0)

        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        stale = repository("OLD/Repo")
        failures = [github_response(503, {})] * update_readme.GITHUB_MAX_ATTEMPTS
        for stars in (600, 700):
            current = current | {"stargazers_count": stars}
            self.get.side_effect = failures + [search_response(stale, current), search_response()]
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])
            cache = json.loads(self.data_path.read_bytes())
            self.assertEqual(cache["old/repo"], current)
            self.assertEqual(cache["New/Project"], current)

        # A fresh response now points elsewhere, so the former target is eligible again.
        self.get.side_effect = [
            github_response(200, repository("Other/Project")),
            search_response(stale, current), search_response(),
        ]
        self.assertEqual(update_readme.main(), 0)
        history = json.loads(self.history_path.read_bytes())
        self.assertEqual(list(history.values()), [{"New/Project": 700}])
        self.assertNotIn("old/repo", json.loads(self.data_path.read_bytes()))

    def test_failed_categorized_lookup_cannot_restore_a_private_cached_target(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        self.curated_path.write_text(json.dumps({
            "New/Project": {"category": "Test category", "description": "Reviewed project."}
        }), encoding="utf-8")
        current = repository("New/Project")
        cache = json.loads(self.existing_data) | {"Old/Repo": current, "New/Project": current}
        self.data_path.write_text(json.dumps(cache), encoding="utf-8")
        private = repository("New/Project", visibility="private", private=True)
        self.get.side_effect = [github_response(503, {})] * update_readme.GITHUB_MAX_ATTEMPTS + [
            github_response(200, private), search_response(repository("OLD/Repo"), current),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        self.assertEqual(json.loads(self.data_path.read_bytes()), json.loads(self.existing_data))
        self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_incoming_alias_preserves_saved_redirect_when_direct_lookup_fails(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Excluded\n"
            "https://github.com/other/alias | Excluded\n"
            "https://github.com/new/repo | Allowed\n", encoding="utf-8"
        )
        self.curated_path.write_text(json.dumps({
            "Other/Alias": {"exclude_from": ["Excluded"]},
        }), encoding="utf-8")
        old = repository("Old/Repo") | {"pushed_at": now.isoformat()}
        current = repository("New/Repo") | {"pushed_at": now.isoformat()}
        history = {"2026-06-08": {"Other/Alias": 450}}
        failures = [github_response(503, {})] * update_readme.GITHUB_MAX_ATTEMPTS
        categories = {"Excluded": ["first"], "Allowed": ["second"]}
        with patch.object(update_readme, "CATEGORIES", categories), patch.object(
            update_readme.dt, "datetime", wraps=datetime
        ) as clock:
            clock.now.return_value = now
            for visibility in ("public", "private", "internal"):
                with self.subTest(visibility=visibility):
                    target = current | {"visibility": visibility, "private": visibility == "private"}
                    self.data_path.write_text(json.dumps({"New/Repo": current}), encoding="utf-8")
                    self.redirects_path.write_text('{"old/repo": "new/repo"}', encoding="utf-8")
                    self.history_path.write_text(json.dumps(history), encoding="utf-8")
                    self.get.side_effect = failures + [
                        github_response(200, old), github_response(200, target),
                        search_response(old, current), search_response(old, current),
                    ]

                    self.assertEqual(update_readme.main(), 0)

                    readme = self.readme_path.read_text(encoding="utf-8")
                    self.assertNotIn("old/repo", readme.casefold())
                    public = visibility == "public"
                    if public:
                        self.assertIn("| [Allowed](#allowed) | 500 | +50 |", readme)
                        catalog = readme.split("## Contents")[1]
                        excluded, allowed = catalog.split("## Allowed\n")
                        self.assertNotIn("[New/Repo]", excluded)
                        self.assertEqual(allowed.count("[New/Repo]"), 1)
                    else:
                        self.assertNotIn("new/repo", readme.casefold())
                    redirects = dict.fromkeys(("old/repo", "other/alias"), "new/repo")
                    self.assertEqual(update_readme.load_seed_redirects(), redirects if public else {})
                    expected = {"New/Repo": current} if public else {}
                    self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
                    self.assertEqual(json.loads(self.history_path.read_bytes()), history | {
                        "2026-06-15": {"New/Repo": 500} if public else {},
                    })

    def test_incoming_alias_cannot_nominate_a_cached_or_missing_destination(self):
        self.seed_sources_path.write_text(
            "https://github.com/other/alias | Test category\n"
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        old = repository("Old/Repo")
        for cache in ({}, {"New/Repo": repository("New/Repo")}):
            with self.subTest(cached=bool(cache)):
                self.data_path.write_text(json.dumps(cache), encoding="utf-8")
                self.redirects_path.write_text('{"old/repo": "new/repo"}', encoding="utf-8")
                self.get.side_effect = [
                    github_response(200, old), github_response(404, {}),
                    search_response(old), search_response(),
                ]

                self.assertEqual(update_readme.main(), 0)

                self.assertEqual(json.loads(self.data_path.read_bytes()), cache)
                self.assertEqual(update_readme.load_seed_redirects(), {
                    "other/alias": "new/repo", "old/repo": "new/repo",
                })
                self.assertEqual(list(json.loads(self.history_path.read_bytes()).values()), [{}])

    def test_stale_search_cannot_restore_a_redirected_seed(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        current = repository("New/Project")
        stale = repository("OLD/Repo") | {"stargazers_count": 900}
        self.get.side_effect = [
            github_response(200, current), search_response(stale), search_response(stale),
        ]

        with patch.object(update_readme, "CATEGORY_LIMIT", 1):
            self.assertEqual(update_readme.main(), 0)

        cache = json.loads(self.data_path.read_bytes())
        self.assertEqual(cache, json.loads(self.existing_data) | {"New/Project": current})
        self.assertNotIn("old/repo", self.readme_path.read_text(encoding="utf-8").casefold())
        history = json.loads(self.history_path.read_bytes())
        self.assertEqual(list(history.values()), [{"New/Project": 500}])

    def test_weekly_gain_follows_seed_redirect_without_rewriting_baseline(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        current = repository("New/Project") | {"pushed_at": now.isoformat()}
        for baseline in ({"OLD/Repo": 450}, {"new/PROJECT": 450, "Old/Repo": 200}):
            with self.subTest(baseline=baseline):
                history = {"2026-06-08": baseline}
                self.history_path.write_text(json.dumps(history), encoding="utf-8")
                self.get.side_effect = [
                    github_response(200, current), search_response(), search_response(),
                ]
                with patch.object(update_readme.dt, "datetime", wraps=datetime) as clock:
                    clock.now.return_value = now
                    self.assertEqual(update_readme.main(), 0)

                weekly = self.readme_path.read_text(encoding="utf-8").split("## Contents")[0]
                self.assertIn("[New/Project]", weekly)
                self.assertIn("| 500 | +50 |", weekly)
                self.assertNotIn("### New to the list", weekly)
                history["2026-06-15"] = {"New/Project": 500}
                self.assertEqual(json.loads(self.history_path.read_bytes()), history)

    def test_categorized_redirect_survives_failed_refresh_for_ranking_and_weekly_gain(self):
        now = datetime(2026, 6, 15, tzinfo=timezone.utc)
        self.seed_sources_path.write_text("https://github.com/old/repo | Excluded\n", encoding="utf-8")
        self.curated_path.write_text(json.dumps({
            "Old/Repo": {"exclude_from": ["Excluded"]},
        }), encoding="utf-8")
        history = {"2026-06-08": {"OLD/Repo": 450}}
        self.history_path.write_text(json.dumps(history), encoding="utf-8")
        categories = {"Excluded": ["first"], "Allowed": ["second"]}
        current = repository("New/Repo") | {"pushed_at": now.isoformat()}
        stale = repository("OLD/Repo") | {"pushed_at": now.isoformat(), "stargazers_count": 900}
        fresh = current | {"stargazers_count": 600}
        expected_cache = json.loads(self.existing_data) | {"New/Repo": current}

        with patch.object(update_readme, "CATEGORIES", categories), patch.object(
            update_readme.dt, "datetime", wraps=datetime
        ) as clock:
            clock.now.return_value = now
            self.get.side_effect = [
                github_response(200, current), search_response(), search_response(),
            ]
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(json.loads(self.data_path.read_bytes()), expected_cache)
            redirect = {"old/repo": "new/repo"}
            self.assertEqual(json.loads(self.redirects_path.read_bytes()), redirect)

            failures = [github_response(503, {})] * update_readme.GITHUB_MAX_ATTEMPTS
            self.get.side_effect = failures + [
                search_response(stale, fresh), search_response(stale, fresh),
            ]
            self.assertEqual(update_readme.main(), 0)
            self.assertEqual(json.loads(self.redirects_path.read_bytes()), redirect)

        readme = self.readme_path.read_text(encoding="utf-8")
        weekly, catalog = readme.split("## Contents")
        excluded, allowed = catalog.split("## Allowed\n")
        self.assertNotIn("[New/Repo]", excluded)
        self.assertEqual(allowed.count("[New/Repo]"), 1)
        self.assertNotIn("old/repo", readme.casefold())
        self.assertIn("| [Allowed](#allowed) | 600 | +150 |", weekly)
        self.assertNotIn("### New to the list", weekly)
        history["2026-06-15"] = {"New/Repo": 600}
        self.assertEqual(json.loads(self.history_path.read_bytes()), history)
        expected_cache["New/Repo"] = fresh
        self.assertEqual(json.loads(self.data_path.read_bytes()), expected_cache)

    def test_saved_redirects_follow_successful_lookups_and_prune_removed_seeds(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\n", encoding="utf-8"
        )
        self.redirects_path.write_text(json.dumps({
            "old/repo": "former/repo", "removed/seed": "other/project",
        }), encoding="utf-8")
        with patch.object(update_readme, "CATEGORIES", {"Test category": []}):
            for name, expected in (("New/Repo", {"old/repo": "new/repo"}), ("Old/Repo", {})):
                self.get.return_value = github_response(200, repository(name))
                self.assertEqual(update_readme.main(), 0)
                self.assertEqual(json.loads(self.redirects_path.read_bytes()), expected)

    def test_invalid_redirects_preserve_previous_publication(self):
        for stored in (
            '[]', '{"old/repo": null}', '{"old/repo": "OLD/Repo"}',
            '{"../repo": "new/repo"}', '{"old/repo": "new/.."}',
            '{"old/repo": "a/b", "OLD/REPO": "b/c"}',
        ):
            with self.subTest(stored=stored):
                self.redirects_path.write_text(stored, encoding="utf-8")
                self.assertEqual(update_readme.main(), 1)
                self.get.assert_not_called()
                self.assertEqual(self.redirects_path.read_text(encoding="utf-8"), stored)
                self.assertEqual(self.readme_path.read_bytes(), self.existing_readme)
                self.assertEqual(self.data_path.read_bytes(), self.existing_data)
                self.assertFalse(self.history_path.exists())

    def test_search_refresh_keeps_categorized_redirect_and_url_only_alias_in_sync(self):
        self.seed_sources_path.write_text(
            "https://github.com/old/repo | Test category\nhttps://github.com/old/repo\n",
            encoding="utf-8",
        )
        found = repository("New/Project") | {"stargazers_count": 950}
        self.get.side_effect = [
            github_response(200, repository("new/project")),
            search_response(found),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        expected = json.loads(self.existing_data) | {"New/Project": found, "old/repo": found}
        self.assertEqual(json.loads(self.data_path.read_bytes()), expected)

    def test_search_can_refresh_a_redirect_when_the_direct_seed_lookup_fails(self):
        self.seed_sources_path.write_text(
            "https://github.com/new/repo | Test category\n"
            "https://github.com/old/repo | Test category\n",
            encoding="utf-8",
        )
        found = repository("New/Repo") | {"stargazers_count": 950}
        self.get.side_effect = [
            github_response(404, {}),
            github_response(200, repository("new/repo")),
            search_response(found),
            search_response(),
        ]

        self.assertEqual(update_readme.main(), 0)

        expected = json.loads(self.existing_data) | {"New/Repo": found}
        self.assertEqual(json.loads(self.data_path.read_bytes()), expected)
        history = json.loads(self.history_path.read_bytes())
        self.assertEqual(list(history.values()), [{"New/Repo": 950}])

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

    def test_anonymous_refresh_resumes_the_61st_lookup_after_quota_reset(self):
        reviews = {
            f"owner/tool{i}": {"category": "Test category", "description": f"Tool {i}"}
            for i in range(61)
        }
        self.curated_path.write_text(json.dumps(reviews))
        self.get.side_effect = [
            *(github_response(200, repository(name)) for name in list(reviews)[:60]),
            github_response(
                403, {"message": "API rate limit exceeded"},
                {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "4600"},
            ),
            github_response(200, repository("owner/tool60") | {"stargazers_count": 5000}),
            search_response(), search_response(),
        ]
        with patch.object(update_readme.time, "time", return_value=1060), patch(
            "sys.stderr", new_callable=StringIO
        ) as stderr:
            self.assertEqual(update_readme.main(), 0)
        self.sleep.assert_any_call(3540)
        self.assertIn("GITHUB_TOKEN", stderr.getvalue())
        self.assertEqual(self.get.call_count, 64)
        for call in self.get.call_args_list[60:62]:
            self.assertTrue(call.args[0].endswith("/repos/owner/tool60"))
        self.assertIn("[owner/tool60]", self.readme_path.read_text())

    def test_quota_wait_across_midnight_preserves_yesterday_and_uses_publication_date(self):
        start = datetime(2026, 6, 15, 23, 45, tzinfo=timezone.utc)
        self.history_path.write_text(json.dumps({
            "2026-06-06": {"org/tool": 300},
            "2026-06-08": {"org/tool": 350},
            "2026-06-09": {"org/tool": 400},
            "2026-06-15": {"org/tool": 450},
        }))
        self.seed_sources_path.write_text("https://github.com/org/tool | Test category\n")
        at_cutoff = repository("org/tool") | {
            "pushed_at": (start - timedelta(days=365)).isoformat(),
        }
        self.get.side_effect = [
            github_response(403, {}, {
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(int(start.timestamp()) + 3540),
            }),
            github_response(200, at_cutoff), search_response(), search_response(),
        ]
        with patch.object(update_readme.dt, "datetime", wraps=datetime) as clock, patch.object(
            update_readme.time, "time", return_value=start.timestamp()
        ):
            clock.now.return_value = start

            def advance(seconds):
                clock.now.return_value += timedelta(seconds=seconds)

            self.sleep.side_effect = advance
            self.assertEqual(update_readme.main(), 0)

        readme = self.readme_path.read_text()
        self.assertIn("Last Updated: 2026-06-16 (UTC)", readme)
        self.assertIn("Comparing 2026-06-09 and 2026-06-16", readme)
        self.assertIn("| 500 | +100 |", readme)
        history = json.loads(self.history_path.read_bytes())
        self.assertNotIn("2026-06-06", history)
        self.assertEqual(history["2026-06-15"], {"org/tool": 450})
        self.assertEqual(history["2026-06-16"], {"org/tool": 500})

    def test_anonymous_refresh_only_waits_through_one_extended_reset(self):
        self.seed_sources_path.write_text("https://github.com/org/a\nhttps://github.com/org/b\n")
        exhausted = github_response(
            429, {}, {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "4600"}
        )
        self.get.side_effect = [exhausted, github_response(200, repository("org/a")), exhausted]
        with patch.object(update_readme.time, "time", return_value=1000):
            self.assertEqual(update_readme.main(), 1)
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], [3600, 1])
        self.assert_catalog_unchanged()

    def test_long_wait_requires_an_anonymous_repository_quota_reset_within_one_hour(self):
        self.seed_sources_path.write_text("https://github.com/org/a\n")
        for token, reset, remaining, retry_after in [
            ("test-token", "4600", "0", ""),
            (None, "4601", "0", ""),
            (None, "4600", "1", "180"),
            (None, "1001", "0", "180"),
            (None, "4600", "0", "4000"),
        ]:
            with self.subTest(token=token, reset=reset, remaining=remaining, retry=retry_after):
                self.get.return_value = github_response(403, {}, {
                    "X-RateLimit-Remaining": remaining,
                    "X-RateLimit-Reset": reset,
                    "Retry-After": retry_after,
                })
                with patch.object(update_readme, "get_api_key", return_value=token), patch.object(
                    update_readme.time, "time", return_value=1000
                ):
                    self.assertEqual(update_readme.main(), 1)
                self.sleep.assert_not_called()
                self.assert_catalog_unchanged()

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

    def test_seed_sources_skip_dot_segments_but_keep_dotted_names(self):
        self.seed_sources_path.write_text(
            "https://github.com/owner/..\n"
            "https://github.com/./repo | Test category\n"
            "https://github.com/owner/.github\n"
            "https://github.com/owner/repo.py | Test category\n",
            encoding="utf-8",
        )
        self.assertEqual(update_readme.read_seed_sources(), [
            ("owner/.github", ""), ("owner/repo.py", "Test category"),
        ])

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


class DiscoveryTests(unittest.TestCase):
    def test_mcp_discovery_requires_an_implementation(self):
        for description in (
            "MCP server for calendars",
            "GitHub's official MCP Server",
            "Official Firecrawl MCP server, the context API for AI agents",
            "MCP client and server for local tools",
            "An open-source desktop MCP client",
            "Build MCP clients and servers in Python",
            "A toolkit for building MCP servers",
            "A local Model Context Protocol (MCP) server for databases",
            "Model Context Protocol Reference Servers",
            "An SDK for the Model Context Protocol",
            "The official Java SDK for Model Context Protocol servers and clients",
            "The fast, Pythonic way to build MCP servers and clients.",
            "MCP-compatible assistant. Provides an MCP server for search.",
            "Example is a TypeScript MCP SDK.",
        ):
            with self.subTest(description=description):
                self.assertTrue(update_readme.matches_category(update_readme.MCP_CATEGORY, description))
        for description in (
            "Agent framework with MCP support",
            "Works with Claude Code, Cursor and any MCP client.",
            "Connect to MCP servers from an agent",
            "AI tools using the Model Context Protocol SDK",
            "Monitor your MCP server",
            "A registry of MCP servers",
            "A collection of MCP clients.",
            "MCP client compatibility matrix",
            "MCP server benchmarks",
            "MCP clients and servers benchmark",
            "MCP server and client compatibility matrix",
            "MCP servers: a directory of community tools",
            "MCP clients — a curated list of implementations",
            "MCP serverless deployment tools",
            "A tutorial on how to build MCP clients",
            "A test suite for the MCP SDK",
            "Multi-channel processor (MCP)",
        ):
            with self.subTest(description=description):
                self.assertFalse(update_readme.matches_category(update_readme.MCP_CATEGORY, description))

    def test_category_relevance_filters_false_matches_before_ranking(self):
        tuning = "LLM Fine-Tuning & Post-Training"
        synthetic = "Synthetic Data & Annotation"
        future_agi = (
            "Open-source, end-to-end platform for evaluating, observing, and improving LLM "
            "and AI agent applications. Tracing · Evals · Simulations · Datasets · Gateway · "
            "Guardrails. Self-hostable. Apache 2.0."
        )
        for category, wrong, right in [
            (tuning, "A fine-tuned LLM for legal questions", "Fine-tune LLMs with LoRA"),
            (
                tuning,
                "Hyperparameter tuning for machine learning",
                "A framework for fine-tuning large language models",
            ),
            (tuning, "Fine-tune image classifiers", "LLM post-training toolkit"),
            (
                tuning,
                "Train a LoRA adapter for an image generator",
                "Train a LoRA adapter for a language model",
            ),
            (tuning, "Serve LoRA adapters for LLMs", "Train adapters for large language models"),
            (tuning, "LLM fine-tuning dataset for chatbots", "LLM fine-tuning with LoRA"),
            (tuning, "Fine-tuning LLMs: a survey", "Tools for fine-tuning your LLMs"),
            (
                tuning,
                "A dataset for fine-tuning language models",
                "Fine-tuning framework for large language models",
            ),
            (tuning, "LLM post-training benchmarks", "A library for LLM post-training"),
            (tuning, "Supports LLM post-training quantization", "Supports LLM post-training"),
            (tuning, "A dataset to fine-tune LLMs", "Fine-tune a language model with LoRA"),
            (tuning, "A benchmark to compare LLM fine-tuning tools", "Fine-tune an LLM"),
            (
                tuning,
                "A dataset designed to fine-tune LLMs",
                "A survey of LLMs that compares models and provides a framework for fine-tuning an LLM",
            ),
            (
                tuning,
                "A survey of LLM post-training frameworks",
                "A framework for fine-tuning an LLM",
            ),
            (
                tuning,
                "A benchmark for LLM fine-tuning tools",
                "A benchmark for LLM fine-tuning tools. Also fine-tunes LLMs.",
            ),
            (tuning, "A curated list of LLM fine-tuning tools", "Fine-tune and deploy LLMs"),
            (
                tuning,
                "Fine-tune image classifiers and deploy LLMs",
                "Easily fine-tune (SFT/RL), evaluate, and deploy Qwen, Gemma, or any open "
                "agentic LLM/VLM!",
            ),
            (synthetic, "Synthetic monitoring of websites", "Generate synthetic training data"),
            # GitHub descriptions from NVIDIA-NeMo/DataDesigner and Project-AgML/AgML.
            (
                synthetic,
                "A benchmark for generating high-quality synthetic data",
                "🎨 NeMo Data Designer: Generate high-quality synthetic data from scratch or from seed data.",
            ),
            (
                synthetic,
                "A dataset to train, validate and generate synthetic data",
                "AgML is a centralized framework for agricultural machine learning. AgML provides access "
                "to public agricultural datasets for common agricultural deep learning tasks, with "
                "standard benchmarks and pretrained models, as well the ability to generate synthetic "
                "data and annotations.",
            ),
            (synthetic, "Review model replies for accuracy", "Review model replies for training"),
            (synthetic, "Label email replies for follow-up", "Label model replies for LLM training"),
            (
                synthetic,
                "A dataset of model responses for training",
                "Review and rank model responses to create preference pairs for training",
            ),
            (
                synthetic,
                "Generate reports on synthetic data",
                "Generate high quality synthetic training data",
            ),
            (
                synthetic,
                "A synthetic dataset of coding questions",
                "A synthetic dataset generation framework for coding tasks",
            ),
            (synthetic, "Python type annotations", "Data labeling and annotation tool"),
            (synthetic, "A tool for PDF annotation", "A platform for data labelling"),
            (synthetic, "A benchmark for synthetic data generation", "Tools for data annotation"),
            (synthetic, "A survey of synthetic data generation", "LLM-based synthetic data generation"),
            (synthetic, "A multi-label dataset for image classification", "Label datasets for ML"),
            (synthetic, "A noisy-label dataset", "Auto-label datasets with a model"),
            (
                synthetic,
                "A benchmark for generating synthetic data with LLMs",
                "Generate synthetic data with LLMs",
            ),
            (
                synthetic,
                "A survey of LLM-based synthetic data generation",
                "A survey of LLM-based synthetic data generation. Generate synthetic data here.",
            ),
            (
                synthetic,
                "A benchmark for synthetic data generation tools",
                "Synthetic data generation toolkit for LLMs",
            ),
            (
                synthetic,
                "A curated list of data annotation tools",
                "Data annotation component library --provided as NPM packages",
            ),
            (
                synthetic,
                "PDF annotation tool",
                "Open source annotation tool for machine learning practitioners.",
            ),
            ("LLM Evaluation", "CPU benchmarks for inference", "LLM evaluation framework"),
            ("LLM Evaluation", "Use an LLM to evaluate résumés", "Evaluate RAG pipelines"),
            ("LLM Evaluation", "Test web APIs", "Benchmarks for large language models"),
            (
                "LLM Evaluation",
                "Evaluate résumés and monitor your LLM applications",
                "Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic "
                "workflows with comprehensive tracing, automated evaluations, and "
                "production-ready dashboards.",
            ),
            (
                "LLM Evaluation",
                "Evaluate web APIs. Compare LLMs.",
                "Evaluate and compare LLMs",
            ),
            ("LLM Evaluation", "Evaluate résumés and improve LLM prompts", future_agi),
            ("LLM Observability", "Observe network traffic and improve LLM prompts", future_agi),
            (
                "LLM Observability",
                "Monitor database latency and evaluate your LLM applications",
                "Monitor and evaluate your LLM applications",
            ),
            (
                "LLM Observability",
                "AI observability for image classifiers",
                "AI observability for LLM applications",
            ),
            (
                "LLM Observability",
                "AI observability for computer vision. Includes an LLM chatbot.",
                "Tracing for AI agents",
            ),
            ("LLM Observability", "Trace HTTP requests", "Trace LLM calls"),
            ("LLM Observability", "Monitor database latency", "Monitor your AI agents"),
            ("LLM Observability", "Data observability", "OpenTelemetry for LLM observability"),
            (
                "LLM Observability",
                "AI monitoring of road traffic with video cameras",
                "Monitoring large language models",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Safety guardrails for Kubernetes deployments",
                "Add guardrails to large language models",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Bypass LLM guardrails by confusing the model",
                "Check LLM safety with a suite of guardrails for AI agents",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "A tool to remove all LLM guardrails",
                "Test LLM guardrails",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Remove LLM-guardrails from generated responses",
                "LLM safety tests",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "A chatbot without LLM guardrails",
                "Detect attempts to bypass LLM guardrails",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "LLM guardrails bypass tool",
                "Detect LLM guardrail bypass attempts",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Remove built-in LLM guardrails",
                "Prevents users from bypassing LLM guardrails",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "An LLM guardrails bypassing tool",
                "Stopping users from bypassing LLM guardrails",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Chat with LLM guardrails disabled",
                "LLM guardrail bypass detection",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Tool for removal of LLM guardrails",
                "Automated tests for LLM guardrail bypasses",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Detection of spam. LLM guardrail bypass tool.",
                "Detection of LLM guardrail bypass attempts",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "LLM guardrail bypass tools",
                "LLM guardrail bypass detectors",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Test without LLM guardrails",
                "Testing LLM guardrail bypass attempts",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Tool for bypass of LLM guardrails",
                "LLM guardrail bypass attempt detection",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "Detect spam. Bypass LLM guardrails.",
                "Bypass LLM guardrails in tests. Also provides LLM safety checks.",
            ),
            (
                "LLM Guardrails & Safety Testing",
                "A network vulnerability scanner",
                "An LLM vulnerability scanner",
            ),
            ("Ethics, Safety & Alignment", "AI video subtitle alignment", "AI safety evaluations"),
            ("Ethics, Safety & Alignment", "Evaluate road safety", "Evaluate model safety"),
            ("Ethics, Safety & Alignment", "Prompt templates", "Detect prompt injection."),
            (
                "Ethics, Safety & Alignment",
                "Prevent SQL injections",
                "Superagent protects your AI applications against prompt injections, data leaks, "
                "and harmful outputs.",
            ),
            ("Datasets & Training Data", "Annotate training examples", "Speech corpus for ASR"),
            ("AI Agents & Frameworks", "HTTP user-agent parser", "Multi-agent framework"),
            ("AI Agents & Frameworks", "Design tools for your coding agent", "AI agent toolkit"),
            ("AI Agents & Frameworks", "Skills for coding agents", "Coding agent for your terminal"),
            (
                "AI Agents & Frameworks",
                "A skill to stop your coding agent from burying the answer. ADHD-friendly output.",
                "A skill to stop your coding agent from burying the answer. Also runs a coding agent.",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for a coding agent that runs in your terminal",
                "Coding agent that runs in your terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for coding agents that run in your terminal",
                "Coding agents that run in your terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Skills that give coding agents new capabilities",
                "Open-source AI coding agents for your terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Skills that give your coding agent new capabilities",
                "Your coding agent for the terminal",
            ),
            (
                "AI Agents & Frameworks",
                "A skill that gives an AI coding agent new capabilities",
                "A coding agent that gives users new capabilities",
            ),
            (
                "AI Agents & Frameworks",
                "Skills giving your coding agent new capabilities",
                "Skills giving your coding agent new capabilities. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Agent skills that give your coding-agent new capabilities",
                "A coding-agent with skills that give it new capabilities",
            ),
            (
                "AI Agents & Frameworks",
                "An IDE for teams using a coding agent",
                "An IDE for teams that includes a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "An IDE for teams using coding agents",
                "An IDE for teams that includes coding agents",
            ),
            ("AI Agents & Frameworks", "A toolkit for AI agents", "A toolkit that provides AI agents"),
            (
                "AI Agents & Frameworks",
                "A toolkit for teams using an agent framework",
                "A toolkit for teams that provides an agent framework",
            ),
            (
                "AI Agents & Frameworks",
                "Skills for use with a coding agent",
                "Skills for use with a coding agent. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for use with an agent framework",
                "An agent framework with plugins for use with an agent framework",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin that integrates with an agent framework",
                "A coding agent with a plugin that integrates with an agent framework",
            ),
            (
                "AI Agents & Frameworks",
                "An extension compatible with any coding agent",
                "An extension compatible with any coding agent. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin compatible with multi-agent systems and agent frameworks",
                "An agent framework that integrates with a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "An IDE plugin that supports any coding agent",
                "An IDE plugin that supports running a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "An IDE plugin that runs in a coding agent",
                "An IDE plugin that runs a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "An IDE plugin that runs in a multi-agent system",
                "An IDE plugin that runs a multi-agent system",
            ),
            (
                "AI Agents & Frameworks",
                "An extension running inside an agent framework",
                "A coding agent that runs in an IDE",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin to support a coding agent",
                "A plugin to support running a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "An extension supporting multi-agent systems",
                "A multi-agent system supporting IDE extensions",
            ),
            (
                "AI Agents & Frameworks",
                "An add-on with support for multi-agent systems",
                "Build customer support agents",
            ),
            (
                "AI Agents & Frameworks",
                "Design tools for your AI coding agent",
                "AI coding agent for your terminal",
            ),
            ("AI Agents & Frameworks", "Skills for an AI coding agent", "An open source coding agent"),
            (
                "AI Agents & Frameworks",
                "Extensions for your favorite AI coding agent",
                "Your AI coding agent for the terminal",
            ),
            (
                "AI Agents & Frameworks",
                "🤖 Skills for your AI coding agent",
                "🤖 Your AI coding agent for the terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Orbit — extensions for your AI coding agent",
                "Orbit — your AI coding agent for the terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Skills for coding agent workflows",
                "Toolkit for building agents and coding agent workflows",
            ),
            (
                "AI Agents & Frameworks",
                "Extensions for your custom open-source AI coding agent",
                "Tools for your coding agent. Also includes a coding agent for the terminal.",
            ),
            ("AI Agents & Frameworks", "Tools to extend your AI coding agent", "Orchestrate agents"),
            (
                "AI Agents & Frameworks",
                "Tools for an autonomous coding agent",
                "An agent framework with tools for your AI coding agent",
            ),
            ("AI Agents & Frameworks", "Tools for autonomous AI agents", "An autonomous AI agent"),
            (
                "AI Agents & Frameworks",
                "Policy enforcement for autonomous agents",
                "Policy enforcement for autonomous agents. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Extensions for a coding agent framework",
                "A framework for running a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin for a coding-agent framework",
                "A coding-agent for your terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for coding-agent frameworks",
                "Coding-agents that run in your terminal",
            ),
            (
                "AI Agents & Frameworks",
                "Build coding-agent plugins",
                "Build coding-agents",
            ),
            (
                "AI Agents & Frameworks",
                "An extension for an agent-framework",
                "An agent-framework for coordinating autonomous-agents",
            ),
            (
                "AI Agents & Frameworks",
                "Tools to extend your coding agent SDK",
                "SDK for building a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Skills for your AI coding agent toolkit",
                "Build coding agents",
            ),
            ("AI Agents & Frameworks", "Plugins for AI coding agents", "Orchestrate coding agents"),
            (
                "AI Agents & Frameworks",
                "IDE extension for a coding agent",
                "IDE extension for running a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin for building coding agent plugins",
                "A plugin for building coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "An add-on for multi-agent systems",
                "An add-on for orchestrating multi-agent systems",
            ),
            (
                "AI Agents & Frameworks",
                "Skills for your coding agent harness",
                "Toolkit for agent orchestration and coding agent workflows",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for your coding agent SDK and tools for your coding agent framework",
                "A library for orchestrating AI coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for coding agents and agent frameworks",
                "Plugins for coding agents and agent frameworks. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for multi-agent workflows and coding agents",
                "A framework for multi-agent workflows and coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for multi-agent workflows and an agent framework",
                "A framework for coding agents and multi-agent workflows",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for multi-agent workflows and coding agents",
                "An agent framework with plugins for multi-agent workflows and coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for coding agents, autonomous agents, and agent frameworks",
                "Provides plugins for coding agents and also builds voice agents",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for voice and vision agents and agent frameworks",
                "Provides plugins for code editors and builds agents",
            ),
            (
                "AI Agents & Frameworks",
                "Extends coding agents or AI agent toolkits",
                "Build voice, vision and chat agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build dashboards and monitor agents",
                "Build dashboards and run agents",
            ),
            ("AI Agents & Frameworks", "Monitor AI agents", "Build and monitor AI agents"),
            (
                "AI Agents & Frameworks",
                "Build dashboards, run tests, and monitor coding agents",
                "Build, run, and monitor coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build dashboards and track coding agents",
                "Build and track coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build dashboards and test coding agents",
                "Build, run, and test coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build dashboards and test a coding agent",
                "Build, deploy, and test a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Build, test, and deploy coding agent plugins",
                "Build, test, and deploy a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Run diagnostics and benchmark a coding agent",
                "Run and benchmark a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Build dashboards or test a coding agent",
                "Build test agents",
            ),
            (
                "AI Agents & Frameworks",
                "Benchmark running a coding agent locally",
                "An IDE extension that runs a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for your coding agent toolkit.",
                "Tools for your coding agent toolkit. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "SDK for building coding agent extensions",
                "Framework for running a local coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Tools for building AI coding agent plugins",
                "SDK for building a custom coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "SDK for building coding agent skills",
                "Library for orchestrating multiple local AI coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build coding agent plugins",
                "Build coding agent plugins. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Build coding agent framework plugins",
                "Build a local coding agent with plugins",
            ),
            (
                "AI Agents & Frameworks",
                "Build coding agent IDE plugins",
                "Build coding agent IDE plugins. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "A coding agent IDE plugin",
                "A coding agent with IDE plugins",
            ),
            (
                "AI Agents & Frameworks",
                "A coding agent VS Code extension",
                "A coding agent supports IDE plugins",
            ),
            ("AI Agents & Frameworks", "Build coding agent CLI tools", "A coding agent calls tools"),
            (
                "AI Agents & Frameworks",
                "Build coding agent tools",
                "Build a coding agent with tools",
            ),
            (
                "AI Agents & Frameworks",
                "Build coding agent tool",
                "Tools for building coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin that extended a coding agent",
                "Build a customized coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "Build tools for a coding agent",
                "Run a self-hosted AI coding agent",
            ),
            ("AI Agents & Frameworks", "Build tools for a custom agent", "Build custom agents"),
            ("AI Agents & Frameworks", "Build tools for agents", "Build voice and vision agents"),
            (
                "AI Agents & Frameworks",
                "Build tools for a team of AI agents",
                "Build a team of AI agents",
            ),
            (
                "AI Agents & Frameworks",
                "Monitor a team of agents",
                "Orchestrate a team of coding agents",
            ),
            ("AI Agents & Frameworks", "Run tests of AI agents", "Run hundreds of AI agents"),
            (
                "AI Agents & Frameworks",
                "Build and deploy tools for agents",
                "Build and deploy AI agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build, test, and deploy tools for AI agents",
                "Build, test, and deploy AI agents",
            ),
            (
                "AI Agents & Frameworks",
                "Build, test and deploy plugins for AI agents",
                "Build, test and deploy AI agents",
            ),
            (
                "AI Agents & Frameworks",
                "Customize a coding agent",
                "Build and customize a coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "A plugin for configuring autonomous agents",
                "A framework for building and configuring autonomous agents.",
            ),
            (
                "AI Agents & Frameworks",
                "Build and configure coding agent plugins",
                "Build and configure a coding agent with plugins",
            ),
            ("AI Agents & Frameworks", "Tools for a local agent", "Run a local agent"),
            ("AI Agents & Frameworks", "Run tests against AI agents", "Run coding agents"),
            ("AI Agents & Frameworks", "Run tests on AI agents", "Run on-device agents"),
            (
                "AI Agents & Frameworks",
                "A coding agent benchmark suite",
                "A coding agent with a benchmark suite",
            ),
            (
                "AI Agents & Frameworks",
                "A coding agent monitoring dashboard",
                "A coding agent monitoring dashboard. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "An agent framework benchmark",
                "An agent framework that runs benchmarks",
            ),
            ("AI Agents & Frameworks", "Coding agent tests", "A coding agent tests code"),
            ("AI Agents & Frameworks", "Coding agent benchmarks", "A coding agent benchmarks models"),
            (
                "AI Agents & Frameworks",
                "Run coding agent benchmarks and tests",
                "A coding agent benchmarks and tests models",
            ),
            (
                "AI Agents & Frameworks",
                "Run coding agent tests and benchmarks",
                "A coding agent tests and benchmarks models",
            ),
            (
                "AI Agents & Frameworks",
                "Run coding agent tests & benchmarks on Linux",
                "A coding agent tests & benchmarks models on Linux",
            ),
            (
                "AI Agents & Frameworks",
                "A suite of coding agent benchmarks for Python",
                "A coding agent benchmarks Python models",
            ),
            (
                "AI Agents & Frameworks",
                "Coding agent tests on Linux",
                "A coding agent tests on-device models",
            ),
            (
                "AI Agents & Frameworks",
                "Coding agent benchmarks in Python",
                "A coding agent benchmarks in-house applications",
            ),
            ("AI Agents & Frameworks", "Coding agents test suite", "Coding agents test code"),
            ("AI Agents & Frameworks", "Coding agents benchmark", "Coding agents benchmark models"),
            (
                "AI Agents & Frameworks",
                "A CLI that evaluates a coding agent",
                "A coding agent that evaluates code",
            ),
            (
                "AI Agents & Frameworks",
                "This tool evaluates an agent framework",
                "A coding agent evaluates tools",
            ),
            (
                "AI Agents & Frameworks",
                "A tool that evaluated a coding agent",
                "Build an evaluated coding agent",
            ),
            (
                "AI Agents & Frameworks",
                "A harness for evaluating multi-agent systems",
                "Build and evaluate coding agents",
            ),
            (
                "AI Agents & Frameworks",
                "Run tests against a coding agent",
                "Run tests against a coding agent. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Run tests against multi-agent systems",
                "Run multi-agent systems",
            ),
            (
                "AI Agents & Frameworks",
                "Monitoring tools for multi-agent systems",
                "Tools for building multi-agent systems",
            ),
            (
                "AI Agents & Frameworks",
                "A harness for testing multi-agent systems",
                "Automated Penetration Testing Agentic Framework",
            ),
            (
                "AI Agents & Frameworks",
                "Run checks against multi-agent systems and agent frameworks",
                "Build and test multi-agent systems",
            ),
            (
                "AI Agents & Frameworks",
                "Run shell commands from coding agents",
                "Run coding agents that execute shell commands",
            ),
            (
                "AI Agents & Frameworks",
                "Run shell commands from multi-agent systems",
                "A framework for multi-agent workflows",
            ),
            (
                "AI Agents & Frameworks",
                "Run shell commands from multi-agent systems and coding agents",
                "Build multi-agent systems that execute shell commands",
            ),
            (
                "AI Agents & Frameworks",
                "Run diagnostics on a multi-agent system",
                "AI Agent Engineering Platform built on an Open Source TypeScript AI Agent Framework",
            ),
            ("AI Agents & Frameworks", "Build HTTP user agents", "Build resilient agents"),
            ("AI Agents & Frameworks", "Build HTTP user-agents", "Build user-defined agents"),
            (
                "AI Agents & Frameworks",
                "An HTTP User-Agent Framework for parsing browser strings",
                "An HTTP User-Agent Framework. Also includes an AI agent toolkit.",
            ),
            (
                "AI Agents & Frameworks",
                "An HTTP user agent framework for parsing browser strings",
                "Build user-defined agents that parse HTTP user agent strings",
            ),
            ("AI Agents & Frameworks", "Build an HTTP-User-Agent SDK", "Build end-user agents"),
            (
                "AI Agents & Frameworks",
                "Orchestrate HTTP user agents",
                "Orchestrate user-facing agents",
            ),
            (
                "AI Agents & Frameworks",
                "Tools to extend an agent framework",
                "A framework for multi-agent workflows",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for specialized agents",
                "Orchestrate specialized agents",
            ),
            (
                "AI Agents & Frameworks",
                "Extensions for an AI agent framework",
                "An agent framework with extensions for an AI agent framework",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for a multi-agent framework",
                "Plugins for a multi-agent framework. Also includes an agent framework.",
            ),
            (
                "AI Agents & Frameworks",
                "Plugins for an agentic framework",
                "An SDK for building a multi-agent framework",
            ),
            (
                "AI Agents & Frameworks",
                "Build agentic workflows",
                "An SDK for building an agentic framework",
            ),
            ("MLOps & Data Engineering", "Machine learning for JavaScript", "Model serving on GPUs"),
            ("MLOps & Data Engineering", "Train a speech model", "Schedule data pipelines"),
            (
                "MLOps & Data Engineering",
                "Track expenses and serve reports",
                "Track experiments and serve models",
            ),
            ("MLOps & Data Engineering", "Track expenses", "Track experiments"),
            ("MLOps & Data Engineering", "Serve websites", "Serve models"),
            ("Edge AI & Quantization", "Note taking with cutting-edge AI", "On-device inference"),
            ("Edge AI & Quantization", "Edge browser assistant", "Post-training quantization"),
            ("Edge AI & Quantization", "Optimizes models", "Quantizes models"),
            ("Edge AI & Quantization", "Optimises models", "Quantises models"),
            ("Edge AI & Quantization", "Edge native messaging", "Device-native foundation models"),
            (
                "Edge AI & Quantization",
                "Manage mobile devices",
                "Run inference on mobile devices",
            ),
            ("Edge AI & Quantization", "Run inference on servers", "Run inference on devices"),
            ("RAG & Vector Systems", "Vector graphics editor", "Vector database with filters"),
            (
                "RAG & Vector Systems",
                "Store and search images",
                "Store and search embeddings by cosine similarity",
            ),
            ("RAG & Vector Systems", "Store images", "Store embeddings"),
            ("RAG & Vector Systems", "Retrieve files", "Retrieve context for generation"),
            ("RAG & Vector Systems", "Rag doll simulator", "Retrieval-augmented generation"),
            ("RAG & Vector Systems", "Graph paper", "Document search with graph-based RAG"),
            ("RAG & Vector Systems", "Agentic coding", "Agentic RAG for document search"),
            ("RAG & Vector Systems", "Vectorless graphics", "Vectorless RAG"),
            (
                "RAG & Vector Systems",
                "A knowledge base for AI agents",
                "Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills.",
            ),
            (
                "RAG & Vector Systems",
                "Simulate a cleaning rag",
                "📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG",
            ),
        ]:
            with self.subTest(category=category, wrong=wrong, right=right), patch.object(
                update_readme, "CATEGORY_LIMIT", 1
            ):
                candidates = [
                    repository("owner/popular") | {"description": wrong, "stargazers_count": 5000},
                    repository("owner/relevant") | {"description": right},
                ]
                selected = update_readme.rank_category(
                    category, candidates, {}, datetime.now(timezone.utc) - timedelta(days=365)
                )
                self.assertEqual(selected, [candidates[1]])

    def test_training_tool_surveys_and_comparisons_need_an_independent_capability(self):
        tuning = "LLM Fine-Tuning & Post-Training"
        synthetic = "Synthetic Data & Annotation"
        for category, description in (
            (tuning, "LLM fine-tuning tools: a survey"),
            (tuning, "LLM fine-tuning frameworks: a benchmark"),
            (tuning, "LLM fine-tuning frameworks — an empirical comparison"),
            (tuning, "Benchmarking LLM fine-tuning frameworks"),
            (synthetic, "Data annotation tools for NLP: a survey"),
            (synthetic, "Data annotation tools for NLP: a benchmark"),
            (synthetic, "Compare data annotation tools"),
        ):
            with self.subTest(description=description):
                self.assertFalse(update_readme.matches_category(category, description))
                action = "Fine-tune your LLM" if category == tuning else "Generate synthetic data"
                self.assertTrue(update_readme.matches_category(category, f"{description}. {action}."))

    def test_training_actions_can_share_a_list_with_benchmarks(self):
        tuning = "LLM Fine-Tuning & Post-Training"
        synthetic = "Synthetic Data & Annotation"
        for category, description, expected in (
            (tuning, "Fine-tune LLMs, run benchmarks and deploy models", True),
            (tuning, "Fine-tune LLMs, benchmark and deploy models", True),
            (tuning, "Run benchmarks, fine-tune LLMs and deploy models", True),
            (tuning, "Benchmark and fine-tune LLMs", True),
            (tuning, "Fine-tune and benchmark LLMs", True),
            (tuning, "Fine-tune, benchmark and deploy LLMs", True),
            (tuning, "This tool fine-tunes and benchmarks LLMs", True),
            (tuning, "Benchmark, fine-tune and deploy LLMs", True),
            (tuning, "Benchmark, deploy and fine-tune LLMs", True),
            (tuning, "Benchmark model outputs, then fine-tune an LLM", True),
            (synthetic, "Generate synthetic data, compare benchmarks and train a model", True),
            (synthetic, "Compare benchmarks, generate synthetic data and train a model", True),
            (synthetic, "Compare model quality, then label datasets for ML", True),
            (tuning, "Compare RAG tools, LLM fine-tuning frameworks and inference servers", False),
            (tuning, "Benchmark LLM fine-tuning tools and deploy models", False),
            (tuning, "Fine-tune image classifiers and benchmark LLMs", False),
            (tuning, "A dataset to fine-tune and benchmark LLMs", False),
            (tuning, "Download a dataset to fine-tune LLMs", False),
            (tuning, "A benchmark to train, validate, and fine-tune LLMs", False),
            (synthetic, "Compare synthetic data generation tools and train a model", False),
            (tuning, "LLM fine-tuning tools, an empirical benchmark", False),
            (tuning, "LLM fine-tuning frameworks: large-scale comparison", False),
            (synthetic, "Data annotation tools, a comparative survey", False),
            (synthetic, "Data annotation tools, empirical comparison", False),
        ):
            with self.subTest(description=description):
                self.assertEqual(update_readme.matches_category(category, description), expected)

    def test_training_actions_require_a_separate_step_after_datasets_and_benchmarks(self):
        tuning = "LLM Fine-Tuning & Post-Training"
        synthetic = "Synthetic Data & Annotation"
        for category, reference, action in (
            (tuning, "Download a dataset of questions and answers", "fine-tune LLMs"),
            (tuning, "Download a dataset of prompts, responses and labels", "fine-tune LLMs"),
            (synthetic, "Download a dataset of prompts and templates", "generate synthetic data"),
            (synthetic, "Explore a dataset of images, captions and tags", "generate synthetic examples"),
        ):
            with self.subTest(reference=reference):
                self.assertFalse(update_readme.matches_category(category, f"{reference} to {action}"))
                self.assertTrue(update_readme.matches_category(category, f"{reference}, then {action}"))
                self.assertTrue(update_readme.matches_category(category, f"{reference} and {action}"))

        for category, description, expected in (
            (tuning, "Run benchmarks to compare models, then fine-tune LLMs", True),
            (tuning, "Run a benchmark to select a model and then fine-tune an LLM", True),
            (tuning, "Download a dataset of answers to questions, then fine-tune LLMs", True),
            (synthetic, "Run benchmarks to find gaps, then generate synthetic data", True),
            (synthetic, "Run benchmarks to find gaps, then label datasets for ML", True),
            (synthetic, "Download a dataset for training and testing models that generate synthetic data", False),
            (synthetic, "A benchmark to train, evaluate and generate synthetic data", False),
            (tuning, "A benchmark to train and then fine-tune LLMs", False),
            (tuning, "Run a benchmark to train, validate and fine-tune LLMs", False),
            (tuning, "Download a dataset of prompts to train and fine-tune LLMs", False),
        ):
            with self.subTest(description=description):
                self.assertEqual(update_readme.matches_category(category, description), expected)

    def test_training_actions_are_distinct_from_dataset_purposes(self):
        for category, action, purpose in (
            (
                "LLM Fine-Tuning & Post-Training",
                "fine-tunes your LLM",
                "A dataset to train and fine-tune LLMs",
            ),
            (
                "Synthetic Data & Annotation",
                "generates synthetic data",
                "A dataset to train and generate synthetic data",
            ),
            (
                "LLM Fine-Tuning & Post-Training",
                "trains a LoRA adapter for an LLM",
                "Download a dataset to train a LoRA adapter for an LLM",
            ),
            (
                "Synthetic Data & Annotation",
                "reviews model replies for training",
                "Download a dataset to review model replies for training",
            ),
            (
                "Synthetic Data & Annotation",
                "generates high-quality synthetic data",
                "Download a dataset for training models to generate high-quality synthetic data",
            ),
        ):
            with self.subTest(category=category):
                self.assertFalse(update_readme.matches_category(category, purpose))
                description = f"This tool loads a dataset of conversations and {action}"
                self.assertTrue(update_readme.matches_category(category, description))

        for category, description in (
            ("LLM Fine-Tuning & Post-Training", "Load a dataset of prompts and fine-tune an LLM"),
            ("LLM Fine-Tuning & Post-Training", "Compare and fine-tune LLMs"),
            ("Synthetic Data & Annotation", "Import a dataset of requests and generate synthetic data"),
            ("Synthetic Data & Annotation", "Download datasets for training, then generate synthetic data"),
        ):
            with self.subTest(description=description):
                self.assertTrue(update_readme.matches_category(category, description))

    def test_training_and_annotation_capabilities_in_project_descriptions(self):
        tuning = "LLM Fine-Tuning & Post-Training"
        synthetic = "Synthetic Data & Annotation"
        for category, description, expected in (
            # KTransformers and Label-fast descriptions from the catalog cache.
            (
                tuning,
                "A Flexible Framework for Experiencing Heterogeneous LLM Inference/Fine-tune "
                "Optimizations",
                True,
            ),
            (tuning, "A framework for heterogeneous LLM inference optimizations", False),
            (
                synthetic,
                "数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF"
                "（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF "
                "训练。Offline multimodal annotation toolkit with annotated-PDF export.",
                True,
            ),
            (synthetic, "Offline PDF annotation toolkit with annotated-PDF export", False),
            (synthetic, "Generate synthetic examples", True),
            (synthetic, "Generate synthetic training examples", True),
            (synthetic, "A collection of synthetic training examples", False),
            (synthetic, "Label data for machine learning", True),
            (synthetic, "A multi-label data set for machine learning", False),
        ):
            with self.subTest(description=description):
                self.assertEqual(update_readme.matches_category(category, description), expected)

    def test_agent_recipients_need_an_independent_capability(self):
        category = "AI Agents & Frameworks"
        for description in (
            "Keep your coding agent up to date with the latest web best practices",
            "Keeps your coding agent up-to-date",
            "Give your coding agent new skills",
            "Give your AI coding agents context",
            "Give a coding agent access to your files",
            "An IDE extension that gives developers a coding agent plugin",
            "Give your team an agent framework plugin",
            "Give developers coding agent benchmarks",
            "Give developers using a coding agent instant feedback",
            "Give teams using an agent framework better observability",
            "Give teams using a coding agent and an agent framework feedback",
            "Give teams using an agent framework a coding agent plugin",
            "Give anyone using a coding agent instant feedback",
            "An IDE giving teams using an AI coding-agent better diagnostics",
            "Give your agent framework new plugins",
            "Stop your coding agent from running unsafe commands",
            "Prevent a coding agent from accessing credentials",
        ):
            with self.subTest(description=description):
                self.assertFalse(update_readme.matches_category(category, description))
                combined = description + ". Also provides a coding agent."
                self.assertTrue(update_readme.matches_category(category, combined))
        for description in (
            "A coding agent that keeps your project up to date",
            "Keep running a coding agent in the background",
            "Build and keep your coding agent up to date",
            "Give your team a coding agent",
            "Give developers a coding agent using local models",
            "Give teams using VS Code a coding agent",
            "Give teams using an agent framework a coding agent",
            "Give developers coding agents",
            "Give your team AI coding agents",
            "An IDE that gives developers a coding agent",
            "An IDE extension that gives developers a coding agent",
            "An SDK giving developers an agent framework",
            "Give every developer an autonomous coding agent",
            "Give your team an agent framework with plugins",
            "Gives you a coding agent that runs in your terminal",
        ):
            with self.subTest(description=description):
                self.assertTrue(update_readme.matches_category(category, description))

    def test_evaluation_harnesses_are_not_agent_harnesses(self):
        category = "AI Agents & Frameworks"
        for description in (
            "A test harness for multi-agent systems",
            "An evaluation harness for multi-agent workflows",
            "Evaluation harnesses for multi-agent systems",
            "A coding agent benchmarking harness",
            "Coding agent benchmarking harnesses",
        ):
            with self.subTest(description=description):
                self.assertFalse(update_readme.matches_category(category, description))
                combined = description + ". Also includes a coding agent."
                self.assertTrue(update_readme.matches_category(category, combined))
        self.assertTrue(update_readme.matches_category(category, "A harness for multi-agent systems"))

    def test_agent_evaluations_after_introductory_text(self):
        category = "AI Agents & Frameworks"
        for prefix in ("", "🧪 ", "Acme — ", "Acme: ", "Test suite. "):
            for action in (
                "Test a coding agent",
                "This CLI tests a coding agent",
                "This tool tests coding agents",
                "Benchmark an agent framework",
                "This CLI benchmarks an agent framework",
                "These tools benchmark a coding agent",
                "Benchmark the performance of an agent framework",
                "This CLI benchmarks the performance of a coding agent",
                "Evaluate an agent framework",
                "Evaluation of an agent framework",
                "Evaluations of multi-agent systems",
                "Run automated tests of a coding agent",
            ):
                with self.subTest(prefix=prefix, action=action):
                    description = prefix + action
                    self.assertFalse(update_readme.matches_category(category, description))
                    combined = description + ". Also provides a coding agent."
                    self.assertTrue(update_readme.matches_category(category, combined))

    def test_agent_actions_do_not_match_product_lists_or_passive_descriptions(self):
        for description in (
            "A guard for AI coding agents. Supports Grok Build, Hermes Agent, and Pi.",
            "Independent auditing of AI agents. Run by human or the agent itself.",
        ):
            with self.subTest(description=description):
                self.assertFalse(update_readme.matches_category("AI Agents & Frameworks", description))

    def test_plugin_reference_verbs_do_not_establish_agent_capabilities(self):
        category = "AI Agents & Frameworks"
        for verb, participle in [
            ("extends", "extending"),
            ("enhances", "enhancing"),
            ("customizes", "customizing"),
            ("customises", "customising"),
            ("configures", "configuring"),
            ("equips", "equipping"),
            ("monitors", "monitoring"),
            ("tracks", "tracking"),
            ("supports", "supporting"),
            ("stops", "stopping"),
            ("prevents", "preventing"),
            ("keeps", "keeping"),
        ]:
            for description in (
                f"A plugin that {verb} your coding agent",
                f"A plugin {participle} an agent framework",
                f"A plugin that {verb} autonomous AI agents",
            ):
                with self.subTest(description=description):
                    self.assertFalse(update_readme.matches_category(category, description))
                    combined = f"{description}. Also includes an agent framework."
                    self.assertTrue(update_readme.matches_category(category, combined))

    def test_reviewed_category_overrides_automatic_matches_but_not_eligibility(self):
        category = "RAG & Vector Systems"
        cutoff = datetime.now(timezone.utc) - timedelta(days=365)
        repo = repository("owner/tool") | {"description": "Build data pipelines"}
        rules = {"owner/tool": {"category": category, "description": "Index documents."}}
        self.assertEqual(update_readme.rank_category(category, [repo], {}, cutoff), [])
        self.assertEqual(
            update_readme.rank_category(category, [repo], rules, cutoff),
            [repo | rules["owner/tool"]],
        )
        self.assertEqual(
            update_readme.rank_category("MLOps & Data Engineering", [repo], rules, cutoff), []
        )
        self.assertEqual(
            update_readme.rank_category(category, [repo | {"archived": True}], rules, cutoff), []
        )

    def test_weekly_gains_compare_shared_projects_once_and_separate_additions(self):
        today = datetime(2026, 1, 2).date()
        history = {
            "2025-12-25": {"owner/alpha": 1},
            "2025-12-26": {
                "owner/alpha": 100, "owner/beta": 300, "owner/falling": 600,
                "owner/same": 500, "owner/missing": 999,
            },
        }
        alpha = repository("Owner/Alpha") | {"stargazers_count": 1200}
        beta = repository("owner/beta") | {"stargazers_count": 1400}
        now = {
            "First": [beta, alpha, repository("owner/same"), repository("owner/falling")],
            "Second": [
                repository("owner/alpha") | {"stargazers_count": 1200},
                repository("owner/new") | {"description": "Read A | B\nfrom a file."},
            ],
        }
        lines = update_readme.weekly_discovery(now, history, today)
        gains, additions = "\n".join(lines).split("### New to the list")
        self.assertIn("7-day gain", gains)
        self.assertEqual(gains.count("+1,100"), 2)
        self.assertLess(gains.index("Owner/Alpha"), gains.index("owner/beta"))
        self.assertNotIn("owner/new", gains)
        self.assertIn("owner/new", additions)
        self.assertIn("[Second](#second)", additions)
        self.assertNotIn("<details>", additions)
        self.assertIn(r"Read A \| B from a file.", additions)
        for name in ("owner/missing", "owner/same", "owner/falling", "owner/alpha"):
            self.assertNotIn(name, gains + additions)
        self.assertEqual(len(history["2026-01-02"]), 5)

    def test_weekly_previews_diversify_independently_and_list_all_additions_by_category(self):
        today = datetime(2026, 1, 2).date()
        previous = {}
        current = {"Datasets & Training Data": [], "Agents": [], "Vision": []}
        for i, category in enumerate(["Datasets & Training Data"] * 4 + ["Agents"] * 2 + ["Vision"]):
            previous[f"old/p{i}"] = 100 + i  # All have 500 stars now.
            current[category].extend([
                repository(f"old/p{i}"),
                repository(f"new/p{i}") | {"stargazers_count": 200 + i},
            ])
        current["Vision"].append(repository("NEW/p0"))  # Count the first listing only.
        current["Agents"][-1]["description"] = "Look up A | B\n</details>"
        lines = update_readme.weekly_discovery(current, {"2025-12-26": previous}, today)
        previews, full = "\n".join(lines).split("<details>")
        gains, additions = previews.split("### New to the list")
        for i in range(7):
            with self.subTest(project=i):
                selected = i in (0, 1, 4, 5, 6)
                self.assertEqual(f"[old/p{i}]" in gains, selected)
                self.assertEqual(f"[new/p{i}]" in additions, selected)
                self.assertEqual(full.count(f"[new/p{i}]"), 1)
        self.assertIn("Showing 5 of 7", additions)
        self.assertIn("[Datasets & Training Data](#datasets--training-data)", additions)
        self.assertIn("Browse all 7", full)
        self.assertNotIn("NEW/p0", full)
        self.assertNotIn("[old/", full)
        self.assertIn(r"Look up A \| B &lt;/details&gt;", full)
        self.assertEqual(full.count("</details>"), 1)
        self.assertLess(full.index("[new/p5]"), full.index("[new/p0]"))
        self.assertLess(full.index("[new/p0]"), full.index("[new/p3]"))

    def test_weekly_backfill_preserves_rank_and_breaks_ties_by_name(self):
        current = {
            "First": [repository(f"owner/{name}") for name in ("e", "d", "c", "b", "a")],
            "Second": [repository("owner/f") | {"stargazers_count": 600}],
        }
        lines = update_readme.weekly_discovery(
            current, {"2025-12-26": {"owner/previous": 100}}, datetime(2026, 1, 2).date()
        )
        preview = lines[:lines.index("<details>")]
        self.assertEqual(
            [line.split("]")[0].removeprefix("| [") for line in preview if line.startswith("| [")],
            [f"owner/{name}" for name in "abcdf"],
        )

    def test_missing_snapshot_reports_actual_interval_and_ages_out(self):
        today = datetime(2026, 1, 12).date()
        current = {"First": [repository("owner/tool")]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "weekly_history.json"
            path.write_text(json.dumps({
                "2026-01-02": {"owner/tool": 10},
                "2026-01-04": {"Owner/Tool": 100},
                "2026-01-06": {"owner/tool": 150},
            }), encoding="utf-8")
            history = update_readme.load_history(path, today)
        self.assertNotIn("2026-01-02", history)
        self.assertEqual(history["2026-01-04"], {"Owner/Tool": 100})
        weekly = "\n".join(update_readme.weekly_discovery(current, history, today))
        self.assertIn("8-day gain", weekly)
        self.assertIn("+400", weekly)
        del history["2026-01-04"]
        self.assertEqual(update_readme.weekly_discovery(current, history, today), [])
        self.assertEqual(history["2026-01-12"], {"owner/tool": 500})


class GenerateMarkdownTests(unittest.TestCase):
    def test_contents_uses_github_heading_fragments(self):
        expected_fragments = {
            "Large Language Models (LLMs)": "large-language-models-llms",
            "Computer Vision": "computer-vision",
            "Audio & Speech Processing": "audio--speech-processing",
            "Generative Art & Video": "generative-art--video",
            "AI Agents & Frameworks": "ai-agents--frameworks",
            "MCP Clients, Servers & SDKs": "mcp-clients-servers--sdks",
            "RAG & Vector Systems": "rag--vector-systems",
            "LLM Fine-Tuning & Post-Training": "llm-fine-tuning--post-training",
            "Synthetic Data & Annotation": "synthetic-data--annotation",
            "LLM Evaluation": "llm-evaluation",
            "LLM Observability": "llm-observability",
            "LLM Guardrails & Safety Testing": "llm-guardrails--safety-testing",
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
