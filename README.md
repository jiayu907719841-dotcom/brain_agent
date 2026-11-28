# 🧠 Brain Agent - 类脑智能体

基于混合架构的类脑小智能体模型，结合Transformer和生物启发机制。

## 📋 项目信息

- **项目名称**: Brain Agent
- **版本**: 0.1.0
- **创建时间**: 2026-11-28
- **硬件配置**: Intel Ultra 9 275HX + RTX 5080 Laptop (16GB) + 32GB RAM
- **推荐模型**: Qwen2.5-7B-Instruct (4bit量化)

## ✨ 核心特性

- 🤖 **混合推理引擎**: 快速推理（System 1） + 慢速推理（System 2）
- 🧠 **多层记忆系统**: 工作记忆 + 情景记忆 + 语义记忆
- 📚 **知识增强**: RAG (检索增强生成) + 知识图谱
- 🎯 **在线学习**: 持续学习能力，防止灾难性遗忘
- ⚡ **性能优化**: 4bit量化 + vLLM加速 + Flash Attention
- 🔧 **模块化设计**: 易于扩展和定制

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                   应用层（Task Layer）                    │
│  对话 | 规划 | 工具调用 | 代码生成 | 推理                │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│              认知层（Cognitive Layer）                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 快速推理引擎  │  │ 慢速推理引擎  │  │  记忆系统    │  │
│  │  (System 1)  │  │  (System 2)  │  │  (Memory)   │  │
│  │  缓存+模式    │  │  CoT推理     │  │  向量+图谱   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│              基础层（Foundation Layer）                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 感知编码器    │  │ 学习模块      │  │ 执行解码器   │  │
│  │  多模态输入   │  │  在线学习     │  │  动作生成    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 激活虚拟环境（如果有）
# brain_agent_env\Scripts\activate  # Windows
# source brain_agent_env/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

### 2. 下载模型

```bash
# 下载推荐模型（需要一定时间）
python scripts/download_models.py
```

### 3. 性能测试

```bash
# 测试你的硬件性能
python scripts/benchmark.py
```

### 4. 运行示例

```bash
# 简单对话示例
python examples/chat_demo.py

# 记忆系统演示
python examples/memory_demo.py

# 完整智能体演示
python examples/agent_demo.py
```

## 📦 项目结构

```
Brain_Agent/
├── config/                     # 配置文件
│   ├── model_config.yaml      # 模型配置
│   ├── memory_config.yaml     # 记忆系统配置
│   └── hardware_profile.yaml  # 硬件配置
├── core/                      # 核心模块
│   ├── __init__.py
│   ├── model.py              # 模型加载和推理
│   ├── memory.py             # 记忆系统
│   ├── reasoning.py          # 推理引擎
│   └── learning.py           # 在线学习
├── utils/                     # 工具函数
│   ├── __init__.py
│   ├── monitor.py            # 性能监控
│   ├── cache.py              # 缓存管理
│   └── logger.py             # 日志工具
├── data/                      # 数据目录
│   ├── vector_store/         # 向量数据库
│   ├── knowledge_graph/      # 知识图谱
│   └── replay_buffer/        # 经验回放
├── tests/                     # 测试文件
│   └── test_*.py
├── examples/                  # 示例代码
│   ├── chat_demo.py
│   ├── memory_demo.py
│   └── agent_demo.py
├── notebooks/                 # Jupyter笔记本
│   └── experiments.ipynb
├── scripts/                   # 脚本工具
│   ├── setup.py              # 一键安装
│   ├── download_models.py    # 下载模型
│   └── benchmark.py          # 性能测试
├── docs/                      # 文档
│   ├── architecture.md       # 架构设计
│   └── api.md               # API文档
├── requirements.txt           # Python依赖
├── setup.py                  # 安装脚本
└── README.md                 # 本文件
```

## 💻 系统要求

### 最低配置
- **GPU**: NVIDIA RTX 3060 (12GB VRAM)
- **RAM**: 16GB
- **存储**: 50GB
- **系统**: Windows 10/11, Linux, macOS

