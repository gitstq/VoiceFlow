<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.9%2B-brightgreen.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License" />
  <img src="https://img.shields.io/badge/zero-Node.js-red.svg" alt="No Node.js" />
</p>

<h1 align="center">
  <img src="https://img.shields.io/badge/VoiceFlow-🎙️-purple.svg" alt="VoiceFlow" />
</h1>

<p align="center">
  <strong>轻量级语音 AI Agent 构建引擎 CLI</strong><br/>
  用 YAML 定义对话流，用命令行构建语音智能体
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a>
</p>

---

<a id="简体中文"></a>

## 🎉 项目介绍

**VoiceFlow** 是一个轻量级的语音 AI Agent 构建引擎，专为开发者设计。通过简洁的 YAML 语法定义对话流程，配合灵活的插件架构，让你能够快速搭建生产级的语音智能体。

无需 Node.js 依赖，纯 Python 实现，开箱即用。

### 🎯 适用场景

- 📞 **智能客服** — 自动应答电话，意图识别，智能转接
- 🤖 **语音助手** — 搭配 TTS/STT 实现自然语言交互
- 📊 **电话调研** — 自动外呼，结构化数据采集
- 🔧 **语音工作流** — 任意需要语音交互的自动化场景

### 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.9+ | 核心运行时 |
| AsyncIO | 异步并发引擎 |
| Pydantic v2 | 数据校验与模型定义 |
| Rich | 终端美化输出 |
| PyYAML | 流程配置解析 |
| httpx | 异步 HTTP 客户端 |

### 📦 依赖

```
pyyaml>=6.0
rich>=13.0
httpx>=0.25
pydantic>=2.0
```

---

## ✨ 核心特性

### 📝 YAML 驱动的对话流定义
用简洁的 YAML 语法描述完整的语音对话逻辑，告别繁琐的代码编排。支持意图识别、条件分支、变量传递、循环等高级特性。

### 🧠 多模型支持
灵活对接各大模型服务商，按需选择，自由组合：

| 能力 | 支持的提供商 |
|------|-------------|
| 🤖 大语言模型 (LLM) | OpenAI、DeepSeek、阿里云通义千问、Ollama（本地部署） |
| 🔊 语音合成 (TTS) | Edge TTS（免费）、阿里云语音合成 |
| 🎤 语音识别 (STT) | OpenAI Whisper、阿里云语音识别 |

### 🔌 插件化架构
可扩展的渠道适配器和模型提供商，轻松接入新的平台：

- **渠道插件**：CLI 终端、电话/Twilio、Webhook
- **模型插件**：LLM / TTS / STT 提供商均可自定义扩展

### 🖥️ 内置对话模拟器
在终端中直接与你的 Agent 交互测试，支持 Mock 模式（无需真实 API 调用），支持查看变量、状态、模拟挂断和超时。

### 🧪 自动化测试脚本
用 YAML 定义测试场景，集成到 CI/CD 流水线中，确保每次迭代不引入回归问题。

### 🚫 零 Node.js 依赖
纯 Python 实现，无需安装 Node.js 运行时，部署更轻量，依赖更干净。

### 🇨🇳 中国生态友好
原生支持阿里云服务（通义千问、语音合成、语音识别），内置中文 TTS 发音人，国内网络环境开箱即用。

### 📡 流式传输支持
支持实时音频流式传输，实现低延迟的语音交互体验。

---

## 🚀 快速开始

### 环境要求

- Python 3.9 或更高版本
- pip 包管理器

### 安装

```bash
# 从 PyPI 安装（即将上线）
pip install voiceflow

# 或从源码安装
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### 三步上手

```bash
# 1️⃣ 初始化一个 Agent 项目
voiceflow init my-agent

# 2️⃣ 进入项目目录，验证流程文件
cd my-agent
voiceflow validate agent.yaml

# 3️⃣ 启动模拟器，开始交互测试
voiceflow simulate agent.yaml --mock
```

> 💡 使用 `--mock` 参数可以在不配置真实 API Key 的情况下体验完整流程。

### 模拟器交互示例

```
╭─────────────── Simulator ───────────────╮
│ VoiceFlow Simulator                     │
│ Agent: Basic Agent (v1.0)               │
│ LLM: openai/gpt-4o-mini                 │
│ Type quit to exit, vars to show vars    │
╰─────────────────────────────────────────╯

Agent: 你好！我是智能助手，请问有什么可以帮您？

You: 今天天气怎么样？
Agent: [Mock Response] 收到您的消息：今天天气怎么样？

You: 再见
Agent: 感谢您的来电，再见！

Conversation ended.
```

---

## 📖 详细使用指南

### 📋 CLI 命令一览

| 命令 | 说明 |
|------|------|
| `voiceflow init <目录>` | 初始化新的 Agent 项目 |
| `voiceflow validate <文件>` | 校验 YAML 流程定义 |
| `voiceflow simulate <文件>` | 启动交互式模拟器 |
| `voiceflow serve <文件>` | 启动 Webhook 服务 |
| `voiceflow test <文件>` | 运行自动化测试 |
| `voiceflow list-models` | 查看可用模型列表 |
| `voiceflow config <操作>` | 管理全局配置 |

### 📐 流程定义详解

VoiceFlow 使用 YAML 文件定义对话流程。一个完整的流程文件包含 **元信息**、**设置** 和 **流程节点** 三大部分。

#### 节点类型

| 节点类型 | 说明 | 必填字段 |
|----------|------|----------|
| `greeting` | 开场问候 | `message` |
| `collect_input` | 等待用户输入 | `timeout` |
| `intent` | 意图识别与路由 | `intents` |
| `response` | LLM 生成回复 | `llm_prompt` |
| `transfer` | 转接人工 | `transfer_to` |
| `hangup` | 结束通话 | `message` |

#### 完整示例：`basic_agent.yaml`

```yaml
name: Basic Agent
version: "1.0"
description: 一个简单的语音 AI 智能体

