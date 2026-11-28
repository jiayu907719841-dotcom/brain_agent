"""
模型下载脚本
下载并缓存推荐的模型
"""
import os
import sys
from pathlib import Path
from typing import List, Dict

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from transformers import AutoModelForCausalLM, AutoTokenizer
from sentence_transformers import SentenceTransformer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.prompt import Prompt, Confirm
from rich.table import Table

console = Console()


# 推荐模型列表
RECOMMENDED_MODELS = {
    "base_models": [
        {
            "name": "Phi-3-mini",
            "id": "microsoft/Phi-3-mini-4k-instruct",
            "size": "7.6 GB",
            "description": "微软3.8B小模型，快速，适合开发",
            "recommended_for": "日常开发"
        },
        {
            "name": "Qwen2.5-7B",
            "id": "Qwen/Qwen2.5-7B-Instruct",
            "size": "14 GB (4bit量化后~4GB)",
            "description": "阿里7B模型，中文能力强，性能优秀",
            "recommended_for": "生产部署"
        },
    ],
    "embedding_models": [
        {
            "name": "bge-large-zh",
            "id": "BAAI/bge-large-zh-v1.5",
            "size": "1.3 GB",
            "description": "中文嵌入模型，向量维度1024",
            "recommended_for": "中文场景"
        },
        {
            "name": "all-MiniLM-L6",
            "id": "sentence-transformers/all-MiniLM-L6-v2",
            "size": "80 MB",
            "description": "轻量级多语言嵌入模型",
            "recommended_for": "英文/多语言"
        },
    ]
}


def show_model_list():
    """显示模型列表"""
    console.print("\n[bold cyan]📦 推荐模型列表[/bold cyan]\n")

    # 基础模型
    table = Table(title="基础模型（LLM）")
    table.add_column("编号", style="cyan", width=6)
    table.add_column("名称", style="green")
    table.add_column("模型ID", style="yellow")
    table.add_column("大小", style="magenta")
    table.add_column("适用场景", style="blue")

    for idx, model in enumerate(RECOMMENDED_MODELS["base_models"], 1):
        table.add_row(
            str(idx),
            model["name"],
            model["id"],
            model["size"],
            model["recommended_for"]
        )

    console.print(table)

    # 嵌入模型
    table2 = Table(title="\n嵌入模型（Embedding）")
    table2.add_column("编号", style="cyan", width=6)
    table2.add_column("名称", style="green")
    table2.add_column("模型ID", style="yellow")
    table2.add_column("大小", style="magenta")
    table2.add_column("适用场景", style="blue")

    for idx, model in enumerate(RECOMMENDED_MODELS["embedding_models"], 1):
        table2.add_row(
            str(idx),
            model["name"],
            model["id"],
            model["size"],
            model["recommended_for"]
        )

    console.print(table2)


def download_base_model(model_id: str, model_name: str):
    """下载基础模型"""
    console.print(f"\n[cyan]📥 下载模型: {model_name}[/cyan]")
    console.print(f"[dim]模型ID: {model_id}[/dim]\n")

    try:
        # 下载tokenizer
        console.print("[yellow]正在下载Tokenizer...[/yellow]")
        tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        console.print("[green]✓ Tokenizer下载完成[/green]")

        # 下载模型（不加载到GPU，只下载）
        console.print("[yellow]正在下载模型权重（这可能需要一些时间）...[/yellow]")
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            device_map=None,  # 不加载到设备
            trust_remote_code=True,
            low_cpu_mem_usage=True
        )
        console.print("[green]✓ 模型下载完成[/green]")

        # 获取缓存路径
        from transformers.utils import TRANSFORMERS_CACHE
        console.print(f"[dim]缓存路径: {TRANSFORMERS_CACHE}[/dim]")

        return True

    except Exception as e:
        console.print(f"[red]❌ 下载失败: {e}[/red]")
        return False


