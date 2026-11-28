"""
简单对话示例
演示基础的对话功能
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.model import BrainAgentModel
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()


def main():
    """主函数"""
    console.print(Panel.fit(
        "[bold cyan]Brain Agent 对话演示[/bold cyan]\n"
        "简单的对话交互示例",
        border_style="cyan"
    ))

    # 选择模式
    console.print("\n[bold]请选择运行模式：[/bold]")
    console.print("1. 开发模式（Phi-3-mini，快速，8GB显存）")
    console.print("2. 生产模式（Qwen2.5-7B，高性能，10-13GB显存）")

    mode_choice = Prompt.ask("请选择", choices=["1", "2"], default="2")

    if mode_choice == "1":
        mode = "dev_mode"
        console.print("[cyan]使用开发模式[/cyan]")
    else:
        mode = "prod_mode"
        console.print("[cyan]使用生产模式[/cyan]")

    # 加载模型
    try:
        agent = BrainAgentModel(mode=mode)
    except Exception as e:
        console.print(f"\n[red]模型加载失败: {e}[/red]")
        console.print("[yellow]提示: 请先运行 'python scripts/download_models.py' 下载模型[/yellow]")
        return

    # 系统提示
    system_prompt = "你是一个友好、专业的AI助手，名叫Brain Agent。你可以回答问题、提供帮助。"

    # 对话历史
    history = []

    console.print("\n[green]✓ 模型加载完成！开始对话...[/green]")
    console.print("[dim]输入 'quit' 或 'exit' 退出，输入 'clear' 清空历史[/dim]\n")

    # 对话循环
    while True:
        # 获取用户输入
        user_input = Prompt.ask("\n[bold cyan]你[/bold cyan]")

        if user_input.lower() in ['quit', 'exit', '退出']:
            console.print("[yellow]再见！[/yellow]")
            break

        if user_input.lower() in ['clear', '清空']:
            history = []
            console.print("[yellow]对话历史已清空[/yellow]")
            continue

        if not user_input.strip():
            continue

        try:
            # 生成回复
            console.print("[dim]正在思考...[/dim]")

            response = agent.chat(
                message=user_input,
                history=history,
                system_prompt=system_prompt,
                max_new_tokens=512
            )

            # 显示回复
            console.print(f"\n[bold green]Brain Agent[/bold green]: {response}")

            # 更新历史
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": response})

            # 限制历史长度
            if len(history) > 10:
                history = history[-10:]

            # 显示显存使用（如果有GPU）
            mem_usage = agent.get_memory_usage()
            if mem_usage.get("gpu_available"):
                console.print(
                    f"[dim]显存: {mem_usage['allocated_gb']:.2f}GB / "
                    f"{mem_usage['total_gb']:.2f}GB[/dim]"
                )

        except KeyboardInterrupt:
            console.print("\n[yellow]对话已中断[/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]发生错误: {e}[/red]")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]程序已退出[/yellow]")
    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        import traceback
        traceback.print_exc()
