"""
性能基准测试脚本
测试模型加载、推理速度、显存占用等
"""
import os
import sys
import time
import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

console = Console()


class HardwareBenchmark:
    """硬件性能测试"""

    def __init__(self):
        self.results = {}

    def check_gpu(self) -> Dict[str, Any]:
        """检查GPU信息"""
        console.print("[cyan]检查GPU信息...[/cyan]")

        if not torch.cuda.is_available():
            console.print("[yellow]⚠ CUDA不可用[/yellow]")
            return {"available": False}

        gpu_info = {
            "available": True,
            "name": torch.cuda.get_device_name(0),
            "count": torch.cuda.device_count(),
            "total_memory_gb": torch.cuda.get_device_properties(0).total_memory / 1024**3,
            "cuda_version": torch.version.cuda,
            "pytorch_version": torch.__version__
        }

        # 显示信息
        table = Table(title="GPU信息")
        table.add_column("属性", style="cyan")
        table.add_column("值", style="green")

        table.add_row("GPU名称", gpu_info["name"])
        table.add_row("GPU数量", str(gpu_info["count"]))
        table.add_row("显存大小", f"{gpu_info['total_memory_gb']:.2f} GB")
        table.add_row("CUDA版本", gpu_info["cuda_version"])
        table.add_row("PyTorch版本", gpu_info["pytorch_version"])

        console.print(table)

        return gpu_info

    def test_memory_bandwidth(self) -> Dict[str, float]:
        """测试显存带宽"""
        if not torch.cuda.is_available():
            return {}

        console.print("\n[cyan]测试显存带宽...[/cyan]")

        # 测试不同大小的数据传输
        sizes = [100, 1000, 10000]  # MB
        results = {}

        for size_mb in sizes:
            size_bytes = size_mb * 1024 * 1024
            size_elements = size_bytes // 4  # float32

            # CPU -> GPU
            data_cpu = torch.randn(size_elements)
            torch.cuda.synchronize()

            start = time.time()
            data_gpu = data_cpu.cuda()
            torch.cuda.synchronize()
            elapsed = time.time() - start

            bandwidth = size_mb / elapsed
            results[f"{size_mb}MB"] = bandwidth
            console.print(f"  {size_mb}MB: {bandwidth:.2f} MB/s")

        return results


class ModelBenchmark:
    """模型性能测试"""

    def __init__(self):
        self.results = {}

    def benchmark_model(
        self,
        model_name: str,
        mode: str = "prod_mode",
        num_tokens: int = 100,
        num_runs: int = 3
    ) -> Dict[str, Any]:
        """
        测试单个模型性能

        Args:
            model_name: 模型名称
            mode: 运行模式
            num_tokens: 生成token数
            num_runs: 运行次数（取平均）
        """
        console.print(f"\n[bold cyan]测试模型: {model_name} ({mode})[/bold cyan]")

        try:
            from core.model import BrainAgentModel

            # 加载模型
            start_load = time.time()
            model = BrainAgentModel(model_name=model_name, mode=mode)
            load_time = time.time() - start_load

            # 获取初始显存
            if torch.cuda.is_available():
                torch.cuda.reset_peak_memory_stats()
                memory_allocated = torch.cuda.memory_allocated() / 1024**3

            # 测试推理
            test_prompts = [
                "请解释什么是人工智能：",
                "请列举Python的三个优点：",
                "什么是机器学习？"
            ]

            inference_times = []
            tokens_per_second_list = []

            for run in range(num_runs):
                prompt = test_prompts[run % len(test_prompts)]

                start_time = time.time()
                response = model.generate(prompt, max_new_tokens=num_tokens)
                inference_time = time.time() - start_time

                inference_times.append(inference_time)
                tokens_per_second = num_tokens / inference_time
                tokens_per_second_list.append(tokens_per_second)

                console.print(f"  Run {run+1}: {tokens_per_second:.2f} tokens/s")

            # 计算平均值
            avg_inference_time = sum(inference_times) / len(inference_times)
            avg_tokens_per_second = sum(tokens_per_second_list) / len(tokens_per_second_list)

            # 获取峰值显存
            if torch.cuda.is_available():
                peak_memory = torch.cuda.max_memory_allocated() / 1024**3
            else:
                peak_memory = 0

            results = {
                "model_name": model_name,
                "mode": mode,
                "load_time_seconds": load_time,
                "avg_inference_time_seconds": avg_inference_time,
                "avg_tokens_per_second": avg_tokens_per_second,
                "memory_allocated_gb": memory_allocated if torch.cuda.is_available() else 0,
                "peak_memory_gb": peak_memory,
                "num_tokens": num_tokens,
                "num_runs": num_runs
            }

            # 显示结果表格
            table = Table(title=f"性能指标 - {model_name}")
            table.add_column("指标", style="cyan")
            table.add_column("值", style="green")

            table.add_row("加载时间", f"{load_time:.2f} 秒")
            table.add_row("平均推理时间", f"{avg_inference_time:.2f} 秒")
            table.add_row("平均生成速度", f"{avg_tokens_per_second:.2f} tokens/s")
            if torch.cuda.is_available():
                table.add_row("显存占用", f"{memory_allocated:.2f} GB")
                table.add_row("峰值显存", f"{peak_memory:.2f} GB")

            console.print(table)

            return results

        except Exception as e:
            console.print(f"[red]❌ 测试失败: {e}[/red]")
            import traceback
            traceback.print_exc()
            return None


