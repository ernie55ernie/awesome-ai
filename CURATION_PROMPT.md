# Awesome AI Curation Prompt

You are maintaining a GitHub repository called `awesome-ai`.

Goal:
Build and maintain a high-quality Awesome List of Artificial Intelligence research, frameworks, and datasets, starting from GitHub repositories.

Scope:
Include resources related to:
- Large Language Models (LLMs)
- Computer Vision
- Audio & Speech Processing
- Generative Art & Video
- AI Agents & Frameworks
- MCP Clients, Servers & SDKs
- RAG & Vector Systems
- LLM Fine-Tuning & Post-Training
- Synthetic Data & Annotation
- LLM Evaluation
- LLM Observability
- LLM Guardrails & Safety Testing
- MLOps & Data Engineering
- Datasets & Training Data
- Reinforcement Learning
- Machine Learning Frameworks (PyTorch, JAX, etc.)
- Ethics, Safety & Alignment
- Edge AI & Quantization

Exclude:
- Low-quality toy projects or basic tutorials
- Abandoned repos with no clear research or production value
- Repositories that are just thin wrappers over OpenAI's API
- Projects with unclear licensing
- Duplicate forks unless the fork is substantially more maintained

Quality criteria:
For each candidate repo, evaluate:
1. Relevance to advanced AI research or engineering
2. Code quality
3. Documentation quality
4. Community signal and activity. Automatic entries must be unarchived and have at least 100 stars. Search queries may set a higher threshold. A candidate's GitHub `pushed_at` timestamp must include a timezone and be at or after the cutoff of 365 days before the refresh starts in UTC.
5. Reproducibility: examples, notebooks, datasets, papers
6. License clarity. Automatic entries require a GitHub-detected `license.spdx_id`. Treat missing or blank values and placeholders such as `N/A`, `NOASSERTION`, `NONE`, `OTHER`, and `UNKNOWN` as unverified.

## Suggest a project or correct a listing

See the [contribution guide](CONTRIBUTING.md) for the suggestion form and submission examples. The daily updater regenerates the README. Send corrections in a pull request against the following source files so they survive refreshes.

- Use `URL | Category` in [seed_sources.txt](data/seed_sources.txt) to nominate a project for automatic ranking in an existing category. A URL alone fills the cache. Categorized and reviewed lookups take priority over cache-only metadata.
- Use [curated.json](data/curated.json) for editorial decisions. Key entries by GitHub `owner/repository`. Give a reviewed project one exact `category` and a short `description` explaining what someone can do with it. An `exclude_from` list blocks an irrelevant match in specific categories.

```json
{
  "ollama/ollama": {
    "category": "Large Language Models (LLMs)",
    "description": "Download and run local language models from the command line or call them through a local HTTP API."
  },
  "Huanshere/VideoLingo": {
    "exclude_from": ["Ethics, Safety & Alignment"]
  }
}
```

The updater refreshes reviewed projects directly from GitHub. It applies the public visibility, activity, archive and star requirements to all projects. Each category has ten slots. Eligible reviewed projects rank first, followed by other candidates. Within each group, projects rank by stars, with repository name as the tiebreaker.

The updater collects all nominations before ranking. If several searches return the same project, its last search result supplies the metadata for every category, the cache and weekly history. The direct lookup rules for reviewed entries and redirected seeds still take priority.

For automatic search results and categorized seeds, the following categories require evidence in the GitHub description before ranking. A reviewed project uses its assigned category and description instead.

| Category | Examples of relevant work |
| --- | --- |
| AI Agents & Frameworks | Build or orchestrate agents, run a coding agent |
| MCP Clients, Servers & SDKs | Implement a Model Context Protocol client or server, or provide an SDK for building them |
| RAG & Vector Systems | Retrieve context for generation, store or search embeddings |
| LLM Fine-Tuning & Post-Training | Fine-tune language models or provide a framework for LLM post-training |
| Synthetic Data & Annotation | Generate synthetic examples or provide tools for labeling training data |
| LLM Evaluation | Score generated answers, benchmark language models or test RAG pipelines |
| LLM Observability | Trace model and tool calls or monitor LLM applications over time |
| LLM Guardrails & Safety Testing | Apply runtime checks to model inputs, outputs or actions, or test model safeguards offline |
| MLOps & Data Engineering | Track experiments, serve models, schedule data pipelines |
| Edge AI & Quantization | Run inference on devices, quantize models |
| Datasets & Training Data | Publish a dataset or corpus |
| Ethics, Safety & Alignment | Evaluate model safety, detect prompt injections |

Run `python -m unittest discover -s tests -b` from the repository root after installing `requirements-dev.txt`. Each pull request runs the same offline tests, including checks on the suggestion form, curation entries, seed URLs and categories, redirects, the public repository cache and weekly snapshots.

