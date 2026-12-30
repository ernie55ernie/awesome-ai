"""Exercise the MCP catalog with the committed reviews and offline GitHub responses."""

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from html import unescape
from pathlib import Path
from unittest.mock import patch

from cmarkgfm import github_flavored_markdown_to_html

from scripts import update_readme
from tests.test_update_readme import repository


class McpCatalogTests(unittest.TestCase):
    def test_mcp_move_preserves_weekly_history_and_only_compares_ranked_tools(self):
        agents = "AI Agents & Frameworks"
        mcp = "MCP Clients, Servers & SDKs"
        categories = {name: update_readme.CATEGORIES[name] for name in (agents, mcp)}
        sdk = "modelcontextprotocol/python-sdk"
        reviewed = [
            sdk, "modelcontextprotocol/typescript-sdk", "modelcontextprotocol/inspector",
            "modelcontextprotocol/servers",
        ]
        rules = update_readme.load_curation()
        direct = {name: repository(name) for name in reviewed}
        agent = repository("org/agent") | {"description": "Agent framework with MCP support"}
        server = repository("org/calendar") | {"description": "MCP server for calendars"}

        def github_get(path, *, params=None):
            if path == "/search/repositories":
                hits = [agent, direct[sdk]]
                if params["q"].removesuffix(" is:public") in categories[mcp]:
                    hits.append(server)
                return {"items": hits}
            return direct[path.removeprefix("/repos/")]

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        readme = root / "README.md"
        seeds = root / "seed_sources.txt"
        # A nomination under the former category must not duplicate the reviewed SDK.
        seeds.write_text(f"https://github.com/{sdk} | {agents}\n")
        (root / "curated.json").write_text(json.dumps({name: rules[name] for name in reviewed}))
        baseline = datetime.now(timezone.utc).date() - timedelta(days=7)
        history = root / "weekly_history.json"
        history.write_text(json.dumps({baseline.isoformat(): {sdk: 490}}))

        with (
            patch.multiple(
                update_readme, CATEGORIES=categories, DATA_DIR=root, README_PATH=readme,
                DATA_PATH=root / "github_repos.json", SEED_SOURCES_PATH=seeds,
                github_get=github_get,
            ),
            patch.object(update_readme.time, "sleep"),
        ):
            for archived in (False, True):
                with self.subTest(archived=archived):
                    for name in reviewed[1:]:
                        direct[name]["archived"] = archived
                    self.assertEqual(update_readme.main(), 0)
                    guide, catalog = readme.read_text().split("## Contents")
                    comparisons, weekly = guide.split("## Weekly discovery")
                    agent_rows, mcp_rows = catalog.split(f"## {mcp}\n")

                    link = f"[{mcp}](#mcp-clients-servers--sdks)"
                    self.assertIn(link, catalog)
                    self.assertIn(f"| {link} | 500 | +10 |", weekly)
                    self.assertIn("[org/agent]", agent_rows)
                    self.assertNotIn("[org/agent]", mcp_rows)
                    self.assertNotIn(sdk, agent_rows)
                    self.assertEqual(mcp_rows.count(f"[{sdk}]"), 1)
                    self.assertEqual(mcp_rows.count("[org/calendar]"), 1)

                    # The unreviewed calendar server cannot supply a second comparison row.
                    self.assertEqual("[MCP tools](#mcp-tools)" in comparisons, not archived)
                    self.assertEqual("### MCP tools\n" in comparisons, not archived)
                    rendered = unescape(github_flavored_markdown_to_html(comparisons))
                    if not archived:
                        self.assertIn("<th>Transport and deployment</th>", rendered)
                        self.assertIn("examples/mcp-order-lookup/README.md", comparisons)
                    for name in reviewed:
                        self.assertEqual(f"[{name}]" in mcp_rows, name == sdk or not archived)
                        connection = rules[name]["comparison"]["connection"]
                        self.assertEqual(f"<td>{connection}</td>" in rendered, not archived)
                        self.assertEqual(f'href="https://github.com/{name}"' in rendered, not archived)
