#!/usr/bin/env python3
"""
Auto-update README.md for awesome-ai.

Run from the repository root.

    python scripts/update_readme.py

An anonymous refresh can pause once for up to an hour when GitHub's quota
of 60 requests per hour runs out. To avoid that wait, set GITHUB_TOKEN or
copy api_keys.template.json to api_keys.json at the repository root and
replace the GITHUB_TOKEN placeholder in the copy. A nonempty environment
value takes precedence. Git ignores the local api_keys.json file.

The script combines GitHub searches with reviewed entries, ranks the
catalog, and updates README.md and the weekly discovery history.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
import time
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import requests

README_PATH = Path("README.md")
DATA_DIR = Path("data")
DATA_PATH = DATA_DIR / "github_repos.json"
SEED_SOURCES_PATH = Path("data/seed_sources.txt")
CONFIG_PATH = Path("api_keys.json")

def load_config() -> dict[str, str]:
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as exc:
            print(f"Warning: Failed to parse {CONFIG_PATH}: {exc}", file=sys.stderr)
    return {}

CONFIG = load_config()

def get_api_key(service: str) -> str | None:
    token = os.getenv(service)
    if token:
        return token
    return CONFIG.get(service)

GITHUB_API = "https://api.github.com"
GITHUB_REQUEST_TIMEOUT = 10
GITHUB_MAX_ATTEMPTS = 3
GITHUB_MAX_RETRY_DELAY = 120

GITHUB_REPO_RE = re.compile(
    r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"
)

MCP_CATEGORY = "MCP Clients, Servers & SDKs"

CATEGORIES: dict[str, list[str]] = {
    "Large Language Models (LLMs)": [
        'large language model stars:>500 fork:false archived:false',
        'llm framework stars:>500 fork:false archived:false',
    ],
    "Computer Vision": [
        'computer vision stars:>500 fork:false archived:false',
        'object detection stars:>500 fork:false archived:false',
    ],
    "Audio & Speech Processing": [
        'speech recognition stars:>500 fork:false archived:false',
        'text to speech stars:>500 fork:false archived:false',
    ],
    "Generative Art & Video": [
        'stable diffusion stars:>500 fork:false archived:false',
        'generative video stars:>500 fork:false archived:false',
    ],
    "AI Agents & Frameworks": [
        '"agent framework" in:description stars:>500 fork:false archived:false',
        '"coding agent" in:description stars:>500 fork:false archived:false',
    ],
    MCP_CATEGORY: [
        '"MCP client" in:description stars:>100 fork:false archived:false',
        '"MCP server" in:description stars:>100 fork:false archived:false',
        '"Model Context Protocol" "SDK" in:description stars:>100 fork:false archived:false',
    ],
    "RAG & Vector Systems": [
        '"retrieval-augmented generation" in:description stars:>500 fork:false archived:false',
        'topic:vector-database stars:>500 fork:false archived:false',
    ],
    "LLM Fine-Tuning & Post-Training": [
        'topic:llm-finetuning stars:>100 fork:false archived:false',
        '"fine-tuning" "llm" in:description stars:>100 fork:false archived:false',
        '"llm post-training" in:description stars:>100 fork:false archived:false',
    ],
    "Synthetic Data & Annotation": [
        '"synthetic data" "llm" in:description stars:>100 fork:false archived:false',
        'topic:data-labeling stars:>100 fork:false archived:false',
        '"data annotation" in:description stars:>100 fork:false archived:false',
    ],
    "LLM Evaluation": [
        'topic:llm-evaluation stars:>100 fork:false archived:false',
        '"llm evaluation" in:description stars:>100 fork:false archived:false',
    ],
    "LLM Observability": [
        'topic:llm-observability stars:>100 fork:false archived:false',
        '"llm observability" in:description stars:>100 fork:false archived:false',
    ],
    "LLM Guardrails & Safety Testing": [
        'topic:llm-guardrails stars:>100 fork:false archived:false',
        '"guardrails" "llm" in:description stars:>100 fork:false archived:false',
    ],
    "MLOps & Data Engineering": [
        '"mlops" in:description stars:>500 fork:false archived:false',
        '"model serving" in:description stars:>500 fork:false archived:false',
        '"data pipelines" in:description stars:>500 fork:false archived:false',
    ],
    "Datasets & Training Data": [
        'topic:dataset topic:large-language-models stars:>100 fork:false archived:false',
    ],
    "Reinforcement Learning": [
        'reinforcement learning stars:>500 fork:false archived:false',
    ],
    "Machine Learning Frameworks": [
        '"machine learning framework" in:description stars:>1000 fork:false archived:false',
        '"deep learning framework" in:description stars:>1000 fork:false archived:false',
    ],
    "Ethics, Safety & Alignment": [
        'topic:ai-alignment stars:>100 fork:false archived:false',
        'topic:ai-safety stars:>100 fork:false archived:false',
    ],
    "Edge AI & Quantization": [
        '"quantization" in:description stars:>100 fork:false archived:false',
        'topic:edge-ai stars:>100 fork:false archived:false',
    ]
}

NEGATIVE_KEYWORDS = {
    "get rich",
    "course",
    "tutorial",
    "awesome-",
}

CATEGORY_LIMIT = 10
QUERY_RESULT_LIMIT = 10
WEEKLY_LIMIT = 5
WEEKLY_CATEGORY_LIMIT = 2
WEEKLY_DAYS = 7
MAX_BASELINE_AGE = 9
MIN_STARS = 100
ACTIVITY_WINDOW_DAYS = 365
UNVERIFIED_LICENSE_IDS = {"", "N/A", "NOASSERTION", "NONE", "OTHER", "UNKNOWN"}
REPO_NAME = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")

COMPARISON_TITLES = {
    "Large Language Models (LLMs)": "Inference runtimes",
    "AI Agents & Frameworks": "Agent frameworks",
    MCP_CATEGORY: "MCP tools",
    "RAG & Vector Systems": "Vector databases",
    "LLM Fine-Tuning & Post-Training": "Fine-tuning frameworks",
    "Synthetic Data & Annotation": "Synthetic data and annotation tools",
    "LLM Evaluation": "Evaluation tools",
    "LLM Observability": "Tracing and monitoring",
    "LLM Guardrails & Safety Testing": "Guardrails and safety tests",
}

# Mask the HTTP term before both action and framework checks. Keep modifiers
# such as "user-defined" and "end-user" intact.
HTTP_USER_AGENT = re.compile(r"(?<!-)\b(?:http-)?user(?:-|\s+)agents?\b", re.I)
AGENT_FRAMEWORK_NOUN = r"(?:framework|harness|orchestrator|runtime|sdk|toolkit)"
# Normalize agent compounds for both the accessory and capability checks.
# Leave unrelated hyphens in modifiers such as "on-device" intact.
AGENT_COMPOUND = re.compile(
    r"\b(?:autonomous-|ai-|coding-|multi-)*agent(?:ic)?s?"
    rf"(?:-(?:{AGENT_FRAMEWORK_NOUN}s?|orchestration))?\b", re.I
)
AGENT_ACCESSORY_NOUN = r"(?:extensions?|plug[- ]?ins?|skills?|add[- ]?ons?)"
# Require a relative clause for past tense so "a customized coding agent"
# still describes the agent itself.
AGENT_REFERENCE_VERB = (
    r"(?:(?:extend|monitor|track)(?:s|ing)?|(?:enhanc|customi[sz]|configur|evaluat)(?:es?|ing)"
    r"|equip(?:s|ping)?|(?:that|which)\s+"
    r"(?:extended|monitored|tracked|enhanced|customi[sz]ed|configured|equipped|evaluated))"
)
# A standalone "keep your coding agent up to date" describes the recipient.
# Unlike "benchmark running an agent", "keep running an agent" is a capability.
AGENT_RECIPIENT_VERB = r"(?:giv(?:es?|ing)|stop(?:s|ping)?|prevent(?:s|ing)?|keep(?:s|ing)?)"
AGENT_CONTEXT_PREPOSITION = r"(?:from|on|in|inside|within|against)"
AGENT_REFERENCE_PREPOSITION = rf"(?:for|{AGENT_CONTEXT_PREPOSITION})"
AGENT_NOUN = r"(?:multi[- ])?agent(?:ic)?s?"
AGENT_FRAMEWORK = rf"{AGENT_NOUN}[\s-]+{AGENT_FRAMEWORK_NOUN}s?"
# Keep both targets together in "multi-agent systems and agent frameworks".
AGENT_TARGET = rf"(?:{AGENT_FRAMEWORK}|{AGENT_NOUN}(?:\s+(?:systems?|workflows?))?)"
AUTONOMOUS_AGENT = r"autonomous (?:ai )?agents?"
AGENT_ACTION_VERB = r"(?:build(?:s|ing)?|run(?:s|ning)?|orchestrat(?:es?|ing))"
AGENT_TEST_ROOT = r"(?:test|benchmark)"
AGENT_TEST_VERB = rf"{AGENT_TEST_ROOT}(?:s|ing)?"
AGENT_PROVISION_VERB = r"(?:includes?|provides?|offers?|features?|ships?)"
AGENT_CONJUNCTION = r"(?:and|or|&)\s+"
AGENT_LIST_SEPARATOR = rf"(?:\s*,\s*(?:{AGENT_CONJUNCTION})?|\s+{AGENT_CONJUNCTION})"
# Only verbs can share the target in "build, deploy, and test agents".
# A separate object in "build dashboards and test agents" ends the list.
AGENT_SHARED_VERB = (
    rf"(?:{AGENT_ACTION_VERB}|{AGENT_REFERENCE_VERB}|{AGENT_RECIPIENT_VERB}|"
    rf"{AGENT_TEST_VERB}|deploy(?:s|ing)?)"
)
AGENT_COORDINATED_ACTION = re.compile(
    rf"\b(?P<action>{AGENT_ACTION_VERB})"
    rf"(?:{AGENT_LIST_SEPARATOR}{AGENT_SHARED_VERB})+"
    # Keep the conjunction but drop the Oxford comma before any remaining verb.
    rf"(?:\s*,\s*(?={AGENT_CONJUNCTION})|\s+)",
    re.I,
)
# Actions and references both stop at a new predicate or preposition.
# Only block whole words so "on-device" remains a valid modifier.
AGENT_PREDICATE = rf"(?:{AGENT_ACTION_VERB}|{AGENT_REFERENCE_VERB}|{AGENT_PROVISION_VERB})"
AGENT_MODIFIER = (
    rf"(?!(?:{AGENT_PREDICATE}|{AGENT_REFERENCE_PREPOSITION}|by|to|of|with|and|or|"
    rf"tools?|{AGENT_ACCESSORY_NOUN})[\s,])\w[\w-]*"
)
AGENT_MODIFIER_TERM = rf"(?:{AGENT_MODIFIER}(?:{AGENT_LIST_SEPARATOR}|\s+))"
AGENT_REFERENCED_TARGET = rf"{AGENT_MODIFIER_TERM}{{0,5}}?{AGENT_TARGET}\b"
AGENT_NEXT_TARGET = rf"(?:{AGENT_LIST_SEPARATOR}{AGENT_REFERENCED_TARGET})"
# In "give teams using an agent framework feedback", the teams already use
# the framework. Stop at a new article, as in "give teams using VS Code a coding agent".
AGENT_RECIPIENT_CONTEXT = re.compile(
    rf"\b(?P<recipient>giv(?:es?|ing)(?:\s+{AGENT_MODIFIER}){{1,4}}?)\s+using\s+"
    rf"(?:an?\s+)?(?:(?!an?\s){AGENT_MODIFIER}\s+){{0,5}}?{AGENT_TARGET}\b"
    rf"{AGENT_NEXT_TARGET}*", re.I
)
# The article in "give your team a coding agent" starts the item provided.
# Without an article, require a clear recipient to distinguish "give developers
# coding agents" from "give your coding agents context".
AGENT_GIVEN_TO_USER = re.compile(
    rf"\bgiv(?:es?|ing)\s+(?:(?!{AGENT_NOUN}\b){AGENT_MODIFIER}\s+){{0,3}}?"
    rf"(?!{AGENT_NOUN}\b)(?:{AGENT_MODIFIER}\s+an?|you|us|them|everyone|"
    rf"teams?|developers?|engineers?|users?)\s+(?={AGENT_REFERENCED_TARGET})", re.I
)
# Only skip accessory labels. Arbitrary words here would also mask actual
# capabilities such as "a coding agent calls tools" or "supports IDE plugins".
AGENT_ACCESSORY_LABEL = (
    r"(?:ide|editor|browser|terminal|cli|desktop|web|vs[- ]?code|jetbrains|"
    r"vim|neovim|custom|integration|debugging|security)"
)
AGENT_COMPATIBILITY = (
    r"(?:for\s+use|compatible|integrat(?:es?|ed|ing|ions?)|work(?:s|ing)?)\s+with"
)
AGENT_EVALUATION_LABEL = rf"(?:{AGENT_TEST_VERB}|monitoring|tracking|evaluations?)"
AGENT_EVALUATION_TOOL = (
    rf"{AGENT_EVALUATION_LABEL}[\s-]+(?:tools?|suites?|dashboards?|frameworks?|harness(?:es)?)"
)
# A preposition in "coding agent benchmarks for Python" introduces a qualifier.
# A direct object in "a coding agent benchmarks models" makes it a verb.
AGENT_EVALUATION_QUALIFIER = rf"(?:{AGENT_REFERENCE_PREPOSITION}|of|with|by)"
AGENT_EVALUATION_ITEM = rf"(?:{AGENT_EVALUATION_LABEL}|monitors)"
AGENT_NEXT_EVALUATION = rf"(?:{AGENT_LIST_SEPARATOR}{AGENT_EVALUATION_ITEM}\b)"
AGENT_EVALUATION_NOUN = (
    rf"(?:{AGENT_EVALUATION_TOOL}|(?<!agents\s){AGENT_TEST_ROOT}"
    rf"|monitor|trackers?|evaluations?|dashboards?"
    # Check the whole list because "tests and benchmarks" can still take a
    # direct object, including when the separator is a comma or "&".
    rf"|{AGENT_EVALUATION_ITEM}{AGENT_NEXT_EVALUATION}*(?!{AGENT_NEXT_EVALUATION})"
    rf"(?=\s*(?:$|[^\w\s]|{AGENT_EVALUATION_QUALIFIER}\s)))"
)
AGENT_EVALUATION = (
    rf"(?:against|(?:{AGENT_EVALUATION_TOOL}|{AGENT_EVALUATION_LABEL})"
    rf"\s+(?:for|on|from|of)|(?:for|to|that|which)\s+{AGENT_TEST_VERB})"
)
AGENT_CLAUSE_START = r"(?:^|[^\w\s])\s*"
# A verb ending in "s" or followed by a determiner can follow a subject.
# Keep "test" as a modifier in "build test agents".
AGENT_TEST_CLAUSE = (
    rf"(?:(?:{AGENT_CLAUSE_START}|\b{AGENT_CONJUNCTION}){AGENT_TEST_VERB}"
    rf"|\b{AGENT_TEST_ROOT}(?:s|(?=\s+(?:an?|the|your|our|any)\s)))"
)
AGENT_INDIRECT_ACTION = (
    rf"(?:{AGENT_TEST_CLAUSE}|\b(?:{AGENT_COMPATIBILITY}|{AGENT_EVALUATION}|{AGENT_REFERENCE_VERB}))"
    # An evaluation may target a property, as in "benchmark the performance of".
    rf"(?:\s+(?:{AGENT_MODIFIER}\s+){{1,3}}of)?"
    rf"(?:\s+{AGENT_ACTION_VERB})?"
)
# Match the whole phrase "agent skills that give your coding agent context"
# before the shorter "agent skills" can leave the second agent unmasked.
AGENT_ACCESSORY_OWNER = (
    rf"{AGENT_TARGET}(?:['’]s?)?[\s-]+(?:{AGENT_ACCESSORY_LABEL}[\s-]+){{0,2}}"
)
AGENT_ACCESSORY_PREFIX = (
    rf"(?:{AGENT_ACCESSORY_OWNER})?{AGENT_ACCESSORY_NOUN}\s+"
    r"(?:for|with\s+support\s+for|(?:(?:that|which|to)\s+)?"
    rf"(?:support(?:s|ing)?|{AGENT_RECIPIENT_VERB}))"
)
AGENT_ACCESSORY = re.compile(
    rf"(?:\b{AGENT_ACCESSORY_PREFIX}|\b{AGENT_RECIPIENT_VERB}|{AGENT_INDIRECT_ACTION})\s+"
    rf"{AGENT_REFERENCED_TARGET}{AGENT_NEXT_TARGET}*|"
    rf"\b{AGENT_ACCESSORY_OWNER}(?:tools?|{AGENT_ACCESSORY_NOUN}|{AGENT_EVALUATION_NOUN})\b", re.I
)
# Limit "of" to groups and quantities so "run tests of agents" stays excluded.
AGENT_GROUP = (
    r"(?:(?:team|group|swarm|fleet|pool|network|cluster|ensemble|pair|set)s?"
    r"|dozens|hundreds|thousands|millions)"
)
# Allow conjunctions before modifiers ("voice and vision") and paired
# verbs ("build and deploy") without crossing "tools" or "for".
# "Agentic" needs a framework noun, since it can also describe workflows.
AGENT_ACTION = re.compile(
    rf"\b{AGENT_ACTION_VERB}\s+(?:{AGENT_CONJUNCTION})?"
    r"(?:(?:an?|the|your|multiple)\s+)?"
    rf"(?:(?:{AGENT_MODIFIER}\s+){{0,2}}{AGENT_GROUP}\s+of\s+)?"
    rf"{AGENT_MODIFIER_TERM}{{0,4}}(?:{AGENT_FRAMEWORK}|agents?)\b", re.I
)
# A framework for multi-agent workflows still qualifies when it lists
# additional targets. Check this before removing references introduced by "for".
AGENT_WORKFLOW_FRAMEWORK = re.compile(
    rf"\b{AGENT_FRAMEWORK_NOUN}s?\s+for\s+{AGENT_MODIFIER_TERM}{{0,5}}?"
    r"multi[- ]agents?\s+(?:workflows?|systems?)\b", re.I
)
AGENT_REFERENCE = re.compile(
    # Start at "tools" so the single-target branch cannot consume only the
    # first item of "tools for multi-agent workflows and an agent framework".
    rf"\b(?:(?:{AGENT_REFERENCE_PREPOSITION}|tools?\s+for)\s+"
    rf"{AGENT_REFERENCED_TARGET}{AGENT_NEXT_TARGET}+|"
    rf"(?:{AGENT_CONTEXT_PREPOSITION}|tools?\s+for)\s+{AGENT_MODIFIER_TERM}{{0,5}}?multi[- ]agents?\b|"
    rf"(?P<prefix>{AGENT_REFERENCE_PREPOSITION}\s+(?:{AGENT_MODIFIER}\s+){{0,4}}?)"
    rf"(?:coding agents?|{AUTONOMOUS_AGENT}|{AGENT_FRAMEWORK})\b)", re.I
)

# Split introductions to a new capability here. Check verbs against the
# actual match below, since "labels" can also be part of a dataset's contents.
TRAINING_SEPARATOR = r"(?:,\s*|\b(?:and|but|as well(?: as)?) )"
TRAINING_CLAUSE = re.compile(
    rf"[.!?;\n]+\s*|{TRAINING_SEPARATOR}(?:also )?"
    r"(?=(?:provides?|includes?|offers?|supports?|(?:the )?(?:ability|option) to)\b)", re.I
)
TRAINING_ACTION_START = re.compile(
    r"(?:fine[- ]?tune|post[- ]?train|train|generate|annotate|label|review|rank|rate)(?P<finite>s)?\b", re.I
)
TRAINING_ACTION_LINK = re.compile(rf"{TRAINING_SEPARATOR}(?:also |(?P<then>then ))?$", re.I)
STUDY_NOUN = r"(?:surveys?|benchmarks?|comparisons?)"
DATASET_NOUN = r"(?:data[- ]?sets?|corpus|corpora)"
DATASET_OBJECT = rf"(?:a |the |your )?{DATASET_NOUN}"
TRAINING_INPUT = re.compile(rf"\b(?:load|import|read|process|use)s? {DATASET_OBJECT}\b", re.I)
# An earlier action can supply inputs or measurements for a later one.
TRAINING_PRIOR_STEP = re.compile(
    rf"\b(?:(?:download|explore)s? {DATASET_OBJECT} (?:of|for)|"
    r"(?:run|execute|use)s? (?:a |the )?benchmarks?)\b", re.I
)
# Keep purposes across lists, as in "a benchmark to train, test and fine-tune LLMs".
TRAINING_REFERENCE = re.compile(
    rf"\b(?:{DATASET_NOUN} (?:(?:used|designed) )?(?:to|for|of)|"
    rf"{STUDY_NOUN} to|"
    r"(?:lists?|collections?) of)\b", re.I
)
TRAINING_STUDY_PREFIX = re.compile(
    rf"\b(?:{STUDY_NOUN}|(?:survey|benchmark)ing|compar(?:es?|ing))\b(?! (?:and|or|but) )", re.I
)
# A study title can follow the subject, as in "Annotation tools for NLP: a survey".
# After a comma, distinguish titles from actions like "run benchmarks".
TRAINING_STUDY_SUFFIX = re.compile(
    rf"(?:^\s+|[:(–—-]\s*(?:(?:an?|the) )?(?:[\w-]+ ){{0,2}}){STUDY_NOUN}\b|"
    r",\s*(?:(?:an?|the) (?:[\w-]+ ){0,2}|(?:empirical|systematic|comparative) )?"
    rf"{STUDY_NOUN}\b(?!,| (?:and|or|but) )", re.I
)
LANGUAGE_MODEL = r"(?:llms?|(?:large |small )?language models?)"
TRAINING_TARGET = rf"(?:(?:an?|any|your|\d+\+?) )?(?:open(?:-source)? )?(?:agentic )?{LANGUAGE_MODEL}"
TRAINING_VERB = r"(?:fine[- ]?tune|post[- ]?train)s?"
# Allow a method abbreviation and adjacent verbs sharing a target, but do
# not skip the first object in "fine-tune images and deploy LLMs".
TRAINING_ACTION = (
    rf"{TRAINING_VERB}(?: \([\w/+-]{{1,24}}\))?"
    rf"(?:(?:, |,? (?:and|or) )(?:{TRAINING_VERB}|"
    r"(?:benchmark|build|compare|deploy|evaluate|run|serve|test)s?)){0,2} "
    # A list of model names can end in "or any ... LLM".
    r"(?:(?:(?-i:[A-Z][\w-]*), ){1,3}(?:and|or) )?"
    rf"{TRAINING_TARGET}"
)
ADAPTER_TRAINING = (
    r"train(?:s|ing)? (?:(?:an?|the|your) )?(?:(?:q?lora|low[- ]rank) )?adapters? "
    rf"(?:for|on) {TRAINING_TARGET}"
)
TRAINING_TASK = r"(?:fine[- ]?tuning|post[- ]?training)"
MODEL_TRAINING = (
    rf"(?:{LANGUAGE_MODEL}[- ]{TRAINING_TASK}|{TRAINING_TASK} (?:of |for )?{TRAINING_TARGET})"
)
TOOL_NOUN = r"(?:(?:framework|tool(?:kit)?|platform|pipeline|studio|gui|suite)s?|librar(?:y|ies))"
SYNTHETIC_DATA = r"synthetic (?:training |instruction )?(?:data(?:sets?)?|examples?)"
EXAMPLE_GENERATION = (
    r"generat(?:es?|ing) (?:(?:high[- ]quality|realistic|diverse|domain[- ]specific) ){0,2}"
    rf"(?:{SYNTHETIC_DATA}|training examples)"
)
REPLY_ANNOTATION = (
    r"(?:review(?:s|ing)?|rank(?:s|ing)?|rat(?:es?|ing)|label(?:s|l?ing)?) "
    rf"(?:model|{LANGUAGE_MODEL}) (?:replies|responses|outputs|answers) "
    r"(?:to (?:create|build) preference pairs )?for (?:llm |model )?training"
)
DATA_LABELING = r"(?:data labell?ing(?: and annotation)?|(?:data|multimodal) annotation)"
ML_CONTEXT = r"(?:machine learning|ml|nlp|computer vision|model training)"

# Keep generic benchmarks, infrastructure monitoring and unrelated safety tools
# out of the LLM categories. Require a task tied to a model or AI application.
LLM_TARGET = (
    r"(?:(?:llms?|(?:large )?language models?)"
    r"(?:[- ](?:apps?|applications?|agents?|calls?|outputs?|responses?))?"
    r"|rag(?: (?:pipelines?|systems?|apps?))?|ai agents?)"
)
EVALUATION_VERB = r"(?:evaluat(?:es?|ing)|benchmark(?:s|ing)?|test(?:s|ing)?)"
OBSERVABILITY_VERB = r"(?:(?:trac|observ)(?:es?|ing)|(?:monitor|instrument)(?:s|ing)?)"
# "Evaluate and monitor LLMs" and "monitor and evaluate LLMs" share the same
# object. Only skip adjacent verbs, never an intervening object or sentence.
LLM_SHARED_OBJECT = (
    rf"(?:(?:, |,? (?:and|or) )(?:{EVALUATION_VERB}|{OBSERVABILITY_VERB}|"
    r"(?:compar|optimis|optimiz|improv)(?:es?|ing)|debug(?:s|ging)?)){0,2} "
    rf"(?:your )?{LLM_TARGET}"
)
GUARDRAIL_TERM = rf"(?:{LLM_TARGET}[- ])?guardrails?"
GUARDRAIL_DEFENSE = (
    r"(?:(?:detect|prevent|block)(?:s|ing)?|stop(?:s|ping)?|(?:detection|prevention) of|"
    r"(?:tests?|testing|benchmarks?|detectors?) (?:for|of|against)|"
    # "Test LLM guardrail bypasses" describes a check. "Test without LLM guardrails" does not.
    rf"(?:test|benchmark)(?:s|ing)?(?= {GUARDRAIL_TERM}\b))"
)
GUARDRAIL_REMOVAL = re.compile(
    rf"\b(?P<defense>{GUARDRAIL_DEFENSE} (?:attempts? to |users? from )?)?"
    r"(?:(?:without|no|removal of|bypass(?:es|ing| of)?|disabl(?:e[sd]?|ing)|remov(?:e[sd]?|ing)|"
    r"evad(?:e[sd]?|ing)) (?:(?:all|the|your|any|built-in) ){0,3}"
    rf"{GUARDRAIL_TERM}|{GUARDRAIL_TERM}[- ](?:bypass(?:es|ing)?|removal|"
    r"(?:are )?(?:disabled|removed|bypassed))"
    r"(?P<detection> (?:attempt )?(?:detection|prevention|detectors?|tests?|testing|benchmarks?))?)\b",
    re.I,
)

MCP_NAME = r"(?:mcp(?: \(model context protocol\))?|model context protocol(?: \(mcp\))?)"
MCP_ROLE = r"(?:clients?|servers?|sdks?)"
MCP_IMPLEMENTATION = (
    rf"(?:{MCP_NAME}[- ](?:reference )?{MCP_ROLE}|"
    rf"{MCP_ROLE} for (?:the )?{MCP_NAME}(?: (?:clients?|servers?))?)"
)
MCP_MODIFIER = (
    r"(?:open[- ]source|local|remote|desktop|terminal|cross-platform|lightweight|"
    r"python|typescript|javascript|java|rust|go|c\+\+|c#|php|ruby|swift|kotlin)"
)
MCP_REFERENCE = (
    r"(?:an? |the )?(?:curated )?(?:lists?|director(?:y|ies)|registr(?:y|ies)|"
    r"benchmarks?|comparisons?|collections?|compatibility|surveys?)\b"
)

# Require a description that supports the category for ambiguous search and seed matches.
CATEGORY_SIGNALS = {
    "AI Agents & Frameworks": re.compile(
        # Plural subjects describe the project itself. Mid-sentence mentions
        # such as "give coding agents new skills" need a separate capability.
        rf"{AGENT_CLAUSE_START}(?:(?:open[- ]source|local|autonomous|ai)\s+)*coding agents\b|"
        rf"\b(?:multi[- ]agents?|agent(?:ic)? {AGENT_FRAMEWORK_NOUN}s?|"
        rf"agent orchestration|{AUTONOMOUS_AGENT}|coding agent|"
        rf"{AGENT_PROVISION_VERB}\s+(?:ai(?:\s+coding)?|coding)\s+agents?)\b", re.I
    ),
    MCP_CATEGORY: re.compile(
        # Require a role or an implementation claim. An agent that works
        # with any MCP client, a server directory or a monitor is insufficient.
        rf"(?:^|[.!?;]\s+)\W*"
        rf"(?:(?:\w[\w.-]* is |(?:build|implement|provide|ship)s? )?(?:an? |the )?"
        rf"(?:official (?:[\w.+-]+ )?|[\w.-]+['’]s official )?"
        rf"(?:{MCP_MODIFIER} )*"
        rf"(?:(?:framework|sdk|toolkit) (?:for building|to build) (?:an? )?)?"
        rf"|[^.!?;]{{1,60}}? way to build ){MCP_IMPLEMENTATION}"
        # Check the end of the whole role label, including "clients and servers".
        rf"(?:(?: (?:and|or|&) |/)(?:{MCP_NAME} )?{MCP_ROLE})?"
        rf"(?![,:—-]\s*{MCP_REFERENCE})"
        rf"(?=$|[.,:;!?)—]| (?:for|in|to|that|with|using|over|built|written|which)\b)",
        re.I,
    ),
    "RAG & Vector Systems": re.compile(
        r"\b(?:retrieval[- ]augmented generation|retriev(?:es?|ing) context for generation|"
        r"(?:stor(?:es?|ing)|search(?:es|ing)?) (?:vector )?embeddings?|"
        r"(?:agentic|knowledge|vectorless|(?:reasoning|graph)[- ]based) rag|"
        r"(?:graph[- ]?)?rag (?:engine|framework|pipeline|server|system)s?|"
        r"vector (?:databases?|stores?|(?:similarity )?search|index(?:es)?))\b", re.I
    ),
    "LLM Fine-Tuning & Post-Training": re.compile(
        rf"\b(?:{TRAINING_ACTION}|{ADAPTER_TRAINING}|"
        rf"{LANGUAGE_MODEL} inference\s*(?:/|and)\s*fine[- ]?tun(?:e|ing) optimi[sz]ations?|"
        rf"{LANGUAGE_MODEL}[- ]{TRAINING_TASK} {TOOL_NOUN}|"
        rf"{TRAINING_TASK} {TOOL_NOUN} for {TRAINING_TARGET}|"
        rf"(?:{TOOL_NOUN} for |supports? ){MODEL_TRAINING}|"
        rf"^{MODEL_TRAINING}(?=\.?$| (?:with|using|via|on) ))\b"
        r"(?! (?:quanti[sz]ation|datasets?|benchmarks?)\b)", re.I
    ),
    "Synthetic Data & Annotation": re.compile(
        # Require generation or labeling capability. A fixed synthetic dataset
        # or a survey that mentions data generation alone is insufficient.
        rf"\b(?:{EXAMPLE_GENERATION}|{REPLY_ANNOTATION}|{SYNTHETIC_DATA} generators?|"
        rf"{SYNTHETIC_DATA} generation {TOOL_NOUN}|"
        rf"(?:^|{TOOL_NOUN} for |(?:powered|based|driven) ){SYNTHETIC_DATA} generation"
        r"(?=\.?$| [—-]| (?:for|with|using|via) )|"
        rf"{DATA_LABELING} (?:component )?{TOOL_NOUN}|{TOOL_NOUN} for {DATA_LABELING}|"
        rf"annotation {TOOL_NOUN} for {ML_CONTEXT}|"
        # "Multi-label dataset" describes a corpus. "Label datasets" is an action.
        r"(?:annotat(?:es?|ing)|(?<!-)(?<!multi )(?<!single )(?:(?:auto|pre|re)-)?label(?:s|l?ing)?) "
        rf"(?:training (?:data|examples?)|datasets?|data for {ML_CONTEXT}))\b", re.I
    ),
    "LLM Evaluation": re.compile(
        rf"\b(?:{LLM_TARGET}[- ](?:evals?|evaluations?|benchmarks?|testing)|"
        rf"{EVALUATION_VERB}{LLM_SHARED_OBJECT}|"
        rf"(?:evals?|evaluations?|benchmarks?) (?:for|of) {LLM_TARGET})\b", re.I
    ),
    "LLM Observability": re.compile(
        rf"\b(?:{LLM_TARGET}[- ](?:observability|tracing|monitoring)|"
        rf"{OBSERVABILITY_VERB}{LLM_SHARED_OBJECT}|"
        rf"(?:observability|tracing|instrumentation|monitoring) for (?:your )?{LLM_TARGET})\b", re.I
    ),
    "LLM Guardrails & Safety Testing": re.compile(
        rf"\b(?:{LLM_TARGET}[- ](?:guardrails?|safety (?:checks?|tests?|testing)|"
        r"vulnerability scanners?|red[- ]teaming|prompt injection detection)|"
        rf"(?:guardrails?|safety (?:checks?|tests?|testing)) (?:for|to) {LLM_TARGET}|"
        rf"red[- ]team(?:s|ing)? {LLM_TARGET})\b", re.I
    ),
    "MLOps & Data Engineering": re.compile(
        r"\b(?:mlops|llmops|model (?:serving|deployments?|monitoring|registry)|"
        r"track(?:s|ing)? (?:ml )?experiments?|serv(?:es?|ing) (?:ml )?models?|"
        r"experiment tracking|feature stores?|data (?:pipelines?|ingestion|orchestration|"
        r"observability|versioning|quality)|workflow orchestration|etl)\b", re.I
    ),
    "Edge AI & Quantization": re.compile(
        r"\b(?:quanti[sz](?:ation|e[ds]?|ing)|gguf|gptq|awq|tinyml|mobile inference|"
        r"inference on (?:(?:mobile|embedded|edge) )?devices?|"
        r"on[- ]device (?:ai|ml|inference|models?|llms?)|device[- ]native (?:foundation )?models?|"
        r"(?<!cutting[- ])edge (?:ai|devices?|inference))\b", re.I
    ),
    "Ethics, Safety & Alignment": re.compile(
        r"\b(?:ai safety|evaluat(?:es?|ing) model safety|ai alignment|align(?:ing)? (?:language )?models|"
        r"red[- ]team(?:ing)?|guardrails?|auditing|governance|safety[- ]net|"
        r"prompt injections?|jailbreaks?|fairness|interpretability|trustworthiness)\b", re.I
    ),
    "Datasets & Training Data": re.compile(r"\b(?:datasets?|corpus|corpora|training data)\b", re.I),
}

CATALOG_FIELD_TYPES = {
    "full_name": (str,),
    "name": (str,),
    "html_url": (str,),
    "description": (str, type(None)),
    "language": (str, type(None)),
    "stargazers_count": (int,),
    "forks_count": (int,),
    "pushed_at": (str, type(None)),
    "visibility": (str,),
    "private": (bool,),
    "archived": (bool,),
}


class GitHubRequestError(Exception):
    """A GitHub request did not produce a usable response."""


class GitHubRateLimitError(GitHubRequestError):
    """A GitHub rate limit could not be cleared within the retry budget."""


class AnonymousQuotaReset(GitHubRateLimitError):
    """An anonymous repository lookup must wait for the next hourly window."""

    def __init__(self, delay: float):
        self.delay = delay
        super().__init__(
            f"Anonymous GitHub quota exhausted for {delay:.0f}s. "
            "Set GITHUB_TOKEN for a higher limit."
        )


def github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Awesome-AI-Curator",
    }
    token = get_api_key("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def search_interval(headers: dict[str, str]) -> float:
    # Stay below GitHub's limits of 30 authenticated or 10 anonymous searches per minute.
    return 2.1 if "Authorization" in headers else 6.1


def retry_after_seconds(value: str) -> float | None:
    if value.isdecimal():
        return int(value)
    try:
        retry_at = parsedate_to_datetime(value)
    except (ValueError, OverflowError):
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=dt.timezone.utc)
    return max(0, retry_at.timestamp() - time.time())


def github_rate_limit_delay(
    response: requests.Response, attempt: int, *, anonymous_lookup: bool = False
) -> float | None:
    status = response.status_code
    exhausted = response.headers.get("X-RateLimit-Remaining") == "0"
    retry_after = response.headers.get("Retry-After", "")
    forbidden_due_to_limit = status == 403 and (
        exhausted or retry_after or "rate limit" in response.text.lower()
    )
    if status != 429 and not forbidden_due_to_limit:
        return None

    delay = retry_after_seconds(retry_after)
    reset = response.headers.get("X-RateLimit-Reset", "")
    if exhausted and reset.isdecimal():
        until_reset = int(reset) - time.time()
        delay = max(delay or 0, until_reset)
        # Only a confirmed hourly reset can extend the ordinary retry budget.
        if anonymous_lookup and GITHUB_MAX_RETRY_DELAY < until_reset and delay <= 3600:
            raise AnonymousQuotaReset(delay)
    if delay is None:
        return 60 * 2 ** (attempt - 1)
    return delay


def parse_github_response(response: requests.Response, *, search: bool) -> dict[str, Any]:
    try:
        payload = response.json()
    except ValueError as exc:
        raise GitHubRequestError("invalid JSON response") from exc
    if not isinstance(payload, dict):
        raise GitHubRequestError("expected a JSON object")
    if search:
        if payload.get("incomplete_results") is not False:
            raise GitHubRequestError("search did not return complete results")
        items = payload.get("items")
        if not isinstance(items, list):
            raise GitHubRequestError("invalid repository search results")
    else:
        items = [payload]
    for item in items:
        if not isinstance(item, dict) or not is_valid_repo_name(item.get("full_name")):
            if not search and is_explicitly_nonpublic(payload):
                # The request still identifies the seed to suppress. An invalid
                # destination cannot confirm or replace its saved redirect.
                payload.pop("full_name", None)
                return payload
            raise GitHubRequestError("missing or invalid repository name")
    return payload


def github_get(
    path: str, *, params: dict[str, str | int] | None = None
) -> dict[str, Any]:
    headers = github_headers()
    search = path == "/search/repositories"
    minimum_delay = search_interval(headers) if search else 1

    for attempt in range(1, GITHUB_MAX_ATTEMPTS + 1):
        backoff = minimum_delay * 2 ** (attempt - 1)
        delay: float | None = backoff
        error_type: type[GitHubRequestError] = GitHubRequestError
        try:
            response = requests.get(
                f"{GITHUB_API}{path}",
                headers=headers,
                params=params,
                timeout=GITHUB_REQUEST_TIMEOUT,
            )
            if response.status_code == 200:
                return parse_github_response(response, search=search)
            reason = f"HTTP {response.status_code}"
            rate_limit_delay = github_rate_limit_delay(
                response,
                attempt,
                anonymous_lookup=path.startswith("/repos/") and "Authorization" not in headers,
            )
            if rate_limit_delay is not None:
                error_type = GitHubRateLimitError
                delay = max(backoff, rate_limit_delay)
            elif 500 <= response.status_code < 600:
                retry_after = retry_after_seconds(response.headers.get("Retry-After", ""))
                delay = max(backoff, retry_after or 0)
            else:
                delay = None
        except (
            requests.Timeout,
            requests.ConnectionError,
            requests.exceptions.ChunkedEncodingError,
        ) as exc:
            reason = type(exc).__name__
        except AnonymousQuotaReset:
            raise
        except GitHubRequestError as exc:
            reason = str(exc)

        if delay is None or attempt == GITHUB_MAX_ATTEMPTS:
            break
        if delay > GITHUB_MAX_RETRY_DELAY:
            raise error_type(f"{reason} requires a {delay:.0f}s wait, exceeding the retry limit")
        # A later lookup can identify this repository as private.
        operation = "search" if search else "repository lookup"
        print(f"GitHub {operation} failed ({reason}). Retrying in {delay:.1f}s.", file=sys.stderr)
        time.sleep(delay)

    raise error_type(f"{reason} after {attempt} attempt(s)")


def is_public_repo(repo: object) -> bool:
    return (
        isinstance(repo, dict)
        and repo.get("visibility") == "public"
        and repo.get("private") is False
    )


def is_explicitly_nonpublic(repo: dict[str, Any]) -> bool:
    """Either field can rule out publication even when the other is missing."""
    return repo.get("private") is True or repo.get("visibility") in ("private", "internal")


def catalog_record(repo: dict[str, Any]) -> dict[str, Any]:
    """Keep the fields used to filter, render, and validate a public repository."""
    record = {
        field: repo[field]
        for field, allowed_types in CATALOG_FIELD_TYPES.items()
        if field in repo and type(repo[field]) in allowed_types
    }
    if "full_name" in record:
        record["html_url"] = f"https://github.com/{record['full_name']}"
    license_info = repo.get("license")
    if isinstance(license_info, dict):
        spdx_id = license_info.get("spdx_id")
        if "spdx_id" in license_info and isinstance(spdx_id, (str, type(None))):
            record["license"] = {"spdx_id": spdx_id}
    elif "license" in repo and license_info is None:
        record["license"] = None
    return record


def parse_push_time(pushed_at: object) -> dt.datetime | None:
    if not isinstance(pushed_at, str):
        return None
    try:
        last_push = dt.datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
    except ValueError:
        return None
    return last_push if last_push.tzinfo is not None else None


def eligibility_metadata_error(repo: dict[str, Any]) -> str | None:
    """Distinguish an incomplete public record from a known ineligible project."""
    if repo.get("archived") is True:
        return None

    # catalog_record drops mistyped fields but preserves explicit nulls.
    for field in ("archived", "name", "stargazers_count", "pushed_at", "license"):
        if field not in repo:
            return f"missing or invalid {field}"
    if repo["name"].casefold() != repo["full_name"].rsplit("/", 1)[-1].casefold():
        return "inconsistent repository name"
    if repo["stargazers_count"] < 0:
        return "negative stargazers_count"
    if repo["pushed_at"] is not None and parse_push_time(repo["pushed_at"]) is None:
        return "invalid pushed_at"
    return None


def validate_reviewed_record(repo: dict[str, Any], expected_name: str) -> None:
    if is_explicitly_nonpublic(repo):
        return
    if not is_public_repo(repo):
        raise GitHubRequestError("missing or invalid repository visibility")
    # A second lookup can identify a redirect as private. Resolve moves before
    # reporting a rename or checking metadata against the original name.
    if repo["full_name"].casefold() != expected_name.casefold():
        return
    error = eligibility_metadata_error(repo)
    if error is not None:
        raise GitHubRequestError(error)


def fetch_github_repo_info(owner: str, name: str, *, reviewed: bool = False) -> dict[str, Any] | None:
    """Return public metadata, only the name (if known) for nonpublic results, or None on failure."""
    try:
        repo = catalog_record(github_get(f"/repos/{owner}/{name}"))
        if reviewed:
            validate_reviewed_record(repo, f"{owner}/{name}")
    except GitHubRateLimitError:
        raise
    except GitHubRequestError as exc:
        if reviewed:
            raise GitHubRequestError(f"Could not refresh a reviewed project ({exc})") from exc
        print(f"Skipping optional seed ({exc}).", file=sys.stderr)
        return None
    if is_public_repo(repo):
        return repo
    if is_explicitly_nonpublic(repo):
        return {"full_name": repo.get("full_name")}
    return None


def search_github(query: str, limit: int = QUERY_RESULT_LIMIT) -> list[dict[str, Any]]:
    params = {"q": f"{query} is:public", "sort": "stars", "order": "desc", "per_page": limit}
    results = github_get("/search/repositories", params=params)["items"]
    return [catalog_record(repo) for repo in results if is_public_repo(repo)]


def is_valid_repo_name(name: object) -> bool:
    return (
        isinstance(name, str)
        and REPO_NAME.fullmatch(name) is not None
        and all(part not in {".", ".."} for part in name.split("/"))
    )


def load_local_data() -> dict[str, Any]:
    if DATA_PATH.exists():
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f, object_pairs_hook=unique_json_fields)
            except (json.JSONDecodeError, UnicodeDecodeError):
                return {}
        if isinstance(data, dict):
            # Redirects can reuse a cached record after a failed seed lookup.
            # Its key may be an alias, so it cannot supply a missing full_name.
            return {
                name: catalog_record(repo)
                for name, repo in data.items()
                if is_valid_repo_name(name)
                and is_public_repo(repo)
                and is_valid_repo_name(repo.get("full_name"))
            }
    return {}


def unique_json_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate JSON key: {key}")
        fields[key] = value
    return fields


def load_seed_redirects() -> dict[str, str]:
    """Read the last public destinations independently of cached repository records."""
    path = DATA_DIR / "seed_redirects.json"
    if not path.exists():
        return {}
    stored = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json_fields)
    if not isinstance(stored, dict):
        raise ValueError(f"Expected a mapping of seed names to destinations in {path}")
    redirects = {}
    for name, target in stored.items():
        if not is_valid_repo_name(name) or not is_valid_repo_name(target):
            raise ValueError(f"Invalid repository name in {path}")
        key, destination = name.casefold(), target.casefold()
        if key == destination or key in redirects:
            raise ValueError(f"Invalid or duplicate redirect in {path}")
        redirects[key] = destination
    return redirects


def publish_catalog(
    cache: dict[str, Any],
    history: dict[str, dict[str, int]],
    readme: str,
    seed_redirects: dict[str, str],
) -> None:
    """Stage on each destination filesystem and undo completed replacements on failure."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        DATA_PATH: json.dumps(cache, indent=2),
        DATA_DIR / "seed_redirects.json": json.dumps(
            seed_redirects, sort_keys=True, indent=2
        ) + "\n",
        DATA_DIR / "weekly_history.json": json.dumps(
            history, ensure_ascii=False, sort_keys=True, indent=2
        ) + "\n",
        README_PATH: readme,
    }
    with ExitStack() as cleanup:
        staged = []
        for path, contents in outputs.items():
            directory = Path(cleanup.enter_context(tempfile.TemporaryDirectory(dir=path.parent)))
            pending = directory / path.name
            pending.write_text(contents, encoding="utf-8")
            backup = None
            if path.exists() or path.is_symlink():
                backup = directory / "previous"
                shutil.copy2(path, backup, follow_symlinks=False)
            staged.append((path, pending, backup))

        with ExitStack() as rollback:
            for path, pending, backup in staged:
                pending.replace(path)
                if backup is None:
                    rollback.callback(path.unlink, missing_ok=True)
                else:
                    rollback.callback(backup.replace, path)
            rollback.pop_all()


