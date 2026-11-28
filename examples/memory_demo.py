"""
记忆系统演示
展示工作记忆、情景记忆和语义记忆的使用
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.memory import MemorySystem
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def demo_working_memory(memory: MemorySystem):
    """演示工作记忆"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]1. 工作记忆演示（短期记忆）[/bold cyan]")
    console.print("="*60)

    # 添加一些信息
    console.print("\n[yellow]添加信息到工作记忆...[/yellow]")
    items = [
        ("今天是2026年11月28日", 0.8),
        ("我正在开发Brain Agent项目", 1.0),
        ("天气很好", 0.5),
        ("Python是我最喜欢的语言", 0.9),
    ]

    for content, importance in items:
        memory.working_memory.add(content, importance)
        console.print(f"  • {content} (重要性: {importance})")

    # 显示当前内容
    console.print("\n[green]当前工作记忆内容：[/green]")
    console.print(memory.working_memory.get_context())


def demo_episodic_memory(memory: MemorySystem):
    """演示情景记忆"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]2. 情景记忆演示（中期记忆）[/bold cyan]")
    console.print("="*60)

    # 存储一些经历
    console.print("\n[yellow]存储经历到情景记忆...[/yellow]")
    experiences = [
        "我今天学习了关于类脑智能体的知识",
        "Python是一种高级编程语言，广泛用于AI开发",
        "深度学习是机器学习的一个分支",
        "Transformer架构是现代大语言模型的基础",
        "记忆系统包括工作记忆、情景记忆和语义记忆",
    ]

    for exp in experiences:
        memory.episodic_memory.store(exp, importance=0.9)
        console.print(f"  • {exp}")

    # 检索记忆
    console.print("\n[green]检索相关记忆：[/green]")
    queries = [
        "什么是Python?",
        "介绍一下深度学习",
        "记忆系统有哪些类型？"
    ]

    for query in queries:
        console.print(f"\n[bold]查询: {query}[/bold]")
        results = memory.episodic_memory.retrieve(query, top_k=3)

        if results:
            table = Table(show_header=True)
            table.add_column("相似度", style="cyan", width=10)
            table.add_column("内容", style="green")

            for mem, score in results:
                table.add_row(f"{score:.3f}", mem.content)

            console.print(table)
        else:
            console.print("[dim]  未找到相关记忆[/dim]")


def demo_semantic_memory(memory: MemorySystem):
    """演示语义记忆"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]3. 语义记忆演示（长期知识）[/bold cyan]")
    console.print("="*60)

    # 添加知识
    console.print("\n[yellow]添加知识到知识图谱...[/yellow]")
    knowledge = [
        ("Python", "是", "编程语言"),
        ("Python", "用于", "AI开发"),
        ("Python", "支持", "面向对象编程"),
        ("Transformer", "是", "神经网络架构"),
        ("Transformer", "包含", "注意力机制"),
        ("GPT", "基于", "Transformer"),
        ("类脑智能", "模仿", "生物大脑"),
    ]

    for subj, rel, obj in knowledge:
        memory.semantic_memory.add_knowledge(subj, rel, obj)
        console.print(f"  • {subj} --[{rel}]--> {obj}")

    # 查询知识
    console.print("\n[green]查询实体相关知识：[/green]")
    entities = ["Python", "Transformer"]

    for entity in entities:
        console.print(f"\n[bold]实体: {entity}[/bold]")
        results = memory.semantic_memory.query(entity, max_hops=2)

        if results:
            table = Table(show_header=True)
            table.add_column("主语", style="cyan")
            table.add_column("关系", style="yellow")
            table.add_column("宾语", style="green")

            for subj, rel, obj in results:
                table.add_row(subj, rel, obj)

            console.print(table)
        else:
            console.print("[dim]  未找到相关知识[/dim]")


def demo_integrated_retrieval(memory: MemorySystem):
    """演示整合检索"""
    console.print("\n" + "="*60)
    console.print("[bold cyan]4. 整合检索演示[/bold cyan]")
    console.print("="*60)

    # 先添加一些内容到工作记忆
    memory.working_memory.clear()
    memory.working_memory.add("我们正在讨论AI技术", 1.0)

    # 整合检索
    query = "介绍一下AI开发中使用的编程语言"
    console.print(f"\n[bold]查询: {query}[/bold]\n")

    results = memory.retrieve(query, top_k=3)

    # 显示工作记忆
    console.print("[yellow]工作记忆（当前上下文）：[/yellow]")
    console.print(results["working_memory"])

    # 显示情景记忆
    console.print("\n[yellow]情景记忆（相关经历）：[/yellow]")
    if results["episodic_memory"]:
        for item in results["episodic_memory"]:
            console.print(f"  [{item['score']:.3f}] {item['content']}")
    else:
        console.print("  [dim]无相关记忆[/dim]")


def main():
    """主函数"""
    console.print(Panel.fit(
        "[bold cyan]Brain Agent 记忆系统演示[/bold cyan]\n"
        "展示三层记忆系统的工作原理",
        border_style="cyan"
    ))

    try:
        # 初始化记忆系统
        console.print("\n[cyan]初始化记忆系统...[/cyan]")
        memory = MemorySystem()

        # 演示各个记忆层
        demo_working_memory(memory)
        demo_episodic_memory(memory)
        demo_semantic_memory(memory)
        demo_integrated_retrieval(memory)

        # 保存记忆
        console.print("\n" + "="*60)
        console.print("[yellow]保存记忆到磁盘...[/yellow]")
        memory.save_all()

        console.print("\n[bold green]✓ 演示完成！[/bold green]")
        console.print("[dim]记忆已保存到 ./data/ 目录[/dim]")

    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]演示已中断[/yellow]")
    except Exception as e:
        console.print(f"\n[red]发生错误: {e}[/red]")
        import traceback
        traceback.print_exc()
