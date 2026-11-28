"""
完整智能体演示
结合模型和记忆系统的完整示例
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.model import BrainAgentModel
from core.memory import MemorySystem
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()


class BrainAgent:
    """完整的类脑智能体"""

    def __init__(self, mode: str = "prod_mode"):
        """
        初始化智能体

        Args:
            mode: 运行模式
        """
        console.print("[cyan]初始化Brain Agent...[/cyan]")

        # 加载模型
        self.model = BrainAgentModel(mode=mode)

        # 初始化记忆系统
        self.memory = MemorySystem()

        # 对话历史
        self.conversation_history = []

        console.print("[green]✓ Brain Agent 初始化完成[/green]\n")

    def chat(self, user_input: str) -> str:
        """
        对话接口（带记忆增强）

        Args:
            user_input: 用户输入

        Returns:
            智能体回复
        """
        # 1. 添加到工作记忆
        self.memory.working_memory.add(f"用户说: {user_input}", importance=1.0)

        # 2. 检索相关记忆
        relevant_memories = self.memory.retrieve(user_input, top_k=3)

        # 3. 构建增强的上下文
        context_parts = []

        # 添加工作记忆
        if relevant_memories["working_memory"]:
            context_parts.append(f"当前上下文:\n{relevant_memories['working_memory']}")

        # 添加情景记忆
        if relevant_memories["episodic_memory"]:
            episodic_context = "\n".join([
                f"- {item['content']}"
                for item in relevant_memories["episodic_memory"][:2]
            ])
            context_parts.append(f"相关记忆:\n{episodic_context}")

        # 构建系统提示
        system_prompt = """你是Brain Agent，一个类脑智能体。你有记忆能力，可以记住之前的对话和学到的知识。
请基于提供的上下文和记忆来回答问题。"""

        if context_parts:
            system_prompt += "\n\n" + "\n\n".join(context_parts)

        # 4. 生成回复
        response = self.model.chat(
            message=user_input,
            history=self.conversation_history[-4:],  # 只保留最近2轮对话
            system_prompt=system_prompt,
            max_new_tokens=512
        )

        # 5. 更新记忆
        # 存储这次对话到情景记忆
        conversation = f"用户问: {user_input}\n我回答: {response}"
        self.memory.episodic_memory.store(conversation, importance=0.8)

        # 更新工作记忆
        self.memory.working_memory.add(f"我回答: {response}", importance=0.9)

        # 更新对话历史
        self.conversation_history.append({"role": "user", "content": user_input})
        self.conversation_history.append({"role": "assistant", "content": response})

        return response

    def learn(self, knowledge: str):
        """
        学习新知识

        Args:
            knowledge: 知识内容
        """
        # 存储到情景记忆
        self.memory.episodic_memory.store(knowledge, importance=1.0)
        console.print(f"[green]✓ 已学习: {knowledge}[/green]")

    def save_memory(self):
        """保存记忆"""
        self.memory.save_all()
        console.print("[green]✓ 记忆已保存[/green]")


def demo_basic_chat(agent: BrainAgent):
    """演示基础对话"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]演示1: 基础对话[/bold cyan]")
    console.print("="*60 + "\n")

    questions = [
        "你好，请介绍一下你自己",
        "你有什么特殊能力吗？",
    ]

    for question in questions:
        console.print(f"[bold cyan]用户:[/bold cyan] {question}")
        response = agent.chat(question)
        console.print(f"[bold green]Agent:[/bold green] {response}\n")