def is_license_url(name: str, url: object) -> bool:
    if not isinstance(url, str) or any(part in {".", ".."} for part in url.split("/")):
        return False
    # A GitHub blob link needs both a ref and a file in the reviewed repository.
    prefix = f"https://github.com/{name}/blob/"
    if not url.lower().startswith(prefix.lower()):
        return False
    return re.fullmatch(r"[\w.-]+(?:/[\w.-]+)+", url[len(prefix):]) is not None


def comparison_columns(category: str) -> dict[str, tuple[str, int]]:
    """Keep column order, headings and plain-text limits in one place."""
    columns = {"use_case": ("Goal", 90), "name": ("Start with", 32)}
    if category == MCP_CATEGORY:
        columns["connection"] = ("Transport and deployment", 80)
    columns["first_test"] = ("First experiment", 140)
    return columns


def validate_discovery_fields(name: str, rule: dict[str, Any]) -> None:
    if "tags" in rule:
        tags = rule["tags"]
        if (
            not isinstance(tags, list) or not 1 <= len(tags) <= 4
            or any(
                not isinstance(tag, str) or len(tag) > 24
                or not re.fullmatch(r"[A-Za-z0-9]+(?:[ -][A-Za-z0-9]+)*", tag)
                for tag in tags
            )
            or len({tag.casefold() for tag in tags}) != len(tags)
        ):
            raise ValueError(f"Expected one to four distinct short tags for {name}")

    if "comparison" not in rule:
        return
    row = rule["comparison"]
    columns = comparison_columns(rule["category"])
    if (
        rule["category"] not in COMPARISON_TITLES
        or not isinstance(row, dict) or row.keys() != columns.keys()
    ):
        raise ValueError(f"Invalid comparison for {name} in {rule['category']}")
    # Only the generator supplies the table markup and repository link.
    for field, (_, limit) in columns.items():
        value = row[field]
        if (
            not isinstance(value, str) or not 1 <= len(value) <= limit
            or value != value.strip() or not re.fullmatch(r"""[\w .,+/'‘’"“”()?!%&:;=…–—-]+""", value)
            or not any(char.isalnum() for char in value)
            # GFM can start an autolink after an underscore, even inside a word.
            or re.search(r"(?:\b|_)www\.|://", value, re.I)
        ):
            raise ValueError(f"Expected short plain text for comparison.{field} in {name}")