Cache keys in [github_repos.json](data/github_repos.json) must be unique regardless of capitalization. Distinct aliases can share a destination. If case variants in a local cache point to different projects, the updater stops before making any GitHub requests.

If GitHub returns too little information to determine a reviewed project's eligibility, the updater stops and keeps the last published files. Archived projects drop out of the published list. A direct lookup or redirect that reports `private: true` or a `visibility` of `private` or `internal` excludes the repository for that refresh. Either field is sufficient even if the other is missing or another lookup reports the repository as public. If that response lacks a valid repository name, the updater excludes the requested name and follows any saved redirects to exclude the destination as well.

When GitHub redirects a seed, category exclusions under both the old and current names apply to the project. The updater records public redirects for active seeds in [seed_redirects.json](data/seed_redirects.json). If an optional seed lookup fails, the updater keeps its last known redirect for exclusions and weekly comparisons, even when another seed points to that name. A successful direct lookup can replace the mapping. Removing the seed or confirming a private or internal destination clears it. Cached metadata alone cannot qualify a project for ranking.

If separate lookups catch different stages of a move, the updater ranks the final public repository in each eligible category suggested by those seeds. The updater saves only the final destination for each active seed. If any intermediate name is private or internal, the updater excludes the final repository and all aliases that lead to it for that refresh.

When the old and current names are both categorized seeds, a successful direct lookup of the current name supplies the metadata for both nominations and any matching search results. Search can still suggest additional categories. If several categorized seeds redirect to the same project without a direct lookup, the updater prefers a response with complete eligibility information over a partial response, regardless of seed order. When those fields are equally complete, it prefers a nonblank description for category relevance checks.

After several moves, the updater follows cached redirects through intermediate names even if those names have left the seed list. If the cached path and fresh lookups lead to the same final project, those names still count for category exclusions and weekly comparisons during that refresh. This also applies when the previous destination moves again. A conflicting lookup supersedes the old path.

If redirects form a loop, the updater clears the loop and any aliases leading into it. It ignores search results for those names during that refresh so it can retry the active URLs on the next run.

The updater checks visibility across all seed lookups before reporting a reviewed project's new name. Retry and failure messages omit repository names while visibility is unknown. If the final destination is public, update the project's entry in `curated.json` before the refresh can proceed. For a private or internal destination, the updater clears every name on the confirmed path from the cache, including intermediate names. It ignores stale search results for those names and keeps the destination out of the logs.

## Tags and comparisons

Reviewed entries in [curated.json](data/curated.json) can include two optional fields. Neither field affects eligibility, ranking or weekly star counts.

- `tags` lists one to four distinct labels for tasks, capabilities or deployment contexts. Reuse existing labels such as `Local`, `Inference`, `GPU` and `Vector search`. Use up to 24 characters per tag, with letters and digits separated by single spaces or hyphens. CI treats `GPU` and `gpu` as duplicates. A tag such as `Production` describes a use case and carries no guarantee of reliability.
- `comparison` adds a row with three shared plain-text fields. Use `name` for the display name (32 characters), `use_case` for a goal (90 characters) and `first_test` for a repeatable experiment (140 characters). Only MCP rows also require `connection` (80 characters) for the transport and deployment, such as `Local stdio or hosted Streamable HTTP`. These are maximum lengths. The generator links the name to the repository. Ordinary punctuation such as ampersands, colons and dashes is welcome. Keep Markdown, URLs, vertical bars, line breaks and benchmark claims out of the cells.

| Comparison | Eligible category | What to compare |
| --- | --- | --- |
| Inference runtimes | Large Language Models (LLMs) | Hardware constraints, request load or input types |
| Agent frameworks | AI Agents & Frameworks | Tool calls, roles or approval steps |
| MCP tools | MCP Clients, Servers & SDKs | Client, server or SDK role, supported transports and where the server runs |
| Vector databases | RAG & Vector Systems | Retrieval setup or filtering needs |
| Fine-tuning frameworks | LLM Fine-Tuning & Post-Training | Adapter memory use, training configuration or preference pairs |
| Synthetic data and annotation tools | Synthetic Data & Annotation | Example generation, label review or export formats |
| Evaluation tools | LLM Evaluation | Reference labels, response relevance or faithfulness to retrieved context |
| Tracing and monitoring | LLM Observability | Instrumentation, trace inspection or changes across batches |
| Guardrails and safety tests | LLM Guardrails & Safety Testing | Format checks, tool permissions or offline safety reports |

Choose one primary category for each reviewed project. Use LLM Fine-Tuning & Post-Training for tools that adapt language models, Reinforcement Learning for general RL algorithms and environments, and MLOps & Data Engineering for training infrastructure. List a released language model under Large Language Models (LLMs) and a fixed corpus under Datasets & Training Data. Reserve Synthetic Data & Annotation for tools that create or label examples.

