"""
一键安装脚本
自动检测环境并安装所有依赖
"""
import os
import sys
import subprocess
import platform
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

console = Console()


def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        console.print("[red]❌ Python版本过低，需要 Python 3.10 或更高版本[/red]")
        console.print(f"[yellow]当前版本: {sys.version}[/yellow]")
        sys.exit(1)
    console.print(f"[green]✓ Python版本: {sys.version.split()[0]}[/green]")


def check_cuda():
    """检查CUDA是否可用"""
    try:
        import torch
        if torch.cuda.is_available():
            console.print(f"[green]✓ CUDA可用: {torch.version.cuda}[/green]")
            console.print(f"[green]✓ GPU: {torch.cuda.get_device_name(0)}[/green]")
            return True
        else:
            console.print("[yellow]⚠ CUDA不可用，将使用CPU模式（速度较慢）[/yellow]")
            return False
    except ImportError:
        console.print("[yellow]⚠ PyTorch未安装，稍后将安装[/yellow]")
        return False


def install_pytorch():
    """安装PyTorch"""
    console.print("\n[cyan]安装PyTorch...[/cyan]")

    # 检测系统
    system = platform.system()

    if system == "Windows":
        # Windows + CUDA
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio",
            "--index-url", "https://download.pytorch.org/whl/cu121"
        ]
    elif system == "Linux":
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio"
        ]
    else:  # macOS
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio"
        ]

    try:
        subprocess.run(cmd, check=True)
        console.print("[green]✓ PyTorch安装完成[/green]")
    except subprocess.CalledProcessError as e:
        console.print(f"[red]❌ PyTorch安装失败: {e}[/red]")
        sys.exit(1)


def install_requirements():
    """安装依赖包"""
    console.print("\n[cyan]安装项目依赖...[/cyan]")

    requirements_file = Path(__file__).parent.parent / "requirements.txt"

    if not requirements_file.exists():
        console.print("[red]❌ requirements.txt 不存在[/red]")
        sys.exit(1)

    cmd = [
        sys.executable, "-m", "pip", "install",
        "-r", str(requirements_file),
        "--upgrade"
    ]

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]安装中...", total=None)
            subprocess.run(cmd, check=True)
            progress.update(task, completed=True)

        console.print("[green]✓ 依赖安装完成[/green]")
    except subprocess.CalledProcessError as e:
        console.print(f"[red]❌ 依赖安装失败: {e}[/red]")
        sys.exit(1)


def create_directories():
    """创建必要的目录"""
    console.print("\n[cyan]创建项目目录...[/cyan]")

    base_dir = Path(__file__).parent.parent
    directories = [
        "data/vector_store",
        "data/knowledge_graph",
        "data/replay_buffer",
        "logs",
        "checkpoints",
        "benchmark_results"
    ]

    for dir_path in directories:
        full_path = base_dir / dir_path
        full_path.mkdir(parents=True, exist_ok=True)

    console.print("[green]✓ 目录创建完成[/green]")


def create_env_file():
    """创建环境变量文件"""
    console.print("\n[cyan]创建环境配置文件...[/cyan]")

    env_file = Path(__file__).parent.parent / ".env"

    if env_file.exists():
        console.print("[yellow]⚠ .env文件已存在，跳过创建[/yellow]")
        return

    env_content = """# Brain Agent 环境配置

# 模型缓存路径
HF_HOME=~/.cache/huggingface
TRANSFORMERS_CACHE=~/.cache/huggingface/transformers

# 日志级别
LOG_LEVEL=INFO

# 设备配置
CUDA_VISIBLE_DEVICES=0

# 其他配置
TOKENIZERS_PARALLELISM=false
"""

    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)

    console.print("[green]✓ 环境配置文件已创建[/green]")


def verify_installation():
    """验证安装"""
    console.print("\n[cyan]验证安装...[/cyan]")

    checks = {
        "torch": "PyTorch",
        "transformers": "Transformers",
        "sentence_transformers": "Sentence Transformers",
        "faiss": "Faiss",
        "langchain": "LangChain"
    }

    all_ok = True
    for module, name in checks.items():
        try:
            __import__(module)
            console.print(f"[green]✓ {name}[/green]")
        except ImportError:
            console.print(f"[red]❌ {name} 未安装[/red]")
            all_ok = False

    return all_ok


def main():
    """主函数"""
    console.print(Panel.fit(
        "[bold cyan]Brain Agent 安装向导[/bold cyan]\n"
        "这将安装所有必要的依赖和配置环境",
        border_style="cyan"
    ))

    # 1. 检查Python版本
    console.print("\n[bold]步骤 1/7: 检查Python版本[/bold]")
    check_python_version()

    # 2. 升级pip
    console.print("\n[bold]步骤 2/7: 升级pip[/bold]")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
    console.print("[green]✓ pip已升级[/green]")

    # 3. 检查CUDA
    console.print("\n[bold]步骤 3/7: 检查CUDA[/bold]")
    has_cuda = check_cuda()

    # 4. 安装PyTorch
    console.print("\n[bold]步骤 4/7: 安装PyTorch[/bold]")
    try:
        import torch
        console.print("[green]✓ PyTorch已安装[/green]")
    except ImportError:
        install_pytorch()

    # 5. 安装依赖
    console.print("\n[bold]步骤 5/7: 安装依赖包[/bold]")
    install_requirements()

    # 6. 创建目录
    console.print("\n[bold]步骤 6/7: 创建项目目录[/bold]")
    create_directories()
    create_env_file()

    # 7. 验证安装
    console.print("\n[bold]步骤 7/7: 验证安装[/bold]")
    if verify_installation():
        console.print(Panel.fit(
            "[bold green]🎉 安装成功！[/bold green]\n\n"
            "接下来的步骤：\n"
            "1. 下载模型: python scripts/download_models.py\n"
            "2. 运行测试: python scripts/benchmark.py\n"
            "3. 运行示例: python examples/chat_demo.py",
            border_style="green",
            title="安装完成"
        ))
    else:
        console.print(Panel.fit(
            "[bold red]安装过程中出现错误[/bold red]\n\n"
            "请检查上面的错误信息并重试",
            border_style="red",
            title="安装失败"
        ))
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]安装已取消[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        sys.exit(1)