def load_curation() -> dict[str, dict[str, Any]]:
    path = DATA_DIR / "curated.json"
    if not path.exists():
        return {}
    records = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json_fields)
    if not isinstance(records, dict):
        raise ValueError(f"{path} must map repository names to editorial decisions")

    rules = {}
    for name, rule in records.items():
        key = name.casefold()
        if not is_valid_repo_name(name) or key in rules or not isinstance(rule, dict):
            raise ValueError(f"Invalid or duplicate repository in {path}: {name}")
        if "exclude_from" in rule:
            categories = rule["exclude_from"]
            if (
                set(rule) != {"exclude_from"}
                or not isinstance(categories, list)
                or not categories
                or any(not isinstance(cat, str) or cat not in CATEGORIES for cat in categories)
            ):
                raise ValueError(f"Invalid category exclusion for {name}")
        else:
            if (
                rule.keys() - {"category", "description", "license_url", "tags", "comparison"}
                or not isinstance(rule.get("category"), str)
                or rule["category"] not in CATEGORIES
                or not isinstance(rule.get("description"), str)
                or not rule["description"].strip()
            ):
                raise ValueError(f"Expected a category and description for {name}")
            if "\n" in rule["description"] or "\r" in rule["description"]:
                raise ValueError(f"Expected a one-line description for {name}")
            if "license_url" in rule and not is_license_url(name, rule["license_url"]):
                raise ValueError(f"Expected a link to the license in {name}")
            validate_discovery_fields(name, rule)
        rules[key] = rule
    return rules


