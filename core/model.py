"""
核心模型加载和推理模块
支持多种模型和量化方式
"""
import os
import yaml
import torch
from typing import Optional, Dict, Any, List
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    GenerationConfig
)
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


class BrainAgentModel:
    """类脑智能体模型类"""

    def __init__(
        self,
        model_name: Optional[str] = None,
        mode: str = "prod_mode",
        config_path: str = "./config/model_config.yaml"
    ):
        """
        初始化模型

        Args:
            model_name: 模型名称，如果为None则从配置文件读取
            mode: 运行模式 (dev_mode, prod_mode, max_mode)
            config_path: 配置文件路径
        """
        self.console = console
        self.mode = mode

        # 加载配置
        self.config = self._load_config(config_path)

        # 获取模型配置
        mode_config = self.config.get(mode, self.config.get("prod_mode"))
        self.model_name = model_name or mode_config["model_name"]
        self.model_config = mode_config

        # 初始化模型和分词器
        self.model = None
        self.tokenizer = None

        # 加载模型
        self._load_model()

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        config_file = Path(config_path)
        if not config_file.exists():
            self.console.print(f"[yellow]警告: 配置文件不存在 {config_path}，使用默认配置[/yellow]")
            return self._get_default_config()

        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _get_default_config(self) -> Dict:
        """默认配置"""
        return {
            "prod_mode": {
                "model_name": "Qwen/Qwen2.5-7B-Instruct",
                "load_in_4bit": True,
                "max_new_tokens": 2048,
                "temperature": 0.7,
                "top_p": 0.9,
            }
        }

    def _load_model(self):
        """加载模型和分词器"""
        print(f"Loading model: {self.model_name} ({self.mode})...")

        try:
                # 加载分词器
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name,
                    trust_remote_code=self.model_config.get("trust_remote_code", True)
                )

                # 配置量化
                quantization_config = None
                if self.model_config.get("load_in_4bit"):
                    quantization_config = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_compute_dtype=torch.float16,
                        bnb_4bit_quant_type=self.model_config.get("bnb_4bit_quant_type", "nf4"),
                        bnb_4bit_use_double_quant=self.model_config.get("bnb_4bit_use_double_quant", True)
                    )
                elif self.model_config.get("load_in_8bit"):
                    quantization_config = BitsAndBytesConfig(load_in_8bit=True)

                # 加载模型
                # 准备加载参数
                load_kwargs = {
                    "quantization_config": quantization_config,
                    "device_map": self.model_config.get("device_map", "auto"),
                    "torch_dtype": self._get_torch_dtype(),
                    "trust_remote_code": self.model_config.get("trust_remote_code", True),
                }

                # Flash Attention只在GPU模式下使用
                if self.model_config.get("device_map") != "cpu" and self.model_config.get("use_flash_attention_2", False):
                    load_kwargs["use_flash_attention_2"] = True

                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    **load_kwargs
                )

                print("[OK] Model loaded successfully")

                # 显示模型信息（简化版，避免编码问题）
                try:
                    self._print_model_info()
                except:
                    # 如果显示失败，使用简单输出
                    print(f"Model: {self.model_name}")
                    print(f"Mode: {self.mode}")

        except Exception as e:
            print(f"[ERROR] Model loading failed: {e}")
            raise

    def _get_torch_dtype(self):
        """获取torch数据类型"""
        dtype_str = self.model_config.get("torch_dtype", "auto")
        if dtype_str == "auto":
            return "auto"
        elif dtype_str == "float16":
            return torch.float16
        elif dtype_str == "bfloat16":
            return torch.bfloat16
        elif dtype_str == "float32":
            return torch.float32
        return "auto"

    def _print_model_info(self):
        """打印模型信息（简化版，避免编码问题）"""
        print("\n=== Model Info ===")
        print(f"Model: {self.model_name}")
        print(f"Mode: {self.mode}")

        if torch.cuda.is_available():
            memory_allocated = torch.cuda.memory_allocated() / 1024**3
            memory_reserved = torch.cuda.memory_reserved() / 1024**3
            print(f"GPU Memory: {memory_allocated:.2f} GB allocated")
            print(f"GPU Memory: {memory_reserved:.2f} GB reserved")

        # 计算参数量
        total_params = sum(p.numel() for p in self.model.parameters())
        print(f"Parameters: {total_params / 1e9:.2f}B")
        print("==================\n")

    def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        **kwargs
    ) -> str:
        """
        生成文本

        Args:
            prompt: 输入提示
            max_new_tokens: 最大生成token数
            temperature: 温度参数
            top_p: nucleus sampling参数
            **kwargs: 其他生成参数

        Returns:
            生成的文本
        """
        # 使用配置中的默认值
        max_new_tokens = max_new_tokens or self.model_config.get("max_new_tokens", 512)
        temperature = temperature or self.model_config.get("temperature", 0.7)
        top_p = top_p or self.model_config.get("top_p", 0.9)

        # 编码输入
        inputs = self.tokenizer(prompt, return_tensors="pt")
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

        # 生成
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                top_k=self.model_config.get("top_k", 50),
                do_sample=self.model_config.get("do_sample", True),
                repetition_penalty=self.model_config.get("repetition_penalty", 1.1),
                pad_token_id=self.tokenizer.eos_token_id,
                **kwargs
            )

        # 解码输出
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # 移除输入部分（只返回生成的文本）
        if generated_text.startswith(prompt):
            generated_text = generated_text[len(prompt):].strip()

        return generated_text

    def chat(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        对话接口

        Args:
            message: 用户消息
            history: 对话历史 [{"role": "user", "content": "..."}, ...]
            system_prompt: 系统提示
            **kwargs: 其他生成参数

        Returns:
            模型回复
        """
        # 构建对话历史
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": message})

        # 应用对话模板
        if hasattr(self.tokenizer, "apply_chat_template"):
            prompt = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
        else:
            # 简单的对话格式
            prompt = self._format_chat(messages)

        # 生成回复
        response = self.generate(prompt, **kwargs)

        return response

    def _format_chat(self, messages: List[Dict[str, str]]) -> str:
        """简单的对话格式化"""
        formatted = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                formatted += f"System: {content}\n\n"
            elif role == "user":
                formatted += f"User: {content}\n\n"
            elif role == "assistant":
                formatted += f"Assistant: {content}\n\n"
        formatted += "Assistant: "
        return formatted

    def get_memory_usage(self) -> Dict[str, float]:
        """获取内存使用情况"""
        if not torch.cuda.is_available():
            return {"gpu_available": False}

        return {
            "gpu_available": True,
            "allocated_gb": torch.cuda.memory_allocated() / 1024**3,
            "reserved_gb": torch.cuda.memory_reserved() / 1024**3,
            "max_allocated_gb": torch.cuda.max_memory_allocated() / 1024**3,
            "total_gb": torch.cuda.get_device_properties(0).total_memory / 1024**3
        }

    def reset_memory_stats(self):
        """重置显存统计"""
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
            torch.cuda.empty_cache()


if __name__ == "__main__":
    # 测试代码
    console.print("[bold cyan]测试 BrainAgentModel[/bold cyan]\n")

    # 加载模型（开发模式，更快）
    model = BrainAgentModel(mode="dev_mode")

    # 测试生成
    console.print("\n[bold]测试生成:[/bold]")
    prompt = "请解释什么是人工智能："
    response = model.generate(prompt, max_new_tokens=100)
    console.print(f"输入: {prompt}")
    console.print(f"输出: {response}\n")

    # 测试对话
    console.print("[bold]测试对话:[/bold]")
    response = model.chat(
        "你好，请介绍一下你自己",
        system_prompt="你是一个友好的AI助手。"
    )
    console.print(f"回复: {response}\n")

    # 显示内存使用
    mem_usage = model.get_memory_usage()
    if mem_usage.get("gpu_available"):
        console.print(f"[bold]显存使用:[/bold]")
        console.print(f"  已分配: {mem_usage['allocated_gb']:.2f} GB")
        console.print(f"  已预留: {mem_usage['reserved_gb']:.2f} GB")
        console.print(f"  峰值: {mem_usage['max_allocated_gb']:.2f} GB")
