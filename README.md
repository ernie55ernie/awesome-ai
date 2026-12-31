# Awesome AI

Find AI tools, frameworks and datasets [by task](#contents). The catalog updates daily with reviewed picks and GitHub search results.

[Compare tools](#compare-tools) · [Weekly discovery](#weekly-discovery) · [Suggest a project or correct a listing](CONTRIBUTING.md)

> Last Updated: 2026-12-31 (UTC)

## Compare tools

[Inference runtimes](#inference-runtimes) · [Agent frameworks](#agent-frameworks) · [Vector databases](#vector-databases) · [Fine-tuning frameworks](#fine-tuning-frameworks) · [Synthetic data and annotation tools](#synthetic-data-and-annotation-tools) · [Evaluation tools](#evaluation-tools) · [Tracing and monitoring](#tracing-and-monitoring) · [Guardrails and safety tests](#guardrails-and-safety-tests)

Choose a goal and try the suggested experiment. When comparing tools for the same task, keep the inputs and expected results fixed. Search the [catalog](#contents) for tags such as `Local`, `RAG`, `LoRA`, `Synthetic data`, `Tracing` or `Guardrails`.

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

A customer asks, “Can I return this order?” The agent retrieves the policy from a vector database and checks access before calling a Model Context Protocol (MCP) tool. Record timings for each step and redact personal data before exporting traces.

For training, generate requests for other order ages. Check replies against the policy and remove near-duplicates of the reserved cases. Give the base and tuned models the same policy and held-out orders. These two cases are a smoke test.

```mermaid
flowchart TD
    Q[Customer question] --> V[Agent retrieves return policy]
    V --> C{Order access allowed?}
    C -->|Yes| T[MCP order lookup]
    C -->|No| H[Escalate to a person]
    T --> M[Model drafts a reply]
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

Comparing 2026-12-24 and 2026-12-31 (UTC). 79 projects appeared on both lists.

Each preview highlights up to 5 projects, with at most 2 per category when possible.

### Biggest star gains

| Project | Category | Stars | 7-day gain |
| --- | --- | ---: | ---: |
| [openai/whisper](https://github.com/openai/whisper) | [Audio & Speech Processing](#audio--speech-processing) | 117,115 | +1,663 |
| [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2) | [Generative Art & Video](#generative-art--video) | 21,754 | +1,046 |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | [Large Language Models (LLMs)](#large-language-models-llms) | 141,422 | +918 |
| [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) | [Generative Art & Video](#generative-art--video) | 40,915 | +890 |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | [MLOps & Data Engineering](#mlops--data-engineering) | 30,919 | +868 |

### New to the list

Showing 5 of 70 new or returning projects since 2026-12-24, starting with the fewest stars.

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Synthetic Data Generation Toolkit for LLMs | 178 |
| [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) | [LLM Observability](#llm-observability) | Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and… | 227 |
| [booydar/babilong](https://github.com/booydar/babilong) | [LLM Evaluation](#llm-evaluation) | BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. | 260 |
| [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) | [LLM Evaluation](#llm-evaluation) | Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio… | 338 |
| [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) | [Synthetic Data & Annotation](#synthetic-data--annotation) | 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit… | 836 |

<details>
<summary>Browse all 70 new or returning projects by category</summary>

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [camel-ai/camel](https://github.com/camel-ai/camel) | [AI Agents & Frameworks](#ai-agents--frameworks) | 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org | 18,175 |
| [earendil-works/pi](https://github.com/earendil-works/pi) | [AI Agents & Frameworks](#ai-agents--frameworks) | AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI | 130,865 |
| [openai/codex](https://github.com/openai/codex) | [AI Agents & Frameworks](#ai-agents--frameworks) | Coding agent that runs in your terminal | 140,831 |
| [anomalyco/opencode](https://github.com/anomalyco/opencode) | [AI Agents & Frameworks](#ai-agents--frameworks) | The open source coding agent. | 238,235 |
| [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) | [Audio & Speech Processing](#audio--speech-processing) | Lightweight speech recognition library and collection of quantized INT4 models bringing competitive, multilingual ASR accuracy at a tiny download… | 13,908 |
| [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) | [Edge AI & Quantization](#edge-ai--quantization) | Vector (and Scalar) Quantization, in Pytorch | 4,039 |
| [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) | [Edge AI & Quantization](#edge-ai--quantization) | LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. | 7,324 |
| [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) | [Edge AI & Quantization](#edge-ai--quantization) | Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac,… | 10,905 |
| [huggingface/diffusers](https://github.com/huggingface/diffusers) | [Generative Art & Video](#generative-art--video) | Generate images from text in Python and swap diffusion models or schedulers to compare results. | 35,216 |
| [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | [Generative Art & Video](#generative-art--video) | Connect visual nodes to build and reuse image and video generation workflows without writing code. | 154,103 |
| [booydar/babilong](https://github.com/booydar/babilong) | [LLM Evaluation](#llm-evaluation) | BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. | 260 |
| [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) | [LLM Evaluation](#llm-evaluation) | Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio… | 338 |
| [allenai/olmes](https://github.com/allenai/olmes) | [LLM Evaluation](#llm-evaluation) | Reproducible, flexible LLM evaluations | 419 |
| [open-compass/opencompass](https://github.com/open-compass/opencompass) | [LLM Evaluation](#llm-evaluation) | OpenCompass is an LLM evaluation platform, supporting a wide range of models from OpenAI, Anthropic, Gemini, Qwen, GLM, DeepSeek, etc, across 100+… | 7,735 |
| [future-agi/future-agi](https://github.com/future-agi/future-agi) | [LLM Evaluation](#llm-evaluation) | Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets ·… | 8,446 |
| [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) | [LLM Evaluation](#llm-evaluation) | Measure retrieval quality and check whether the claims in a generated answer are supported by the retrieved passages. | 16,736 |
| [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | [LLM Evaluation](#llm-evaluation) | Add model-based checks for answer relevance and other response qualities to Python test suites. | 20,565 |
| [comet-ml/opik](https://github.com/comet-ml/opik) | [LLM Evaluation](#llm-evaluation) | Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and… | 23,749 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | [LLM Evaluation](#llm-evaluation) | Run the same test cases against different prompts or models and check the outputs with assertions in CI. | 29,089 |
| [google/tunix](https://github.com/google/tunix) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | A Lightweight LLM Post-Training Library | 2,570 |
| [h2oai/h2o-llmstudio](https://github.com/h2oai/h2o-llmstudio) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | H2O LLM Studio - a framework and no-code GUI for fine-tuning LLMs. Documentation: https://docs.h2o.ai/h2o-llmstudio/ | 5,200 |
| [oumi-ai/oumi](https://github.com/oumi-ai/oumi) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Easily fine-tune (SFT/RL), evaluate, and deploy Qwen, Gemma, or any open agentic LLM/VLM! | 9,456 |
| [MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Fine-tune LLMs from one YAML. Layer streaming trains an 8B model on a 4 GB laptop GPU. | 11,491 |
| [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Configure the model, dataset and adapter settings for language model fine-tuning in a reusable YAML file. | 12,838 |
| [modelscope/ms-swift](https://github.com/modelscope/ms-swift) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | ModelScope's open-source LLM training framework: fine-tune and post-train 1000+ LLMs, multimodal and MoE models with SFT, LoRA, RLHF, GRPO and… | 16,397 |
| [kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | A Flexible Framework for Experiencing Heterogeneous LLM Inference/Fine-tune Optimizations | 19,834 |
| [hiyouga/LlamaFactory](https://github.com/hiyouga/LlamaFactory) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Select a model, dataset and training method in a web interface to fine-tune a language model. | 76,758 |
| [unslothai/unsloth](https://github.com/unslothai/unsloth) | [LLM Fine-Tuning & Post-Training](#llm-fine-tuning--post-training) | Fine-tune a language model on a GPU with low-rank adapters and optional 4-bit model loading. | 86,193 |
| [sherwinvishesh/SurrogateShield](https://github.com/sherwinvishesh/SurrogateShield) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | A privacy-first guardrail for LLMs and RAG pipelines. SurrogateShield detects, redacts, and reconstructs sensitive PII data on the fly while… | 1,028 |
| [gabotechs/dep-tree](https://github.com/gabotechs/dep-tree) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Formal architecture specs, deterministic CI & LLM-agent guardrails, and 3D dependency graphs for TypeScript/JS, Python, Rust, and Go. | 1,731 |
| [msoedov/agentic_security](https://github.com/msoedov/agentic_security) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Agentic LLM Vulnerability Scanner / AI red teaming harness 🧪 | 2,106 |
| [confident-ai/deepteam](https://github.com/confident-ai/deepteam) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | DeepTeam is a framework to red team LLMs and AI agents. | 3,185 |
| [NVIDIA-NeMo/Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Apply programmable rules to user input, model responses and tool calls before an agent acts. | 7,906 |
| [NVIDIA/garak](https://github.com/NVIDIA/garak) | [LLM Guardrails & Safety Testing](#llm-guardrails--safety-testing) | Review offline model safety test reports to identify failure patterns before deploying a new model version. | 13,821 |
| [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) | [LLM Observability](#llm-observability) | Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and… | 227 |
| [Arize-ai/openinference](https://github.com/Arize-ai/openinference) | [LLM Observability](#llm-observability) | Instrument model, retriever and tool calls with shared OpenTelemetry conventions and export spans to a trace viewer. | 1,387 |
| [openlit/openlit](https://github.com/openlit/openlit) | [LLM Observability](#llm-observability) | Open-source intelligence layer for AI ROI: OpenTelemetry-native AI agent & LLM observability with evals, guardrails, prompt management, cost & GPU… | 3,192 |
| [Helicone/helicone](https://github.com/Helicone/helicone) | [LLM Observability](#llm-observability) | 🧊 Open source LLM observability platform. One line of code to monitor, evaluate, and experiment. YC W23 🍓 | 6,339 |
| [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | [LLM Observability](#llm-observability) | Compare batches of model responses and track changes in quality metrics over time with Python reports and dashboards. | 8,190 |
| [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) | [LLM Observability](#llm-observability) | Inspect traces of LLM applications and turn individual failures into dataset examples for repeatable experiments. | 12,900 |
| [openobserve/openobserve](https://github.com/openobserve/openobserve) | [LLM Observability](#llm-observability) | Open source observability platform for logs, metrics, traces, RUM (web, android, ios), Session replay, pipelines, SLO and LLM observability. A… | 23,567 |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | [LLM Observability](#llm-observability) | Trace model calls, retrieval and tools in one request to inspect latency, token use and costs. | 39,263 |
| [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | [Large Language Models (LLMs)](#large-language-models-llms) | FinGPT: Open-Source Financial Large Language Models! Revolutionize 🔥 We release the trained model on HuggingFace. | 21,885 |
| [QwenLM/Qwen](https://github.com/QwenLM/Qwen) | [Large Language Models (LLMs)](#large-language-models-llms) | The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. | 22,254 |
| [cloudquery/cloudquery](https://github.com/cloudquery/cloudquery) | [MLOps & Data Engineering](#mlops--data-engineering) | Data pipelines for cloud config and security data. Build cloud asset inventory, CSPM, FinOps, and vulnerability management solutions. Extract from… | 6,602 |
| [clearml/clearml](https://github.com/clearml/clearml) | [MLOps & Data Engineering](#mlops--data-engineering) | ClearML - Auto-Magical CI/CD to streamline your AI workload. Experiment Management, Data Management, Pipeline, Orchestration, Scheduling & Serving in… | 6,999 |
| [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) | [MLOps & Data Engineering](#mlops--data-engineering) | 🧙 Build, run, and manage data pipelines for integrating and transforming data. | 8,871 |
| [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) | [MLOps & Data Engineering](#mlops--data-engineering) | High-speed Large Language Model Serving for Local Deployment | 9,933 |
| [treeverse/dvc](https://github.com/treeverse/dvc) | [MLOps & Data Engineering](#mlops--data-engineering) | Track dataset and model versions in Git while keeping large files in remote storage. | 16,079 |
| [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) | [MLOps & Data Engineering](#mlops--data-engineering) | FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. | 18,166 |
| [vectordotdev/vector](https://github.com/vectordotdev/vector) | [MLOps & Data Engineering](#mlops--data-engineering) | A high-performance observability data pipeline. | 23,238 |
| [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) | [MLOps & Data Engineering](#mlops--data-engineering) | Turn Python functions into data pipelines that retry failed tasks and respond to events. | 24,415 |
| [deepset-ai/haystack](https://github.com/deepset-ai/haystack) | [RAG & Vector Systems](#rag--vector-systems) | Connect retrievers, routers and language models in a Python pipeline for document search and question answering. | 27,354 |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | [RAG & Vector Systems](#rag--vector-systems) | Index a collection of documents and find similar passages with a text query or your own embeddings. | 29,986 |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | [RAG & Vector Systems](#rag--vector-systems) | Build a knowledge graph from text to answer questions about relationships across documents. | 37,584 |
| [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) | [RAG & Vector Systems](#rag--vector-systems) | 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG | 41,443 |
| [volcengine/OpenViking](https://github.com/volcengine/OpenViking) | [RAG & Vector Systems](#rag--vector-systems) | Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. | 44,339 |
| [milvus-io/milvus](https://github.com/milvus-io/milvus) | [RAG & Vector Systems](#rag--vector-systems) | Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search | 46,973 |
| [pathwaycom/serviette](https://github.com/pathwaycom/serviette) | [RAG & Vector Systems](#rag--vector-systems) | A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. | 58,523 |
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | [RAG & Vector Systems](#rag--vector-systems) | Extract text and tables from documents and trace generated answers back to the source passages. | 97,445 |
| [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) | [Reinforcement Learning](#reinforcement-learning) | Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. | 3,580 |
| [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Synthetic Data Generation Toolkit for LLMs | 178 |
| [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) | [Synthetic Data & Annotation](#synthetic-data--annotation) | 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit… | 836 |
| [InternScience/GraphGen](https://github.com/InternScience/GraphGen) | [Synthetic Data & Annotation](#synthetic-data--annotation) | GraphGen: Enhancing Supervised Fine-Tuning for LLMs with Knowledge-Driven Synthetic Data Generation | 1,246 |
| [opendatalab/LabelLLM](https://github.com/opendatalab/LabelLLM) | [Synthetic Data & Annotation](#synthetic-data--annotation) | The Open-Source Data Annotation Platform | 1,303 |
| [opendatalab/labelU](https://github.com/opendatalab/labelU) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Open-source multimodal data annotation platform with AI auto-annotation support. | 1,731 |
| [argilla-io/distilabel](https://github.com/argilla-io/distilabel) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Generate synthetic training examples with language models and send them for human review using this community-maintained framework. | 3,506 |
| [argilla-io/argilla](https://github.com/argilla-io/argilla) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Collect human ratings of generated replies in a shared workspace. The maintainers plan only patches and bug fixes. | 5,253 |
| [doccano/doccano](https://github.com/doccano/doccano) | [Synthetic Data & Annotation](#synthetic-data--annotation) | Open source annotation tool for machine learning practitioners. | 10,836 |
| [cvat-ai/cvat](https://github.com/cvat-ai/cvat) | [Synthetic Data & Annotation](#synthetic-data--annotation) | CVAT is a leading data annotation platform for image, video, audio, and 3D datasets. It offers open-source, cloud, and enterprise products, as well… | 17,390 |

</details>

## Contents

- [Large Language Models (LLMs)](#large-language-models-llms)
- [Computer Vision](#computer-vision)
- [Audio & Speech Processing](#audio--speech-processing)
- [Generative Art & Video](#generative-art--video)
- [AI Agents & Frameworks](#ai-agents--frameworks)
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

- [ollama/ollama](https://github.com/ollama/ollama) `Local` `Inference` — Download and run local language models from the command line or call them through a local HTTP API. `Go` · ⭐ 192,037 · forks 20,037 · updated 2026-12-31 · license MIT · **Reviewed**
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) `Local` `Inference` `Quantization` — Run quantized GGUF models on a CPU or offload selected layers to a GPU. `C++` · ⭐ 141,422 · forks 28,219 · updated 2026-12-31 · license MIT · **Reviewed**
- [vllm-project/vllm](https://github.com/vllm-project/vllm) `Serving` `GPU` `Production` — Serve concurrent LLM requests with continuous batching and shared prefix caching. `Python` · ⭐ 99,963 · forks 27,105 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [sgl-project/sglang](https://github.com/sgl-project/sglang) `Serving` `GPU` `Multimodal` — Serve language and vision-language models or generate rollouts for reinforcement learning. `Python` · ⭐ 40,355 · forks 12,209 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [huggingface/transformers](https://github.com/huggingface/transformers) — 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training. `Python` · ⭐ 170,557 · forks 35,671 · updated 2026-12-31 · license Apache-2.0
- [microsoft/BitNet](https://github.com/microsoft/BitNet) — Official inference framework for 1-bit LLMs `C++` · ⭐ 43,226 · forks 4,108 · updated 2026-07-27 · license MIT
- [lm-sys/FastChat](https://github.com/lm-sys/FastChat) — An open platform for training, serving, and evaluating large language models. Release repo for Vicuna and Chatbot Arena. `Python` · ⭐ 39,550 · forks 4,761 · updated 2026-05-01 · license Apache-2.0
- [HandsOnLLM/Hands-On-Large-Language-Models](https://github.com/HandsOnLLM/Hands-On-Large-Language-Models) — Official code repo for the O'Reilly Book - "Hands-On Large Language Models" `Jupyter Notebook` · ⭐ 30,823 · forks 6,963 · updated 2026-12-24 · license Apache-2.0
- [QwenLM/Qwen](https://github.com/QwenLM/Qwen) — The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. `Python` · ⭐ 22,254 · forks 2,027 · updated 2026-03-05 · license Apache-2.0
- [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) — FinGPT: Open-Source Financial Large Language Models!  Revolutionize 🔥    We release the trained model on HuggingFace. `Jupyter Notebook` · ⭐ 21,885 · forks 3,097 · updated 2026-12-31 · license MIT

## Computer Vision

- [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) `Vision` `Detection` `Training` — Train YOLO models to detect objects, segment individual instances or estimate poses. `Python` · ⭐ 64,663 · forks 12,189 · updated 2026-12-31 · license AGPL-3.0 · **Reviewed**
- [roboflow/supervision](https://github.com/roboflow/supervision) `Vision` `Detection` `Object tracking` — Draw bounding boxes on video frames and count detected objects as they cross a line. `Python` · ⭐ 52,382 · forks 5,078 · updated 2026-12-30 · license MIT · **Reviewed**
- [opencv/opencv](https://github.com/opencv/opencv) — Open Source Computer Vision Library `C++` · ⭐ 92,385 · forks 57,253 · updated 2026-12-30 · license Apache-2.0
- [ultralytics/yolov5](https://github.com/ultralytics/yolov5) — Ultralytics YOLOv5 in PyTorch for object detection, instance segmentation, classification, training, and export. `Python` · ⭐ 58,399 · forks 17,402 · updated 2026-12-31 · license AGPL-3.0
- [blakeblackshear/frigate](https://github.com/blakeblackshear/frigate) — Network video recorder (NVR) with realtime local object detection for IP cameras `Python` · ⭐ 39,133 · forks 4,111 · updated 2026-12-31 · license MIT
- [facebookresearch/detectron2](https://github.com/facebookresearch/detectron2) — Detectron2 is a platform for object detection, segmentation and other visual recognition tasks. `Python` · ⭐ 35,051 · forks 7,925 · updated 2026-12-22 · license Apache-2.0
- [WZMIAOMIAO/deep-learning-for-image-processing](https://github.com/WZMIAOMIAO/deep-learning-for-image-processing) — deep learning for image processing including classification and object-detection etc. `Python` · ⭐ 26,483 · forks 8,137 · updated 2026-01-01 · license GPL-3.0
- [pytorch/vision](https://github.com/pytorch/vision) — Datasets, Transforms and Models specific to Computer Vision `Python` · ⭐ 18,097 · forks 7,323 · updated 2026-12-31 · license BSD-3-Clause
- [PaddlePaddle/PaddleDetection](https://github.com/PaddlePaddle/PaddleDetection) — Object Detection toolkit based on PaddlePaddle. It supports object detection, instance segmentation, multiple object tracking and real-time multi-person keypoint detection. `Python` · ⭐ 14,512 · forks 3,019 · updated 2026-05-28 · license Apache-2.0
- [jacobgil/pytorch-grad-cam](https://github.com/jacobgil/pytorch-grad-cam) — Advanced AI Explainability for computer vision.  Support for CNNs, Vision Transformers, Classification, Object detection, Segmentation, Image similarity and more. `Python` · ⭐ 13,028 · forks 1,726 · updated 2026-12-13 · license MIT

## Audio & Speech Processing

- [openai/whisper](https://github.com/openai/whisper) `Speech` `Transcription` `Translation` — Transcribe recordings in their original language or translate speech into English with a multilingual model. `Python` · ⭐ 117,115 · forks 14,254 · updated 2026-08-31 · license MIT · **Reviewed**
- [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) `Speech` `Local` `Mobile` — Add offline speech recognition, voice synthesis and speaker identification to mobile or embedded apps. `C++` · ⭐ 17,061 · forks 2,118 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [cjpais/Handy](https://github.com/cjpais/Handy) — A free, open source, and extensible speech-to-text application that works completely offline. `Rust` · ⭐ 44,447 · forks 4,356 · updated 2026-12-22 · license MIT
- [m-bain/whisperX](https://github.com/m-bain/whisperX) — WhisperX:  Automatic Speech Recognition with Word-level Timestamps (& Diarization) `Python` · ⭐ 27,316 · forks 2,873 · updated 2026-12-24 · license BSD-2-Clause
- [modelscope/FunASR](https://github.com/modelscope/FunASR) — Open-source speech recognition toolkit for training, inference, streaming ASR, VAD, punctuation, speaker diarization pipelines, and OpenAI-compatible/MCP serving. `Python` · ⭐ 21,535 · forks 2,237 · updated 2026-12-31 · license MIT
- [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) — A scalable generative AI framework built for researchers and developers working on Large Language Models, Multimodal, and Speech AI (Automatic Speech Recognition and Text-to-Speech) `Python` · ⭐ 18,894 · forks 3,734 · updated 2026-12-31 · license Apache-2.0
- [alphacep/vosk-api](https://github.com/alphacep/vosk-api) — Offline speech recognition API for Android, iOS, Raspberry Pi and servers with Python, Java, C# and Node `Jupyter Notebook` · ⭐ 15,344 · forks 1,774 · updated 2026-12-15 · license Apache-2.0
- [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) — Lightweight speech recognition library and collection of quantized INT4 models bringing competitive, multilingual ASR accuracy at a tiny download size (~30–38 MiB per model) for 75 languages to every device — mobile, desktop, and browser (WebAssembly). `HTML` · ⭐ 13,908 · forks 1,467 · updated 2026-12-29 · license Apache-2.0
- [PaddlePaddle/PaddleSpeech](https://github.com/PaddlePaddle/PaddleSpeech) — Easy-to-use Speech Toolkit including Self-Supervised Learning model, SOTA/Streaming ASR with punctuation, Streaming TTS with text frontend, Speaker Verification System, End-to-End Speech Translation and Keyword Spotting. Won NAACL2022 Best Demo Award. `Python` · ⭐ 12,702 · forks 1,946 · updated 2026-08-12 · license Apache-2.0
- [QuentinFuxa/WhisperLiveKit](https://github.com/QuentinFuxa/WhisperLiveKit) — Real-time, local speech-to-text with streaming ASR, speaker diarization, translation, and OpenAI/Deepgram-compatible APIs. `Python` · ⭐ 11,511 · forks 1,200 · updated 2026-12-31 · license Apache-2.0

## Generative Art & Video

- [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) `Images` `Video` `Workflows` — Connect visual nodes to build and reuse image and video generation workflows without writing code. `Python` · ⭐ 154,103 · forks 18,644 · updated 2026-12-31 · license GPL-3.0 · **Reviewed**
- [huggingface/diffusers](https://github.com/huggingface/diffusers) `Images` `Video` `Inference` — Generate images from text in Python and swap diffusion models or schedulers to compare results. `Python` · ⭐ 35,216 · forks 7,631 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2) `Video` `Generation` — Generate 720p video from a text prompt or animate a still image with the 5B model. `Python` · ⭐ 21,754 · forks 3,112 · updated 2026-09-21 · license Apache-2.0 · **Reviewed**
- [AUTOMATIC1111/stable-diffusion-webui](https://github.com/AUTOMATIC1111/stable-diffusion-webui) — Stable Diffusion web UI `Python` · ⭐ 165,530 · forks 30,323 · updated 2026-03-02 · license AGPL-3.0
- [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) — Uncensored AI Image & Video Generator — Free AI image & video generation studio with 1000+ models (Flux, Midjourney, Kling, Sora, Veo). No content filters. Self-hosted, MIT licensed. `JavaScript` · ⭐ 40,915 · forks 7,843 · updated 2026-12-31 · license MIT
- [apple-aiml-research/ml-stable-diffusion](https://github.com/apple-aiml-research/ml-stable-diffusion) — Stable Diffusion with Core ML on Apple Silicon `Python` · ⭐ 17,963 · forks 1,076 · updated 2026-09-11 · license MIT
- [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) — Wan: Open and Advanced Large-Scale Video Generative Models `Python` · ⭐ 17,874 · forks 4,392 · updated 2026-03-05 · license Apache-2.0
- [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) — Official Python inference and LoRA trainer package for the LTX-2 audio–video generative model. `Python` · ⭐ 10,890 · forks 1,775 · updated 2026-11-24 · license Apache-2.0
- [NVlabs/Sana](https://github.com/NVlabs/Sana) — SANA & Sol: Efficient Generative Models and Full-Stack Training & Inference Engines for Image, Video, World Modeling and Robotics `Python` · ⭐ 10,108 · forks 845 · updated 2026-12-31 · license Apache-2.0
- [LykosAI/StabilityMatrix](https://github.com/LykosAI/StabilityMatrix) — Multi-Platform Package Manager for Stable Diffusion `C#` · ⭐ 9,199 · forks 644 · updated 2026-12-26 · license AGPL-3.0

## AI Agents & Frameworks

- [langchain-ai/langchain](https://github.com/langchain-ai/langchain) `Agents` `Tool use` — Build agents that call tools and switch between model providers through a common interface. `Python` · ⭐ 151,396 · forks 25,428 · updated 2026-12-31 · license MIT · **Reviewed**
- [cline/cline](https://github.com/cline/cline) `Agents` `Coding` `Human review` — Review a coding agent's proposed edits in your editor and approve terminal commands as it works. `TypeScript` · ⭐ 72,469 · forks 8,301 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) `Agents` `Multi-agent` `Workflows` — Assign roles and tasks to cooperating agents and coordinate their work with event-driven Python workflows. `Python` · ⭐ 62,433 · forks 9,726 · updated 2026-12-31 · license MIT · **Reviewed**
- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) `Agents` `Workflows` `Human review` — Build agents that save workflow state, pause for human review and resume after interruptions. `Python` · ⭐ 47,065 · forks 8,226 · updated 2026-12-31 · license MIT · **Reviewed**
- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) `MCP` `Tool use` — Build Python clients and servers that exchange tools, prompts and resources over the Model Context Protocol. `Python` · ⭐ 25,347 · forks 4,346 · updated 2026-12-23 · license MIT · **Reviewed**
- [anomalyco/opencode](https://github.com/anomalyco/opencode) — The open source coding agent. `Rust` · ⭐ 238,235 · forks 33,079 · updated 2026-12-31 · license MIT
- [openai/codex](https://github.com/openai/codex) — Coding agent that runs in your terminal `Rust` · ⭐ 140,831 · forks 22,315 · updated 2026-12-28 · license Apache-2.0
- [earendil-works/pi](https://github.com/earendil-works/pi) — AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI `TypeScript` · ⭐ 130,865 · forks 17,072 · updated 2026-12-31 · license MIT
- [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) — 🌟 The Multi-Agent Framework: First AI Software Company, Towards Natural Language Programming `Python` · ⭐ 71,902 · forks 9,183 · updated 2026-01-21 · license MIT
- [camel-ai/camel](https://github.com/camel-ai/camel) — 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org `Python` · ⭐ 18,175 · forks 2,202 · updated 2026-12-30 · license Apache-2.0

## RAG & Vector Systems

- [infiniflow/ragflow](https://github.com/infiniflow/ragflow) `RAG` `Documents` — Extract text and tables from documents and trace generated answers back to the source passages. `Go` · ⭐ 97,445 · forks 11,952 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [run-llama/llama_index](https://github.com/run-llama/llama_index) `RAG` `Retrieval` — Index your documents and retrieve relevant passages to answer questions with a language model. `Python` · ⭐ 53,426 · forks 8,968 · updated 2026-12-30 · license MIT · **Reviewed**
- [microsoft/graphrag](https://github.com/microsoft/graphrag) `RAG` `Knowledge graphs` — Build a knowledge graph from text to answer questions about relationships across documents. `Python` · ⭐ 37,584 · forks 4,006 · updated 2026-12-28 · license MIT · **Reviewed**
- [qdrant/qdrant](https://github.com/qdrant/qdrant) `Vector search` `Filtering` — Search embeddings by similarity and filter matches by metadata such as language or document type. `Rust` · ⭐ 36,251 · forks 2,999 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [chroma-core/chroma](https://github.com/chroma-core/chroma) `Vector search` `Local` — Index a collection of documents and find similar passages with a text query or your own embeddings. `Rust` · ⭐ 29,986 · forks 2,717 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [deepset-ai/haystack](https://github.com/deepset-ai/haystack) `RAG` `Retrieval` `Pipelines` — Connect retrievers, routers and language models in a Python pipeline for document search and question answering. `Python` · ⭐ 27,354 · forks 3,688 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [pathwaycom/serviette](https://github.com/pathwaycom/serviette) — A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. `Python` · ⭐ 58,523 · forks 1,531 · updated 2026-11-10 · license MIT
- [milvus-io/milvus](https://github.com/milvus-io/milvus) — Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search `Go` · ⭐ 46,973 · forks 4,395 · updated 2026-12-31 · license Apache-2.0
- [volcengine/OpenViking](https://github.com/volcengine/OpenViking) — Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. `Python` · ⭐ 44,339 · forks 3,823 · updated 2026-12-31 · license AGPL-3.0
- [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) — 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG `Python` · ⭐ 41,443 · forks 3,568 · updated 2026-12-31 · license MIT

## LLM Fine-Tuning & Post-Training

- [unslothai/unsloth](https://github.com/unslothai/unsloth) `Fine-tuning` `LoRA` `GPU` `Quantization` — Fine-tune a language model on a GPU with low-rank adapters and optional 4-bit model loading. `Python` · ⭐ 86,193 · forks 8,095 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [hiyouga/LlamaFactory](https://github.com/hiyouga/LlamaFactory) `Fine-tuning` `LoRA` `Web UI` — Select a model, dataset and training method in a web interface to fine-tune a language model. `Python` · ⭐ 76,758 · forks 9,517 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [huggingface/trl](https://github.com/huggingface/trl) `Fine-tuning` `Preferences` `RL` — Fine-tune language models using preferred and rejected replies or rewards for generated answers. `Python` · ⭐ 20,135 · forks 3,253 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) `Fine-tuning` `LoRA` `YAML` — Configure the model, dataset and adapter settings for language model fine-tuning in a reusable YAML file. `Python` · ⭐ 12,838 · forks 1,521 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [kvcache-ai/ktransformers](https://github.com/kvcache-ai/ktransformers) — A Flexible Framework for Experiencing Heterogeneous LLM Inference/Fine-tune Optimizations `Python` · ⭐ 19,834 · forks 1,640 · updated 2026-12-31 · license Apache-2.0
- [modelscope/ms-swift](https://github.com/modelscope/ms-swift) — ModelScope's open-source LLM training framework: fine-tune and post-train 1000+ LLMs, multimodal and MoE models with SFT, LoRA, RLHF, GRPO and agentic RL on Megatron, Transformers, vLLM or SGLang — from a single GPU to multi-node clusters.(AAAI 2025). `Python` · ⭐ 16,397 · forks 1,919 · updated 2026-12-31 · license Apache-2.0
- [MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup) — Fine-tune LLMs from one YAML. Layer streaming trains an 8B model on a 4 GB laptop GPU. `Python` · ⭐ 11,491 · forks 1,896 · updated 2026-12-25 · license Apache-2.0
- [oumi-ai/oumi](https://github.com/oumi-ai/oumi) — Easily fine-tune (SFT/RL), evaluate, and deploy Qwen, Gemma, or any open agentic LLM/VLM! `Python` · ⭐ 9,456 · forks 822 · updated 2026-12-31 · license Apache-2.0
- [h2oai/h2o-llmstudio](https://github.com/h2oai/h2o-llmstudio) — H2O LLM Studio - a framework and no-code GUI for fine-tuning LLMs. Documentation: https://docs.h2o.ai/h2o-llmstudio/ `Python` · ⭐ 5,200 · forks 564 · updated 2026-12-25 · license Apache-2.0
- [google/tunix](https://github.com/google/tunix) — A Lightweight LLM Post-Training Library `Python` · ⭐ 2,570 · forks 404 · updated 2026-12-31 · license Apache-2.0

## Synthetic Data & Annotation

- [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) `Data` `Annotation` — Annotate text, images, audio and video in a browser and export the labels for model training. `TypeScript` · ⭐ 28,955 · forks 3,848 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [argilla-io/argilla](https://github.com/argilla-io/argilla) `Annotation` `Preferences` `Human feedback` — Collect human ratings of generated replies in a shared workspace. The maintainers plan only patches and bug fixes. `Python` · ⭐ 5,253 · forks 525 · updated 2026-12-21 · license Apache-2.0 · **Reviewed**
- [argilla-io/distilabel](https://github.com/argilla-io/distilabel) `Synthetic data` `Pipelines` `Human feedback` — Generate synthetic training examples with language models and send them for human review using this community-maintained framework. `Python` · ⭐ 3,506 · forks 276 · updated 2026-12-21 · license Apache-2.0 · **Reviewed**
- [cvat-ai/cvat](https://github.com/cvat-ai/cvat) — CVAT is a leading data annotation platform for image, video, audio, and 3D datasets. It offers open-source, cloud, and enterprise products, as well as labeling services, with AI-assisted labeling, quality assurance, team collaboration, analytics, and developer APIs. `Python` · ⭐ 17,390 · forks 4,115 · updated 2026-12-31 · license MIT
- [doccano/doccano](https://github.com/doccano/doccano) — Open source annotation tool for machine learning practitioners. `Python` · ⭐ 10,836 · forks 1,818 · updated 2026-12-30 · license MIT
- [opendatalab/labelU](https://github.com/opendatalab/labelU) — Open-source multimodal data annotation platform with AI auto-annotation support. `Python` · ⭐ 1,731 · forks 193 · updated 2026-12-29 · license Apache-2.0
- [opendatalab/LabelLLM](https://github.com/opendatalab/LabelLLM) — The Open-Source Data Annotation Platform `TypeScript` · ⭐ 1,303 · forks 135 · updated 2026-07-02 · license Apache-2.0
- [InternScience/GraphGen](https://github.com/InternScience/GraphGen) — GraphGen: Enhancing Supervised Fine-Tuning for LLMs with Knowledge-Driven Synthetic Data Generation `Python` · ⭐ 1,246 · forks 107 · updated 2026-12-17 · license Apache-2.0
- [HuangZC0419/Label-fast](https://github.com/HuangZC0419/Label-fast) — 数据标注与分类工具 Label-Fast：离线多模态标注平台，PDF 混合标注可导出原版式标注 PDF（逐行高亮 + 图/表/公式框），覆盖文本 NER/RE、图像框选、VQA、国标分类与 RoBERTa-CRF 训练。Offline multimodal annotation toolkit with annotated-PDF export. `Python` · ⭐ 836 · forks 9 · updated 2026-12-25 · license MIT
- [Red-Hat-AI-Innovation-Team/sdg_hub](https://github.com/Red-Hat-AI-Innovation-Team/sdg_hub) — Synthetic Data Generation Toolkit for LLMs `Python` · ⭐ 178 · forks 64 · updated 2026-12-09 · license Apache-2.0

## LLM Evaluation

- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) `Evaluation` `Prompts` `Regression tests` — Run the same test cases against different prompts or models and check the outputs with assertions in CI. `TypeScript` · ⭐ 29,089 · forks 3,234 · updated 2026-12-31 · license MIT · **Reviewed**
- [confident-ai/deepeval](https://github.com/confident-ai/deepeval) `Evaluation` `Regression tests` `LLM judges` — Add model-based checks for answer relevance and other response qualities to Python test suites. `Python` · ⭐ 20,565 · forks 2,626 · updated 2026-12-29 · license Apache-2.0 · **Reviewed**
- [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas) `Evaluation` `RAG` `Retrieval` — Measure retrieval quality and check whether the claims in a generated answer are supported by the retrieved passages. `Python` · ⭐ 16,736 · forks 2,008 · updated 2026-11-14 · license Apache-2.0 · **Reviewed**
- [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) `Agents` `Evaluation` `Safety` — Build reproducible evaluations of language models and agents with custom tasks and scoring functions. `Python` · ⭐ 3,729 · forks 1,232 · updated 2026-12-31 · license MIT · **Reviewed**
- [comet-ml/opik](https://github.com/comet-ml/opik) — Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and production-ready dashboards. `Java` · ⭐ 23,749 · forks 2,113 · updated 2026-12-31 · license Apache-2.0
- [future-agi/future-agi](https://github.com/future-agi/future-agi) — Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets · Gateway · Guardrails. Self-hostable. Apache 2.0. `Python` · ⭐ 8,446 · forks 844 · updated 2026-12-31 · license Apache-2.0
- [open-compass/opencompass](https://github.com/open-compass/opencompass) — OpenCompass is an LLM evaluation platform, supporting a wide range of models from OpenAI, Anthropic, Gemini, Qwen, GLM, DeepSeek, etc, across 100+ datasets covering knowledge, reasoning, coding, science, language, long-context, and safety. `Python` · ⭐ 7,735 · forks 986 · updated 2026-12-31 · license Apache-2.0
- [allenai/olmes](https://github.com/allenai/olmes) — Reproducible, flexible LLM evaluations `Python` · ⭐ 419 · forks 115 · updated 2026-03-24 · license Apache-2.0
- [OpenBMB/UltraEval-Audio](https://github.com/OpenBMB/UltraEval-Audio) — Your faithful, impartial partner for audio evaluation — know yourself, know your rivals. 真实评测，知己知彼。A unified benchmark framework for ASR/TTS/Audio Codec/audio LLM evaluation `Python` · ⭐ 338 · forks 43 · updated 2026-12-28 · license Apache-2.0
- [booydar/babilong](https://github.com/booydar/babilong) — BABILong is a benchmark for LLM evaluation using the needle-in-a-haystack approach. `Jupyter Notebook` · ⭐ 260 · forks 33 · updated 2026-06-01 · license Apache-2.0

## LLM Observability

- [langfuse/langfuse](https://github.com/langfuse/langfuse) `Tracing` `Observability` `OpenTelemetry` — Trace model calls, retrieval and tools in one request to inspect latency, token use and costs. `TypeScript` · ⭐ 39,263 · forks 4,572 · updated 2026-12-31 · license [terms](https://github.com/langfuse/langfuse/blob/main/LICENSE) · **Reviewed**
- [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) `Tracing` `Observability` `Evaluation` — Inspect traces of LLM applications and turn individual failures into dataset examples for repeatable experiments. `Python` · ⭐ 12,900 · forks 1,469 · updated 2026-12-31 · license [terms](https://github.com/Arize-ai/phoenix/blob/main/LICENSE) · **Reviewed**
- [evidentlyai/evidently](https://github.com/evidentlyai/evidently) `Monitoring` `Observability` `Evaluation` — Compare batches of model responses and track changes in quality metrics over time with Python reports and dashboards. `Jupyter Notebook` · ⭐ 8,190 · forks 1,019 · updated 2026-09-29 · license Apache-2.0 · **Reviewed**
- [Arize-ai/openinference](https://github.com/Arize-ai/openinference) `Tracing` `OpenTelemetry` `Instrumentation` — Instrument model, retriever and tool calls with shared OpenTelemetry conventions and export spans to a trace viewer. `Python` · ⭐ 1,387 · forks 449 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [comet-ml/opik](https://github.com/comet-ml/opik) — Debug, evaluate, and monitor your LLM applications, RAG systems, and agentic workflows with comprehensive tracing, automated evaluations, and production-ready dashboards. `Java` · ⭐ 23,749 · forks 2,113 · updated 2026-12-31 · license Apache-2.0
- [openobserve/openobserve](https://github.com/openobserve/openobserve) — Open source observability platform for logs, metrics, traces, RUM (web, android, ios), Session replay, pipelines, SLO and LLM observability. A sophisticated, simple and highly performant alternative to Datadog, Splunk, and Elasticsearch with 140x lower storage costs and single binary deployment. `TypeScript` · ⭐ 23,567 · forks 1,253 · updated 2026-12-31 · license AGPL-3.0
- [future-agi/future-agi](https://github.com/future-agi/future-agi) — Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets · Gateway · Guardrails. Self-hostable. Apache 2.0. `Python` · ⭐ 8,446 · forks 844 · updated 2026-12-31 · license Apache-2.0
- [Helicone/helicone](https://github.com/Helicone/helicone) — 🧊 Open source LLM observability platform. One line of code to monitor, evaluate, and experiment. YC W23 🍓 `TypeScript` · ⭐ 6,339 · forks 733 · updated 2026-12-20 · license Apache-2.0
- [openlit/openlit](https://github.com/openlit/openlit) — Open-source intelligence layer for AI ROI: OpenTelemetry-native AI agent & LLM observability with evals, guardrails, prompt management, cost & GPU monitoring. Self-host free. `TypeScript` · ⭐ 3,192 · forks 559 · updated 2026-12-30 · license Apache-2.0
- [comet-ml/opik-mcp](https://github.com/comet-ml/opik-mcp) — Model Context Protocol (MCP) server for Opik, the open-source LLM observability and evaluation platform, built by Comet. Read traces, log scores, and manage prompts from Claude Code, Cursor, or VS Code. `Python` · ⭐ 227 · forks 39 · updated 2026-12-30 · license Apache-2.0

## LLM Guardrails & Safety Testing

- [NVIDIA/garak](https://github.com/NVIDIA/garak) `Safety` `Evaluation` `Regression tests` — Review offline model safety test reports to identify failure patterns before deploying a new model version. `Python` · ⭐ 13,821 · forks 2,037 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [NVIDIA-NeMo/Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) `Guardrails` `Tool use` `Safety` — Apply programmable rules to user input, model responses and tool calls before an agent acts. `Python` · ⭐ 7,906 · forks 988 · updated 2026-12-30 · license [terms](https://github.com/NVIDIA-NeMo/Guardrails/blob/develop/LICENSE.md) · **Reviewed**
- [confident-ai/deepteam](https://github.com/confident-ai/deepteam) — DeepTeam is a framework to red team LLMs and AI agents. `Python` · ⭐ 3,185 · forks 530 · updated 2026-12-10 · license Apache-2.0
- [msoedov/agentic_security](https://github.com/msoedov/agentic_security) — Agentic LLM Vulnerability Scanner / AI red teaming harness 🧪 `Python` · ⭐ 2,106 · forks 464 · updated 2026-12-31 · license Apache-2.0
- [gabotechs/dep-tree](https://github.com/gabotechs/dep-tree) — Formal architecture specs, deterministic CI & LLM-agent guardrails, and 3D dependency graphs for TypeScript/JS, Python, Rust, and Go. `Go` · ⭐ 1,731 · forks 61 · updated 2026-12-30 · license MIT
- [sherwinvishesh/SurrogateShield](https://github.com/sherwinvishesh/SurrogateShield) — A privacy-first guardrail for LLMs and RAG pipelines. SurrogateShield detects, redacts, and reconstructs sensitive PII data on the fly while defending against adversarial attacks. `Python` · ⭐ 1,028 · forks 167 · updated 2026-10-16 · license Apache-2.0

## MLOps & Data Engineering

- [apache/airflow](https://github.com/apache/airflow) `Pipelines` `Scheduling` — Define task dependencies in Python, schedule data pipelines and investigate failed runs in a web interface. `Python` · ⭐ 48,135 · forks 18,848 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [mlflow/mlflow](https://github.com/mlflow/mlflow) `Experiment tracking` `Deployment` `Production` — Compare parameters and metrics across training runs and register model versions for deployment. `Python` · ⭐ 30,919 · forks 6,881 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) `Pipelines` `Scheduling` — Turn Python functions into data pipelines that retry failed tasks and respond to events. `Python` · ⭐ 24,415 · forks 2,824 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [treeverse/dvc](https://github.com/treeverse/dvc) `Data` `Versioning` — Track dataset and model versions in Git while keeping large files in remote storage. `Python` · ⭐ 16,079 · forks 1,374 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [vectordotdev/vector](https://github.com/vectordotdev/vector) — A high-performance observability data pipeline. `Rust` · ⭐ 23,238 · forks 2,505 · updated 2026-12-31 · license MPL-2.0
- [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) — FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. `Python` · ⭐ 18,166 · forks 1,800 · updated 2026-12-28 · license Apache-2.0
- [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) — High-speed Large Language Model Serving for Local Deployment `C++` · ⭐ 9,933 · forks 622 · updated 2026-05-11 · license MIT
- [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) — 🧙 Build, run, and manage data pipelines for integrating and transforming data. `Python` · ⭐ 8,871 · forks 1,015 · updated 2026-12-15 · license Apache-2.0
- [clearml/clearml](https://github.com/clearml/clearml) — ClearML - Auto-Magical CI/CD to streamline your AI workload. Experiment Management, Data Management, Pipeline, Orchestration, Scheduling & Serving in one MLOps/LLMOps solution `Python` · ⭐ 6,999 · forks 839 · updated 2026-12-22 · license Apache-2.0
- [cloudquery/cloudquery](https://github.com/cloudquery/cloudquery) — Data pipelines for cloud config and security data. Build cloud asset inventory, CSPM, FinOps, and vulnerability management solutions. Extract from AWS, Azure, GCP, and 70+ cloud and SaaS sources. `Go` · ⭐ 6,602 · forks 566 · updated 2026-12-30 · license MPL-2.0

## Datasets & Training Data

- [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) `Coding` `Agents` `Evaluation` — Test coding agents against real GitHub issues and check their proposed patches with repository tests. `Python` · ⭐ 6,390 · forks 1,106 · updated 2026-09-18 · license MIT · **Reviewed**
- [opendatalab/OmniDocBench](https://github.com/opendatalab/OmniDocBench) `Documents` `Evaluation` — Evaluate document parsers on annotated pages with complex layouts, tables and formulas in this research-only dataset. `Python` · ⭐ 2,241 · forks 225 · updated 2026-12-30 · license Apache-2.0 · **Reviewed**
- [allenai/dolma](https://github.com/allenai/dolma) `Text` `Pretraining` — Pretrain language models on the ODC-BY text and code corpus used for OLMo. `Python` · ⭐ 1,580 · forks 208 · updated 2026-08-24 · license Apache-2.0 · **Reviewed**
- [onyx-dot-app/EnterpriseRAG-Bench](https://github.com/onyx-dot-app/EnterpriseRAG-Bench) `RAG` `Evaluation` — Test retrieval on 500 questions about a fictional company using its simulated emails, chats and documents. `N/A` · ⭐ 678 · forks 83 · updated 2026-09-03 · license MIT · **Reviewed**
- [common-voice/cv-dataset](https://github.com/common-voice/cv-dataset) `Speech` `Data` — Find multilingual speech recordings and transcripts for training and evaluating speech recognition systems. `JavaScript` · ⭐ 182 · forks 19 · updated 2026-12-12 · license MPL-2.0 · **Reviewed**

## Reinforcement Learning

- [DLR-RM/stable-baselines3](https://github.com/DLR-RM/stable-baselines3) `RL` `Training` — Train agents in Gymnasium environments with PyTorch implementations of PPO, DQN and other algorithms. `Python` · ⭐ 14,179 · forks 2,194 · updated 2026-12-11 · license MIT · **Reviewed**
- [Farama-Foundation/Gymnasium](https://github.com/Farama-Foundation/Gymnasium) `RL` `Environments` — Train and compare reinforcement learning agents across environments that share a standard Python API. `Python` · ⭐ 12,976 · forks 1,604 · updated 2026-12-28 · license MIT · **Reviewed**
- [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) `RL` `Multi-agent` `Environments` — Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. `Python` · ⭐ 3,580 · forks 597 · updated 2026-12-29 · license MIT · **Reviewed**
- [AI4Finance-Foundation/FinRL](https://github.com/AI4Finance-Foundation/FinRL) — FinRL®:  Financial Reinforcement Learning. 🔥 `Jupyter Notebook` · ⭐ 17,432 · forks 3,714 · updated 2026-12-31 · license MIT

## Machine Learning Frameworks

- [tensorflow/tensorflow](https://github.com/tensorflow/tensorflow) `Training` `Deployment` — Train neural networks and export them for deployment on servers, browsers and mobile devices. `C++` · ⭐ 200,477 · forks 76,848 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [pytorch/pytorch](https://github.com/pytorch/pytorch) `Training` `GPU` — Build and train neural networks in Python with automatic differentiation and GPU acceleration. `Python` · ⭐ 106,596 · forks 30,441 · updated 2026-12-31 · license [terms](https://github.com/pytorch/pytorch/blob/main/LICENSE) · **Reviewed**
- [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) `Training` `Evaluation` `Pipelines` — Combine preprocessing, model fitting and cross-validation in reproducible Python pipelines. `Python` · ⭐ 68,850 · forks 27,876 · updated 2026-12-31 · license BSD-3-Clause · **Reviewed**
- [jax-ml/jax](https://github.com/jax-ml/jax) `Training` `GPU` `TPU` — Differentiate, vectorize and compile NumPy-style functions for CPUs, GPUs and TPUs. `Python` · ⭐ 36,862 · forks 4,042 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [PaddlePaddle/Paddle](https://github.com/PaddlePaddle/Paddle) — PArallel Distributed Deep LEarning: Machine Learning Framework from Industrial Practice （『飞桨』核心框架，深度学习&机器学习高性能单机、分布式训练和跨平台部署） `Python` · ⭐ 24,168 · forks 6,027 · updated 2026-12-31 · license Apache-2.0
- [RasaHQ/rasa](https://github.com/RasaHQ/rasa) — 💬   Open source machine learning framework to automate text- and voice-based conversations: NLU, dialogue management, connect to Slack, Facebook, and more - Create chatbots and voice assistants `Python` · ⭐ 21,427 · forks 4,902 · updated 2026-12-13 · license Apache-2.0
- [tracel-ai/burn](https://github.com/tracel-ai/burn) — Burn is a next generation tensor library and Deep Learning Framework that doesn't compromise on flexibility, efficiency and portability. `Rust` · ⭐ 16,533 · forks 1,197 · updated 2026-12-31 · license Apache-2.0
- [dotnet/machinelearning](https://github.com/dotnet/machinelearning) — ML.NET is an open source and cross-platform machine learning framework for .NET. `C#` · ⭐ 9,355 · forks 1,983 · updated 2026-12-28 · license MIT
- [deepjavalibrary/djl](https://github.com/deepjavalibrary/djl) — An Engine-Agnostic Deep Learning Framework in Java `Java` · ⭐ 4,870 · forks 769 · updated 2026-12-29 · license Apache-2.0
- [rust-ml/linfa](https://github.com/rust-ml/linfa) — A Rust machine learning framework. `Rust` · ⭐ 4,797 · forks 350 · updated 2026-12-28 · license Apache-2.0

## Ethics, Safety & Alignment

- [huggingface/alignment-handbook](https://github.com/huggingface/alignment-handbook) `Fine-tuning` `Alignment` — Fine-tune chat models on preference data with recipes for direct preference optimization. `Python` · ⭐ 5,739 · forks 500 · updated 2026-09-23 · license Apache-2.0 · **Reviewed**
- [Trusted-AI/AIF360](https://github.com/Trusted-AI/AIF360) `Fairness` `Evaluation` — Measure disparities across demographic groups and compare bias mitigation methods in Python or R. `Python` · ⭐ 2,897 · forks 937 · updated 2026-06-15 · license Apache-2.0 · **Reviewed**
- [whitecircle/rise](https://github.com/whitecircle/rise) `Images` `Safety` `Evaluation` — Evaluate the safeguards of text-to-image models by comparing automated red-teaming strategies. `Python` · ⭐ 150 · forks 24 · updated 2026-10-14 · license Apache-2.0 · **Reviewed**
- [ifixai-ai/iFixAi](https://github.com/ifixai-ai/iFixAi) — Independent Auditing of AI Agents. Run by human or the agent itself, to answer the most crucial question in the AI Agent Economy. Is the agent doing what is supposed to do? With iFixAi you can have this answer in less than 120 seconds. `Python` · ⭐ 47,296 · forks 1,868 · updated 2026-12-24 · license Apache-2.0
- [Tencent/AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) — A full-stack AI Red Teaming platform securing AI ecosystems via Agent Scan, Skills Scan, MCP scan, AI Infra scan and LLM jailbreak evaluation. `Python` · ⭐ 8,139 · forks 927 · updated 2026-12-31 · license Apache-2.0
- [microsoft/agent-governance-toolkit](https://github.com/microsoft/agent-governance-toolkit) — AI Agent Governance Toolkit — Policy enforcement, zero-trust identity, execution sandboxing, and reliability engineering for autonomous AI agents. Covers 10/10 OWASP Agentic Top 10. `Python` · ⭐ 6,884 · forks 1,110 · updated 2026-12-29 · license MIT
- [microsoft/PyRIT](https://github.com/microsoft/PyRIT) — Open-source AI red teaming toolkit from Microsoft. Test generative AI systems with automated scans, adaptive multi-turn attacks, and a web UI. `Python` · ⭐ 5,504 · forks 1,365 · updated 2026-12-31 · license MIT

## Edge AI & Quantization

- [alibaba/MNN](https://github.com/alibaba/MNN) `Mobile` `Local` `Inference` — Run language and multimodal models locally on Android and iOS devices. `C++` · ⭐ 16,889 · forks 2,621 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [bitsandbytes-foundation/bitsandbytes](https://github.com/bitsandbytes-foundation/bitsandbytes) `Quantization` `Fine-tuning` — Reduce memory use in PyTorch with 8-bit optimizers or fine-tune 4-bit language models with QLoRA. `Python` · ⭐ 8,583 · forks 990 · updated 2026-12-14 · license MIT · **Reviewed**
- [NVIDIA/Model-Optimizer](https://github.com/NVIDIA/Model-Optimizer) `Quantization` `Deployment` `GPU` — Quantize pretrained language models and export checkpoints for inference with TensorRT-LLM or vLLM. `Python` · ⭐ 5,901 · forks 910 · updated 2026-12-31 · license Apache-2.0 · **Reviewed**
- [nunchux-ai/nunchaku](https://github.com/nunchux-ai/nunchaku) `Quantization` `Images` `GPU` — Run 4-bit diffusion models such as FLUX and Qwen-Image on NVIDIA GPUs with SVDQuant. `Python` · ⭐ 3,979 · forks 294 · updated 2026-09-06 · license Apache-2.0 · **Reviewed**
- [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr) — Lightweight speech recognition library and collection of quantized INT4 models bringing competitive, multilingual ASR accuracy at a tiny download size (~30–38 MiB per model) for 75 languages to every device — mobile, desktop, and browser (WebAssembly). `HTML` · ⭐ 13,908 · forks 1,467 · updated 2026-12-29 · license Apache-2.0
- [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) — Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac, iPhone, Android, Windows. `C++` · ⭐ 10,905 · forks 1,285 · updated 2026-12-24 · license Apache-2.0
- [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) — LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. `C++` · ⭐ 7,324 · forks 857 · updated 2026-12-31 · license Apache-2.0
- [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) — GGUF Quantization support for native ComfyUI models `Python` · ⭐ 4,382 · forks 489 · updated 2026-01-12 · license Apache-2.0
- [thu-ml/SageAttention](https://github.com/thu-ml/SageAttention) — [ICLR2025, ICML2025, NeurIPS2025 Spotlight] Quantized Attention achieves speedup of 2-5x compared to FlashAttention, without losing end-to-end metrics across language, image, and video models. `Cuda` · ⭐ 4,062 · forks 593 · updated 2026-12-04 · license Apache-2.0
- [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) — Vector (and Scalar) Quantization, in Pytorch `Python` · ⭐ 4,039 · forks 348 · updated 2026-12-21 · license MIT

---
[How projects are selected](CURATION_PROMPT.md)

Licenses refer to the repositories. Models and datasets may have separate terms.