settings:
  llm:
    provider: openai
    model: gpt-4o-mini
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
  tts:
    provider: edge
    voice: zh-CN-XiaoxiaoNeural
  stt:
    provider: openai
    model: whisper-1
  max_duration: 300
  language: zh-CN

flow:
  # 开场问候
  - id: greeting
    type: greeting
    message: "你好！我是智能助手，请问有什么可以帮您？"
    next: await_input

  # 等待用户输入
  - id: await_input
    type: collect_input
    timeout: 10
    no_input_message: "请问您还在吗？"
    no_input_retries: 3
    next: process_intent

  # 意图识别
  - id: process_intent
    type: intent
    intents:
      - name: greeting
        patterns: ["你好", "嗨", "hello"]
        next: greeting
      - name: farewell
        patterns: ["再见", "拜拜", "bye"]
        next: goodbye
      - name: default
        next: ai_response

  # AI 智能回复
  - id: ai_response
    type: response
    llm_prompt: "你是一个友好的AI助手。用户说：{user_input}。请简洁回复。"
    next: await_input

  # 结束通话
  - id: goodbye
    type: hangup
    message: "感谢您的来电，再见！"
```

#### 变量与模板

在 `llm_prompt` 和 `message` 字段中，可以使用 `{变量名}` 的语法引用上下文变量：

```yaml
- id: ai_response
  type: response
  llm_prompt: "用户名叫{user_name}，他说：{user_input}。请用亲切的语气回复。"
  next: await_input
```

系统内置变量：
- `{user_input}` — 用户最新输入的文本

### ⚙️ 模型配置

#### 全局配置

使用 `voiceflow config` 命令管理全局配置：

```bash
# 初始化默认配置文件（~/.voiceflow/config.yaml）
voiceflow config init

# 查看当前配置（API Key 会自动脱敏显示）
voiceflow config show

# 设置配置项
voiceflow config set providers.openai.api_key sk-your-key-here
```

#### 配置文件示例

```yaml
# ~/.voiceflow/config.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    default_model: gpt-4o-mini
  deepseek:
    api_key: ${DEEPSEEK_API_KEY}
    base_url: https://api.deepseek.com/v1
    default_model: deepseek-chat
  aliyun:
    api_key: ${ALIYUN_API_KEY}
    region: cn-shanghai
    default_model: qwen-plus
  ollama:
    base_url: http://localhost:11434
    default_model: llama3
defaults:
  tts_provider: edge
  stt_provider: openai
  language: zh-CN
```

> 💡 支持 `${ENV_VAR}` 语法引用环境变量，推荐使用环境变量管理 API Key。

#### 在流程文件中覆盖模型配置

每个 Agent 的 YAML 文件中可以独立指定模型配置，优先级高于全局配置：

```yaml
settings:
  llm:
    provider: aliyun          # 使用阿里云通义千问
    model: qwen-plus
    api_key: ${ALIYUN_API_KEY}
  tts:
    provider: edge            # 使用免费 Edge TTS
    voice: zh-CN-YunxiNeural  # 男声
  stt:
    provider: aliyun          # 使用阿里云语音识别
```

### 📡 渠道接入

VoiceFlow 通过插件化架构支持多种接入渠道：

#### CLI 终端（默认）

用于本地开发和调试：

```bash
voiceflow simulate agent.yaml --mock
```

#### Webhook 服务

启动 HTTP 服务，对接外部系统：

```bash
voiceflow serve agent.yaml --channel webhook --port 8080
```

#### 电话渠道（Twilio 兼容）

对接电话网络，实现真实语音通话：

```bash
voiceflow serve agent.yaml --channel phone --port 8080
```

### 🖥️ 模拟器使用指南

模拟器是 VoiceFlow 的核心调试工具，支持以下交互命令：

| 命令 | 说明 |
|------|------|
| 直接输入文本 | 发送消息给 Agent |
| `quit` / `exit` | 退出模拟器 |
| `vars` | 查看当前上下文变量 |
| `state` | 查看当前对话状态和活跃节点 |
| `help` | 显示帮助信息 |
| `hangup` | 模拟用户挂断 |
| `timeout` | 模拟用户无输入超时 |

```bash
# 启动模拟器（Mock 模式，无需 API Key）
voiceflow simulate agent.yaml --mock

# 启动模拟器（真实 API 调用）
voiceflow simulate agent.yaml
```

### 🧪 自动化测试

VoiceFlow 支持用代码定义测试脚本，适合集成到 CI/CD 流水线：

```bash
voiceflow test agent.yaml
```

测试框架会自动使用 MockLLM 替代真实 API，并输出结构化的测试报告：

```
╭────────────────── Test Results ──────────────────╮
│ #  │ Input  │ Status │ Response           │ Time  │
│ 1  │ 你好   │  PASS  │ 你好！我是智能... │ 12ms  │
│ 2  │ 再见   │  PASS  │ 感谢您的来电...   │ 8ms   │
╰──────────────────────────────────────────────────╯