def is_valid_repo(repo_info: dict[str, Any], *, activity_cutoff: dt.datetime) -> bool:
    if not repo_info or repo_info.get("archived") is not False:
        return False
    if repo_info.get("stargazers_count", 0) < MIN_STARS:
        return False
    desc = (repo_info.get("description") or "").lower()
    name = (repo_info.get("name") or "").lower()
    for kw in NEGATIVE_KEYWORDS:
        if kw in desc or kw in name:
            return False

    last_push = parse_push_time(repo_info.get("pushed_at"))
    if last_push is None or last_push < activity_cutoff:
        return False

    license_info = repo_info.get("license")
    license_id = license_info.get("spdx_id") if isinstance(license_info, dict) else None
    return bool(repo_info.get("license_url")) or (
        isinstance(license_id, str) and license_id.strip().upper() not in UNVERIFIED_LICENSE_IDS
    )


def is_training_capability(match: re.Match[str]) -> bool:
    """Distinguish a tool's own action from a dataset purpose or study subject."""
    clause = match.string
    if TRAINING_STUDY_SUFFIX.search(clause[match.end():]):
        return False

    # Only inspect the prefix. A dataset can be the object in "Label datasets".
    prefix = TRAINING_INPUT.sub("", clause[:match.start()])
    action = TRAINING_ACTION_START.match(match[0])
    if action and (link := TRAINING_ACTION_LINK.search(prefix)):
        if action["finite"]:
            return True
        # "to train and fine-tune" shares a purpose. "Run benchmarks to
        # compare models, then fine-tune" starts a separate step.
        step = TRAINING_PRIOR_STEP.search(prefix)
        if step and (link["then"] or not re.search(r"\bto\b", prefix[step.end():], re.I)):
            prefix = prefix[:step.start()]

    if TRAINING_REFERENCE.search(prefix):
        return False
    # A verb starts its own action in "Benchmark, fine-tune and deploy LLMs".
    # Nouns can remain in a list of tools under comparison across commas.
    if action:
        prefix = prefix.rpartition(",")[2]
    return not TRAINING_STUDY_PREFIX.search(prefix)