def save_results(results: Dict[str, Any], output_dir: str = "./benchmark_results"):
    """保存测试结果"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"benchmark_{timestamp}.json"
    filepath = output_path / filename

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    console.print(f"\n[green]✓ 结果已保存: {filepath}[/green]")


def main():
    """主函数"""
    console.print(Panel.fit(
        "[bold cyan]Brain Agent 性能基准测试[/bold cyan]\n"
        "测试硬件性能和模型推理速度",
        border_style="cyan"
    ))

    all_results = {
        "timestamp": datetime.now().isoformat(),
        "hardware": {},
        "models": []
    }

    # 1. 硬件测试
    console.print("\n[bold]步骤 1/2: 硬件性能测试[/bold]")
    hw_bench = HardwareBenchmark()

    gpu_info = hw_bench.check_gpu()
    all_results["hardware"]["gpu"] = gpu_info

    if gpu_info.get("available"):
        bandwidth = hw_bench.test_memory_bandwidth()
        all_results["hardware"]["memory_bandwidth"] = bandwidth

    # 2. 模型测试
    console.print("\n[bold]步骤 2/2: 模型性能测试[/bold]")

    # 检测哪些模型可用
    test_models = []

    # 尝试测试Phi-3
    console.print("\n[yellow]检测可用模型...[/yellow]")
    try:
        from transformers import AutoTokenizer
        AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
        test_models.append(("microsoft/Phi-3-mini-4k-instruct", "dev_mode"))
        console.print("[green]✓ 检测到 Phi-3-mini[/green]")
    except:
        console.print("[dim]  Phi-3-mini 未下载[/dim]")

    # 尝试测试Qwen
    try:
        from transformers import AutoTokenizer
        AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")
        test_models.append(("Qwen/Qwen2.5-7B-Instruct", "prod_mode"))
        console.print("[green]✓ 检测到 Qwen2.5-7B[/green]")
    except:
        console.print("[dim]  Qwen2.5-7B 未下载[/dim]")

    if not test_models:
        console.print("\n[red]❌ 未检测到可用模型[/red]")
        console.print("[yellow]请先运行: python scripts/download_models.py[/yellow]")
        return

    # 测试每个模型
    model_bench = ModelBenchmark()
    for model_name, mode in test_models:
        result = model_bench.benchmark_model(model_name, mode)
        if result:
            all_results["models"].append(result)

    # 保存结果
    save_results(all_results)

    # 总结
    console.print(Panel.fit(
        "[bold green]✓ 基准测试完成！[/bold green]\n\n"
        f"测试了 {len(all_results['models'])} 个模型配置\n"
        "结果已保存到 ./benchmark_results/",
        border_style="green",
        title="测试完成"
    ))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]测试已取消[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)