Results: 2 passed, 0 failed, 2 total
```

---

## 💡 设计思路与迭代规划

### 🏗️ 设计理念

VoiceFlow 的核心设计哲学是 **「配置即逻辑」**：

1. **YAML 优先** — 用声明式配置替代命令式代码，降低语音智能体的开发门槛
2. **插件解耦** — 模型提供商、渠道适配器均为独立插件，按需加载
3. **异步原生** — 基于 AsyncIO 构建异步管道，天然支持高并发和流式传输
4. **类型安全** — 使用 Pydantic v2 进行数据校验，在启动时即可发现配置错误
5. **渐进增强** — 从最简单的 YAML 开始，逐步添加意图、变量、条件等高级特性

### 🗺️ 架构概览

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Channel    │────▶│  Conversation    │────▶│   Channel    │
│  (输入渠道)   │     │     Engine       │     │  (输出渠道)   │
└─────────────┘     │  (核心引擎)       │     └─────────────┘
                    └──────┬───────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │   LLM    │ │   TTS    │ │   STT    │
        │ (大模型)  │ │ (语音合成) │ │ (语音识别) │
        └──────────┘ └──────────┘ └──────────┘
```

### 📅 Roadmap

- [x] v0.1.0 — 核心引擎、CLI、模拟器、基础插件
- [ ] v0.2.0 — 流式音频传输、更多 TTS/STT 提供商
- [ ] v0.3.0 — 可视化流程编辑器（Web UI）
- [ ] v0.4.0 — 对话 analytics 仪表盘
- [ ] v0.5.0 — 多轮对话上下文管理增强
- [ ] v1.0.0 — 生产就绪，完整文档，插件市场

---

## 📦 打包与部署指南

### 从源码安装

```bash
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### 构建 Distribution

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 产物在 dist/ 目录下
ls dist/
# voiceflow-0.1.0.tar.gz
# voiceflow-0.1.0-py3-none-any.whl
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# 启动 Webhook 服务
CMD ["voiceflow", "serve", "agent.yaml", "--channel", "webhook", "--port", "8080"]
```

```bash
docker build -t voiceflow .
docker run -p 8080:8080 \
  -e OPENAI_API_KEY=sk-your-key \
  voiceflow
```

### 生产环境建议

- 使用 `gunicorn` 或 `uvicorn` 作为 ASGI 服务器承载 Webhook 服务
- 通过环境变量或密钥管理服务管理 API Key
- 配置日志收集和监控告警
- 使用 `voiceflow validate` 在部署前校验流程文件

---

## 🤝 贡献指南

我们欢迎各种形式的贡献！无论是提交 Bug、改进文档，还是贡献新功能。

### 参与步骤

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 开发环境

```bash
# 克隆仓库
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 运行特定测试
pytest tests/test_flow.py -v
```

### 代码规范

- 遵循 PEP 8 编码规范
- 所有公共 API 需包含完整的 docstring
- 提交前确保 `pytest` 全部通过
- 使用类型注解（Type Hints）

### 提交规范

我们采用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
feat: 新增 Ollama LLM 提供商
fix: 修复意图匹配的编码问题
docs: 更新 README 部署指南
refactor: 重构流程解析器
test: 增加模拟器测试用例
```

---

## 📄 开源协议

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源。

```
MIT License

Copyright (c) 2024 VoiceFlow Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/VoiceFlow">VoiceFlow Team</a>
</p>

---
---

<a id="english"></a>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.9%2B-brightgreen.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License" />
  <img src="https://img.shields.io/badge/zero-Node.js-red.svg" alt="No Node.js" />
</p>

<h1 align="center">
  <img src="https://img.shields.io/badge/VoiceFlow-🎙️-purple.svg" alt="VoiceFlow" />
</h1>

<p align="center">
  <strong>Lightweight Voice AI Agent Building Engine CLI</strong><br/>
  Define voice agents with YAML. Build with the command line.
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a>
</p>

---

## 🎉 Project Introduction

**VoiceFlow** is a lightweight voice AI agent building engine designed for developers. Define conversation flows with clean YAML syntax, leverage a flexible plugin architecture, and ship production-grade voice agents in minutes.

Zero Node.js dependency. Pure Python. Ready to go.

### 🎯 Use Cases

- 📞 **Customer Service Bots** — Auto-answering calls, intent recognition, smart transfers
- 🤖 **Voice Assistants** — Natural language interaction powered by TTS/STT
- 📊 **Phone Surveys** — Automated outbound calls with structured data collection
- 🔧 **Voice Workflows** — Any automation scenario that requires voice interaction

### 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.9+ | Core runtime |
| AsyncIO | Async concurrency engine |
| Pydantic v2 | Data validation & model definitions |
| Rich | Beautiful terminal output |
| PyYAML | Flow configuration parsing |
| httpx | Async HTTP client |

### 📦 Dependencies

```
pyyaml>=6.0
rich>=13.0
httpx>=0.25
pydantic>=2.0
```

---

## ✨ Core Features

### 📝 YAML-Driven Conversation Flow Definition
Describe complete voice dialog logic with concise YAML syntax. Supports intent recognition, conditional branching, variable passing, loops, and more.

