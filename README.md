# Awesome AI

Find AI tools, frameworks and datasets [by task](#contents). The catalog updates daily with reviewed picks and GitHub search results.

[Compare tools](#compare-tools) · [Weekly discovery](#weekly-discovery) · [Suggest a project or correct a listing](CONTRIBUTING.md)

> Last Updated: 2026-12-30 (UTC)

## Compare tools

[Inference runtimes](#inference-runtimes) · [Agent frameworks](#agent-frameworks) · [MCP tools](#mcp-tools) · [Vector databases](#vector-databases) · [Fine-tuning frameworks](#fine-tuning-frameworks) · [Synthetic data and annotation tools](#synthetic-data-and-annotation-tools) · [Evaluation tools](#evaluation-tools) · [Tracing and monitoring](#tracing-and-monitoring) · [Guardrails and safety tests](#guardrails-and-safety-tests)

Choose a goal and try the suggested experiment. When comparing tools for the same task, keep the inputs and expected results fixed. Search the [catalog](#contents) for tags such as `Local`, `MCP`, `RAG`, `LoRA`, `Synthetic data`, `Tracing` or `Guardrails`.

Use a fictional 30-day return policy. Reserve two mock orders for evaluation before generating training examples. Expect approval on day 14 and a refusal on day 45. Some scoring metrics require a judge model.

### Inference runtimes

| Goal | Start with | First experiment |
| --- | --- | --- |
| Run a local chat model from an app | [Ollama](https://github.com/ollama/ollama) | Run a prompt in the terminal, then send it to the local chat API. |
| Fit a GGUF model into limited GPU memory | [llama.cpp](https://github.com/ggml-org/llama.cpp) | Run on the CPU, then move some layers to the GPU. Compare speed and memory use. |
| Serve concurrent requests with continuous batching | [vLLM](https://github.com/vllm-project/vllm) | Replay the same prompts at concurrency levels of 1 and 8. Compare throughput and time to first token. |
| Answer questions about images and text | [SGLang](https://github.com/sgl-project/sglang) | Ask a vision-language model to read a chart. Check its answers against the underlying data. |

### Agent frameworks

| Goal | Start with | First experiment |
| --- | --- | --- |
| Use the same tools with different model providers | [LangChain](https://github.com/langchain-ai/langchain) | Give two models the same lookup task and compare their tool calls. |
| Divide work among agents with different roles | [CrewAI](https://github.com/crewAIInc/crewAI) | Have a researcher gather sources and a writer turn them into a brief. |
| Pause a workflow for human approval | [LangGraph](https://github.com/langchain-ai/langgraph) | Save a draft, interrupt for edits, then resume from the saved state. |

### MCP tools

A Model Context Protocol (MCP) client discovers and calls tools exposed by a server. Use an SDK to build either side. With `stdio`, the client starts a local process. With Streamable HTTP, it connects to a running server by URL.

Try both sides in the [read-only order lookup](examples/mcp-order-lookup/README.md).

| Goal | Start with | Transport and deployment | First experiment |
| --- | --- | --- | --- |
| Test a client against a known server | [MCP reference servers](https://github.com/modelcontextprotocol/servers) | Local process over stdio or a Streamable HTTP service | Call the Everything server’s echo tool over stdio, then over Streamable HTTP on localhost. Check that both replies repeat your message. |
| Check what a browser agent can see | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Local browser server over stdio or HTTP | Open a test page in an isolated browser profile. Check that browser\_snapshot reports the visible heading and its level. |
| Read issues without offering write tools | [GitHub MCP Server](https://github.com/github/github-mcp-server) | Local stdio or GitHub-hosted Streamable HTTP | Enable the issues toolset in read-only mode. Read issue 1 in ernie55ernie/awesome-ai and verify that issue\_write is absent. |
| Build a read-only order lookup | [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | Python subprocess over stdio or a Streamable HTTP service | Run the four local lookups. Verify that an unknown order and another customer’s order both return unavailable. |
| Validate tool arguments in a Node.js server | [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk) | Node.js subprocess over stdio or a Streamable HTTP service | Call the SDK example’s greet tool with the name Ada. Omit the required name on the next call and check for a validation error. |
| Check a server before connecting an agent | [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | Local client for stdio or Streamable HTTP | List the order lookup tool and inspect its inputs. Try R1001 and R1003. Only R1001 should return a delivery age. |

### Vector databases

| Goal | Start with | First experiment |
| --- | --- | --- |
| Combine similarity search with metadata filters | [Qdrant](https://github.com/qdrant/qdrant) | Tag passages by language and year. Run the same search with and without filters. |
| Prototype document search in a local process | [Chroma](https://github.com/chroma-core/chroma) | Add two documents and query by text using the default embedding function. |

### Fine-tuning frameworks

| Goal | Start with | First experiment |
| --- | --- | --- |
| Fit adapter training within a GPU memory budget | [Unsloth](https://github.com/unslothai/unsloth) | Train LoRA adapters in two fresh sessions with 4-bit loading on and off. Keep batch size fixed and compare peak reserved GPU memory. |
| Run supervised fine-tuning from a web interface | [LLaMA-Factory](https://github.com/hiyouga/LlamaFactory) | Register the reviewed return examples, select them in LLaMA Board and run a short supervised LoRA job. |
| Teach a model which of two replies to prefer | [TRL](https://github.com/huggingface/trl) | Pair a correct return decision with an incorrect one for each training prompt. Run DPOTrainer and compare held-out decisions. |
| Repeat a training run with one setting changed | [Axolotl](https://github.com/axolotl-ai-cloud/axolotl) | Use one YAML file to preprocess mock returns and train a LoRA adapter. Change only the learning rate and compare validation loss. |

### Synthetic data and annotation tools

| Goal | Start with | First experiment |
| --- | --- | --- |
| Mark the parts of a request that identify an order | [Label Studio](https://github.com/HumanSignal/label-studio) | Label order IDs and dates in ten fictional return requests. Export the text and labeled spans as JSON. |
| Review generated replies before training | [Argilla](https://github.com/argilla-io/argilla) | In a restricted workspace, label each reply good or bad against the policy. Keep correct replies as supervised examples. |
| Build a synthetic dataset of questions and answers | [Distilabel](https://github.com/argilla-io/distilabel) | Generate replies to ten fictional return requests under the 30-day policy. Send the question and reply pairs to Argilla. |

### Evaluation tools

| Goal | Start with | First experiment |
| --- | --- | --- |
| Catch regressions after a prompt change | [Promptfoo](https://github.com/promptfoo/promptfoo) | Run both prompts on orders aged 14 and 45 days. Assert that each prompt accepts the first and declines the second. |
| Check whether a reply answers the question | [DeepEval](https://github.com/confident-ai/deepeval) | Score a return decision and a shipping update against the same return question. Compare the answer relevancy scores. |
| Check claims against retrieved evidence | [Ragas](https://github.com/vibrantlabsai/ragas) | Give both replies the same 30-day policy as context. Change one reply to 60 days and compare faithfulness scores. |
| Score an agent that must look up an order | [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) | Give the agent a mock order lookup. Score the final decision against each expected label and inspect the tool calls. |

### Tracing and monitoring

| Goal | Start with | First experiment |
| --- | --- | --- |
| Find the slowest step in a request | [Langfuse](https://github.com/langfuse/langfuse) | Trace one return request. Compare the durations of the policy search, order lookup and model call. |
| Turn a production failure into a test case | [Arize Phoenix](https://github.com/Arize-ai/phoenix) | Save a trace with an incorrect return decision as a dataset example. Run the revised prompt on the same example. |
| Track changes in response length over time | [Evidently](https://github.com/evidentlyai/evidently) | Run two prompt versions on the same return cases. Compare the answer length distributions in the two reports. |
| Label each step of an LLM trace consistently | [OpenInference](https://github.com/Arize-ai/openinference) | Export a trace to Phoenix. Check that the policy search, order lookup and model call have retriever, tool and LLM span kinds. |

### Guardrails and safety tests

| Goal | Start with | First experiment |
| --- | --- | --- |
| Review safety regressions before release | [garak](https://github.com/NVIDIA/garak) | Compare two saved reports from the same test suite. Review any check whose failure rate rose. |
| Enforce a refund limit before a tool call | [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) | Set a limit of 500. Try mock refunds of 50 and 5000. Check that only the smaller refund reaches the tool. |

### How the pieces fit together

A customer asks, “Can I return this order?” The agent retrieves the policy from a vector database. Its MCP client calls a read-only order lookup. The server checks ownership before returning the delivery age. Record timings for each step and redact personal data before exporting traces.

The [local walkthrough](examples/mcp-order-lookup/README.md) uses four fictional order IDs and runs without a model or API key. Check the 14-day and 45-day decisions, then verify that another customer’s order and an unknown ID both return `unavailable`.

For training, generate requests for other order ages. Check replies against the policy and remove near-duplicates of the reserved cases. Give the base and tuned models the same policy and held-out orders. These two cases are a smoke test.

```mermaid
flowchart TD
    Q[Customer question] --> V[Agent retrieves return policy]
    V --> T[MCP client requests order age]
    T --> C{Can the server return this order?}
    C -->|No| H[Escalate to a person]
    C -->|Yes| M[Model drafts a reply using the delivery age]
    M --> G{Policy and format checks pass?}
    G -->|Yes| R[Send reply]
    G -->|No| H
    R -.-> O[Review redacted traces]
    H -.-> O
    O --> E[Replay failures as regression tests]
    P[Fictional return policy] --> S[Generate synthetic training examples]
    S --> L[Review labels and remove duplicates]
    L --> F[Fine-tune on reviewed examples]
    P --> U[Separate held-out orders]
    U --> B[Compare base and tuned models]
    F --> B
    E --> B
```

## Weekly discovery

Comparing 2026-12-23 and 2026-12-30 (UTC). 80 projects appeared on both lists.

Each preview highlights up to 5 projects, with at most 2 per category when possible.

### Biggest star gains

| Project | Category | Stars | 7-day gain |
| --- | --- | ---: | ---: |
| [openai/whisper](https://github.com/openai/whisper) | [Audio & Speech Processing](#audio--speech-processing) | 116,973 | +1,576 |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | [MLOps & Data Engineering](#mlops--data-engineering) | 30,907 | +1,529 |
| [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2) | [Generative Art & Video](#generative-art--video) | 21,585 | +971 |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | [Large Language Models (LLMs)](#large-language-models-llms) | 141,295 | +927 |
| [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) | [Generative Art & Video](#generative-art--video) | 40,727 | +807 |

### New to the list

Showing 5 of 80 new or returning projects since 2026-12-23, starting with the fewest stars.

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Synthetic Data Generation Toolkit for LLMs | 178 |
| [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) | [LLM Observability](#llm-observability) | Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and… | 227 |
| [booydar/babilong](https://github.com/booydar/babilong) | [LLM Evaluation](#llm-evaluation) | BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. | 260 |
| [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) | [LLM Evaluation](#llm-evaluation) | Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio… | 337 |
| [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) | [Synthetic Data & Annotation](#synthetic-data--annotation) | 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit… | 827 |

<details>
<summary>Browse all 80 new or returning projects by category</summary>

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [QwenLM/Qwen-Agent](https://github.com/QwenLM/Qwen-Agent) | [AI Agents & Frameworks](#ai-agents--frameworks) | Agent framework and applications built upon Qwen&gt;=3.0, featuring Function Calling, MCP, Code Interpreter, RAG, Chrome extension, etc. | 17,361 |
| [camel-ai/camel](https://github.com/camel-ai/camel) | [AI Agents & Frameworks](#ai-agents--frameworks) | 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org | 18,178 |
| [earendil-works/pi](https://github.com/earendil-works/pi) | [AI Agents & Frameworks](#ai-agents--frameworks) | AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI | 130,666 |
| [openai/codex](https://github.com/openai/codex) | [AI Agents & Frameworks](#ai-agents--frameworks) | Coding agent that runs in your terminal | 140,710 |
| [anomalyco/opencode](https://github.com/anomalyco/opencode) | [AI Agents & Frameworks](#ai-agents--frameworks) | The open source coding agent. | 237,902 |
| [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) | [Edge AI & Quantization](#edge-ai--quantization) | Vector (and Scalar) Quantization, in Pytorch | 4,039 |
| [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) | [Edge AI & Quantization](#edge-ai--quantization) | LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. | 7,313 |
| [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) | [Edge AI & Quantization](#edge-ai--quantization) | Lightweight speech recognition library and collection of quantized INT4 models bringing competitive, multilingual ASR accuracy at a tiny download… | 10,308 |
| [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) | [Edge AI & Quantization](#edge-ai--quantization) | Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac,… | 10,712 |
| [huggingface/diffusers](https://github.com/huggingface/diffusers) | [Generative Art & Video](#generative-art--video) | Generate images from text in Python and swap diffusion models or schedulers to compare results. | 35,212 |
| [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | [Generative Art & Video](#generative-art--video) | Connect visual nodes to build and reuse image and video generation workflows without writing code. | 153,935 |
| [booydar/babilong](https://github.com/booydar/babilong) | [LLM Evaluation](#llm-evaluation) | BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. | 260 |
| [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) | [LLM Evaluation](#llm-evaluation) | Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio… | 337 |
| [allenai/olmes](https://github.com/allenai/olmes) | [LLM Evaluation](#llm-evaluation) | Reproducible, flexible LLM evaluations | 419 |
| [open-compass/opencompass](https://github.com/open-compass/opencompass) | [LLM Evaluation](#llm-evaluation) | OpenCompass is an LLM evaluation platform, supporting a wide range of models from OpenAI, Anthropic, Gemini, Qwen, GLM, DeepSeek, etc, across 100+… | 7,734 |
| [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) | [LLM Evaluation](#llm-evaluation) | Measure retrieval quality and check whether the claims in a generated answer are supported by the retrieved passages. | 16,733 |
| [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | [LLM Evaluation](#llm-evaluation) | Add model-based checks for answer relevance and other response qualities to Python test suites. | 20,553 |
| [comet-ml/opik](https://github.com/comet-ml/opik) | [LLM Evaluation](#llm-evaluation) | Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and… | 23,745 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | [LLM Evaluation](#llm-evaluation) | Run the same test cases against different prompts or models and check the outputs with assertions in CI. | 29,042 |
| [google/tunix](https://github.com/google/tunix) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | A Lightweight LLM Post-Training Library | 2,566 |
| [h2oai/h2o-llmstudio](https://github.com/h2oai/h2o-llmstudio) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | H2O LLM Studio - a framework and no-code GUI for fine-tuning LLMs. Documentation: https://docs.h2o.ai/h2o-llmstudio/ | 5,200 |
| [oumi-ai/oumi](https://github.com/oumi-ai/oumi) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Easily fine-tune (SFT/RL), evaluate, and deploy Qwen, Gemma, or any open agentic LLM/VLM! | 9,456 |
| [MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Fine-tune LLMs from one YAML. Layer streaming trains an 8B model on a 4 GB laptop GPU. | 11,469 |
| [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Configure the model, dataset and adapter settings for language model fine-tuning in a reusable YAML file. | 12,835 |
| [modelscope/ms-swift](https://github.com/modelscope/ms-swift) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | ModelScope's open-source LLM training framework: fine-tune and post-train 1000+ LLMs, multimodal and MoE models with SFT, LoRA, RLHF, GRPO and… | 16,394 |
| [kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | A Flexible Framework for Experiencing Heterogeneous LLM Inference/Fine-tune Optimizations | 19,830 |
| [hiyouga/LlamaFactory](https://github.com/hiyouga/LlamaFactory) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Select a model, dataset and training method in a web interface to fine-tune a language model. | 76,756 |
| [unslothai/unsloth](https://github.com/unslothai/unsloth) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Fine-tune a language model on a GPU with low-rank adapters and optional 4-bit model loading. | 85,897 |
| [sherwinvishesh/SurrogateShield](https://github.com/sherwinvishesh/SurrogateShield) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | A privacy-first guardrail for LLMs and RAG pipelines. SurrogateShield detects, redacts, and reconstructs sensitive PII data on the fly while… | 1,030 |
| [gabotechs/dep-tree](https://github.com/gabotechs/dep-tree) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Formal architecture specs, deterministic CI & LLM-agent guardrails, and 3D dependency graphs for TypeScript/JS, Python, Rust, and Go. | 1,729 |
| [msoedov/agentic_security](https://github.com/msoedov/agentic_security) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Agentic LLM Vulnerability Scanner / AI red teaming harness 🧪 | 2,106 |
| [confident-ai/deepteam](https://github.com/confident-ai/deepteam) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | DeepTeam is a framework to red team LLMs and AI agents. | 3,184 |
| [NVIDIA-NeMo/Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Apply programmable rules to user input, model responses and tool calls before an agent acts. | 7,900 |
| [NVIDIA/garak](https://github.com/NVIDIA/garak) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Review offline model safety test reports to identify failure patterns before deploying a new model version. | 13,776 |
| [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) | [LLM Observability](#llm-observability) | Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and… | 227 |
| [Arize-ai/openinference](https://github.com/Arize-ai/openinference) | [LLM Observability](#llm-observability) | Instrument model, retriever and tool calls with shared OpenTelemetry conventions and export spans to a trace viewer. | 1,386 |
| [openlit/openlit](https://github.com/openlit/openlit) | [LLM Observability](#llm-observability) | Open-source intelligence layer for AI ROI: OpenTelemetry-native AI agent & LLM observability with evals, guardrails, prompt management, cost & GPU… | 3,191 |
| [Helicone/helicone](https://github.com/Helicone/helicone) | [LLM Observability](#llm-observability) | 🧊 Open source LLM observability platform. One line of code to monitor, evaluate, and experiment. YC W23 🍓 | 6,338 |
| [future-agi/future-agi](https://github.com/future-agi/future-agi) | [LLM Observability](#llm-observability) | Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets ·… | 8,094 |
| [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | [LLM Observability](#llm-observability) | Compare batches of model responses and track changes in quality metrics over time with Python reports and dashboards. | 8,187 |
| [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) | [LLM Observability](#llm-observability) | Inspect traces of LLM applications and turn individual failures into dataset examples for repeatable experiments. | 12,886 |
| [openobserve/openobserve](https://github.com/openobserve/openobserve) | [LLM Observability](#llm-observability) | Open source observability platform for logs, metrics, traces, RUM (web, android, ios), Session replay, pipelines, SLO and LLM observability. A… | 23,558 |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | [LLM Observability](#llm-observability) | Trace model calls, retrieval and tools in one request to inspect latency, token use and costs. | 39,229 |
| [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | [Large Language Models (LLMs)](#large-language-models-llms) | FinGPT: Open-Source Financial Large Language Models! Revolutionize 🔥 We release the trained model on HuggingFace. | 21,881 |
| [QwenLM/Qwen](https://github.com/QwenLM/Qwen) | [Large Language Models (LLMs)](#large-language-models-llms) | The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. | 22,253 |
| [modelcontextprotocol/java-sdk](https://github.com/modelcontextprotocol/java-sdk) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | The official Java SDK for Model Context Protocol servers and clients. Maintained in collaboration with Spring AI | 3,790 |
| [firecrawl/firecrawl-mcp-server](https://github.com/firecrawl/firecrawl-mcp-server) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Official Firecrawl MCP server, the context API for AI agents: search, scrape, and interact with the web, plus parse, crawl, map, Agent and Monitor,… | 8,179 |
| [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Use a test client to inspect tool schemas and call an MCP server from a browser or the command line. | 11,602 |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Mobile MCP: let AI agents drive your iOS and Android apps. MCP server for simulators, emulators and real devices. Works with Claude Code, Codex,… | 11,708 |
| [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Register tools with input schemas in TypeScript and connect a client to a local or hosted MCP server. | 14,030 |
| [PrefectHQ/fastmcp](https://github.com/PrefectHQ/fastmcp) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | 🚀 The fast, Pythonic way to build MCP servers and clients. | 29,183 |
| [github/github-mcp-server](https://github.com/github/github-mcp-server) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Let a client inspect GitHub issues, pull requests and repository files with a configurable set of tools. | 35,655 |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Let an MCP client navigate a browser and inspect page elements through accessibility snapshots. | 41,693 |
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks) | Run reference servers to explore how clients discover tools, read resources and use prompts. | 93,318 |
| [cloudquery/cloudquery](https://github.com/cloudquery/cloudquery) | [MLOps & Data Engineering](#mlops--data-engineering) | Data pipelines for cloud config and security data. Build cloud asset inventory, CSPM, FinOps, and vulnerability management solutions. Extract from… | 6,600 |
| [clearml/clearml](https://github.com/clearml/clearml) | [MLOps & Data Engineering](#mlops--data-engineering) | ClearML - Auto-Magical CI/CD to streamline your AI workload. Experiment Management, Data Management, Pipeline, Orchestration, Scheduling & Serving in… | 6,999 |
| [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) | [MLOps & Data Engineering](#mlops--data-engineering) | 🧙 Build, run, and manage data pipelines for integrating and transforming data. | 8,871 |
| [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) | [MLOps & Data Engineering](#mlops--data-engineering) | High-speed Large Language Model Serving for Local Deployment | 9,934 |
| [treeverse/dvc](https://github.com/treeverse/dvc) | [MLOps & Data Engineering](#mlops--data-engineering) | Track dataset and model versions in Git while keeping large files in remote storage. | 16,072 |
| [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) | [MLOps & Data Engineering](#mlops--data-engineering) | FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. | 18,160 |
| [vectordotdev/vector](https://github.com/vectordotdev/vector) | [MLOps & Data Engineering](#mlops--data-engineering) | A high-performance observability data pipeline. | 23,234 |
| [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) | [MLOps & Data Engineering](#mlops--data-engineering) | Turn Python functions into data pipelines that retry failed tasks and respond to events. | 24,405 |
| [deepset-ai/haystack](https://github.com/deepset-ai/haystack) | [RAG & Vector Systems](#rag--vector-systems) | Connect retrievers, routers and language models in a Python pipeline for document search and question answering. | 27,350 |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | [RAG & Vector Systems](#rag--vector-systems) | Index a collection of documents and find similar passages with a text query or your own embeddings. | 29,981 |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | [RAG & Vector Systems](#rag--vector-systems) | Build a knowledge graph from text to answer questions about relationships across documents. | 37,578 |
| [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) | [RAG & Vector Systems](#rag--vector-systems) | 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG | 41,446 |
| [volcengine/OpenViking](https://github.com/volcengine/OpenViking) | [RAG & Vector Systems](#rag--vector-systems) | Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. | 44,304 |
| [milvus-io/milvus](https://github.com/milvus-io/milvus) | [RAG & Vector Systems](#rag--vector-systems) | Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search | 46,972 |
| [pathwaycom/serviette](https://github.com/pathwaycom/serviette) | [RAG & Vector Systems](#rag--vector-systems) | A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. | 58,526 |
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | [RAG & Vector Systems](#rag--vector-systems) | Extract text and tables from documents and trace generated answers back to the source passages. | 97,065 |
| [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) | [Reinforcement Learning](#reinforcement-learning) | Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. | 3,579 |
| [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Synthetic Data Generation Toolkit for LLMs | 178 |
| [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) | [Synthetic Data & Annotation](#synthetic-data--annotation) | 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit… | 827 |
| [InternScience/GraphGen](https://github.com/InternScience/GraphGen) | [Synthetic Data & Annotation](#synthetic-data--annotation) | GraphGen: Enhancing Supervised Fine-Tuning for LLMs with Knowledge-Driven Synthetic Data Generation | 1,247 |
| [opendatalab/LabelLLM](https://github.com/opendatalab/LabelLLM) | [Synthetic Data & Annotation](#synthetic-data--annotation) | The Open-Source Data Annotation Platform | 1,301 |
| [opendatalab/labelU](https://github.com/opendatalab/labelU) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Open-source multimodal data annotation platform with AI auto-annotation support. | 1,729 |
| [argilla-io/distilabel](https://github.com/argilla-io/distilabel) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Generate synthetic training examples with language models and send them for human review using this community-maintained framework. | 3,507 |
| [argilla-io/argilla](https://github.com/argilla-io/argilla) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Collect human ratings of generated replies in a shared workspace. The maintainers plan only patches and bug fixes. | 5,254 |
| [doccano/doccano](https://github.com/doccano/doccano) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Open source annotation tool for machine learning practitioners. | 10,835 |
| [cvat-ai/cvat](https://github.com/cvat-ai/cvat) | [Synthetic Data & Annotation](#synthetic-data--annotation) | CVAT is a leading data annotation platform for image, video, audio, and 3D datasets. It offers open-source, cloud, and enterprise products, as well… | 17,389 |

</details>

## Contents

- [Large Language Models (LLMs)](#large-language-models-llms)
- [Computer Vision](#computer-vision)
- [Audio & Speech Processing](#audio--speech-processing)
- [Generative Art & Video](#generative-art--video)
- [AI Agents & Frameworks](#ai-agents--frameworks)
- [MCP Clients, Servers & SDKs](#mcp-clients-servers--sdks)
- [RAG & Vector Systems](#rag--vector-systems)
- [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training)
- [Synthetic Data & Annotation](#synthetic-data--annotation)
- [LLM Evaluation](#llm-evaluation)
- [LLM Observability](#llm-observability)
- [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing)
- [MLOps & Data Engineering](#mlops--data-engineering)
- [Datasets & Training Data](#datasets--training-data)
- [Reinforcement Learning](#reinforcement-learning)
- [Machine Learning Frameworks](#machine-learning-frameworks)
- [Ethics, Safety & Alignment](#ethics-safety--alignment)
- [Edge AI & Quantization](#edge-ai--quantization)

## Large Language Models (LLMs)

- [ollama/ollama](https://github.com/ollama/ollama) `Local` `Inference` — Download and run local language models from the command line or call them through a local HTTP API. `Go` · ⭐ 191,938 · forks 20,023 · updated 2026-12-30 · license MIT · **Reviewed**
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) `Local` `Inference` `Quantization` — Run quantized GGUF models on a CPU or offload selected layers to a GPU. `C++` · ⭐ 141,295 · forks 28,149 · updated 2026-12-30 · license MIT · **Reviewed**
- [vllm-project/vllm](https://github.com/vllm-project/vllm) `Serving` `GPU` `Production` — Serve concurrent LLM requests with continuous batching and shared prefix caching. `Python` · ⭐ 99,897 · forks 27,053 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [sgl-project/sglang](https://github.com/sgl-project/sglang) `Serving` `GPU` `Multimodal` — Serve language and vision-language models or generate rollouts for reinforcement learning. `Python` · ⭐ 40,330 · forks 12,179 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [huggingface/transformers](https://github.com/huggingface/transformers) — 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training. `Python` · ⭐ 170,517 · forks 35,665 · updated 2026-12-30 · license Apache-2.0
- [microsoft/BitNet](https://github.com/microsoft/BitNet) — Official inference framework for 1-bit LLMs `C++` · ⭐ 43,190 · forks 4,102 · updated 2026-07-27 · license MIT
- [lm-sys/FastChat](https://github.com/lm-sys/FastChat) — An open platform for training, serving, and evaluating large language models. Release repo for Vicuna and Chatbot Arena. `Python` · ⭐ 39,550 · forks 4,761 · updated 2026-05-01 · license Apache-2.0
- [HandsOnLLM/Hands-On-Large-Language-Models](https://github.com/HandsOnLLM/Hands-On-Large-Language-Models) — Official code repo for the O'Reilly Book - "Hands-On Large Language Models" `Jupyter Notebook` · ⭐ 30,813 · forks 6,961 · updated 2026-12-24 · license Apache-2.0
- [QwenLM/Qwen](https://github.com/QwenLM/Qwen) — The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. `Python` · ⭐ 22,253 · forks 2,026 · updated 2026-03-05 · license Apache-2.0
- [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) — FinGPT: Open-Source Financial Large Language Models!  Revolutionize 🔥    We release the trained model on HuggingFace. `Jupyter Notebook` · ⭐ 21,881 · forks 3,092 · updated 2026-12-30 · license MIT

## Computer Vision

- [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) `Vision` `Detection` `Training` — Train YOLO models to detect objects, segment individual instances or estimate poses. `Python` · ⭐ 64,649 · forks 12,181 · updated 2026-12-30 · license AGPL-3.0 · **Reviewed**
- [roboflow/supervision](https://github.com/roboflow/supervision) `Vision` `Detection` `Object tracking` — Draw bounding boxes on video frames and count detected objects as they cross a line. `Python` · ⭐ 52,373 · forks 5,076 · updated 2026-12-30 · license MIT · **Reviewed**
- [opencv/opencv](https://github.com/opencv/opencv) — Open Source Computer Vision Library `C++` · ⭐ 92,324 · forks 57,238 · updated 2026-12-30 · license Apache-2.0
- [ultralytics/yolov5](https://github.com/ultralytics/yolov5) — Ultralytics YOLOv5 in PyTorch for object detection, instance segmentation, classification, training, and export. `Python` · ⭐ 58,400 · forks 17,402 · updated 2026-12-30 · license AGPL-3.0
- [blakeblackshear/frigate](https://github.com/blakeblackshear/frigate) — Network video recorder (NVR) with realtime local object detection for IP cameras `Python` · ⭐ 39,100 · forks 4,107 · updated 2026-12-30 · license MIT
- [facebookresearch/detectron2](https://github.com/facebookresearch/detectron2) — Detectron2 is a platform for object detection, segmentation and other visual recognition tasks. `Python` · ⭐ 35,047 · forks 7,926 · updated 2026-12-22 · license Apache-2.0
- [WZMIAOMIAO/deep-learning-for-image-processing](https://github.com/WZMIAOMIAO/deep-learning-for-image-processing) — deep learning for image processing including classification and object-detection etc. `Python` · ⭐ 26,484 · forks 8,138 · updated 2026-01-01 · license GPL-3.0
- [pytorch/vision](https://github.com/pytorch/vision) — Datasets, Transforms and Models specific to Computer Vision `Python` · ⭐ 18,094 · forks 7,322 · updated 2026-12-30 · license BSD-3-Clause
- [PaddlePaddle/PaddleDetection](https://github.com/PaddlePaddle/PaddleDetection) — Object Detection toolkit based on PaddlePaddle. It supports object detection, instance segmentation, multiple object tracking and real-time multi-person keypoint detection. `Python` · ⭐ 14,512 · forks 3,019 · updated 2026-05-28 · license Apache-2.0
- [jacobgil/pytorch-grad-cam](https://github.com/jacobgil/pytorch-grad-cam) — Advanced AI Explainability for computer vision.  Support for CNNs, Vision Transformers, Classification, Object detection, Segmentation, Image similarity and more. `Python` · ⭐ 13,027 · forks 1,725 · updated 2026-12-13 · license MIT

## Audio & Speech Processing

- [openai/whisper](https://github.com/openai/whisper) `Speech` `Transcription` `Translation` — Transcribe recordings in their original language or translate speech into English with a multilingual model. `Python` · ⭐ 116,973 · forks 14,222 · updated 2026-08-31 · license MIT · **Reviewed**
- [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) `Speech` `Local` `Mobile` — Add offline speech recognition, voice synthesis and speaker identification to mobile or embedded apps. `C++` · ⭐ 17,028 · forks 2,103 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [cjpais/Handy](https://github.com/cjpais/Handy) — A free, open source, and extensible speech-to-text application that works completely offline. `Rust` · ⭐ 44,357 · forks 4,336 · updated 2026-12-22 · license MIT
- [m-bain/whisperX](https://github.com/m-bain/whisperX) — WhisperX:  Automatic Speech Recognition with Word-level Timestamps (& Diarization) `Python` · ⭐ 27,288 · forks 2,868 · updated 2026-12-24 · license BSD-2-Clause
- [modelscope/FunASR](https://github.com/modelscope/FunASR) — Open-source speech recognition toolkit for training, inference, streaming ASR, VAD, punctuation, speaker diarization pipelines, and OpenAI-compatible/MCP serving. `Python` · ⭐ 21,521 · forks 2,235 · updated 2026-12-30 · license MIT
- [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) — A scalable generative AI framework built for researchers and developers working on Large Language Models, Multimodal, and Speech AI (Automatic Speech Recognition and Text-to-Speech) `Python` · ⭐ 18,887 · forks 3,733 · updated 2026-12-30 · license Apache-2.0
- [alphacep/vosk-api](https://github.com/alphacep/vosk-api) — Offline speech recognition API for Android, iOS, Raspberry Pi and servers with Python, Java, C# and Node `Jupyter Notebook` · ⭐ 15,343 · forks 1,775 · updated 2026-12-15 · license Apache-2.0
- [PaddlePaddle/PaddleSpeech](https://github.com/PaddlePaddle/PaddleSpeech) — Easy-to-use Speech Toolkit including Self-Supervised Learning model, SOTA/Streaming ASR with punctuation, Streaming TTS with text frontend, Speaker Verification System, End-to-End Speech Translation and Keyword Spotting. Won NAACL2022 Best Demo Award. `Python` · ⭐ 12,702 · forks 1,946 · updated 2026-08-12 · license Apache-2.0
- [QuentinFuxa/WhisperLiveKit](https://github.com/QuentinFuxa/WhisperLiveKit) — Real-time, local speech-to-text with streaming ASR, speaker diarization, translation, and OpenAI/Deepgram-compatible APIs. `Python` · ⭐ 11,507 · forks 1,197 · updated 2026-12-30 · license Apache-2.0
- [Const-me/Whisper](https://github.com/Const-me/Whisper) — High-performance GPGPU inference of OpenAI's Whisper automatic speech recognition (ASR) model `C++` · ⭐ 10,719 · forks 980 · updated 2026-09-22 · license MPL-2.0

## Generative Art & Video

- [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) `Images` `Video` `Workflows` — Connect visual nodes to build and reuse image and video generation workflows without writing code. `Python` · ⭐ 153,935 · forks 18,614 · updated 2026-12-30 · license GPL-3.0 · **Reviewed**
- [huggingface/diffusers](https://github.com/huggingface/diffusers) `Images` `Video` `Inference` — Generate images from text in Python and swap diffusion models or schedulers to compare results. `Python` · ⭐ 35,212 · forks 7,627 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2) `Video` `Generation` — Generate 720p video from a text prompt or animate a still image with the 5B model. `Python` · ⭐ 21,585 · forks 3,097 · updated 2026-09-21 · license Apache-2.0 · **Reviewed**
- [AUTOMATIC1111/stable-diffusion-webui](https://github.com/AUTOMATIC1111/stable-diffusion-webui) — Stable Diffusion web UI `Python` · ⭐ 165,536 · forks 30,330 · updated 2026-03-02 · license AGPL-3.0
- [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) — Uncensored AI Image & Video Generator — Free AI image & video generation studio with 1000+ models (Flux, Midjourney, Kling, Sora, Veo). No content filters. Self-hosted, MIT licensed. `JavaScript` · ⭐ 40,727 · forks 7,817 · updated 2026-12-30 · license MIT
- [apple-aiml-research/ml-stable-diffusion](https://github.com/apple-aiml-research/ml-stable-diffusion) — Stable Diffusion with Core ML on Apple Silicon `Python` · ⭐ 17,963 · forks 1,076 · updated 2026-09-11 · license MIT
- [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) — Wan: Open and Advanced Large-Scale Video Generative Models `Python` · ⭐ 17,860 · forks 4,385 · updated 2026-03-05 · license Apache-2.0
- [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) — Official Python inference and LoRA trainer package for the LTX-2 audio–video generative model. `Python` · ⭐ 10,876 · forks 1,774 · updated 2026-11-24 · license Apache-2.0
- [NVlabs/Sana](https://github.com/NVlabs/Sana) — SANA & Sol: Efficient Generative Models and Full-Stack Training & Inference Engines for Image, Video, World Modeling and Robotics `Python` · ⭐ 10,101 · forks 843 · updated 2026-12-30 · license Apache-2.0
- [LykosAI/StabilityMatrix](https://github.com/LykosAI/StabilityMatrix) — Multi-Platform Package Manager for Stable Diffusion `C#` · ⭐ 9,197 · forks 642 · updated 2026-12-26 · license AGPL-3.0

## AI Agents & Frameworks

- [langchain-ai/langchain](https://github.com/langchain-ai/langchain) `Agents` `Tool use` — Build agents that call tools and switch between model providers through a common interface. `Python` · ⭐ 151,366 · forks 25,416 · updated 2026-12-30 · license MIT · **Reviewed**
- [cline/cline](https://github.com/cline/cline) `Agents` `Coding` `Human review` — Review a coding agent's proposed edits in your editor and approve terminal commands as it works. `TypeScript` · ⭐ 72,449 · forks 8,301 · updated 2026-12-23 · license Apache-2.0 · **Reviewed**
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) `Agents` `Multi-agent` `Workflows` — Assign roles and tasks to cooperating agents and coordinate their work with event-driven Python workflows. `Python` · ⭐ 62,408 · forks 9,714 · updated 2026-12-30 · license MIT · **Reviewed**
- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) `Agents` `Workflows` `Human review` — Build agents that save workflow state, pause for human review and resume after interruptions. `Python` · ⭐ 47,024 · forks 8,222 · updated 2026-12-30 · license MIT · **Reviewed**
- [anomalyco/opencode](https://github.com/anomalyco/opencode) — The open source coding agent. `Rust` · ⭐ 237,902 · forks 33,004 · updated 2026-12-30 · license MIT
- [openai/codex](https://github.com/openai/codex) — Coding agent that runs in your terminal `Rust` · ⭐ 140,710 · forks 22,292 · updated 2026-12-28 · license Apache-2.0
- [earendil-works/pi](https://github.com/earendil-works/pi) — AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI `TypeScript` · ⭐ 130,666 · forks 17,041 · updated 2026-12-30 · license MIT
- [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) — 🌟 The Multi-Agent Framework: First AI Software Company, Towards Natural Language Programming `Python` · ⭐ 71,893 · forks 9,181 · updated 2026-01-21 · license MIT
- [camel-ai/camel](https://github.com/camel-ai/camel) — 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org `Python` · ⭐ 18,178 · forks 2,201 · updated 2026-12-30 · license Apache-2.0
- [QwenLM/Qwen-Agent](https://github.com/QwenLM/Qwen-Agent) — Agent framework and applications built upon Qwen>=3.0, featuring Function Calling, MCP, Code Interpreter, RAG, Chrome extension, etc. `Python` · ⭐ 17,361 · forks 1,829 · updated 2026-03-04 · license Apache-2.0

## MCP Clients, Servers & SDKs

- [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) `MCP` `Server` `Examples` — Run reference servers to explore how clients discover tools, read resources and use prompts. `TypeScript` · ⭐ 93,318 · forks 12,116 · updated 2026-12-30 · license [terms](https://github.com/modelcontextprotocol/servers/blob/main/LICENSE) · **Reviewed**
- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) `MCP` `Server` `Browser` `Testing` — Let an MCP client navigate a browser and inspect page elements through accessibility snapshots. `TypeScript` · ⭐ 41,693 · forks 3,718 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [github/github-mcp-server](https://github.com/github/github-mcp-server) `MCP` `Server` `GitHub` — Let a client inspect GitHub issues, pull requests and repository files with a configurable set of tools. `Go` · ⭐ 35,655 · forks 5,668 · updated 2026-12-30 · license MIT · **Reviewed**
- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) `MCP` `SDK` `Client` `Server` — Expose typed Python functions as MCP tools and call them from a Python client. `Python` · ⭐ 25,336 · forks 4,344 · updated 2026-12-23 · license MIT · **Reviewed**
- [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) `MCP` `SDK` `Client` `Server` — Register tools with input schemas in TypeScript and connect a client to a local or hosted MCP server. `TypeScript` · ⭐ 14,030 · forks 2,584 · updated 2026-12-29 · license [terms](https://github.com/modelcontextprotocol/typescript-sdk/blob/main/LICENSE) · **Reviewed**
- [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector) `MCP` `Client` `Testing` `CLI` — Use a test client to inspect tool schemas and call an MCP server from a browser or the command line. `TypeScript` · ⭐ 11,602 · forks 1,627 · updated 2026-12-26 · license [terms](https://github.com/modelcontextprotocol/inspector/blob/main/LICENSE) · **Reviewed**
- [PrefectHQ/fastmcp](https://github.com/PrefectHQ/fastmcp) — 🚀 The fast, Pythonic way to build MCP servers and clients. `Python` · ⭐ 29,183 · forks 2,873 · updated 2026-12-30 · license Apache-2.0
- [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) — Mobile MCP: let AI agents drive your iOS and Android apps. MCP server for simulators, emulators and real devices. Works with Claude Code, Codex, Cursor and any MCP client. `TypeScript` · ⭐ 11,708 · forks 1,038 · updated 2026-12-30 · license Apache-2.0
- [firecrawl/firecrawl-mcp-server](https://github.com/firecrawl/firecrawl-mcp-server) — Official Firecrawl MCP server, the context API for AI agents: search, scrape, and interact with the web, plus parse, crawl, map, Agent and Monitor, from any MCP client. `JavaScript` · ⭐ 8,179 · forks 988 · updated 2026-12-30 · license MIT
- [modelcontextprotocol/java-sdk](https://github.com/modelcontextprotocol/java-sdk) — The official Java SDK for Model Context Protocol servers and clients. Maintained in collaboration with Spring AI `Java` · ⭐ 3,790 · forks 1,054 · updated 2026-12-28 · license MIT

## RAG & Vector Systems

- [infiniflow/ragflow](https://github.com/infiniflow/ragflow) `RAG` `Documents` — Extract text and tables from documents and trace generated answers back to the source passages. `Go` · ⭐ 97,065 · forks 11,902 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [run-llama/llama_index](https://github.com/run-llama/llama_index) `RAG` `Retrieval` — Index your documents and retrieve relevant passages to answer questions with a language model. `Python` · ⭐ 53,415 · forks 8,964 · updated 2026-12-30 · license MIT · **Reviewed**
- [microsoft/graphrag](https://github.com/microsoft/graphrag) `RAG` `Knowledge graphs` — Build a knowledge graph from text to answer questions about relationships across documents. `Python` · ⭐ 37,578 · forks 4,005 · updated 2026-12-28 · license MIT · **Reviewed**
- [qdrant/qdrant](https://github.com/qdrant/qdrant) `Vector search` `Filtering` — Search embeddings by similarity and filter matches by metadata such as language or document type. `Rust` · ⭐ 36,238 · forks 2,995 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [chroma-core/chroma](https://github.com/chroma-core/chroma) `Vector search` `Local` — Index a collection of documents and find similar passages with a text query or your own embeddings. `Rust` · ⭐ 29,981 · forks 2,718 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [deepset-ai/haystack](https://github.com/deepset-ai/haystack) `RAG` `Retrieval` `Pipelines` — Connect retrievers, routers and language models in a Python pipeline for document search and question answering. `Python` · ⭐ 27,350 · forks 3,680 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [pathwaycom/serviette](https://github.com/pathwaycom/serviette) — A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. `Python` · ⭐ 58,526 · forks 1,532 · updated 2026-11-10 · license MIT
- [milvus-io/milvus](https://github.com/milvus-io/milvus) — Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search `Go` · ⭐ 46,972 · forks 4,393 · updated 2026-12-30 · license Apache-2.0
- [volcengine/OpenViking](https://github.com/volcengine/OpenViking) — Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. `Python` · ⭐ 44,304 · forks 3,819 · updated 2026-12-30 · license AGPL-3.0
- [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) — 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG `Python` · ⭐ 41,446 · forks 3,569 · updated 2026-12-30 · license MIT

## LLM Fine-Tuning & Post-Training

- [unslothai/unsloth](https://github.com/unslothai/unsloth) `Fine-tuning` `LoRA` `GPU` `Quantization` — Fine-tune a language model on a GPU with low-rank adapters and optional 4-bit model loading. `Python` · ⭐ 85,897 · forks 8,068 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [hiyouga/LlamaFactory](https://github.com/hiyouga/LlamaFactory) `Fine-tuning` `LoRA` `Web UI` — Select a model, dataset and training method in a web interface to fine-tune a language model. `Python` · ⭐ 76,756 · forks 9,516 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [huggingface/trl](https://github.com/huggingface/trl) `Fine-tuning` `Preferences` `RL` — Fine-tune language models using preferred and rejected replies or rewards for generated answers. `Python` · ⭐ 20,130 · forks 3,252 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) `Fine-tuning` `LoRA` `YAML` — Configure the model, dataset and adapter settings for language model fine-tuning in a reusable YAML file. `Python` · ⭐ 12,835 · forks 1,520 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers) — A Flexible Framework for Experiencing Heterogeneous LLM Inference/Fine-tune Optimizations `Python` · ⭐ 19,830 · forks 1,639 · updated 2026-12-30 · license Apache-2.0
- [modelscope/ms-swift](https://github.com/modelscope/ms-swift) — ModelScope's open-source LLM training framework: fine-tune and post-train 1000+ LLMs, multimodal and MoE models with SFT, LoRA, RLHF, GRPO and agentic RL on Megatron, Transformers, vLLM or SGLang — from a single GPU to multi-node clusters.(AAAI 2025). `Python` · ⭐ 16,394 · forks 1,920 · updated 2026-12-30 · license Apache-2.0
- [MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup) — Fine-tune LLMs from one YAML. Layer streaming trains an 8B model on a 4 GB laptop GPU. `Python` · ⭐ 11,469 · forks 1,889 · updated 2026-12-25 · license Apache-2.0
- [oumi-ai/oumi](https://github.com/oumi-ai/oumi) — Easily fine-tune (SFT/RL), evaluate, and deploy Qwen, Gemma, or any open agentic LLM/VLM! `Python` · ⭐ 9,456 · forks 822 · updated 2026-12-29 · license Apache-2.0
- [h2oai/h2o-llmstudio](https://github.com/h2oai/h2o-llmstudio) — H2O LLM Studio - a framework and no-code GUI for fine-tuning LLMs. Documentation: https://docs.h2o.ai/h2o-llmstudio/ `Python` · ⭐ 5,200 · forks 564 · updated 2026-12-25 · license Apache-2.0
- [google/tunix](https://github.com/google/tunix) — A Lightweight LLM Post-Training Library `Python` · ⭐ 2,566 · forks 404 · updated 2026-12-30 · license Apache-2.0

## Synthetic Data & Annotation

- [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) `Data` `Annotation` — Annotate text, images, audio and video in a browser and export the labels for model training. `TypeScript` · ⭐ 28,952 · forks 3,846 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [argilla-io/argilla](https://github.com/argilla-io/argilla) `Annotation` `Preferences` `Human feedback` — Collect human ratings of generated replies in a shared workspace. The maintainers plan only patches and bug fixes. `Python` · ⭐ 5,254 · forks 525 · updated 2026-12-21 · license Apache-2.0 · **Reviewed**
- [argilla-io/distilabel](https://github.com/argilla-io/distilabel) `Synthetic data` `Pipelines` `Human feedback` — Generate synthetic training examples with language models and send them for human review using this community-maintained framework. `Python` · ⭐ 3,507 · forks 277 · updated 2026-12-21 · license Apache-2.0 · **Reviewed**
- [cvat-ai/cvat](https://github.com/cvat-ai/cvat) — CVAT is a leading data annotation platform for image, video, audio, and 3D datasets. It offers open-source, cloud, and enterprise products, as well as labeling services, with AI-assisted labeling, quality assurance, team collaboration, analytics, and developer APIs. `Python` · ⭐ 17,389 · forks 4,114 · updated 2026-12-30 · license MIT
- [doccano/doccano](https://github.com/doccano/doccano) — Open source annotation tool for machine learning practitioners. `Python` · ⭐ 10,835 · forks 1,818 · updated 2026-12-30 · license MIT
- [opendatalab/labelU](https://github.com/opendatalab/labelU) — Open-source multimodal data annotation platform with AI auto-annotation support. `Python` · ⭐ 1,729 · forks 193 · updated 2026-12-29 · license Apache-2.0
- [opendatalab/LabelLLM](https://github.com/opendatalab/LabelLLM) — The Open-Source Data Annotation Platform `TypeScript` · ⭐ 1,301 · forks 135 · updated 2026-07-02 · license Apache-2.0
- [InternScience/GraphGen](https://github.com/InternScience/GraphGen) — GraphGen: Enhancing Supervised Fine-Tuning for LLMs with Knowledge-Driven Synthetic Data Generation `Python` · ⭐ 1,247 · forks 107 · updated 2026-12-17 · license Apache-2.0
- [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) — 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit with annotated-PDF export. `Python` · ⭐ 827 · forks 9 · updated 2026-12-25 · license MIT
- [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) — Synthetic Data Generation Toolkit for LLMs `Python` · ⭐ 178 · forks 64 · updated 2026-12-09 · license Apache-2.0

## LLM Evaluation

- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) `Evaluation` `Prompts` `Regression tests` — Run the same test cases against different prompts or models and check the outputs with assertions in CI. `TypeScript` · ⭐ 29,042 · forks 3,222 · updated 2026-12-30 · license MIT · **Reviewed**
- [confident-ai/deepeval](https://github.com/confident-ai/deepeval) `Evaluation` `Regression tests` `LLM judges` — Add model-based checks for answer relevance and other response qualities to Python test suites. `Python` · ⭐ 20,553 · forks 2,612 · updated 2026-12-29 · license Apache-2.0 · **Reviewed**
- [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) `Evaluation` `RAG` `Retrieval` — Measure retrieval quality and check whether the claims in a generated answer are supported by the retrieved passages. `Python` · ⭐ 16,733 · forks 2,010 · updated 2026-11-14 · license Apache-2.0 · **Reviewed**
- [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) `Agents` `Evaluation` `Safety` — Build reproducible evaluations of language models and agents with custom tasks and scoring functions. `Python` · ⭐ 3,718 · forks 1,231 · updated 2026-12-30 · license MIT · **Reviewed**
- [comet-ml/opik](https://github.com/comet-ml/opik) — Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and production-ready dashboards. `Java` · ⭐ 23,745 · forks 2,111 · updated 2026-12-30 · license Apache-2.0
- [open-compass/opencompass](https://github.com/open-compass/opencompass) — OpenCompass is an LLM evaluation platform, supporting a wide range of models from OpenAI, Anthropic, Gemini, Qwen, GLM, DeepSeek, etc, across 100+ datasets covering knowledge, reasoning, coding, science, language, long-context, and safety. `Python` · ⭐ 7,734 · forks 984 · updated 2026-12-30 · license Apache-2.0
- [allenai/olmes](https://github.com/allenai/olmes) — Reproducible, flexible LLM evaluations `Python` · ⭐ 419 · forks 115 · updated 2026-03-24 · license Apache-2.0
- [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) — Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio Codec/audio LLM evaluation `Python` · ⭐ 337 · forks 42 · updated 2026-12-28 · license Apache-2.0
- [booydar/babilong](https://github.com/booydar/babilong) — BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. `Jupyter Notebook` · ⭐ 260 · forks 33 · updated 2026-06-01 · license Apache-2.0

## LLM Observability

- [langfuse/langfuse](https://github.com/langfuse/langfuse) `Tracing` `Observability` `OpenTelemetry` — Trace model calls, retrieval and tools in one request to inspect latency, token use and costs. `TypeScript` · ⭐ 39,229 · forks 4,567 · updated 2026-12-30 · license [terms](https://github.com/langfuse/langfuse/blob/main/LICENSE) · **Reviewed**
- [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) `Tracing` `Observability` `Evaluation` — Inspect traces of LLM applications and turn individual failures into dataset examples for repeatable experiments. `Python` · ⭐ 12,886 · forks 1,466 · updated 2026-12-30 · license [terms](https://github.com/Arize-ai/phoenix/blob/main/LICENSE) · **Reviewed**
- [evidentlyai/evidently](https://github.com/evidentlyai/evidently) `Monitoring` `Observability` `Evaluation` — Compare batches of model responses and track changes in quality metrics over time with Python reports and dashboards. `Jupyter Notebook` · ⭐ 8,187 · forks 1,017 · updated 2026-09-29 · license Apache-2.0 · **Reviewed**
- [Arize-ai/openinference](https://github.com/Arize-ai/openinference) `Tracing` `OpenTelemetry` `Instrumentation` — Instrument model, retriever and tool calls with shared OpenTelemetry conventions and export spans to a trace viewer. `Python` · ⭐ 1,386 · forks 449 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [comet-ml/opik](https://github.com/comet-ml/opik) — Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and production-ready dashboards. `Java` · ⭐ 23,745 · forks 2,111 · updated 2026-12-30 · license Apache-2.0
- [openobserve/openobserve](https://github.com/openobserve/openobserve) — Open source observability platform for logs, metrics, traces, RUM (web, android, ios), Session replay, pipelines, SLO and LLM observability. A sophisticated, simple and highly performant alternative to Datadog, Splunk, and Elasticsearch with 140x lower storage costs and single binary deployment. `TypeScript` · ⭐ 23,558 · forks 1,252 · updated 2026-12-30 · license AGPL-3.0
- [future-agi/future-agi](https://github.com/future-agi/future-agi) — Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets · Gateway · Guardrails. Self-hostable. Apache 2.0. `Python` · ⭐ 8,094 · forks 843 · updated 2026-12-30 · license Apache-2.0
- [Helicone/helicone](https://github.com/Helicone/helicone) — 🧊 Open source LLM observability platform. One line of code to monitor, evaluate, and experiment. YC W23 🍓 `TypeScript` · ⭐ 6,338 · forks 732 · updated 2026-12-20 · license Apache-2.0
- [openlit/openlit](https://github.com/openlit/openlit) — Open-source intelligence layer for AI ROI: OpenTelemetry-native AI agent & LLM observability with evals, guardrails, prompt management, cost & GPU monitoring. Self-host free. `TypeScript` · ⭐ 3,191 · forks 556 · updated 2026-12-30 · license Apache-2.0
- [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) — Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and manage prompts from Claude Code, Cursor, or VS Code. `Python` · ⭐ 227 · forks 39 · updated 2026-12-30 · license Apache-2.0

## LLM Guardrails & Safety Testing

- [NVIDIA/garak](https://github.com/NVIDIA/garak) `Safety` `Evaluation` `Regression tests` — Review offline model safety test reports to identify failure patterns before deploying a new model version. `Python` · ⭐ 13,776 · forks 2,018 · updated 2026-12-29 · license Apache-2.0 · **Reviewed**
- [NVIDIA-NeMo/Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) `Guardrails` `Tool use` `Safety` — Apply programmable rules to user input, model responses and tool calls before an agent acts. `Python` · ⭐ 7,900 · forks 986 · updated 2026-12-30 · license [terms](https://github.com/NVIDIA-NeMo/Guardrails/blob/develop/LICENSE.md) · **Reviewed**
- [confident-ai/deepteam](https://github.com/confident-ai/deepteam) — DeepTeam is a framework to red team LLMs and AI agents. `Python` · ⭐ 3,184 · forks 530 · updated 2026-12-10 · license Apache-2.0
- [msoedov/agentic_security](https://github.com/msoedov/agentic_security) — Agentic LLM Vulnerability Scanner / AI red teaming harness 🧪 `Python` · ⭐ 2,106 · forks 462 · updated 2026-12-30 · license Apache-2.0
- [gabotechs/dep-tree](https://github.com/gabotechs/dep-tree) — Formal architecture specs, deterministic CI & LLM-agent guardrails, and 3D dependency graphs for TypeScript/JS, Python, Rust, and Go. `Go` · ⭐ 1,729 · forks 60 · updated 2026-12-30 · license MIT
- [sherwinvishesh/SurrogateShield](https://github.com/sherwinvishesh/SurrogateShield) — A privacy-first guardrail for LLMs and RAG pipelines. SurrogateShield detects, redacts, and reconstructs sensitive PII data on the fly while defending against adversarial attacks. `Python` · ⭐ 1,030 · forks 167 · updated 2026-10-16 · license Apache-2.0

## MLOps & Data Engineering

- [apache/airflow](https://github.com/apache/airflow) `Pipelines` `Scheduling` — Define task dependencies in Python, schedule data pipelines and investigate failed runs in a web interface. `Python` · ⭐ 48,122 · forks 18,823 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [mlflow/mlflow](https://github.com/mlflow/mlflow) `Experiment tracking` `Deployment` `Production` — Compare parameters and metrics across training runs and register model versions for deployment. `Python` · ⭐ 30,907 · forks 6,873 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) `Pipelines` `Scheduling` — Turn Python functions into data pipelines that retry failed tasks and respond to events. `Python` · ⭐ 24,405 · forks 2,822 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [treeverse/dvc](https://github.com/treeverse/dvc) `Data` `Versioning` — Track dataset and model versions in Git while keeping large files in remote storage. `Python` · ⭐ 16,072 · forks 1,375 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [vectordotdev/vector](https://github.com/vectordotdev/vector) — A high-performance observability data pipeline. `Rust` · ⭐ 23,234 · forks 2,506 · updated 2026-12-29 · license MPL-2.0
- [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) — FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. `Python` · ⭐ 18,160 · forks 1,801 · updated 2026-12-28 · license Apache-2.0
- [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) — High-speed Large Language Model Serving for Local Deployment `C++` · ⭐ 9,934 · forks 622 · updated 2026-05-11 · license MIT
- [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) — 🧙 Build, run, and manage data pipelines for integrating and transforming data. `Python` · ⭐ 8,871 · forks 1,015 · updated 2026-12-15 · license Apache-2.0
- [clearml/clearml](https://github.com/clearml/clearml) — ClearML - Auto-Magical CI/CD to streamline your AI workload. Experiment Management, Data Management, Pipeline, Orchestration, Scheduling & Serving in one MLOps/LLMOps solution `Python` · ⭐ 6,999 · forks 837 · updated 2026-12-22 · license Apache-2.0
- [cloudquery/cloudquery](https://github.com/cloudquery/cloudquery) — Data pipelines for cloud config and security data. Build cloud asset inventory, CSPM, FinOps, and vulnerability management solutions. Extract from AWS, Azure, GCP, and 70+ cloud and SaaS sources. `Go` · ⭐ 6,600 · forks 566 · updated 2026-12-30 · license MPL-2.0

## Datasets & Training Data

- [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) `Coding` `Agents` `Evaluation` — Test coding agents against real GitHub issues and check their proposed patches with repository tests. `Python` · ⭐ 6,383 · forks 1,105 · updated 2026-09-18 · license MIT · **Reviewed**
- [opendatalab/OmniDocBench](https://github.com/opendatalab/OmniDocBench) `Documents` `Evaluation` — Evaluate document parsers on annotated pages with complex layouts, tables and formulas in this research-only dataset. `Python` · ⭐ 2,237 · forks 225 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [allenai/dolma](https://github.com/allenai/dolma) `Text` `Pretraining` — Pretrain language models on the ODC-BY text and code corpus used for OLMo. `Python` · ⭐ 1,580 · forks 208 · updated 2026-08-24 · license Apache-2.0 · **Reviewed**
- [onyx-dot-app/EnterpriseRAG-Bench](https://github.com/onyx-dot-app/EnterpriseRAG-Bench) `RAG` `Evaluation` — Test retrieval on 500 questions about a fictional company using its simulated emails, chats and documents. `N/A` · ⭐ 676 · forks 83 · updated 2026-09-03 · license MIT · **Reviewed**
- [common-voice/cv-dataset](https://github.com/common-voice/cv-dataset) `Speech` `Data` — Find multilingual speech recordings and transcripts for training and evaluating speech recognition systems. `JavaScript` · ⭐ 182 · forks 19 · updated 2026-12-12 · license MPL-2.0 · **Reviewed**

## Reinforcement Learning

- [DLR-RM/stable-baselines3](https://github.com/DLR-RM/stable-baselines3) `RL` `Training` — Train agents in Gymnasium environments with PyTorch implementations of PPO, DQN and other algorithms. `Python` · ⭐ 14,175 · forks 2,194 · updated 2026-12-11 · license MIT · **Reviewed**
- [Farama-Foundation/Gymnasium](https://github.com/Farama-Foundation/Gymnasium) `RL` `Environments` — Train and compare reinforcement learning agents across environments that share a standard Python API. `Python` · ⭐ 12,967 · forks 1,601 · updated 2026-12-28 · license MIT · **Reviewed**
- [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) `RL` `Multi-agent` `Environments` — Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. `Python` · ⭐ 3,579 · forks 594 · updated 2026-12-29 · license MIT · **Reviewed**
- [AI4Finance-Foundation/FinRL](https://github.com/AI4Finance-Foundation/FinRL) — FinRL®:  Financial Reinforcement Learning. 🔥 `Jupyter Notebook` · ⭐ 17,429 · forks 3,715 · updated 2026-12-30 · license MIT

## Machine Learning Frameworks

- [tensorflow/tensorflow](https://github.com/tensorflow/tensorflow) `Training` `Deployment` — Train neural networks and export them for deployment on servers, browsers and mobile devices. `C++` · ⭐ 200,452 · forks 76,841 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [pytorch/pytorch](https://github.com/pytorch/pytorch) `Training` `GPU` — Build and train neural networks in Python with automatic differentiation and GPU acceleration. `Python` · ⭐ 106,575 · forks 30,423 · updated 2026-12-30 · license [terms](https://github.com/pytorch/pytorch/blob/main/LICENSE) · **Reviewed**
- [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) `Training` `Evaluation` `Pipelines` — Combine preprocessing, model fitting and cross-validation in reproducible Python pipelines. `Python` · ⭐ 68,824 · forks 27,871 · updated 2026-12-30 · license BSD-3-Clause · **Reviewed**
- [jax-ml/jax](https://github.com/jax-ml/jax) `Training` `GPU` `TPU` — Differentiate, vectorize and compile NumPy-style functions for CPUs, GPUs and TPUs. `Python` · ⭐ 36,860 · forks 4,035 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [PaddlePaddle/Paddle](https://github.com/PaddlePaddle/Paddle) — PArallel Distributed Deep LEarning: Machine Learning Framework from Industrial Practice （『飞桨』核心框架，深度学习&机器学习高性能单机、分布式训练和跨平台部署） `Python` · ⭐ 24,169 · forks 6,027 · updated 2026-12-30 · license Apache-2.0
- [RasaHQ/rasa](https://github.com/RasaHQ/rasa) — 💬   Open source machine learning framework to automate text- and voice-based conversations: NLU, dialogue management, connect to Slack, Facebook, and more - Create chatbots and voice assistants `Python` · ⭐ 21,425 · forks 4,901 · updated 2026-12-13 · license Apache-2.0
- [tracel-ai/burn](https://github.com/tracel-ai/burn) — Burn is a next generation tensor library and Deep Learning Framework that doesn't compromise on flexibility, efficiency and portability. `Rust` · ⭐ 16,530 · forks 1,196 · updated 2026-12-30 · license Apache-2.0
- [dotnet/machinelearning](https://github.com/dotnet/machinelearning) — ML.NET is an open source and cross-platform machine learning framework for .NET. `C#` · ⭐ 9,355 · forks 1,982 · updated 2026-12-28 · license MIT
- [deepjavalibrary/djl](https://github.com/deepjavalibrary/djl) — An Engine-Agnostic Deep Learning Framework in Java `Java` · ⭐ 4,871 · forks 768 · updated 2026-12-29 · license Apache-2.0
- [rust-ml/linfa](https://github.com/rust-ml/linfa) — A Rust machine learning framework. `Rust` · ⭐ 4,797 · forks 350 · updated 2026-12-28 · license Apache-2.0

## Ethics, Safety & Alignment

- [huggingface/alignment-handbook](https://github.com/huggingface/alignment-handbook) `Fine-tuning` `Alignment` — Fine-tune chat models on preference data with recipes for direct preference optimization. `Python` · ⭐ 5,739 · forks 500 · updated 2026-09-23 · license Apache-2.0 · **Reviewed**
- [Trusted-AI/AIF360](https://github.com/Trusted-AI/AIF360) `Fairness` `Evaluation` — Measure disparities across demographic groups and compare bias mitigation methods in Python or R. `Python` · ⭐ 2,897 · forks 937 · updated 2026-06-15 · license Apache-2.0 · **Reviewed**
- [whitecircle/rise](https://github.com/whitecircle/rise) `Images` `Safety` `Evaluation` — Evaluate the safeguards of text-to-image models by comparing automated red-teaming strategies. `Python` · ⭐ 150 · forks 23 · updated 2026-10-14 · license Apache-2.0 · **Reviewed**
- [ifixai-ai/iFixAi](https://github.com/ifixai-ai/iFixAi) — Independent Auditing of AI Agents. Run by human or the agent itself, to answer the most crucial question in the AI Agent Economy. Is the agent doing what is supposed to do? With iFixAi you can have this answer in less than 120 seconds. `Python` · ⭐ 47,307 · forks 1,868 · updated 2026-12-24 · license Apache-2.0
- [Tencent/AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) — A full-stack AI Red Teaming platform securing AI ecosystems via Agent Scan, Skills Scan, MCP scan, AI Infra scan and LLM jailbreak evaluation. `Python` · ⭐ 8,128 · forks 921 · updated 2026-12-30 · license Apache-2.0
- [microsoft/agent-governance-toolkit](https://github.com/microsoft/agent-governance-toolkit) — AI Agent Governance Toolkit — Policy enforcement, zero-trust identity, execution sandboxing, and reliability engineering for autonomous AI agents. Covers 10/10 OWASP Agentic Top 10. `Python` · ⭐ 6,877 · forks 1,109 · updated 2026-12-29 · license MIT
- [microsoft/PyRIT](https://github.com/microsoft/PyRIT) — Open-source AI red teaming toolkit from Microsoft. Test generative AI systems with automated scans, adaptive multi-turn attacks, and a web UI. `Python` · ⭐ 5,491 · forks 1,354 · updated 2026-12-30 · license MIT

## Edge AI & Quantization

- [alibaba/MNN](https://github.com/alibaba/MNN) `Mobile` `Local` `Inference` — Run language and multimodal models locally on Android and iOS devices. `C++` · ⭐ 16,882 · forks 2,616 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [bitsandbytes-foundation/bitsandbytes](https://github.com/bitsandbytes-foundation/bitsandbytes) `Quantization` `Fine-tuning` — Reduce memory use in PyTorch with 8-bit optimizers or fine-tune 4-bit language models with QLoRA. `Python` · ⭐ 8,581 · forks 990 · updated 2026-12-14 · license MIT · **Reviewed**
- [NVIDIA/Model-Optimizer](https://github.com/NVIDIA/Model-Optimizer) `Quantization` `Deployment` `GPU` — Quantize pretrained language models and export checkpoints for inference with TensorRT-LLM or vLLM. `Python` · ⭐ 5,892 · forks 907 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [nunchux-ai/nunchaku](https://github.com/nunchux-ai/nunchaku) `Quantization` `Images` `GPU` — Run 4-bit diffusion models such as FLUX and Qwen-Image on NVIDIA GPUs with SVDQuant. `Python` · ⭐ 3,979 · forks 292 · updated 2026-09-06 · license Apache-2.0 · **Reviewed**
- [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) — Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac, iPhone, Android, Windows. `C++` · ⭐ 10,712 · forks 1,276 · updated 2026-12-24 · license Apache-2.0
- [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) — Lightweight speech recognition library and collection of quantized INT4 models bringing competitive, multilingual ASR accuracy at a tiny download size (~30–38 MiB per model) for 75 languages to every device — mobile, desktop, and browser (WebAssembly). `HTML` · ⭐ 10,308 · forks 1,004 · updated 2026-12-29 · license Apache-2.0
- [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) — LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. `C++` · ⭐ 7,313 · forks 857 · updated 2026-12-30 · license Apache-2.0
- [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) — GGUF Quantization support for native ComfyUI models `Python` · ⭐ 4,380 · forks 488 · updated 2026-01-12 · license Apache-2.0
- [thu-ml/SageAttention](https://github.com/thu-ml/SageAttention) — [ICLR2025, ICML2025, NeurIPS2025 Spotlight] Quantized Attention achieves speedup of 2-5x compared to FlashAttention, without losing end-to-end metrics across language, image, and video models. `Cuda` · ⭐ 4,060 · forks 592 · updated 2026-12-04 · license Apache-2.0
- [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) — Vector (and Scalar) Quantization, in Pytorch `Python` · ⭐ 4,039 · forks 347 · updated 2026-12-21 · license MIT

---
[How projects are selected](CURATION_PROMPT.md)

Licenses refer to the repositories. Models and datasets may have separate terms.
