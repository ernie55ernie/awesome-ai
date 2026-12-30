# Contributing to Awesome AI

[Suggest a project](https://github.com/ernie55ernie/awesome-ai/issues/new?template=suggest_repo.yml) without editing any files. Share the GitHub URL, a [catalog category](README.md#contents), a sentence about what someone can do with the project, and a link to its license.

Before submitting, check the catalog, open issues and pull requests for duplicates. If you prefer to open a pull request, choose the change below that fits your suggestion.

## Check eligibility

Look for useful AI research or engineering projects with clear documentation and reproducible examples. The catalog requires a public, unarchived GitHub repository with at least 100 stars and a push in the past 365 days. Automatic entries need a license GitHub identifies with a valid SPDX ID. See [reviewed exceptions](CURATION_PROMPT.md#reviewed-exceptions) for custom licenses and notable inactive projects.

Skip basic tutorials, toy projects and thin API wrappers. Suggest a fork only if it is substantially better maintained than the original. Check the [selection criteria](CURATION_PROMPT.md) for details on category fit.

## Nominate a project for automatic ranking

Add one line to [data/seed_sources.txt](data/seed_sources.txt). Use the public repository URL without a `.git` suffix. Copy the category name exactly, as in this existing entry.

```text
https://github.com/open-mmlab/mmdetection | Computer Vision
```

A URL alone only fills the cache. Each category has ten slots. Eligible reviewed projects rank first, followed by automatic candidates. A nomination puts a project in consideration for the next daily refresh.

### Choose a category for an LLM tool

Pick the task a reader would try first, even if a project supports several.

| Task | Category |
| --- | --- |
| Have an agent plan a task, choose tools or wait for approval | [AI Agents & Frameworks](README.md#ai-agents--frameworks) |
| Connect a client, run a server or implement either side of the Model Context Protocol | [MCP Clients, Servers & SDKs](README.md#mcp-clients-servers--sdks) |
| Train an adapter or use preference pairs to fine-tune a language model | [LLM Fine-Tuning & Post-Training](README.md#llm-fine-tuning--post-training) |
| Generate training examples, label data or review model replies for training | [Synthetic Data & Annotation](README.md#synthetic-data--annotation) |
| Download an existing corpus or benchmark dataset | [Datasets & Training Data](README.md#datasets--training-data) |
| Score answers against references or compare prompt versions on the same cases | [LLM Evaluation](README.md#llm-evaluation) |
| Trace a request, diagnose latency or track response metrics over time | [LLM Observability](README.md#llm-observability) |
| Enforce a rule on input, output or tool use, or test a model’s safeguards before release | [LLM Guardrails & Safety Testing](README.md#llm-guardrails--safety-testing) |

For MCP, describe what the client calls or the server exposes. Keep an agent with optional MCP support under its main task. For an MCP comparison, include a `connection` field such as `Local subprocess over stdio` and link to the transport instructions in the pull request. The [read-only order lookup](examples/mcp-order-lookup/README.md) shows how to test a tool with fictional data.

Keep personal data and live customer traces out of submissions. For a training experiment, reserve evaluation cases before generating examples. Check the labels and remove near-duplicates of the reserved cases. For example, with a fictional 30-day return policy, compare the base and tuned models on the same two held-out orders.

For a safety check, state whether it runs during a request or in a separate test.

## Correct a listing or propose a reviewed entry

Edit [data/curated.json](data/curated.json). Use the current GitHub `owner/repository` name as the key. A redirect from an old name stops the daily refresh for reviewed projects. These two existing entries show the options.

```json
{
  "ollama/ollama": {
    "category": "Large Language Models (LLMs)",
    "description": "Download and run local language models from the command line or call them through a local HTTP API.",
    "tags": ["Local", "Inference"],
    "comparison": {
      "name": "Ollama",
      "use_case": "Run a local chat model from an app",
      "first_test": "Run a prompt in the terminal, then send it to the local chat API."
    }
  },
  "Huanshere/VideoLingo": {
    "exclude_from": ["Ethics, Safety & Alignment"]
  }
}
```

Use `category` and a one-line `description` together for a reviewed listing. Use `exclude_from` alone to block specific mismatches. For example, VideoLingo aligns subtitles, so it should stay out of the AI safety category.

Both `tags` and `comparison` are optional. Reuse tags from similar projects so readers can find related tools across categories. For a comparison, name a concrete task and a first experiment a reader could repeat. Link to the supporting documentation in your pull request. See the [metadata guidelines](CURATION_PROMPT.md#tags-and-comparisons) for supported tables and field limits.

## Validate your pull request

From the repository root, use Python 3.10 to run the same offline tests as CI. No GitHub token is needed.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -b
```

If you run the full updater locally, set `GITHUB_TOKEN` in your environment to avoid GitHub’s [anonymous limit of 60 requests per hour](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api#primary-rate-limit-for-unauthenticated-users). The catalog now needs more than 60 repository lookups. Without a token, the updater can wait once for up to an hour and resume at the interrupted lookup. If it needs another long wait, it stops and keeps the published files intact.

Explain your change in the pull request and link to supporting documentation. Leave `README.md`, `data/github_repos.json`, `data/seed_redirects.json`, and `data/weekly_history.json` to the daily updater. CI rejects README edits unless the same pull request also changes [the generator](scripts/update_readme.py).

CI checks the published README and a temporary preview of every reviewed description, including those outside the top ten. The preview builds comparison tables from the top ten eligible entries in each category using the latest saved public data and GitHub checks for new submissions. Rankings can change at the next daily refresh.

- Relative links in descriptions must resolve from the repository root. CI checks new public HTTP and HTTPS links, including heading anchors. It skips existing external links so an unrelated outage won’t block a submission.
- CI verifies new repositories through the GitHub API. Seeds can follow a rename. Reviewed entries need the current name.
- For a custom license, link directly to the file in the reviewed repository. Directory links and redirects fail validation.