### 🧠 Multi-Model Support
Flexible integration with major model providers. Mix and match as needed:

| Capability | Supported Providers |
|------------|---------------------|
| 🤖 Large Language Models (LLM) | OpenAI, DeepSeek, Aliyun Qwen, Ollama (local) |
| 🔊 Text-to-Speech (TTS) | Edge TTS (free), Aliyun TTS |
| 🎤 Speech-to-Text (STT) | OpenAI Whisper, Aliyun ASR |

### 🔌 Plugin Architecture
Extensible channel adapters and model providers for easy platform integration:

- **Channel Plugins**: CLI Terminal, Phone/Twilio, Webhook
- **Model Plugins**: LLM / TTS / STT providers are all customizable

### 🖥️ Built-in Conversation Simulator
Interact with your agent directly in the terminal. Supports Mock mode (no real API calls needed), variable inspection, state monitoring, and simulated hangup/timeout events.

### 🧪 Automated Test Scripts
Define test scenarios in code, integrate into CI/CD pipelines, and catch regressions before they hit production.

### 🚫 Zero Node.js Dependency
Pure Python implementation. No Node.js runtime required. Lighter deployments, cleaner dependencies.

### 🇨🇳 Chinese Ecosystem Friendly
Native support for Aliyun services (Qwen, TTS, ASR), built-in Chinese TTS voices, and optimized for mainland China network environments.

### 📡 Streaming Support
Real-time audio streaming for low-latency voice interaction experiences.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or later
- pip package manager

### Installation

```bash
# Install from PyPI (coming soon)
pip install voiceflow

# Or install from source
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### Three Steps to Get Started

```bash
# 1️⃣ Initialize a new agent project
voiceflow init my-agent

# 2️⃣ Navigate in and validate the flow file
cd my-agent
voiceflow validate agent.yaml

# 3️⃣ Launch the simulator and start testing
voiceflow simulate agent.yaml --mock
```

> 💡 Use the `--mock` flag to experience the full flow without configuring real API keys.

### Simulator Interaction Example

```
╭─────────────── Simulator ───────────────╮
│ VoiceFlow Simulator                     │
│ Agent: Basic Agent (v1.0)               │
│ LLM: openai/gpt-4o-mini                 │
│ Type quit to exit, vars to show vars    │
╰─────────────────────────────────────────╯

Agent: 你好！我是智能助手，请问有什么可以帮您？

You: 今天天气怎么样？
Agent: [Mock Response] 收到您的消息：今天天气怎么样？

You: 再见
Agent: 感谢您的来电，再见！

Conversation ended.
```

---

## 📖 Detailed Usage Guide

### 📋 CLI Commands Reference

| Command | Description |
|---------|-------------|
| `voiceflow init <dir>` | Initialize a new agent project |
| `voiceflow validate <file>` | Validate YAML flow definition |
| `voiceflow simulate <file>` | Launch interactive simulator |
| `voiceflow serve <file>` | Start webhook server |
| `voiceflow test <file>` | Run automated tests |
| `voiceflow list-models` | List available models |
| `voiceflow config <action>` | Manage global configuration |

### 📐 Flow Definition Guide

VoiceFlow uses YAML files to define conversation flows. A complete flow file consists of **metadata**, **settings**, and **flow nodes**.

#### Node Types

| Node Type | Description | Required Fields |
|-----------|-------------|-----------------|
| `greeting` | Opening greeting | `message` |
| `collect_input` | Wait for user input | `timeout` |
| `intent` | Intent recognition & routing | `intents` |
| `response` | LLM-generated response | `llm_prompt` |
| `transfer` | Transfer to human agent | `transfer_to` |
| `hangup` | End conversation | `message` |

#### Complete Example: `basic_agent.yaml`

```yaml
name: Basic Agent
version: "1.0"
description: A simple voice AI agent

settings:
  llm:
    provider: openai
    model: gpt-4o-mini
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
  tts:
    provider: edge
    voice: zh-CN-XiaoxiaoNeural
  stt:
    provider: openai
    model: whisper-1
  max_duration: 300
  language: zh-CN

flow:
  # Opening greeting
  - id: greeting
    type: greeting
    message: "你好！我是智能助手，请问有什么可以帮您？"
    next: await_input

  # Wait for user input
  - id: await_input
    type: collect_input
    timeout: 10
    no_input_message: "请问您还在吗？"
    no_input_retries: 3
    next: process_intent

  # Intent recognition
  - id: process_intent
    type: intent
    intents:
      - name: greeting
        patterns: ["你好", "嗨", "hello"]
        next: greeting
      - name: farewell
        patterns: ["再见", "拜拜", "bye"]
        next: goodbye
      - name: default
        next: ai_response

  # AI-powered response
  - id: ai_response
    type: response
    llm_prompt: "你是一个友好的AI助手。用户说：{user_input}。请简洁回复。"
    next: await_input

  # End conversation
  - id: goodbye
    type: hangup
    message: "感谢您的来电，再见！"
```

#### Variables & Templates

Use `{variable_name}` syntax in `llm_prompt` and `message` fields to reference context variables:

```yaml
- id: ai_response
  type: response
  llm_prompt: "The user's name is {user_name}. They said: {user_input}. Reply warmly."
  next: await_input