def matches_category(category: str, description: str) -> bool:
    signal = CATEGORY_SIGNALS.get(category)
    if signal is None:
        return True
    if category in {"LLM Fine-Tuning & Post-Training", "Synthetic Data & Annotation"}:
        return any(
            is_training_capability(match)
            for clause in TRAINING_CLAUSE.split(description)
            for match in signal.finditer(clause)
        )
    if category == "LLM Guardrails & Safety Testing":
        # Mask only the removal phrase. Keep explicit detection or prevention
        # and any independent safety capability elsewhere in the description.
        description = GUARDRAIL_REMOVAL.sub(
            lambda m: m[0] if m["defense"] or m["detection"] else ".", description
        )
    if category == "AI Agents & Frameworks":
        description = HTTP_USER_AGENT.sub(".", description)
        description = AGENT_COMPOUND.sub(lambda match: match[0].replace("-", " "), description)
        # Remove agents already in use before identifying the object being given.
        description = AGENT_RECIPIENT_CONTEXT.sub(r"\g<recipient>", description)
        description = AGENT_GIVEN_TO_USER.sub("provide ", description)
        # Reduce "build and customize" to "build" before masking accessories.
        # This keeps the shared object available for the plugin check.
        description = AGENT_COORDINATED_ACTION.sub(r"\g<action> ", description)
        description = AGENT_ACCESSORY.sub(".", description)
        # Check capabilities such as "for running a coding agent" first.
        if AGENT_ACTION.search(description) or AGENT_WORKFLOW_FRAMEWORK.search(description):
            return True
        # Remove entire target lists. For a single reference, keep the prefix
        # because it may describe a separate capability.
        description = AGENT_REFERENCE.sub(r"\g<prefix> ", description)
    return bool(signal.search(description))