For MCP, look for an explicit client, server or SDK implementation. Compatibility claims, directories and benchmarks alone do not qualify. Use the reviewed path for a specialized client such as Inspector when the upstream description only mentions testing. Link to the transport documentation and give readers a small, reproducible check using public or fictional data.

For training comparisons, identify the inputs, what changes between runs and what to measure. Check that the model and dataset terms permit the proposed use. Keep held-out cases separate from generated examples and training inputs.

Keep broad fairness or alignment work under Ethics, Safety & Alignment. For evaluation, observability and guardrails, name the capability that applies to a language model, agent or RAG pipeline. Distinguish instrumentation from a trace viewer and offline testing from enforcement during a live request.

Use the comparison field only for tools that fit the table. Each table follows the published category order and appears when at least two ranked projects have rows. The [contribution guide](CONTRIBUTING.md#correct-a-listing-or-propose-a-reviewed-entry) shows a complete example.

## Reviewed exceptions

Propose an exception in a pull request with the repository URL, category, and reason for inclusion. For a notable inactive project, link to the last release or maintenance activity and explain its continued value. For a custom license, link to the published terms and describe the permissions and restrictions that support inclusion.

A maintainer reviews the evidence and records the repository, rationale, evidence links and approval PR here. For a verified license that GitHub cannot identify, include a `license_url` linking to the license file in the reviewed repository. The catalog links directly to the terms. Inactive exceptions stay on this manual list because the generated catalog applies the activity cutoff.

- PyTorch provides neural network training and deployment tools. GitHub reports `NOASSERTION` for its combined license file. The [published terms](https://github.com/pytorch/pytorch/blob/main/LICENSE) permit source and binary redistribution subject to conditions including retention of copyright notices and disclaimers.
- Langfuse traces LLM requests. Its [license](https://github.com/langfuse/langfuse/blob/main/LICENSE) applies MIT terms to the core with separate terms for enterprise code and third-party components.
- Arize Phoenix supports trace inspection and experiments. Its [Elastic License 2.0](https://github.com/Arize-ai/phoenix/blob/main/LICENSE) permits self-hosting and modification but restricts offering substantial functionality as a hosted or managed service to third parties.
- NeMo Guardrails checks model interactions and tool calls. Its [license file](https://github.com/NVIDIA-NeMo/Guardrails/blob/develop/LICENSE.md) declares Apache-2.0, including notice requirements for redistribution.
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector/blob/main/LICENSE), the [reference servers](https://github.com/modelcontextprotocol/servers/blob/main/LICENSE) and the [TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk/blob/main/LICENSE) let readers test, run and build MCP implementations. GitHub reports `NOASSERTION` during their license transition. New code and specification contributions and code relicensed with consent use Apache-2.0. Earlier MIT contributions without consent remain MIT. Redistribution requires retaining the applicable licenses and notices and marking changes to Apache-2.0 files. Other documentation contributions use CC BY 4.0 and require attribution and disclosure of changes.

## Weekly discovery

Each successful refresh records the star counts of the published projects in [weekly_history.json](data/weekly_history.json), once per repository and UTC date. If a refresh crosses midnight, the README, history retention and weekly comparison use the UTC date at publication. The activity cutoff stays fixed at the start of the refresh. Rerunning on the same day replaces that day's snapshot. The initial snapshots use the last published README for each available date in Git history.

If the history file repeats a date or lists a repository twice in one snapshot, the updater stops before fetching data and leaves the published files unchanged. Repository names are case-insensitive within each snapshot. Their capitalization can change between dates.

The comparison uses the list from seven days earlier. If that day is missing, the updater checks eight and then nine days earlier and shows the actual interval. It omits the comparison until a nonempty baseline is available. Snapshots older than nine days expire.

When GitHub redirects a seed after a rename or transfer, the updater ignores search results under the old name and matches both names for the weekly comparison. If the earlier snapshot lists both names, the current name's star count takes precedence. Earlier snapshots keep the names originally published.

- **Biggest star gains** ranks positive increases among projects present on both dates.
- **New to the list** ranks projects absent on the earlier date, starting with the fewest stars. These can include returning projects and newly reviewed entries. If there are more than five, expand the full table to browse every addition by category.

Each preview independently selects up to five projects, taking the first two per category in rank order. If slots remain, the next highest-ranked projects fill them regardless of category. Repository names break ties. A cross-listed project appears once under its first catalog category. Follow a category link to compare it with related projects.

## Output format

Generate a clean `README.md` in Awesome List style, grouped by the scope topics above. Each item should list its name, description, primary language, stars, forks, last push date, and license.