```

Built-in variables:
- `{user_input}` — The user's latest text input

### ⚙️ Model Configuration

#### Global Configuration

Manage global settings with the `voiceflow config` command:

```bash
# Initialize default config file (~/.voiceflow/config.yaml)
voiceflow config init

# View current config (API keys are auto-masked)
voiceflow config show

# Set a config value
voiceflow config set providers.openai.api_key sk-your-key-here
```

#### Config File Example

```yaml
# ~/.voiceflow/config.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    default_model: gpt-4o-mini
  deepseek:
    api_key: ${DEEPSEEK_API_KEY}
    base_url: https://api.deepseek.com/v1
    default_model: deepseek-chat
  aliyun:
    api_key: ${ALIYUN_API_KEY}
    region: cn-shanghai
    default_model: qwen-plus
  ollama:
    base_url: http://localhost:11434
    default_model: llama3
defaults:
  tts_provider: edge
  stt_provider: openai
  language: zh-CN
```

> 💡 Supports `${ENV_VAR}` syntax for referencing environment variables. We recommend using environment variables to manage API keys.

#### Overriding Model Config in Flow Files

Each agent's YAML file can specify its own model configuration, which takes priority over global settings:

```yaml
settings:
  llm:
    provider: aliyun          # Use Aliyun Qwen
    model: qwen-plus
    api_key: ${ALIYUN_API_KEY}
  tts:
    provider: edge            # Use free Edge TTS
    voice: zh-CN-YunxiNeural  # Male voice
  stt:
    provider: aliyun          # Use Aliyun ASR
```

### 📡 Channel Setup

VoiceFlow supports multiple channels through its plugin architecture:

#### CLI Terminal (Default)

For local development and debugging:

```bash
voiceflow simulate agent.yaml --mock
```

#### Webhook Server

Start an HTTP server for external system integration:

```bash
voiceflow serve agent.yaml --channel webhook --port 8080
```

#### Phone Channel (Twilio Compatible)

Connect to the phone network for real voice calls:

```bash
voiceflow serve agent.yaml --channel phone --port 8080
```

### 🖥️ Simulator Guide

The simulator is VoiceFlow's core debugging tool. It supports the following interactive commands:

| Command | Description |
|---------|-------------|
| Type any text | Send a message to the agent |
| `quit` / `exit` | Exit the simulator |
| `vars` | Show current context variables |
| `state` | Show current conversation state and active node |
| `help` | Display help information |
| `hangup` | Simulate a user hangup |
| `timeout` | Simulate a no-input timeout |

```bash
# Launch simulator (Mock mode, no API key needed)
voiceflow simulate agent.yaml --mock

# Launch simulator (real API calls)
voiceflow simulate agent.yaml
```

### 🧪 Automated Testing

VoiceFlow supports code-based test scripts, perfect for CI/CD pipeline integration:

```bash
voiceflow test agent.yaml
```

The test framework automatically uses MockLLM instead of real APIs and outputs structured test reports:

```
╭────────────────── Test Results ──────────────────╮
│ #  │ Input  │ Status │ Response           │ Time  │
│ 1  │ 你好   │  PASS  │ 你好！我是智能... │ 12ms  │
│ 2  │ 再见   │  PASS  │ 感谢您的来电...   │ 8ms   │
╰──────────────────────────────────────────────────╯

Results: 2 passed, 0 failed, 2 total
```

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Design Philosophy

VoiceFlow's core design principle is **"Configuration as Logic"**:

1. **YAML First** — Declarative configuration over imperative code, lowering the barrier to building voice agents
2. **Plugin Decoupling** — Model providers and channel adapters are independent plugins, loaded on demand
3. **Async Native** — Built on AsyncIO for an async pipeline that naturally supports high concurrency and streaming
4. **Type Safety** — Pydantic v2 data validation catches configuration errors at startup
5. **Progressive Enhancement** — Start with the simplest YAML, then gradually add intents, variables, conditions, and more

### 🗺️ Architecture Overview

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Channel    │────▶│  Conversation    │────▶│   Channel    │
│  (Input)     │     │     Engine       │     │  (Output)    │
└─────────────┘     │  (Core Engine)   │     └─────────────┘
                    └──────┬───────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │   LLM    │ │   TTS    │ │   STT    │
        │          │ │          │ │          │
        └──────────┘ └──────────┘ └──────────┘
```

### 📅 Roadmap

- [x] v0.1.0 — Core engine, CLI, simulator, basic plugins
- [ ] v0.2.0 — Streaming audio, more TTS/STT providers
- [ ] v0.3.0 — Visual flow editor (Web UI)
- [ ] v0.4.0 — Conversation analytics dashboard
- [ ] v0.5.0 — Enhanced multi-turn context management
- [ ] v1.0.0 — Production ready, complete docs, plugin marketplace

---

## 📦 Packaging & Deployment

### Install from Source

```bash
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### Build Distribution Packages

```bash
# Install build tools
pip install build

# Build sdist and wheel
python -m build

# Artifacts are in the dist/ directory
ls dist/
# voiceflow-0.1.0.tar.gz
# voiceflow-0.1.0-py3-none-any.whl
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# Start webhook server
CMD ["voiceflow", "serve", "agent.yaml", "--channel", "webhook", "--port", "8080"]
```

```bash
docker build -t voiceflow .
docker run -p 8080:8080 \
  -e OPENAI_API_KEY=sk-your-key \
  voiceflow