def rank_category(
    category: str,
    repos: list[dict[str, Any]],
    rules: dict[str, dict[str, Any]],
    activity_cutoff: dt.datetime,
    redirects: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    redirects = redirects or {}
    excluded = {
        redirects.get(key, key)
        for key, rule in rules.items()
        if category in rule.get("exclude_from", ())
    }
    candidates = {}
    for repo in repos:
        name = repo.get("full_name")
        if not is_valid_repo_name(name):
            continue
        key = name.casefold()
        if redirects.get(key, key) in excluded:
            continue
        rule = rules.get(key, {})
        if "category" in rule:
            if rule["category"] != category:
                continue
            # Editorial fields belong to the published entry, never the GitHub cache.
            repo = repo | rule
        elif not matches_category(category, repo.get("description") or ""):
            continue
        if is_valid_repo(repo, activity_cutoff=activity_cutoff):
            candidates.setdefault(key, repo)

    return sorted(
        candidates.values(),
        key=lambda repo: (
            "category" not in repo,
            -repo["stargazers_count"],
            repo["full_name"].casefold(),
        ),
    )[:CATEGORY_LIMIT]


def load_history(path: Path, today: dt.date) -> dict[str, dict[str, int]]:
    if not path.exists():
        return {}
    history = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json_fields)
    if not isinstance(history, dict):
        raise ValueError(f"Expected dated snapshots in {path}")
    recent = {}
    for day, snapshot in history.items():
        date = dt.date.fromisoformat(day)
        if date.isoformat() != day or date > today or not isinstance(snapshot, dict):
            raise ValueError(f"Invalid snapshot for {day}")
        if len({name.casefold() for name in snapshot}) != len(snapshot):
            raise ValueError(f"Duplicate repository name in snapshot for {day}")
        if (today - date).days > MAX_BASELINE_AGE:
            continue
        for name, count in snapshot.items():
            if not is_valid_repo_name(name) or type(count) is not int or count < 0:
                raise ValueError(f"Invalid star count or repository for {day}: {name}")
        recent[day] = snapshot
    return recent


def category_link(category: str) -> str:
    # GitHub keeps one hyphen per space, including around removed punctuation.
    anchor = re.sub(r"[^\w-]", "", category.strip().lower().replace(" ", "-"))
    return f"[{category}](#{anchor})"


WeeklyProjects = dict[str, tuple[str, dict[str, Any]]]


def weekly_highlights(ranked: list[str], projects: WeeklyProjects) -> list[str]:
    """Favor the first two per category, then fill spare slots in rank order."""
    counts = Counter()
    preferred, overflow = [], []
    for key in ranked:
        category, _ = projects[key]
        counts[category] += 1
        if counts[category] <= WEEKLY_CATEGORY_LIMIT:
            preferred.append(key)
        else:
            overflow.append(key)
    selected = set((preferred + overflow)[:WEEKLY_LIMIT])
    return [key for key in ranked if key in selected]


def additions_table(keys: list[str], projects: WeeklyProjects) -> list[str]:
    lines = [
        "| Project | Category | What it does | Stars |",
        "| --- | --- | --- | ---: |",
    ]
    for key in keys:
        category, repo = projects[key]
        summary = textwrap.shorten(repo.get("description") or "No description", 150, placeholder="…")
        summary = summary.replace("|", r"\|").replace("<", "&lt;").replace(">", "&gt;")
        lines.append(
            f"| [{repo['full_name']}]({repo['html_url']}) | {category_link(category)} "
            f"| {summary} | {repo['stargazers_count']:,} |"
        )
    return lines + [""]


def weekly_discovery(
    categories_data: dict[str, list[dict[str, Any]]],
    history: dict[str, dict[str, int]],
    today: dt.date,
    redirects: dict[str, str] | None = None,
) -> list[str]:
    """Record only published projects, counting cross-listed repositories once."""
    projects: WeeklyProjects = {}
    for category, repos in categories_data.items():
        for repo in repos:
            projects.setdefault(repo["full_name"].casefold(), (category, repo))
    history[today.isoformat()] = {
        repo["full_name"]: repo["stargazers_count"] for _, repo in projects.values()
    }
    target = (today - dt.timedelta(days=WEEKLY_DAYS)).isoformat()
    baseline = max((day for day in history if day <= target and history[day]), default=None)
    if not baseline or not projects:
        return []

    previous = {name.casefold(): count for name, count in history[baseline].items()}
    # Match known moves without rewriting history. Prefer a count under the current name.
    for old, current in (redirects or {}).items():
        if old in previous:
            previous.setdefault(current, previous[old])
    gains = {}
    additions = []
    for key, (_, repo) in projects.items():
        if key not in previous:
            additions.append(key)
        else:
            gain = repo["stargazers_count"] - previous[key]
            if gain > 0:
                gains[key] = gain

    days = (today - dt.date.fromisoformat(baseline)).days
    lines = [
        "## Weekly discovery",
        "",
        f"Comparing {baseline} and {today} (UTC). "
        f"{len(projects) - len(additions)} projects appeared on both lists.",
        "",
    ]
    if max(len(gains), len(additions)) > WEEKLY_LIMIT:
        lines.extend([
            f"Each preview highlights up to {WEEKLY_LIMIT} projects, "
            f"with at most {WEEKLY_CATEGORY_LIMIT} per category when possible.",
            "",
        ])
    if gains:
        lines.extend([
            "### Biggest star gains",
            "",
            f"| Project | Category | Stars | {days}-day gain |",
            "| --- | --- | ---: | ---: |",
        ])
        ranked = sorted(gains, key=lambda key: (-gains[key], key))
        for key in weekly_highlights(ranked, projects):
            category, repo = projects[key]
            lines.append(
                f"| [{repo['full_name']}]({repo['html_url']}) | {category_link(category)} "
                f"| {repo['stargazers_count']:,} | +{gains[key]:,} |"
            )
        lines.append("")
    if additions:
        # Surface smaller projects among the newly listed or returning entries.
        additions.sort(key=lambda key: (projects[key][1]["stargazers_count"], key))
        preview = weekly_highlights(additions, projects)
        lines.extend([
            "### New to the list",
            "",
            f"Showing {len(preview)} of {len(additions)} new or returning "
            f"projects since {baseline}, starting with the fewest stars.",
            "",
            *additions_table(preview, projects),
        ])
        if len(additions) > len(preview):
            # Stable sort keeps the least-starred projects first within each category.
            additions.sort(key=lambda key: projects[key][0])
            lines.extend([
                "<details>",
                f"<summary>Browse all {len(additions)} new or returning projects by category</summary>",
                "",
                *additions_table(additions, projects),
                "</details>",
                "",
            ])
    if not gains and not additions:
        lines.extend(["No positive star gains or new entries in this period.", ""])
    return lines


