# Awesome AI

Find AI tools, frameworks and datasets [by task](#contents). The catalog updates daily with reviewed picks and GitHub search results.

[Compare tools](#compare-tools) · [Weekly discovery](#weekly-discovery) · [Suggest a project or correct a listing](CONTRIBUTING.md)

> Last Updated: 2026-12-28 (UTC)

## Compare tools

Run the same experiment with two tools on your own data. To find more options, search the [catalog](#contents) for tags such as `Local`, `GPU` or `RAG`.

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

### How the pieces fit together

A customer asks, “Can I return this order?” The agent retrieves the return policy from a vector database and checks the purchase date through a Model Context Protocol (MCP) tool. The model drafts a reply citing the policy.

```mermaid
flowchart TD
    Q[Customer question] --> A[Agent workflow]
    A <-->|Prompts and responses| M[Model runtime]
    A <-->|Document search| V[Vector database]
    A <-->|Authorized order lookup| T[MCP tool]
    A --> G[Check the reply against both sources]
    G --> R[Reply or escalate]
    R -.-> E[Evaluate on sample questions]
```

## Weekly discovery

Comparing 2026-12-21 and 2026-12-28 (UTC). 79 projects appeared on both lists.

Each preview highlights up to 5 projects, with at most 2 per category when possible.

### Biggest star gains

| Project | Category | Stars | 7-day gain |
| --- | --- | ---: | ---: |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | [MLOps & Data Engineering](#mlops--data-engineering) | 30,731 | +1,411 |
| [openai/whisper](https://github.com/openai/whisper) | [Audio & Speech Processing](#audio--speech-processing) | 116,664 | +1,401 |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | [Large Language Models (LLMs)](#large-language-models-llms) | 141,061 | +973 |
| [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) | [Generative Art & Video](#generative-art--video) | 40,514 | +844 |
| [ollama/ollama](https://github.com/ollama/ollama) | [Large Language Models (LLMs)](#large-language-models-llms) | 191,731 | +780 |

### New to the list

Showing 5 of 29 new or returning projects since 2026-12-21, starting with the fewest stars.

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) | [Reinforcement Learning](#reinforcement-learning) | Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. | 3,574 |
| [off-grid-ai/OGAM](https://github.com/off-grid-ai/OGAM) | [Edge AI & Quantization](#edge-ai--quantization) | The Swiss Army Knife of Offline AI. Chat, see, speak, and generate images on your phone or Mac — GGUF LLMs, vision, Whisper speech-to-text, Stable… | 4,001 |
| [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) | [Edge AI & Quantization](#edge-ai--quantization) | Vector (and Scalar) Quantization, in Pytorch | 4,039 |
| [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | [MLOps & Data Engineering](#mlops--data-engineering) | Evidently is ​​an open-source ML and LLM observability framework. Evaluate, test, and monitor any AI-powered system or data pipeline. From tabular… | 8,177 |
| [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) | [MLOps & Data Engineering](#mlops--data-engineering) | 🧙 Build, run, and manage data pipelines for integrating and transforming data. | 8,870 |

<details>
<summary>Browse all 29 new or returning projects by category</summary>

| Project | Category | What it does | Stars |
| --- | --- | --- | ---: |
| [camel-ai/camel](https://github.com/camel-ai/camel) | [AI Agents & Frameworks](#ai-agents--frameworks) | 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org | 18,171 |
| [earendil-works/pi](https://github.com/earendil-works/pi) | [AI Agents & Frameworks](#ai-agents--frameworks) | AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI | 130,198 |
| [openai/codex](https://github.com/openai/codex) | [AI Agents & Frameworks](#ai-agents--frameworks) | Coding agent that runs in your terminal | 140,421 |
| [anomalyco/opencode](https://github.com/anomalyco/opencode) | [AI Agents & Frameworks](#ai-agents--frameworks) | The open source coding agent. | 237,190 |
| [Const-me/Whisper](https://github.com/Const-me/Whisper) | [Audio & Speech Processing](#audio--speech-processing) | High-performance GPGPU inference of OpenAI's Whisper automatic speech recognition (ASR) model | 10,722 |
| [off-grid-ai/OGAM](https://github.com/off-grid-ai/OGAM) | [Edge AI & Quantization](#edge-ai--quantization) | The Swiss Army Knife of Offline AI. Chat, see, speak, and generate images on your phone or Mac — GGUF LLMs, vision, Whisper speech-to-text, Stable… | 4,001 |
| [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) | [Edge AI & Quantization](#edge-ai--quantization) | Vector (and Scalar) Quantization, in Pytorch | 4,039 |
| [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) | [Edge AI & Quantization](#edge-ai--quantization) | LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. | 7,298 |
| [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) | [Edge AI & Quantization](#edge-ai--quantization) | Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac,… | 10,453 |
| [huggingface/diffusers](https://github.com/huggingface/diffusers) | [Generative Art & Video](#generative-art--video) | Generate images from text in Python and swap diffusion models or schedulers to compare results. | 35,209 |
| [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | [Generative Art & Video](#generative-art--video) | Connect visual nodes to build and reuse image and video generation workflows without writing code. | 153,600 |
| [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | [Large Language Models (LLMs)](#large-language-models-llms) | FinGPT: Open-Source Financial Large Language Models! Revolutionize 🔥 We release the trained model on HuggingFace. | 21,871 |
| [QwenLM/Qwen](https://github.com/QwenLM/Qwen) | [Large Language Models (LLMs)](#large-language-models-llms) | The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. | 22,247 |
| [evidentlyai/evidently](https://github.com/evidentlyai/evidently) | [MLOps & Data Engineering](#mlops--data-engineering) | Evidently is ​​an open-source ML and LLM observability framework. Evaluate, test, and monitor any AI-powered system or data pipeline. From tabular… | 8,177 |
| [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) | [MLOps & Data Engineering](#mlops--data-engineering) | 🧙 Build, run, and manage data pipelines for integrating and transforming data. | 8,870 |
| [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) | [MLOps & Data Engineering](#mlops--data-engineering) | High-speed Large Language Model Serving for Local Deployment | 9,930 |
| [treeverse/dvc](https://github.com/treeverse/dvc) | [MLOps & Data Engineering](#mlops--data-engineering) | Track dataset and model versions in Git while keeping large files in remote storage. | 16,068 |
| [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) | [MLOps & Data Engineering](#mlops--data-engineering) | FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. | 18,157 |
| [vectordotdev/vector](https://github.com/vectordotdev/vector) | [MLOps & Data Engineering](#mlops--data-engineering) | A high-performance observability data pipeline. | 23,240 |
| [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) | [MLOps & Data Engineering](#mlops--data-engineering) | Turn Python functions into data pipelines that retry failed tasks and respond to events. | 24,400 |
| [deepset-ai/haystack](https://github.com/deepset-ai/haystack) | [RAG & Vector Systems](#rag--vector-systems) | Connect retrievers, routers and language models in a Python pipeline for document search and question answering. | 27,340 |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | [RAG & Vector Systems](#rag--vector-systems) | Index a collection of documents and find similar passages with a text query or your own embeddings. | 29,970 |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | [RAG & Vector Systems](#rag--vector-systems) | Build a knowledge graph from text to answer questions about relationships across documents. | 37,555 |
| [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) | [RAG & Vector Systems](#rag--vector-systems) | 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG | 41,440 |
| [volcengine/OpenViking](https://github.com/volcengine/OpenViking) | [RAG & Vector Systems](#rag--vector-systems) | Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. | 44,195 |
| [milvus-io/milvus](https://github.com/milvus-io/milvus) | [RAG & Vector Systems](#rag--vector-systems) | Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search | 46,962 |
| [pathwaycom/serviette](https://github.com/pathwaycom/serviette) | [RAG & Vector Systems](#rag--vector-systems) | A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. | 58,530 |
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | [RAG & Vector Systems](#rag--vector-systems) | Extract text and tables from documents and trace generated answers back to the source passages. | 96,213 |
| [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) | [Reinforcement Learning](#reinforcement-learning) | Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. | 3,574 |

</details>

## Contents

- [Large Language Models (LLMs)](#large-language-models-llms)
- [Computer Vision](#computer-vision)
- [Audio & Speech Processing](#audio--speech-processing)
- [Generative Art & Video](#generative-art--video)
- [AI Agents & Frameworks](#ai-agents--frameworks)
- [RAG & Vector Systems](#rag--vector-systems)
- [MLOps & Data Engineering](#mlops--data-engineering)
- [Datasets & Training Data](#datasets--training-data)
- [Reinforcement Learning](#reinforcement-learning)
- [Machine Learning Frameworks](#machine-learning-frameworks)
- [Ethics, Safety & Alignment](#ethics-safety--alignment)
- [Edge AI & Quantization](#edge-ai--quantization)

## Large Language Models (LLMs)

- [ollama/ollama](https://github.com/ollama/ollama) `Local` `Inference` — Download and run local language models from the command line or call them through a local HTTP API. `Go` · ⭐ 191,731 · forks 19,962 · updated 2026-12-28 · license MIT · **Reviewed**
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) `Local` `Inference` `Quantization` — Run quantized GGUF models on a CPU or offload selected layers to a GPU. `C++` · ⭐ 141,061 · forks 28,035 · updated 2026-12-28 · license MIT · **Reviewed**
- [vllm-project/vllm](https://github.com/vllm-project/vllm) `Serving` `GPU` `Production` — Serve concurrent LLM requests with continuous batching and shared prefix caching. `Python` · ⭐ 99,773 · forks 26,951 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [sgl-project/sglang](https://github.com/sgl-project/sglang) `Serving` `GPU` `Multimodal` — Serve language and vision-language models or generate rollouts for reinforcement learning. `Python` · ⭐ 40,271 · forks 12,102 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [huggingface/transformers](https://github.com/huggingface/transformers) — 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training. `Python` · ⭐ 170,458 · forks 35,647 · updated 2026-12-28 · license Apache-2.0
- [microsoft/BitNet](https://github.com/microsoft/BitNet) — Official inference framework for 1-bit LLMs `C++` · ⭐ 43,100 · forks 4,091 · updated 2026-07-27 · license MIT
- [lm-sys/FastChat](https://github.com/lm-sys/FastChat) — An open platform for training, serving, and evaluating large language models. Release repo for Vicuna and Chatbot Arena. `Python` · ⭐ 39,552 · forks 4,761 · updated 2026-05-01 · license Apache-2.0
- [HandsOnLLM/Hands-On-Large-Language-Models](https://github.com/HandsOnLLM/Hands-On-Large-Language-Models) — Official code repo for the O'Reilly Book - "Hands-On Large Language Models" `Jupyter Notebook` · ⭐ 30,789 · forks 6,962 · updated 2026-12-24 · license Apache-2.0
- [QwenLM/Qwen](https://github.com/QwenLM/Qwen) — The official repo of Qwen (通义千问) chat & pretrained large language model proposed by Alibaba Group. `Python` · ⭐ 22,247 · forks 2,025 · updated 2026-03-05 · license Apache-2.0
- [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) — FinGPT: Open-Source Financial Large Language Models!  Revolutionize 🔥    We release the trained model on HuggingFace. `Jupyter Notebook` · ⭐ 21,871 · forks 3,089 · updated 2026-12-15 · license MIT

## Computer Vision

- [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) `Vision` `Detection` `Training` — Train YOLO models to detect objects, segment individual instances or estimate poses. `Python` · ⭐ 64,598 · forks 12,169 · updated 2026-12-28 · license AGPL-3.0 · **Reviewed**
- [roboflow/supervision](https://github.com/roboflow/supervision) `Vision` `Detection` `Object tracking` — Draw bounding boxes on video frames and count detected objects as they cross a line. `Python` · ⭐ 52,347 · forks 5,063 · updated 2026-12-28 · license MIT · **Reviewed**
- [opencv/opencv](https://github.com/opencv/opencv) — Open Source Computer Vision Library `C++` · ⭐ 92,234 · forks 57,211 · updated 2026-12-26 · license Apache-2.0
- [ultralytics/yolov5](https://github.com/ultralytics/yolov5) — Ultralytics YOLOv5 in PyTorch for object detection, instance segmentation, classification, training, and export. `Python` · ⭐ 58,405 · forks 17,399 · updated 2026-12-28 · license AGPL-3.0
- [blakeblackshear/frigate](https://github.com/blakeblackshear/frigate) — Network video recorder (NVR) with realtime local object detection for IP cameras `Python` · ⭐ 39,028 · forks 4,104 · updated 2026-12-28 · license MIT
- [facebookresearch/detectron2](https://github.com/facebookresearch/detectron2) — Detectron2 is a platform for object detection, segmentation and other visual recognition tasks. `Python` · ⭐ 35,041 · forks 7,926 · updated 2026-12-22 · license Apache-2.0
- [WZMIAOMIAO/deep-learning-for-image-processing](https://github.com/WZMIAOMIAO/deep-learning-for-image-processing) — deep learning for image processing including classification and object-detection etc. `Python` · ⭐ 26,481 · forks 8,138 · updated 2026-01-01 · license GPL-3.0
- [pytorch/vision](https://github.com/pytorch/vision) — Datasets, Transforms and Models specific to Computer Vision `Python` · ⭐ 18,092 · forks 7,320 · updated 2026-12-28 · license BSD-3-Clause
- [PaddlePaddle/PaddleDetection](https://github.com/PaddlePaddle/PaddleDetection) — Object Detection toolkit based on PaddlePaddle. It supports object detection, instance segmentation, multiple object tracking and real-time multi-person keypoint detection. `Python` · ⭐ 14,510 · forks 3,021 · updated 2026-05-28 · license Apache-2.0
- [jacobgil/pytorch-grad-cam](https://github.com/jacobgil/pytorch-grad-cam) — Advanced AI Explainability for computer vision.  Support for CNNs, Vision Transformers, Classification, Object detection, Segmentation, Image similarity and more. `Python` · ⭐ 13,030 · forks 1,726 · updated 2026-12-13 · license MIT

## Audio & Speech Processing

- [openai/whisper](https://github.com/openai/whisper) `Speech` `Transcription` `Translation` — Transcribe recordings in their original language or translate speech into English with a multilingual model. `Python` · ⭐ 116,664 · forks 14,159 · updated 2026-08-31 · license MIT · **Reviewed**
- [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) `Speech` `Local` `Mobile` — Add offline speech recognition, voice synthesis and speaker identification to mobile or embedded apps. `C++` · ⭐ 16,955 · forks 2,091 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [cjpais/Handy](https://github.com/cjpais/Handy) — A free, open source, and extensible speech-to-text application that works completely offline. `Rust` · ⭐ 44,172 · forks 4,310 · updated 2026-12-22 · license MIT
- [m-bain/whisperX](https://github.com/m-bain/whisperX) — WhisperX:  Automatic Speech Recognition with Word-level Timestamps (& Diarization) `Python` · ⭐ 27,243 · forks 2,850 · updated 2026-12-24 · license BSD-2-Clause
- [modelscope/FunASR](https://github.com/modelscope/FunASR) — Open-source speech recognition toolkit for training, inference, streaming ASR, VAD, punctuation, speaker diarization pipelines, and OpenAI-compatible/MCP serving. `Python` · ⭐ 21,499 · forks 2,222 · updated 2026-12-28 · license MIT
- [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) — A scalable generative AI framework built for researchers and developers working on Large Language Models, Multimodal, and Speech AI (Automatic Speech Recognition and Text-to-Speech) `Python` · ⭐ 18,880 · forks 3,727 · updated 2026-12-28 · license Apache-2.0
- [alphacep/vosk-api](https://github.com/alphacep/vosk-api) — Offline speech recognition API for Android, iOS, Raspberry Pi and servers with Python, Java, C# and Node `Jupyter Notebook` · ⭐ 15,344 · forks 1,773 · updated 2026-12-15 · license Apache-2.0
- [PaddlePaddle/PaddleSpeech](https://github.com/PaddlePaddle/PaddleSpeech) — Easy-to-use Speech Toolkit including Self-Supervised Learning model, SOTA/Streaming ASR with punctuation, Streaming TTS with text frontend, Speaker Verification System, End-to-End Speech Translation and Keyword Spotting. Won NAACL2022 Best Demo Award. `Python` · ⭐ 12,703 · forks 1,948 · updated 2026-08-12 · license Apache-2.0
- [QuentinFuxa/WhisperLiveKit](https://github.com/QuentinFuxa/WhisperLiveKit) — Real-time, local speech-to-text with streaming ASR, speaker diarization, translation, and OpenAI/Deepgram-compatible APIs. `Python` · ⭐ 11,503 · forks 1,192 · updated 2026-12-28 · license Apache-2.0
- [Const-me/Whisper](https://github.com/Const-me/Whisper) — High-performance GPGPU inference of OpenAI's Whisper automatic speech recognition (ASR) model `C++` · ⭐ 10,722 · forks 981 · updated 2026-09-22 · license MPL-2.0

## Generative Art & Video

- [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) `Images` `Video` `Workflows` — Connect visual nodes to build and reuse image and video generation workflows without writing code. `Python` · ⭐ 153,600 · forks 18,562 · updated 2026-12-28 · license GPL-3.0 · **Reviewed**
- [huggingface/diffusers](https://github.com/huggingface/diffusers) `Images` `Video` `Inference` — Generate images from text in Python and swap diffusion models or schedulers to compare results. `Python` · ⭐ 35,209 · forks 7,629 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2) `Video` `Generation` — Generate 720p video from a text prompt or animate a still image with the 5B model. `Python` · ⭐ 21,230 · forks 3,059 · updated 2026-09-21 · license Apache-2.0 · **Reviewed**
- [AUTOMATIC1111/stable-diffusion-webui](https://github.com/AUTOMATIC1111/stable-diffusion-webui) — Stable Diffusion web UI `Python` · ⭐ 165,538 · forks 30,343 · updated 2026-03-02 · license AGPL-3.0
- [Anil-matcha/Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI) — Uncensored AI Image & Video Generator — Free AI image & video generation studio with 1000+ models (Flux, Midjourney, Kling, Sora, Veo). No content filters. Self-hosted, MIT licensed. `JavaScript` · ⭐ 40,514 · forks 7,770 · updated 2026-12-28 · license MIT
- [apple-aiml-research/ml-stable-diffusion](https://github.com/apple-aiml-research/ml-stable-diffusion) — Stable Diffusion with Core ML on Apple Silicon `Python` · ⭐ 17,962 · forks 1,076 · updated 2026-09-11 · license MIT
- [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) — Wan: Open and Advanced Large-Scale Video Generative Models `Python` · ⭐ 17,846 · forks 4,373 · updated 2026-03-05 · license Apache-2.0
- [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) — Official Python inference and LoRA trainer package for the LTX-2 audio–video generative model. `Python` · ⭐ 10,847 · forks 1,762 · updated 2026-11-24 · license Apache-2.0
- [NVlabs/Sana](https://github.com/NVlabs/Sana) — SANA & Sol: Efficient Generative Models and Full-Stack Training & Inference Engines for Image, Video, World Modeling and Robotics `Python` · ⭐ 10,097 · forks 843 · updated 2026-12-26 · license Apache-2.0
- [LykosAI/StabilityMatrix](https://github.com/LykosAI/StabilityMatrix) — Multi-Platform Package Manager for Stable Diffusion `C#` · ⭐ 9,197 · forks 641 · updated 2026-12-26 · license AGPL-3.0

## AI Agents & Frameworks

- [langchain-ai/langchain](https://github.com/langchain-ai/langchain) `Agents` `Tool use` — Build agents that call tools and switch between model providers through a common interface. `Python` · ⭐ 151,294 · forks 25,409 · updated 2026-12-28 · license MIT · **Reviewed**
- [cline/cline](https://github.com/cline/cline) `Agents` `Coding` `Human review` — Review a coding agent's proposed edits in your editor and approve terminal commands as it works. `TypeScript` · ⭐ 72,414 · forks 8,282 · updated 2026-12-23 · license Apache-2.0 · **Reviewed**
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) `Agents` `Multi-agent` `Workflows` — Assign roles and tasks to cooperating agents and coordinate their work with event-driven Python workflows. `Python` · ⭐ 62,342 · forks 9,687 · updated 2026-12-28 · license MIT · **Reviewed**
- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) `Agents` `Workflows` `Human review` — Build agents that save workflow state, pause for human review and resume after interruptions. `Python` · ⭐ 46,913 · forks 8,200 · updated 2026-12-27 · license MIT · **Reviewed**
- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) `MCP` `Tool use` — Build Python clients and servers that exchange tools, prompts and resources over the Model Context Protocol. `Python` · ⭐ 25,303 · forks 4,334 · updated 2026-12-23 · license MIT · **Reviewed**
- [anomalyco/opencode](https://github.com/anomalyco/opencode) — The open source coding agent. `Rust` · ⭐ 237,190 · forks 32,882 · updated 2026-12-28 · license MIT
- [openai/codex](https://github.com/openai/codex) — Coding agent that runs in your terminal `Rust` · ⭐ 140,421 · forks 22,233 · updated 2026-12-28 · license Apache-2.0
- [earendil-works/pi](https://github.com/earendil-works/pi) — AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI `TypeScript` · ⭐ 130,198 · forks 16,959 · updated 2026-12-28 · license MIT
- [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) — 🌟 The Multi-Agent Framework: First AI Software Company, Towards Natural Language Programming `Python` · ⭐ 71,883 · forks 9,178 · updated 2026-01-21 · license MIT
- [camel-ai/camel](https://github.com/camel-ai/camel) — 🐫 CAMEL: The first and the best multi-agent framework. Finding the Scaling Law of Agents. https://www.camel-ai.org `Python` · ⭐ 18,171 · forks 2,198 · updated 2026-12-21 · license Apache-2.0

## RAG & Vector Systems

- [infiniflow/ragflow](https://github.com/infiniflow/ragflow) `RAG` `Documents` — Extract text and tables from documents and trace generated answers back to the source passages. `Go` · ⭐ 96,213 · forks 11,799 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [run-llama/llama_index](https://github.com/run-llama/llama_index) `RAG` `Retrieval` — Index your documents and retrieve relevant passages to answer questions with a language model. `Python` · ⭐ 53,415 · forks 8,961 · updated 2026-12-22 · license MIT · **Reviewed**
- [microsoft/graphrag](https://github.com/microsoft/graphrag) `RAG` `Knowledge graphs` — Build a knowledge graph from text to answer questions about relationships across documents. `Python` · ⭐ 37,555 · forks 4,001 · updated 2026-12-28 · license MIT · **Reviewed**
- [qdrant/qdrant](https://github.com/qdrant/qdrant) `Vector search` `Filtering` — Search embeddings by similarity and filter matches by metadata such as language or document type. `Rust` · ⭐ 36,211 · forks 2,981 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [chroma-core/chroma](https://github.com/chroma-core/chroma) `Vector search` `Local` — Index a collection of documents and find similar passages with a text query or your own embeddings. `Rust` · ⭐ 29,970 · forks 2,704 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [deepset-ai/haystack](https://github.com/deepset-ai/haystack) `RAG` `Retrieval` `Pipelines` — Connect retrievers, routers and language models in a Python pipeline for document search and question answering. `Python` · ⭐ 27,340 · forks 3,673 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [pathwaycom/serviette](https://github.com/pathwaycom/serviette) — A no-code RAG server that keeps answers in sync with your documents. Works with 8 vector databases. Built on Pathway. `Python` · ⭐ 58,530 · forks 1,531 · updated 2026-11-10 · license MIT
- [milvus-io/milvus](https://github.com/milvus-io/milvus) — Milvus is a high-performance, cloud-native vector database built for scalable vector ANN search `Go` · ⭐ 46,962 · forks 4,384 · updated 2026-12-28 · license Apache-2.0
- [volcengine/OpenViking](https://github.com/volcengine/OpenViking) — Self-evolving Context Database for AI Agents. Unify Agent Memory, Knowledge RAG and Skills. `Python` · ⭐ 44,195 · forks 3,797 · updated 2026-12-28 · license AGPL-3.0
- [VectifyAI/PageIndex](https://github.com/VectifyAI/PageIndex) — 📑 PageIndex: Document Index for Vectorless, Reasoning-based RAG `Python` · ⭐ 41,440 · forks 3,567 · updated 2026-12-28 · license MIT

## MLOps & Data Engineering

- [apache/airflow](https://github.com/apache/airflow) `Pipelines` `Scheduling` — Define task dependencies in Python, schedule data pipelines and investigate failed runs in a web interface. `Python` · ⭐ 48,109 · forks 18,794 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [mlflow/mlflow](https://github.com/mlflow/mlflow) `Experiment tracking` `Deployment` `Production` — Compare parameters and metrics across training runs and register model versions for deployment. `Python` · ⭐ 30,731 · forks 6,874 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) `Data` `Annotation` — Annotate text, images, audio and video in a browser and export the labels for model training. `TypeScript` · ⭐ 28,942 · forks 3,843 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) `Pipelines` `Scheduling` — Turn Python functions into data pipelines that retry failed tasks and respond to events. `Python` · ⭐ 24,400 · forks 2,800 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [treeverse/dvc](https://github.com/treeverse/dvc) `Data` `Versioning` — Track dataset and model versions in Git while keeping large files in remote storage. `Python` · ⭐ 16,068 · forks 1,371 · updated 2026-12-25 · license Apache-2.0 · **Reviewed**
- [vectordotdev/vector](https://github.com/vectordotdev/vector) — A high-performance observability data pipeline. `Rust` · ⭐ 23,240 · forks 2,510 · updated 2026-12-28 · license MPL-2.0
- [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) — FreeToken brings datacenter-scale model serving to your desktop. Run massive models locally, fast and efficiently. `Python` · ⭐ 18,157 · forks 1,802 · updated 2026-12-28 · license Apache-2.0
- [Tiiny-AI/PowerInfer](https://github.com/Tiiny-AI/PowerInfer) — High-speed Large Language Model Serving for Local Deployment `C++` · ⭐ 9,930 · forks 621 · updated 2026-05-11 · license MIT
- [mage-ai/mage-ai](https://github.com/mage-ai/mage-ai) — 🧙 Build, run, and manage data pipelines for integrating and transforming data. `Python` · ⭐ 8,870 · forks 1,014 · updated 2026-12-15 · license Apache-2.0
- [evidentlyai/evidently](https://github.com/evidentlyai/evidently) — Evidently is ​​an open-source ML and LLM observability framework. Evaluate, test, and monitor any AI-powered system or data pipeline. From tabular data to Gen AI. 100+ metrics. `Jupyter Notebook` · ⭐ 8,177 · forks 1,016 · updated 2026-09-29 · license Apache-2.0

## Datasets & Training Data

- [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) `Coding` `Agents` `Evaluation` — Test coding agents against real GitHub issues and check their proposed patches with repository tests. `Python` · ⭐ 6,379 · forks 1,100 · updated 2026-09-18 · license MIT · **Reviewed**
- [opendatalab/OmniDocBench](https://github.com/opendatalab/OmniDocBench) `Documents` `Evaluation` — Evaluate document parsers on annotated pages with complex layouts, tables and formulas in this research-only dataset. `Python` · ⭐ 2,235 · forks 225 · updated 2026-12-17 · license Apache-2.0 · **Reviewed**
- [allenai/dolma](https://github.com/allenai/dolma) `Text` `Pretraining` — Pretrain language models on the ODC-BY text and code corpus used for OLMo. `Python` · ⭐ 1,578 · forks 210 · updated 2026-08-24 · license Apache-2.0 · **Reviewed**
- [onyx-dot-app/EnterpriseRAG-Bench](https://github.com/onyx-dot-app/EnterpriseRAG-Bench) `RAG` `Evaluation` — Test retrieval on 500 questions about a fictional company using its simulated emails, chats and documents. `N/A` · ⭐ 675 · forks 83 · updated 2026-09-03 · license MIT · **Reviewed**
- [common-voice/cv-dataset](https://github.com/common-voice/cv-dataset) `Speech` `Data` — Find multilingual speech recordings and transcripts for training and evaluating speech recognition systems. `JavaScript` · ⭐ 182 · forks 19 · updated 2026-12-12 · license MPL-2.0 · **Reviewed**

## Reinforcement Learning

- [huggingface/trl](https://github.com/huggingface/trl) `RL` `Fine-tuning` — Fine-tune language models with group relative policy optimization using rewards for generated answers. `Python` · ⭐ 20,114 · forks 3,245 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [DLR-RM/stable-baselines3](https://github.com/DLR-RM/stable-baselines3) `RL` `Training` — Train agents in Gymnasium environments with PyTorch implementations of PPO, DQN and other algorithms. `Python` · ⭐ 14,167 · forks 2,194 · updated 2026-12-11 · license MIT · **Reviewed**
- [Farama-Foundation/Gymnasium](https://github.com/Farama-Foundation/Gymnasium) `RL` `Environments` — Train and compare reinforcement learning agents across environments that share a standard Python API. `Python` · ⭐ 12,962 · forks 1,596 · updated 2026-12-28 · license MIT · **Reviewed**
- [Farama-Foundation/PettingZoo](https://github.com/Farama-Foundation/PettingZoo) `RL` `Multi-agent` `Environments` — Test multiple agents in cooperative or competitive environments where they take turns or act simultaneously. `Python` · ⭐ 3,574 · forks 592 · updated 2026-12-28 · license MIT · **Reviewed**
- [AI4Finance-Foundation/FinRL](https://github.com/AI4Finance-Foundation/FinRL) — FinRL®:  Financial Reinforcement Learning. 🔥 `Jupyter Notebook` · ⭐ 17,415 · forks 3,706 · updated 2026-12-15 · license MIT

## Machine Learning Frameworks

- [tensorflow/tensorflow](https://github.com/tensorflow/tensorflow) `Training` `Deployment` — Train neural networks and export them for deployment on servers, browsers and mobile devices. `C++` · ⭐ 200,409 · forks 76,824 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [pytorch/pytorch](https://github.com/pytorch/pytorch) `Training` `GPU` — Build and train neural networks in Python with automatic differentiation and GPU acceleration. `Python` · ⭐ 106,522 · forks 30,398 · updated 2026-12-28 · license [terms](https://github.com/pytorch/pytorch/blob/main/LICENSE) · **Reviewed**
- [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) `Training` `Evaluation` `Pipelines` — Combine preprocessing, model fitting and cross-validation in reproducible Python pipelines. `Python` · ⭐ 68,783 · forks 27,862 · updated 2026-12-28 · license BSD-3-Clause · **Reviewed**
- [jax-ml/jax](https://github.com/jax-ml/jax) `Training` `GPU` `TPU` — Differentiate, vectorize and compile NumPy-style functions for CPUs, GPUs and TPUs. `Python` · ⭐ 36,851 · forks 4,032 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [PaddlePaddle/Paddle](https://github.com/PaddlePaddle/Paddle) — PArallel Distributed Deep LEarning: Machine Learning Framework from Industrial Practice （『飞桨』核心框架，深度学习&机器学习高性能单机、分布式训练和跨平台部署） `Python` · ⭐ 24,166 · forks 6,026 · updated 2026-12-28 · license Apache-2.0
- [RasaHQ/rasa](https://github.com/RasaHQ/rasa) — 💬   Open source machine learning framework to automate text- and voice-based conversations: NLU, dialogue management, connect to Slack, Facebook, and more - Create chatbots and voice assistants `Python` · ⭐ 21,422 · forks 4,901 · updated 2026-12-13 · license Apache-2.0
- [tracel-ai/burn](https://github.com/tracel-ai/burn) — Burn is a next generation tensor library and Deep Learning Framework that doesn't compromise on flexibility, efficiency and portability. `Rust` · ⭐ 16,524 · forks 1,193 · updated 2026-12-28 · license Apache-2.0
- [dotnet/machinelearning](https://github.com/dotnet/machinelearning) — ML.NET is an open source and cross-platform machine learning framework for .NET. `C#` · ⭐ 9,355 · forks 1,982 · updated 2026-12-28 · license MIT
- [deepjavalibrary/djl](https://github.com/deepjavalibrary/djl) — An Engine-Agnostic Deep Learning Framework in Java `Java` · ⭐ 4,872 · forks 768 · updated 2026-12-22 · license Apache-2.0
- [rust-ml/linfa](https://github.com/rust-ml/linfa) — A Rust machine learning framework. `Rust` · ⭐ 4,795 · forks 348 · updated 2026-12-28 · license Apache-2.0

## Ethics, Safety & Alignment

- [huggingface/alignment-handbook](https://github.com/huggingface/alignment-handbook) `Fine-tuning` `Alignment` — Fine-tune chat models on preference data with recipes for direct preference optimization. `Python` · ⭐ 5,739 · forks 500 · updated 2026-09-23 · license Apache-2.0 · **Reviewed**
- [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) `Agents` `Evaluation` `Safety` — Build reproducible evaluations of language models and agents with custom tasks and scoring functions. `Python` · ⭐ 3,695 · forks 1,211 · updated 2026-12-28 · license MIT · **Reviewed**
- [Trusted-AI/AIF360](https://github.com/Trusted-AI/AIF360) `Fairness` `Evaluation` — Measure disparities across demographic groups and compare bias mitigation methods in Python or R. `Python` · ⭐ 2,897 · forks 937 · updated 2026-06-15 · license Apache-2.0 · **Reviewed**
- [whitecircle/rise](https://github.com/whitecircle/rise) `Images` `Safety` `Evaluation` — Evaluate the safeguards of text-to-image models by comparing automated red-teaming strategies. `Python` · ⭐ 150 · forks 24 · updated 2026-10-14 · license Apache-2.0 · **Reviewed**
- [ifixai-ai/iFixAi](https://github.com/ifixai-ai/iFixAi) — Independent Auditing of AI Agents. Run by human or the agent itself, to answer the most crucial question in the AI Agent Economy. Is the agent doing what is supposed to do? With iFixAi you can have this answer in less than 120 seconds. `Python` · ⭐ 47,311 · forks 1,865 · updated 2026-12-24 · license Apache-2.0
- [Tencent/AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) — A full-stack AI Red Teaming platform securing AI ecosystems via Agent Scan, Skills Scan, MCP scan, AI Infra scan and LLM jailbreak evaluation. `Python` · ⭐ 8,117 · forks 916 · updated 2026-12-11 · license Apache-2.0
- [microsoft/agent-governance-toolkit](https://github.com/microsoft/agent-governance-toolkit) — AI Agent Governance Toolkit — Policy enforcement, zero-trust identity, execution sandboxing, and reliability engineering for autonomous AI agents. Covers 10/10 OWASP Agentic Top 10. `Python` · ⭐ 6,869 · forks 1,109 · updated 2026-12-28 · license MIT
- [microsoft/PyRIT](https://github.com/microsoft/PyRIT) — Open-source AI red teaming toolkit from Microsoft. Test generative AI systems with automated scans, adaptive multi-turn attacks, and a web UI. `Python` · ⭐ 5,472 · forks 1,337 · updated 2026-12-28 · license MIT

## Edge AI & Quantization

- [alibaba/MNN](https://github.com/alibaba/MNN) `Mobile` `Local` `Inference` — Run language and multimodal models locally on Android and iOS devices. `C++` · ⭐ 16,866 · forks 2,605 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [bitsandbytes-foundation/bitsandbytes](https://github.com/bitsandbytes-foundation/bitsandbytes) `Quantization` `Fine-tuning` — Reduce memory use in PyTorch with 8-bit optimizers or fine-tune 4-bit language models with QLoRA. `Python` · ⭐ 8,578 · forks 988 · updated 2026-12-14 · license MIT · **Reviewed**
- [NVIDIA/Model-Optimizer](https://github.com/NVIDIA/Model-Optimizer) `Quantization` `Deployment` `GPU` — Quantize pretrained language models and export checkpoints for inference with TensorRT-LLM or vLLM. `Python` · ⭐ 5,880 · forks 902 · updated 2026-12-28 · license Apache-2.0 · **Reviewed**
- [nunchux-ai/nunchaku](https://github.com/nunchux-ai/nunchaku) `Quantization` `Images` `GPU` — Run 4-bit diffusion models such as FLUX and Qwen-Image on NVIDIA GPUs with SVDQuant. `Python` · ⭐ 3,976 · forks 293 · updated 2026-09-06 · license Apache-2.0 · **Reviewed**
- [Edge0-AI/Edge0](https://github.com/Edge0-AI/Edge0) — Device-native foundation models: 145B on a laptop, 35B on a phone. Latent MoE, SSD-streamed weights, a router that predicts loads a step ahead. Mac, iPhone, Android, Windows. `C++` · ⭐ 10,453 · forks 1,261 · updated 2026-12-24 · license Apache-2.0
- [google-ai-edge/LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) — LiteRT-LM is Google's production-ready, high-performance, open-source inference framework for deploying Large Language Models on edge devices. `C++` · ⭐ 7,298 · forks 856 · updated 2026-12-28 · license Apache-2.0
- [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) — GGUF Quantization support for native ComfyUI models `Python` · ⭐ 4,377 · forks 484 · updated 2026-01-12 · license Apache-2.0
- [thu-ml/SageAttention](https://github.com/thu-ml/SageAttention) — [ICLR2025, ICML2025, NeurIPS2025 Spotlight] Quantized Attention achieves speedup of 2-5x compared to FlashAttention, without losing end-to-end metrics across language, image, and video models. `Cuda` · ⭐ 4,059 · forks 591 · updated 2026-12-04 · license Apache-2.0
- [lucidrains/vector-quantize-pytorch](https://github.com/lucidrains/vector-quantize-pytorch) — Vector (and Scalar) Quantization, in Pytorch `Python` · ⭐ 4,039 · forks 347 · updated 2026-12-21 · license MIT
- [off-grid-ai/OGAM](https://github.com/off-grid-ai/OGAM) — The Swiss Army Knife of Offline AI. Chat, see, speak, and generate images on your phone or Mac — GGUF LLMs, vision, Whisper speech-to-text, Stable Diffusion, tool calling, and local-network servers. Runs on your CPU, GPU, or NPU. No account, no API key, zero data leaves your device. `TypeScript` · ⭐ 4,001 · forks 414 · updated 2026-12-28 · license MIT

---
[How projects are selected](CURATION_PROMPT.md)

Licenses refer to the repositories. Models and datasets may have separate terms.