```

### Production Recommendations

- Use `gunicorn` or `uvicorn` as the ASGI server for the webhook service
- Manage API keys through environment variables or a secrets manager
- Configure log collection and monitoring alerts
- Run `voiceflow validate` before every deployment

---

## 🤝 Contributing

We welcome contributions of all kinds! Whether it's filing bugs, improving documentation, or contributing new features.

### How to Contribute

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Submit a **Pull Request**

### Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run specific tests
pytest tests/test_flow.py -v
```

### Code Standards

- Follow PEP 8 coding conventions
- All public APIs must include complete docstrings
- Ensure all `pytest` tests pass before committing
- Use type hints throughout

### Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Ollama LLM provider
fix: resolve encoding issue in intent matching
docs: update README deployment guide
refactor: refactor flow parser
test: add simulator test cases
```

---

## 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

```
MIT License

Copyright (c) 2024 VoiceFlow Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/VoiceFlow">VoiceFlow Team</a>
</p>

---
---

<a id="繁體中文"></a>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.9%2B-brightgreen.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License" />
  <img src="https://img.shields.io/badge/zero-Node.js-red.svg" alt="No Node.js" />
</p>

<h1 align="center">
  <img src="https://img.shields.io/badge/VoiceFlow-🎙️-purple.svg" alt="VoiceFlow" />
</h1>

<p align="center">
  <strong>輕量級語音 AI Agent 建構引擎 CLI</strong><br/>
  用 YAML 定義對話流程，用命令列建構語音智慧體
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a>
</p>

---

## 🎉 專案介紹

**VoiceFlow** 是一個輕量級的語音 AI Agent 建構引擎，專為開發者設計。透過簡潔的 YAML 語法定義對話流程，搭配靈活的插件架構，讓你能夠快速搭建生產級的語音智慧體。

無需 Node.js 依賴，純 Python 實作，開箱即用。

### 🎯 適用場景

- 📞 **智慧客服** — 自動接聽電話、意圖辨識、智慧轉接
- 🤖 **語音助理** — 搭配 TTS/STT 實現自然語言互動
- 📊 **電話調研** — 自動外撥、結構化資料採集
- 🔧 **語音工作流** — 任何需要語音互動的自動化場景

### 🛠️ 技術棧

| 技術 | 用途 |
|------|------|
| Python 3.9+ | 核心執行期 |
| AsyncIO | 非同步並行引擎 |
| Pydantic v2 | 資料驗證與模型定義 |
| Rich | 終端美化輸出 |
| PyYAML | 流程設定解析 |
| httpx | 非同步 HTTP 用戶端 |

### 📦 依賴套件

```
pyyaml>=6.0
rich>=13.0
httpx>=0.25
pydantic>=2.0
```

---

## ✨ 核心特性

### 📝 YAML 驅動的對話流程定義
用簡潔的 YAML 語法描述完整的語音對話邏輯，告別繁瑣的程式碼編排。支援意圖辨識、條件分支、變數傳遞、迴圈等進階特性。

### 🧠 多模型支援
靈活對接各大模型服務商，按需選擇，自由組合：

| 能力 | 支援的服務商 |
|------|-------------|
| 🤖 大語言模型 (LLM) | OpenAI、DeepSeek、阿里雲通義千問、Ollama（本地部署） |
| 🔊 語音合成 (TTS) | Edge TTS（免費）、阿里雲語音合成 |
| 🎤 語音辨識 (STT) | OpenAI Whisper、阿里雲語音辨識 |

### 🔌 插件化架構
可擴充的通道適配器和模型供應商，輕鬆接入新的平台：

- **通道插件**：CLI 終端、電話/Twilio、Webhook
- **模型插件**：LLM / TTS / STT 供應商均可自訂擴充

### 🖥️ 內建對話模擬器
在終端中直接與你的 Agent 互動測試，支援 Mock 模式（無需真實 API 呼叫），支援檢視變數、狀態、模擬掛斷和逾時。

### 🧪 自動化測試腳本
用程式碼定義測試場景，整合到 CI/CD 流水線中，確保每次迭代不引入回歸問題。

### 🚫 零 Node.js 依賴
純 Python 實作，無需安裝 Node.js 執行期，部署更輕量，依賴更乾淨。

### 🇨🇳 中國生態友善
原生支援阿里雲服務（通義千問、語音合成、語音辨識），內建中文 TTS 發音人，國內網路環境開箱即用。

### 📡 串流傳輸支援
支援即時音訊串流傳輸，實現低延遲的語音互動體驗。

---

## 🚀 快速開始

### 環境需求

- Python 3.9 或更高版本
- pip 套件管理器

### 安裝

```bash
# 從 PyPI 安裝（即將上線）
pip install voiceflow

# 或從原始碼安裝
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### 三步上手

```bash
# 1️⃣ 初始化一個 Agent 專案
voiceflow init my-agent

# 2️⃣ 進入專案目錄，驗證流程檔案
cd my-agent
voiceflow validate agent.yaml

# 3️⃣ 啟動模擬器，開始互動測試
voiceflow simulate agent.yaml --mock
```

> 💡 使用 `--mock` 參數可以在不設定真實 API Key 的情況下體驗完整流程。

### 模擬器互動範例

```
╭─────────────── Simulator ───────────────╮
│ VoiceFlow Simulator                     │
│ Agent: Basic Agent (v1.0)               │
│ LLM: openai/gpt-4o-mini                 │
│ Type quit to exit, vars to show vars    │
╰─────────────────────────────────────────╯