def tool_comparisons(categories: dict[str, list[dict[str, Any]]]) -> list[str]:
    """Use the same eligible entries and links as the ranked catalog."""
    tables = []
    links = []
    for category, title in COMPARISON_TITLES.items():
        columns = comparison_columns(category)
        rows = []
        for repo in categories.get(category, []):
            if "comparison" not in repo:
                continue
            # Preserve literal text even for entity names and emphasis delimiters.
            row = {
                key: value.replace("&", "&amp;").replace("_", r"\_")
                for key, value in repo["comparison"].items()
            }
            row["name"] = f"[{row['name']}]({repo['html_url']})"
            rows.append("| " + " | ".join(row[key] for key in columns) + " |")
        if len(rows) < 2:
            continue
        links.append(category_link(title))
        tables.extend([f"### {title}", ""])
        if category == MCP_CATEGORY:
            tables.extend([
                "A Model Context Protocol (MCP) client discovers and calls tools exposed by a "
                "server. Use an SDK to build either side. With `stdio`, the client starts a local "
                "process. With Streamable HTTP, it connects to a running server by URL.",
                "",
                "Try both sides in the [read-only order lookup](examples/mcp-order-lookup/README.md).",
                "",
            ])
        tables.extend([
            "| " + " | ".join(heading for heading, _ in columns.values()) + " |",
            "| --- " * len(columns) + "|",
            *rows,
            "",
        ])

    if not tables:
        return []
    return [
        "## Compare tools",
        "",
        " · ".join(links),
        "",
        "Choose a goal and try the suggested experiment. When comparing tools for the same task, "
        "keep the inputs and expected results fixed. Search the [catalog](#contents) "
        "for tags such as `Local`, `MCP`, `RAG`, `LoRA`, `Synthetic data`, `Tracing` or `Guardrails`.",
        "",
        "Use a fictional 30-day return policy. Reserve two mock orders for evaluation before "
        "generating training examples. Expect approval on day 14 and a refusal on day 45. "
        "Some scoring metrics require a judge model.",
        "",
        *tables,
        "### How the pieces fit together",
        "",
        "A customer asks, “Can I return this order?” The agent retrieves the policy from a "
        "vector database. Its MCP client calls a read-only order lookup. The server checks "
        "ownership before returning the delivery age. Record timings for each step and "
        "redact personal data before exporting traces.",
        "",
        "The [local walkthrough](examples/mcp-order-lookup/README.md) uses four fictional order IDs "
        "and runs without a model or API key. Check the 14-day and 45-day decisions, then verify "
        "that another customer’s order and an unknown ID both return `unavailable`.",
        "",
        "For training, generate requests for other order ages. Check replies against the policy "
        "and remove near-duplicates of the reserved cases. Give the base and tuned models the same "
        "policy and held-out orders. These two cases are a smoke test.",
        "",
        "```mermaid",
        "flowchart TD",
        "    Q[Customer question] --> V[Agent retrieves return policy]",
        "    V --> T[MCP client requests order age]",
        "    T --> C{Can the server return this order?}",
        "    C -->|No| H[Escalate to a person]",
        "    C -->|Yes| M[Model drafts a reply using the delivery age]",
        "    M --> G{Policy and format checks pass?}",
        "    G -->|Yes| R[Send reply]",
        "    G -->|No| H",
        "    R -.-> O[Review redacted traces]",
        "    H -.-> O",
        "    O --> E[Replay failures as regression tests]",
        "    P[Fictional return policy] --> S[Generate synthetic training examples]",
        "    S --> L[Review labels and remove duplicates]",
        "    L --> F[Fine-tune on reviewed examples]",
        "    P --> U[Separate held-out orders]",
        "    U --> B[Compare base and tuned models]",
        "    F --> B",
        "    E --> B",
        "```",
        "",
    ]


def generate_markdown(
    categories_data: dict[str, list[dict[str, Any]]],
    *,
    today: dt.date | None = None,
    weekly: list[str] | None = None,
) -> str:
    """Render each category in its supplied ranking order."""
    today = today or dt.datetime.now(dt.timezone.utc).date()
    comparisons = tool_comparisons(categories_data)
    navigation = []
    if comparisons:
        navigation.append("[Compare tools](#compare-tools)")
    if weekly:
        navigation.append("[Weekly discovery](#weekly-discovery)")
    navigation.append("[Suggest a project or correct a listing](CONTRIBUTING.md)")
    md = [
        "# Awesome AI",
        "",
        "Find AI tools, frameworks and datasets [by task](#contents). The catalog updates daily with "
        "reviewed picks and GitHub search results.",
        "",
        " · ".join(navigation),
        "",
        f"> Last Updated: {today} (UTC)",
        "",
        *comparisons,
        *(weekly or []),
        "## Contents",
        ""
    ]
    
    for cat in CATEGORIES:
        md.append(f"- {category_link(cat)}")
    
    md.append("")
    
    for cat, repos in categories_data.items():
        md.append(f"## {cat}\n")
        if not repos:
            md.append("_No repositories found in this update._\n")
            continue
            
        for repo in repos:
            name = repo.get("full_name")
            url = repo.get("html_url")
            desc = (repo.get("description") or "No description").strip()
            lang = repo.get("language") or "N/A"
            stars = repo.get("stargazers_count", 0)
            forks = repo.get("forks_count", 0)
            pushed_at = repo.get("pushed_at", "")[:10] if repo.get("pushed_at") else "Unknown"
            
            license_info = repo.get("license")
            lic = license_info.get("spdx_id") if license_info else "N/A"
            if "license_url" in repo:
                lic = f"[terms]({repo['license_url']})"
            
            tags = "".join(f" `{tag}`" for tag in repo.get("tags", ()))
            reviewed = " · **Reviewed**" if "category" in repo else ""
            md.append(
                f"- [{name}]({url}){tags} — {desc} `{lang}` · ⭐ {stars:,} · forks {forks:,} "
                f"· updated {pushed_at} · license {lic}{reviewed}"
            )
        md.append("")
        
    md.append("---")
    md.append("[How projects are selected](CURATION_PROMPT.md)")
    md.append("")
    md.append("Licenses refer to the repositories. Models and datasets may have separate terms.")
    
    return "\n".join(md) + "\n"


def read_seed_sources() -> list[tuple[str, str]]:
    sources = []
    if not SEED_SOURCES_PATH.exists():
        return sources
    lines = SEED_SOURCES_PATH.read_text(encoding="utf-8").splitlines()
    for line_number, line in enumerate(lines, start=1):
        source, separator, category = line.partition("|")
        if source.lstrip().startswith("#"):
            continue
        match = GITHUB_REPO_RE.search(source)
        if not match:
            continue

        full_name = "/".join(match.groups())
        if not is_valid_repo_name(full_name):
            continue
        category = category.strip()
        if separator and category not in CATEGORIES:
            print(f"Skipping seed on line {line_number} with unknown category.", file=sys.stderr)
            continue
        sources.append((full_name, category))
    return sources


def update_repository_cache(
    local_data: dict[str, Any],
    updates: dict[str, dict[str, Any] | None],
    sources: list[tuple[str, str]],
) -> None:
    """Apply case-folded updates (None removes a record) and prune inactive seed aliases."""
    seed_names = {name.casefold(): name for name, _ in sources}
    url_only = {name.casefold(): name for name, category in sources if not category}
    missing_url_seeds = url_only.keys() - updates.keys() - {name.casefold() for name in local_data}
    aliases = {}
    for name, repo in list(local_data.items()):
        key = name.casefold()
        canonical = repo.get("full_name", name).casefold()
        # Older caches could store the only copy of an active seed under a retired URL.
        if canonical in missing_url_seeds:
            local_data[repo["full_name"]] = repo
            missing_url_seeds.remove(canonical)
        if key != canonical and key not in seed_names:
            del local_data[name]
            continue
        if key not in updates and canonical not in updates:
            continue
        # A direct lookup of an alias takes precedence over its previous destination.
        current = updates.get(key, updates.get(canonical))
        if current is None or name != current["full_name"]:
            del local_data[name]
        # A target refresh alone cannot invalidate a seed's cached redirect.
        if key in seed_names and key not in updates and current is not None:
            aliases[url_only.get(key, seed_names[key])] = current

    local_data.update(aliases)
    for key, repo in updates.items():
        if repo is None:
            continue
        local_data[repo["full_name"]] = repo
        if key in url_only and key != repo["full_name"].casefold():
            local_data[url_only[key]] = repo


def resolve_seed_redirects(
    links: dict[str, str], active_seeds: set[str]
) -> dict[str, str | None]:
    """Follow active seeds through all known aliases. Paths entering a cycle resolve to None."""
    resolved: dict[str, str | None] = {}
    for start in active_seeds:
        name = start
        path = []
        while name in links and name not in resolved:
            # Revisiting an unfinished path gives it no usable destination.
            resolved[name] = None
            path.append(name)
            name = links[name]
        target = resolved.get(name, name)
        for alias in path:
            resolved[alias] = target
    return resolved