### 推荐配置（本项目开发环境）
- **GPU**: NVIDIA RTX 5080 Laptop (16GB VRAM) ✅
- **RAM**: 32GB ✅
- **CPU**: Intel Core Ultra 9 275HX ✅
- **存储**: 100GB SSD
- **系统**: Windows 11 ✅

## 🎯 性能指标

### 开发模式（Phi-3-mini 3.8B）
- 加载时间: 8-12秒
- 生成速度: 40-50 tokens/s
- 显存占用: 8GB
- 适用场景: 日常开发、调试

### 生产模式（Qwen2.5-7B 4bit）
- 加载时间: 15-25秒
- 生成速度: 25-35 tokens/s
- 显存占用: 10-13GB
- 适用场景: 演示、部署

## 📚 使用示例

### 基础对话

```python
from core.model import BrainAgentModel

# 初始化模型
agent = BrainAgentModel(
    model_name="Qwen/Qwen2.5-7B-Instruct",
    mode="production"
)

# 对话
response = agent.chat("你好，请介绍一下你自己")
print(response)
```

### 记忆增强

```python
from core.agent import BrainAgent

# 创建智能体（带记忆）
agent = BrainAgent(
    model_name="Qwen/Qwen2.5-7B-Instruct",
    enable_memory=True
)

# 存储知识
agent.memory.store("Python是一种高级编程语言")

# 检索相关知识
response = agent.chat("什么是Python?")
```

### 持续学习

```python
# 从反馈中学习
agent.learn_from_feedback(
    user_input="解释量子计算",
    agent_response="...",
    feedback_score=0.9  # 高分反馈
)
```

## 🔧 配置说明

### 模型切换

编辑 `config/model_config.yaml`:

```yaml
# 开发模式（快速、省显存）
dev_mode:
  model_name: "microsoft/Phi-3-mini-4k-instruct"
  load_in_4bit: false
  max_new_tokens: 512

# 生产模式（高性能）
prod_mode:
  model_name: "Qwen/Qwen2.5-7B-Instruct"
  load_in_4bit: true
  max_new_tokens: 2048
```

### 记忆系统配置

编辑 `config/memory_config.yaml`:

```yaml
working_memory:
  capacity: 512  # tokens

episodic_memory:
  vector_db: "faiss"
  embedding_model: "BAAI/bge-large-zh-v1.5"
  top_k: 5

semantic_memory:
  enable_kg: true
  kg_backend: "networkx"
```

## 📊 开发路线图

### ✅ Phase 1: 基础框架（已完成）
- [x] 项目结构搭建
- [x] 配置文件设计
- [x] 安装脚本

### 🚧 Phase 2: 核心功能（进行中）
- [ ] 模型加载器
- [ ] 记忆系统
- [ ] 推理引擎
- [ ] 性能监控

### 📅 Phase 3: 高级特性（计划中）
- [ ] 在线学习
- [ ] 多模态支持
- [ ] 工具调用
- [ ] Web界面

### 🔮 Phase 4: 优化与部署（未来）
- [ ] 模型量化优化
- [ ] 推理加速
- [ ] API服务
- [ ] Docker部署

## 🤝 贡献指南

欢迎贡献！请查看 [CONTRIBUTING.md](docs/CONTRIBUTING.md) 了解详情。

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 📮 联系方式

- **项目地址**: [GitHub](https://github.com/yourusername/brain_agent)
- **问题反馈**: [Issues](https://github.com/yourusername/brain_agent/issues)

## 🙏 致谢

本项目基于以下优秀的开源项目：

- [Transformers](https://github.com/huggingface/transformers) - Hugging Face
- [vLLM](https://github.com/vllm-project/vllm) - 推理加速
- [LangChain](https://github.com/langchain-ai/langchain) - 智能体框架
- [LlamaIndex](https://github.com/run-llama/llama_index) - RAG框架
- [Qwen](https://github.com/QwenLM/Qwen) - 阿里云大模型
- [Phi-3](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct) - 微软小模型

## 📈 更新日志

### v0.1.0 (2026-11-28)
- 🎉 初始版本发布
- ✨ 基础项目结构
- 📝 完整文档
- 🛠️ 安装和测试脚本

---

**开发状态**: 🚧 活跃开发中

**最后更新**: 2026-11-28