Agent: 你好！我是智能助手，请问有什么可以帮您？

You: 今天天气怎么样？
Agent: [Mock Response] 收到您的消息：今天天气怎么样？

You: 再见
Agent: 感谢您的来电，再见！

Conversation ended.
```

---

## 📖 詳細使用指南

### 📋 CLI 指令一覽

| 指令 | 說明 |
|------|------|
| `voiceflow init <目錄>` | 初始化新的 Agent 專案 |
| `voiceflow validate <檔案>` | 驗證 YAML 流程定義 |
| `voiceflow simulate <檔案>` | 啟動互動式模擬器 |
| `voiceflow serve <檔案>` | 啟動 Webhook 伺服器 |
| `voiceflow test <檔案>` | 執行自動化測試 |
| `voiceflow list-models` | 查看可用模型清單 |
| `voiceflow config <操作>` | 管理全域設定 |

### 📐 流程定義詳解

VoiceFlow 使用 YAML 檔案定義對話流程。一個完整的流程檔案包含 **元資訊**、**設定** 和 **流程節點** 三大部分。

#### 節點類型

| 節點類型 | 說明 | 必填欄位 |
|----------|------|----------|
| `greeting` | 開場問候 | `message` |
| `collect_input` | 等待使用者輸入 | `timeout` |
| `intent` | 意圖辨識與路由 | `intents` |
| `response` | LLM 產生回覆 | `llm_prompt` |
| `transfer` | 轉接人工 | `transfer_to` |
| `hangup` | 結束通話 | `message` |

#### 完整範例：`basic_agent.yaml`

```yaml
name: Basic Agent
version: "1.0"
description: 一個簡單的語音 AI 智慧體

settings:
  llm:
    provider: openai
    model: gpt-4o-mini
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
  tts:
    provider: edge
    voice: zh-CN-XiaoxiaoNeural
  stt:
    provider: openai
    model: whisper-1
  max_duration: 300
  language: zh-CN

flow:
  # 開場問候
  - id: greeting
    type: greeting
    message: "你好！我是智能助手，请问有什么可以帮您？"
    next: await_input

  # 等待使用者輸入
  - id: await_input
    type: collect_input
    timeout: 10
    no_input_message: "请问您还在吗？"
    no_input_retries: 3
    next: process_intent

  # 意圖辨識
  - id: process_intent
    type: intent
    intents:
      - name: greeting
        patterns: ["你好", "嗨", "hello"]
        next: greeting
      - name: farewell
        patterns: ["再见", "拜拜", "bye"]
        next: goodbye
      - name: default
        next: ai_response

  # AI 智慧回覆
  - id: ai_response
    type: response
    llm_prompt: "你是一个友好的AI助手。用户说：{user_input}。请简洁回复。"
    next: await_input

  # 結束通話
  - id: goodbye
    type: hangup
    message: "感谢您的来电，再见！"
```

#### 變數與模板

在 `llm_prompt` 和 `message` 欄位中，可以使用 `{變數名}` 的語法引用上下文變數：

```yaml
- id: ai_response
  type: response
  llm_prompt: "使用者名叫{user_name}，他說：{user_input}。請用親切的語氣回覆。"
  next: await_input
```

系統內建變數：
- `{user_input}` — 使用者最新輸入的文字

### ⚙️ 模型設定

#### 全域設定

使用 `voiceflow config` 指令管理全域設定：

```bash
# 初始化預設設定檔（~/.voiceflow/config.yaml）
voiceflow config init

# 查看目前設定（API Key 會自動脫敏顯示）
voiceflow config show

# 設定設定項
voiceflow config set providers.openai.api_key sk-your-key-here
```

#### 設定檔範例

```yaml
# ~/.voiceflow/config.yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    default_model: gpt-4o-mini
  deepseek:
    api_key: ${DEEPSEEK_API_KEY}
    base_url: https://api.deepseek.com/v1
    default_model: deepseek-chat
  aliyun:
    api_key: ${ALIYUN_API_KEY}
    region: cn-shanghai
    default_model: qwen-plus
  ollama:
    base_url: http://localhost:11434
    default_model: llama3
defaults:
  tts_provider: edge
  stt_provider: openai
  language: zh-CN
```

> 💡 支援 `${ENV_VAR}` 語法引用環境變數，建議使用環境變數管理 API Key。

#### 在流程檔案中覆寫模型設定

每個 Agent 的 YAML 檔案中可以獨立指定模型設定，優先級高於全域設定：

```yaml
settings:
  llm:
    provider: aliyun          # 使用阿里雲通義千問
    model: qwen-plus
    api_key: ${ALIYUN_API_KEY}
  tts:
    provider: edge            # 使用免費 Edge TTS
    voice: zh-CN-YunxiNeural  # 男聲
  stt:
    provider: aliyun          # 使用阿里雲語音辨識