def merge_seed_redirects(
    cached: dict[str, str], fresh: dict[str, str], active_seeds: set[str]
) -> dict[str, str | None]:
    """Resolve active seeds and the intermediate names on confirmed cached paths."""
    links = cached | fresh
    changed = {name for name in fresh if name in cached and cached[name] != fresh[name]}
    if not changed:
        return resolve_seed_redirects(links, active_seeds)

    previous = resolve_seed_redirects(cached, changed)
    # The previous destination may itself have moved during this refresh.
    current = resolve_seed_redirects(links, fresh.keys() | {cached[name] for name in changed})
    confirmed = set()
    for name in changed:
        middle, old_target, target = cached[name], previous[name], current[name]
        if old_target is None or target is None:
            continue
        if current.get(old_target, old_target) == target and current.get(middle) == target:
            confirmed.add(middle)

    # Start from confirmed aliases separately. Replacing a fresh link with an
    # old one could create a loop if the intermediate now points back to it.
    return resolve_seed_redirects(links, active_seeds | confirmed)


@dataclass
class SeedCandidates:
    by_category: dict[str, list[dict[str, Any]]]
    redirects: dict[str, str]
    suppressed_names: set[str]
    direct_targets: dict[str, dict[str, Any]]


def load_seed_candidates(
    local_data: dict[str, Any],
    rules: dict[str, dict[str, Any]],
    sources: list[tuple[str, str]] | None = None,
) -> SeedCandidates:
    """Resolve seed nominations and metadata before processing search results."""
    reviewed_categories = {
        key: rule["category"] for key, rule in rules.items() if "category" in rule
    }
    if sources is None:
        sources = read_seed_sources()
    cached_targets = {}
    cached_records = {}
    for name, repo in local_data.items():
        key = name.casefold()
        target = repo.get("full_name", name).casefold()
        # Older caches may repeat the same destination under different casing.
        # A failed seed lookup must never pick a destination by JSON order.
        if key in cached_targets and cached_targets[key] != target:
            raise ValueError(f"Conflicting repository destinations in {DATA_PATH}")
        cached_targets[key] = target
        # Prefer a canonical record over an older copy stored under an alias.
        if key == target or target not in cached_records:
            cached_records[target] = repo
    cached_names = cached_targets.keys() | cached_records.keys()
    fallback_targets = cached_targets | load_seed_redirects()

    nominations: list[tuple[str, str]] = []
    categorized = {name.casefold() for name, category in sources if category}
    fetched: dict[str, dict[str, Any] | None] = {}
    updates: dict[str, dict[str, Any] | None] = {}
    confirmed_names: set[str] = set()
    alias_completeness: dict[str, tuple[bool, bool]] = {}
    fresh_redirects: dict[str, str] = {}
    nonpublic: set[str] = set()
    waited_for_reset = False
    print("Fetching seed repositories...")
    for full_name, category in [*sources, *reviewed_categories.items()]:
        seed_key = full_name.casefold()
        if not category and seed_key in cached_names:
            continue

        if seed_key not in fetched:
            owner, name = full_name.split("/")
            reviewed = seed_key in reviewed_categories
            try:
                fetched[seed_key] = fetch_github_repo_info(owner, name, reviewed=reviewed)
            except AnonymousQuotaReset as exc:
                # Resume this lookup once per refresh, keeping earlier direct checks intact.
                if waited_for_reset:
                    raise
                waited_for_reset = True
                print(f"{exc} Waiting to resume the refresh.", file=sys.stderr)
                time.sleep(exc.delay)
                fetched[seed_key] = fetch_github_repo_info(owner, name, reviewed=reviewed)
            time.sleep(1)

        repo = fetched[seed_key]
        if repo is not None:
            if repo["full_name"] is None:
                # Only explicitly nonpublic lookups can lack a destination.
                nonpublic.add(seed_key)
                continue
            canonical = repo["full_name"].casefold()
            cached_names.update((seed_key, canonical))
            if canonical == seed_key:
                confirmed_names.add(seed_key)
            else:
                fresh_redirects[seed_key] = canonical
            if not is_public_repo(repo):
                nonpublic.add(canonical)
                continue
            # Defer only public metadata to the reviewed project's direct lookup.
            if canonical != seed_key and canonical in reviewed_categories:
                continue
            if category:
                nominations.append((category, seed_key))
                # Only a categorized direct lookup takes precedence over this nomination.
                if canonical != seed_key:
                    if canonical in categorized and canonical in confirmed_names:
                        continue
                    # Compare required fields first. A description breaks ties
                    # because Safety and Datasets use it to establish relevance.
                    completeness = (
                        eligibility_metadata_error(repo) is None,
                        bool((repo.get("description") or "").strip()),
                    )
                    previous = alias_completeness.get(canonical)
                    if previous is not None and completeness < previous:
                        continue
                    alias_completeness[canonical] = completeness
                updates[canonical] = repo
            else:
                # A cache-only alias must not overwrite a categorized lookup.
                updates.setdefault(canonical, repo)

    # Only a direct lookup can confirm that a name no longer redirects.
    # Another seed returning that name must not erase its saved destination.
    cached_links = {
        key: target for key, target in fallback_targets.items()
        if key != target and key not in confirmed_names
    }
    active_seeds = {name.casefold() for name, _ in sources} | reviewed_categories.keys()
    resolved = merge_seed_redirects(cached_links, fresh_redirects, active_seeds)

    # Each alias points to its final destination. Block that destination before
    # accepting any aliases if a lookup found a nonpublic intermediate name.
    nonpublic |= {
        target for alias, target in resolved.items() if alias in nonpublic and target is not None
    }
    for name in nonpublic:
        updates[name] = None

    direct_names = categorized & confirmed_names
    direct_targets = {}
    redirects = {}
    # Keep weekly comparisons deterministic if several old names share a destination.
    for alias, target in sorted(resolved.items()):
        if target is None or target in nonpublic:
            updates[alias] = None
            continue
        # An intermediate name can carry an exclusion or a weekly baseline.
        redirects[alias] = target
        current = updates.get(target)
        if alias in categorized and target in direct_names and current is not None:
            direct_targets[target] = current
        if alias in reviewed_categories:
            if current is None:
                raise GitHubRequestError("Could not verify the new name of a reviewed project")
            raise GitHubRequestError(
                f"Could not refresh reviewed project {alias}: "
                f"update the reviewed name to {current['full_name']}"
            )
        if alias not in fresh_redirects and cached_targets.get(alias) == target:
            # Ignore an incoming alias's stale record without dropping an
            # existing URL-only copy while its direct lookup is unavailable.
            updates.pop(alias, None)
        else:
            updates[alias] = current or cached_records.get(target)

    # Cached metadata can keep an alias in sync, but only a fresh record for
    # the final name can qualify a nomination for this refresh.
    seeds_by_category: dict[str, list[dict[str, Any]]] = {}
    for category, seed_key in nominations:
        current = updates.get(redirects.get(seed_key, seed_key))
        if current is not None:
            seeds_by_category.setdefault(category, []).append(current)

    update_repository_cache(local_data, updates, sources)
    return SeedCandidates(
        by_category=seeds_by_category,
        redirects=redirects,
        # Stale search hits must not restore discarded aliases before their next lookup.
        suppressed_names=nonpublic.union(resolved),
        direct_targets=direct_targets,
    )


def main() -> int:
    print("Starting Awesome-AI update...")
    started_at = dt.datetime.now(dt.timezone.utc)
    activity_cutoff = started_at - dt.timedelta(days=ACTIVITY_WINDOW_DAYS)
    history_path = DATA_DIR / "weekly_history.json"
    try:
        rules = load_curation()
        history = load_history(history_path, started_at.date())
        local_data = load_local_data()
        sources = read_seed_sources()
        seeds = load_seed_candidates(local_data, rules, sources)
    except (GitHubRequestError, ValueError, OSError) as exc:
        print(f"Could not prepare catalog: {exc}. Kept the existing files.", file=sys.stderr)
        return 1

    # Keep category membership separate from the metadata used for ranking.
    nominations = {cat: list(seeds.by_category.get(cat, ())) for cat in CATEGORIES}
    search_updates = {}
    delay_between_searches = search_interval(github_headers())
    search_started = False
    
    for cat, queries in CATEGORIES.items():
        print(f"Processing category: {cat}")
        for query in queries:
            if search_started:
                time.sleep(delay_between_searches)
            search_started = True
            try:
                results = search_github(query)
            except GitHubRequestError as exc:
                print(
                    f"GitHub search failed for {query!r} ({exc}). Kept the existing README and cache.",
                    file=sys.stderr,
                )
                return 1
            for repo in results:
                key = repo["full_name"].casefold()
                if key in seeds.suppressed_names or "category" in rules.get(key, {}):
                    continue
                # Search can suggest a new category without replacing the direct record.
                search_updates[key] = seeds.direct_targets.get(key, repo)
                nominations[cat].append(repo)

    # Rank after all searches so a later result also updates earlier categories.
    # Only fresh nominations qualify, never an entry from the previous cache.
    categories_data = {}
    for cat, repos in nominations.items():
        candidates = [search_updates.get(repo["full_name"].casefold(), repo) for repo in repos]
        categories_data[cat] = rank_category(
            cat, candidates, rules, activity_cutoff, seeds.redirects
        )

    update_repository_cache(local_data, search_updates, sources)
    active_seeds = {name.casefold() for name, _ in sources}
    seed_redirects = {
        name: target for name, target in seeds.redirects.items() if name in active_seeds
    }
    try:
        # A quota wait can cross midnight. Reapply the retention window and
        # select the weekly baseline for the day we actually publish.
        today = dt.datetime.now(dt.timezone.utc).date()
        if today != started_at.date():
            history = load_history(history_path, today)
        weekly = weekly_discovery(categories_data, history, today, seeds.redirects)
        md_content = generate_markdown(categories_data, today=today, weekly=weekly)
        publish_catalog(local_data, history, md_content, seed_redirects)
    except (ValueError, OSError) as exc:
        print(f"Could not publish catalog: {exc}", file=sys.stderr)
        return 1

    print("Updated README.md successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
