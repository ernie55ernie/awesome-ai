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

Use `URL | Category` in `data/seed_sources.txt` to submit a seed to an existing category. Categorized seeds are refreshed on each run and share the eligibility rules, ranking, and ten-entry cap with search results.

## Reviewed exceptions

Propose an exception in a pull request with the repository URL, category, and reason for inclusion. For a notable inactive project, link to the last release or maintenance activity and explain its continued value. For a custom license, link to the published terms and describe the permissions and restrictions that support inclusion.

A maintainer reviews the evidence and records the repository, rationale, evidence links, and approval PR in this section. Approved exceptions are tracked here as a manual list. The generated README applies the automatic activity and license criteria above.

## Output format

Generate a clean `README.md` in Awesome List style, grouped by the scope topics above. Each item should list its name, description, primary language, stars, forks, last push date, and license.