```

### 📡 通道接入

VoiceFlow 透過插件化架構支援多種接入通道：

#### CLI 終端（預設）

用於本地開發和除錯：

```bash
voiceflow simulate agent.yaml --mock
```

#### Webhook 伺服器

啟動 HTTP 服務，對接外部系統：

```bash
voiceflow serve agent.yaml --channel webhook --port 8080
```

#### 電話通道（Twilio 相容）

對接電話網路，實現真實語音通話：

```bash
voiceflow serve agent.yaml --channel phone --port 8080
```

### 🖥️ 模擬器使用指南

模擬器是 VoiceFlow 的核心除錯工具，支援以下互動指令：

| 指令 | 說明 |
|------|------|
| 直接輸入文字 | 發送訊息給 Agent |
| `quit` / `exit` | 退出模擬器 |
| `vars` | 檢視目前上下文變數 |
| `state` | 檢視目前對話狀態和活躍節點 |
| `help` | 顯示說明資訊 |
| `hangup` | 模擬使用者掛斷 |
| `timeout` | 模擬使用者無輸入逾時 |

```bash
# 啟動模擬器（Mock 模式，無需 API Key）
voiceflow simulate agent.yaml --mock

# 啟動模擬器（真實 API 呼叫）
voiceflow simulate agent.yaml
```

### 🧪 自動化測試

VoiceFlow 支援用程式碼定義測試腳本，適合整合到 CI/CD 流水線：

```bash
voiceflow test agent.yaml
```

測試框架會自動使用 MockLLM 替代真實 API，並輸出結構化的測試報告：

```
╭────────────────── Test Results ──────────────────╮
│ #  │ Input  │ Status │ Response           │ Time  │
│ 1  │ 你好   │  PASS  │ 你好！我是智能... │ 12ms  │
│ 2  │ 再见   │  PASS  │ 感谢您的来电...   │ 8ms   │
╰──────────────────────────────────────────────────╯

Results: 2 passed, 0 failed, 2 total
```

---

## 💡 設計思路與迭代規劃

### 🏗️ 設計理念

VoiceFlow 的核心設計哲學是 **「設定即邏輯」**：

1. **YAML 優先** — 用宣告式設定取代命令式程式碼，降低語音智慧體的開發門檻
2. **插件解耦** — 模型供應商、通道適配器均為獨立插件，按需載入
3. **非同步原生** — 基於 AsyncIO 建構非同步管道，天然支援高並行和串流傳輸
4. **型別安全** — 使用 Pydantic v2 進行資料驗證，在啟動時即可發現設定錯誤
5. **漸進增強** — 從最簡單的 YAML 開始，逐步加入意圖、變數、條件等進階特性

### 🗺️ 架構概覽

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Channel    │────▶│  Conversation    │────▶│   Channel    │
│  (輸入通道)   │     │     Engine       │     │  (輸出通道)   │
└─────────────┘     │  (核心引擎)       │     └─────────────┘
                    └──────┬───────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │   LLM    │ │   TTS    │ │   STT    │
        │ (大模型)  │ │ (語音合成) │ │ (語音辨識) │
        └──────────┘ └──────────┘ └──────────┘
```

### 📅 Roadmap

- [x] v0.1.0 — 核心引擎、CLI、模擬器、基礎插件
- [ ] v0.2.0 — 串流音訊傳輸、更多 TTS/STT 供應商
- [ ] v0.3.0 — 視覺化流程編輯器（Web UI）
- [ ] v0.4.0 — 對話 analytics 儀表板
- [ ] v0.5.0 — 多輪對話上下文管理增強
- [ ] v1.0.0 — 生產就緒，完整文件，插件市集

---

## 📦 打包與部署指南

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow
pip install -e .
```

### 建構 Distribution

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 產物在 dist/ 目錄下
ls dist/
# voiceflow-0.1.0.tar.gz
# voiceflow-0.1.0-py3-none-any.whl
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# 啟動 Webhook 服務
CMD ["voiceflow", "serve", "agent.yaml", "--channel", "webhook", "--port", "8080"]
```

```bash
docker build -t voiceflow .
docker run -p 8080:8080 \
  -e OPENAI_API_KEY=sk-your-key \
  voiceflow
```

### 生產環境建議

- 使用 `gunicorn` 或 `uvicorn` 作為 ASGI 伺服器承載 Webhook 服務
- 透過環境變數或密鑰管理服務管理 API Key
- 設定日誌收集和監控告警
- 部署前使用 `voiceflow validate` 驗證流程檔案

---

## 🤝 貢獻指南

我們歡迎各種形式的貢獻！無論是回報 Bug、改善文件，還是貢獻新功能。

### 參與步驟

1. **Fork** 本儲存庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 開發環境

```bash
# 複製儲存庫
git clone https://github.com/gitstq/VoiceFlow.git
cd VoiceFlow

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 執行特定測試
pytest tests/test_flow.py -v
```

### 程式碼規範

- 遵循 PEP 8 編碼規範
- 所有公共 API 需包含完整的 docstring
- 提交前確保 `pytest` 全部通過
- 使用型別註解（Type Hints）

### 提交規範

我們採用 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

```
feat: 新增 Ollama LLM 供應商
fix: 修復意圖匹配的編碼問題
docs: 更新 README 部署指南
refactor: 重構流程解析器
test: 增加模擬器測試案例
```

---

## 📄 開源授權

本專案基於 [MIT License](https://opensource.org/licenses/MIT) 開源。

```
MIT License

Copyright (c) 2024 VoiceFlow Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/VoiceFlow">VoiceFlow Team</a>
</p>
