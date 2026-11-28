# 快速开始指南

## 🚀 30分钟快速上手

本指南将帮你在30分钟内搭建并运行Brain Agent。

---

## 步骤1: 环境准备（5分钟）

### 检查系统要求

✅ **你的配置（完美！）：**
- CPU: Intel Core Ultra 9 275HX
- RAM: 32GB
- GPU: RTX 5080 Laptop (16GB)
- OS: Windows 11

### 安装Python

确保已安装 Python 3.10 或更高版本：

```bash
python --version
# 应该显示 Python 3.10.x 或更高
```

---

## 步骤2: 克隆/下载项目（1分钟）

如果你是从GitHub克隆：
```bash
git clone <your-repo-url>
cd Brain_Agent
```

如果已有项目文件夹，直接进入：
```bash
cd c:/Users/90771/ClaudeProjects/Brain_Agent
```

---

## 步骤3: 安装依赖（10-15分钟）

### 方法A: 一键安装（推荐）

```bash
python scripts/setup.py
```

这个脚本会自动：
- 检查Python版本
- 安装PyTorch（CUDA版本）
- 安装所有依赖包
- 创建必要的目录
- 验证安装

### 方法B: 手动安装

```bash
# 1. 创建虚拟环境（可选但推荐）
python -m venv brain_agent_env

# 2. 激活虚拟环境
brain_agent_env\Scripts\activate  # Windows
# source brain_agent_env/bin/activate  # Linux/Mac

# 3. 升级pip
python -m pip install --upgrade pip

# 4. 安装PyTorch（CUDA 12.1）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 5. 安装其他依赖
pip install -r requirements.txt
```

### 验证安装

```bash
python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"
```

应该显示：
```
CUDA available: True
GPU: NVIDIA GeForce RTX 5080 Laptop GPU
```

---

## 步骤4: 下载模型（5-10分钟）

### 交互式下载（推荐）

```bash
python scripts/download_models.py
```

选项说明：
- **选项1（推荐）**: Qwen2.5-7B + bge-large-zh（中文优化，约15GB）
- **选项2**: Phi-3-mini + all-MiniLM（快速开发，约8GB）

**建议选择选项1**，获得最佳性能。

### 下载过程

```
1. 推荐配置（Qwen2.5-7B + bge-large-zh）
2. 开发配置（Phi-3-mini + all-MiniLM）
3. 全部下载
4. 自定义选择
```

选择 `1` 然后确认。下载时间取决于网络速度。

---

## 步骤5: 性能测试（3-5分钟）

运行基准测试，验证你的硬件性能：

```bash
python scripts/benchmark.py
```

**预期结果：**
```
✓ GPU信息
  GPU名称: NVIDIA GeForce RTX 5080 Laptop GPU
  显存大小: 16.00 GB

✓ 性能指标 - Qwen2.5-7B
  加载时间: 15-25 秒
  平均生成速度: 25-35 tokens/s
  显存占用: 10-13 GB
```

---

## 步骤6: 运行示例（5分钟）

### 示例1: 简单对话

```bash
python examples/chat_demo.py
```

这会启动一个交互式对话界面：

```
你: 你好，请介绍一下你自己
Brain Agent: 你好！我是Brain Agent，一个类脑智能体...

你: Python有哪些优点？
Brain Agent: Python有以下几个主要优点：1. 语法简洁...
```

### 示例2: 记忆系统

```bash
python examples/memory_demo.py
```

演示三层记忆系统的工作原理。

### 示例3: 完整智能体

```bash
python examples/agent_demo.py
```

体验完整的智能体功能，包括：
- 记忆增强对话
- 上下文理解
- 知识学习

---

## 🎯 快速参考

### 常用命令

```bash
# 安装依赖
python scripts/setup.py

# 下载模型
python scripts/download_models.py

# 性能测试
python scripts/benchmark.py

# 运行对话
python examples/chat_demo.py

# 记忆演示
python examples/memory_demo.py

# 完整演示
python examples/agent_demo.py
```

### 配置文件

```
config/
├── model_config.yaml       # 模型配置（切换模式）
├── memory_config.yaml      # 记忆系统配置
└── hardware_profile.yaml   # 硬件优化配置
```

### 切换运行模式

编辑 `config/model_config.yaml`，修改最后一行：

```yaml
# 开发模式（快速，8GB显存）
default_mode: "dev_mode"

# 生产模式（高性能，10-13GB显存）- 推荐
default_mode: "prod_mode"
```

---

## 🔧 故障排除

### 问题1: CUDA不可用

**症状：** `CUDA available: False`

**解决：**
1. 确认已安装NVIDIA驱动
2. 重新安装PyTorch CUDA版本：
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

### 问题2: 显存不足

**症状：** `CUDA out of memory`

**解决：**
1. 切换到开发模式（Phi-3-mini）
2. 降低 `max_new_tokens`
3. 关闭其他占用GPU的程序

### 问题3: 下载速度慢

**症状：** 模型下载很慢

**解决：**
1. 配置Hugging Face镜像：
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   ```
2. 或使用代理

### 问题4: 模块导入错误

**症状：** `ModuleNotFoundError`

**解决：**
```bash
# 确保在项目根目录
cd c:/Users/90771/ClaudeProjects/Brain_Agent

# 重新安装依赖
pip install -r requirements.txt
```

---

## 📚 下一步

完成快速开始后，你可以：

1. **阅读详细文档**
   - [架构设计](docs/architecture.md)
   - [API文档](docs/api.md)

2. **自定义开发**
   - 修改配置文件
   - 添加自定义功能
   - 训练/微调模型

3. **性能优化**
   - 模型量化
   - 推理加速
   - 内存优化

4. **部署应用**
   - Web界面（Gradio/Streamlit）
   - API服务（FastAPI）
   - 容器化（Docker）

---

## 💡 提示

- **首次运行较慢**：模型加载和编译需要时间，第二次会快很多
- **显存管理**：使用 `torch.cuda.empty_cache()` 释放显存
- **温度监控**：笔记本长时间运行注意散热
- **定期保存记忆**：在交互模式输入 `save` 保存记忆

---

## 📞 获取帮助

如遇问题：
1. 查看 [README.md](README.md)
2. 检查 [故障排除](#故障排除)
3. 提交 Issue

---

**祝使用愉快！ 🎉**