def download_embedding_model(model_id: str, model_name: str):
    """下载嵌入模型"""
    console.print(f"\n[cyan]📥 下载嵌入模型: {model_name}[/cyan]")
    console.print(f"[dim]模型ID: {model_id}[/dim]\n")

    try:
        console.print("[yellow]正在下载...[/yellow]")
        model = SentenceTransformer(model_id)
        console.print("[green]✓ 嵌入模型下载完成[/green]")

        # 测试编码
        test_text = "测试文本"
        embedding = model.encode(test_text)
        console.print(f"[dim]向量维度: {len(embedding)}[/dim]")

        return True

    except Exception as e:
        console.print(f"[red]❌ 下载失败: {e}[/red]")
        return False


def interactive_download():
    """交互式下载"""
    show_model_list()

    console.print("\n[bold]请选择要下载的模型：[/bold]")
    console.print("1. 推荐配置（Qwen2.5-7B + bge-large-zh）")
    console.print("2. 开发配置（Phi-3-mini + all-MiniLM）")
    console.print("3. 全部下载")
    console.print("4. 自定义选择")
    console.print("0. 退出")

    choice = Prompt.ask("\n请输入选项", choices=["0", "1", "2", "3", "4"], default="1")

    if choice == "0":
        console.print("[yellow]已取消下载[/yellow]")
        return

    downloads = []

    if choice == "1":
        # 推荐配置
        downloads = [
            ("base", "Qwen/Qwen2.5-7B-Instruct", "Qwen2.5-7B"),
            ("embedding", "BAAI/bge-large-zh-v1.5", "bge-large-zh")
        ]
    elif choice == "2":
        # 开发配置
        downloads = [
            ("base", "microsoft/Phi-3-mini-4k-instruct", "Phi-3-mini"),
            ("embedding", "sentence-transformers/all-MiniLM-L6-v2", "all-MiniLM-L6")
        ]
    elif choice == "3":
        # 全部下载
        downloads = [
            ("base", m["id"], m["name"]) for m in RECOMMENDED_MODELS["base_models"]
        ] + [
            ("embedding", m["id"], m["name"]) for m in RECOMMENDED_MODELS["embedding_models"]
        ]
    else:
        # 自定义选择
        console.print("\n[bold]基础模型：[/bold]")
        for idx, model in enumerate(RECOMMENDED_MODELS["base_models"], 1):
            if Confirm.ask(f"下载 {model['name']}?", default=idx == 2):
                downloads.append(("base", model["id"], model["name"]))

        console.print("\n[bold]嵌入模型：[/bold]")
        for idx, model in enumerate(RECOMMENDED_MODELS["embedding_models"], 1):
            if Confirm.ask(f"下载 {model['name']}?", default=idx == 1):
                downloads.append(("embedding", model["id"], model["name"]))

    # 确认下载
    if not downloads:
        console.print("[yellow]未选择任何模型[/yellow]")
        return

    console.print(f"\n[bold]将下载 {len(downloads)} 个模型[/bold]")
    for model_type, model_id, model_name in downloads:
        console.print(f"  • {model_name} ({model_id})")

    if not Confirm.ask("\n确认下载？", default=True):
        console.print("[yellow]已取消下载[/yellow]")
        return

    # 开始下载
    success_count = 0
    for model_type, model_id, model_name in downloads:
        try:
            if model_type == "base":
                if download_base_model(model_id, model_name):
                    success_count += 1
            else:
                if download_embedding_model(model_id, model_name):
                    success_count += 1
        except KeyboardInterrupt:
            console.print("\n[yellow]下载已取消[/yellow]")
            return

    # 总结
    console.print(f"\n[bold green]✓ 下载完成: {success_count}/{len(downloads)} 个模型成功[/bold green]")


def main():
    """主函数"""
    console.print("[bold cyan]🚀 Brain Agent 模型下载工具[/bold cyan]\n")

    # 检查网络连接
    console.print("[dim]提示：首次下载需要从 Hugging Face 下载模型，请确保网络畅通[/dim]")
    console.print("[dim]如果下载速度慢，可以配置镜像源或使用代理[/dim]\n")

    # 交互式下载
    interactive_download()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]已取消[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)