def demo_memory_enhanced(agent: BrainAgent):
    """演示记忆增强"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]演示2: 记忆增强对话[/bold cyan]")
    console.print("="*60 + "\n")

    # 先教它一些知识
    console.print("[yellow]教授知识...[/yellow]")
    knowledge_items = [
        "我叫小明，是一名AI研究员",
        "我正在研究类脑智能体技术",
        "我最喜欢的编程语言是Python",
    ]

    for knowledge in knowledge_items:
        agent.learn(knowledge)

    console.print()

    # 然后提问相关问题
    questions = [
        "我叫什么名字？",
        "我在研究什么？",
        "我喜欢什么编程语言？",
    ]

    for question in questions:
        console.print(f"[bold cyan]用户:[/bold cyan] {question}")
        response = agent.chat(question)
        console.print(f"[bold green]Agent:[/bold green] {response}\n")


def demo_contextual_understanding(agent: BrainAgent):
    """演示上下文理解"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]演示3: 上下文理解[/bold cyan]")
    console.print("="*60 + "\n")

    conversation = [
        "Python有哪些优点？",
        "它适合用来做什么？",  # "它"指代Python
        "我应该如何学习它？",  # "它"仍指Python
    ]

    for question in conversation:
        console.print(f"[bold cyan]用户:[/bold cyan] {question}")
        response = agent.chat(question)
        console.print(f"[bold green]Agent:[/bold green] {response}\n")


def interactive_mode(agent: BrainAgent):
    """交互模式"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]进入交互模式[/bold cyan]")
    console.print("="*60)
    console.print("[dim]输入 'quit' 退出，'save' 保存记忆，'clear' 清空历史[/dim]\n")

    while True:
        user_input = Prompt.ask("\n[bold cyan]你[/bold cyan]")

        if user_input.lower() in ['quit', 'exit', '退出']:
            break
        elif user_input.lower() in ['save', '保存']:
            agent.save_memory()
            continue
        elif user_input.lower() in ['clear', '清空']:
            agent.conversation_history = []
            agent.memory.working_memory.clear()
            console.print("[yellow]历史已清空[/yellow]")
            continue
        elif user_input.lower().startswith('learn:'):
            knowledge = user_input[6:].strip()
            agent.learn(knowledge)
            continue

        if not user_input.strip():
            continue

        try:
            response = agent.chat(user_input)
            console.print(f"\n[bold green]Brain Agent:[/bold green] {response}")

            # 显示显存
            mem_usage = agent.model.get_memory_usage()
            if mem_usage.get("gpu_available"):
                console.print(
                    f"[dim]显存: {mem_usage['allocated_gb']:.2f}GB[/dim]"
                )

        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")


def main():
    """主函数"""
    console.print(Panel.fit(
        "[bold cyan]Brain Agent 完整演示[/bold cyan]\n"
        "展示模型 + 记忆系统的完整功能",
        border_style="cyan"
    ))

    # 选择模式
    console.print("\n[bold]请选择运行模式：[/bold]")
    console.print("1. 开发模式（Phi-3-mini，快速）")
    console.print("2. 生产模式（Qwen2.5-7B，高性能）")

    mode_choice = Prompt.ask("请选择", choices=["1", "2"], default="2")
    mode = "dev_mode" if mode_choice == "1" else "prod_mode"

    try:
        # 初始化智能体
        agent = BrainAgent(mode=mode)

        # 运行演示
        console.print("\n[bold]请选择演示模式：[/bold]")
        console.print("1. 自动演示（展示所有功能）")
        console.print("2. 交互模式（自由对话）")

        demo_choice = Prompt.ask("请选择", choices=["1", "2"], default="1")

        if demo_choice == "1":
            # 自动演示
            demo_basic_chat(agent)
            demo_memory_enhanced(agent)
            demo_contextual_understanding(agent)

            console.print("\n[bold green]✓ 自动演示完成！[/bold green]")

            # 询问是否进入交互模式
            if Prompt.ask("\n是否进入交互模式？", choices=["y", "n"], default="y") == "y":
                interactive_mode(agent)
        else:
            # 直接交互
            interactive_mode(agent)

        # 保存记忆
        console.print("\n[yellow]保存记忆...[/yellow]")
        agent.save_memory()

        console.print("\n[bold green]✓ 演示完成！再见！[/bold green]")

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
