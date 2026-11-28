"""
记忆系统模块
实现工作记忆、情景记忆和语义记忆
"""
import yaml
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
import pickle

from sentence_transformers import SentenceTransformer
import faiss
from rich.console import Console

console = Console()


@dataclass
class Memory:
    """记忆条目"""
    content: str
    embedding: Optional[np.ndarray] = None
    timestamp: datetime = field(default_factory=datetime.now)
    importance: float = 1.0
    access_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class WorkingMemory:
    """工作记忆（短期记忆）"""

    def __init__(self, capacity: int = 512):
        """
        初始化工作记忆

        Args:
            capacity: 容量限制（tokens）
        """
        self.capacity = capacity
        self.buffer: List[str] = []
        self.importance_scores: List[float] = []

    def add(self, content: str, importance: float = 1.0):
        """添加内容到工作记忆"""
        self.buffer.append(content)
        self.importance_scores.append(importance)

        # 超出容量时移除最不重要的
        while len(self.buffer) > self.capacity:
            min_idx = self.importance_scores.index(min(self.importance_scores))
            self.buffer.pop(min_idx)
            self.importance_scores.pop(min_idx)

    def get_context(self) -> str:
        """获取当前工作记忆内容"""
        return "\n".join(self.buffer)

    def clear(self):
        """清空工作记忆"""
        self.buffer.clear()
        self.importance_scores.clear()


class EpisodicMemory:
    """情景记忆（中期记忆）"""

    def __init__(
        self,
        embedding_model: str = "BAAI/bge-large-zh-v1.5",
        dimension: int = 1024,
        storage_path: str = "./data/vector_store"
    ):
        """
        初始化情景记忆

        Args:
            embedding_model: 嵌入模型名称
            dimension: 向量维度
            storage_path: 存储路径
        """
        self.dimension = dimension
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # 加载嵌入模型
        console.print(f"[cyan]加载嵌入模型: {embedding_model}...[/cyan]")
        self.encoder = SentenceTransformer(embedding_model)

        # 初始化FAISS索引
        self.index = faiss.IndexFlatIP(dimension)  # Inner Product (余弦相似度)

        # 存储原始记忆
        self.memories: List[Memory] = []

        # 尝试加载已有数据
        self._load()

    def store(self, content: str, importance: float = 1.0, metadata: Optional[Dict] = None):
        """
        存储记忆

        Args:
            content: 记忆内容
            importance: 重要性分数
            metadata: 元数据
        """
        # 生成嵌入
        embedding = self.encoder.encode(content, normalize_embeddings=True)

        # 创建记忆对象
        memory = Memory(
            content=content,
            embedding=embedding,
            importance=importance,
            metadata=metadata or {}
        )

        # 添加到索引
        self.index.add(embedding.reshape(1, -1))
        self.memories.append(memory)

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.7
    ) -> List[Tuple[Memory, float]]:
        """
        检索相关记忆

        Args:
            query: 查询文本
            top_k: 返回top-k个结果
            threshold: 相似度阈值

        Returns:
            [(Memory, similarity_score), ...]
        """
        if len(self.memories) == 0:
            return []

        # 查询嵌入
        query_embedding = self.encoder.encode(query, normalize_embeddings=True)
        query_embedding = query_embedding.reshape(1, -1)

        # 搜索
        distances, indices = self.index.search(query_embedding, min(top_k, len(self.memories)))

        # 过滤和排序结果
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if dist >= threshold:  # FAISS使用内积，值越大越相似
                memory = self.memories[idx]
                memory.access_count += 1  # 增加访问次数
                results.append((memory, float(dist)))

        return results

    def consolidate(self, importance_threshold: float = 0.8):
        """
        记忆巩固：移除不重要的记忆

        Args:
            importance_threshold: 重要性阈值
        """
        if len(self.memories) == 0:
            return

        # 筛选重要记忆
        important_memories = [
            m for m in self.memories
            if m.importance >= importance_threshold or m.access_count > 5
        ]

        if len(important_memories) < len(self.memories):
            console.print(f"[yellow]记忆巩固: {len(self.memories)} -> {len(important_memories)}[/yellow]")

            # 重建索引
            self.memories = important_memories
            self.index = faiss.IndexFlatIP(self.dimension)

            embeddings = np.vstack([m.embedding for m in self.memories])
            self.index.add(embeddings)

    def save(self):
        """保存记忆到磁盘"""
        # 保存FAISS索引
        faiss.write_index(self.index, str(self.storage_path / "episodic.index"))

        # 保存记忆对象
        with open(self.storage_path / "memories.pkl", 'wb') as f:
            pickle.dump(self.memories, f)

        console.print(f"[green]✓ 情景记忆已保存: {len(self.memories)} 条记忆[/green]")

    def _load(self):
        """从磁盘加载记忆"""
        index_path = self.storage_path / "episodic.index"
        memories_path = self.storage_path / "memories.pkl"

        if index_path.exists() and memories_path.exists():
            try:
                self.index = faiss.read_index(str(index_path))
                with open(memories_path, 'rb') as f:
                    self.memories = pickle.load(f)
                console.print(f"[green]✓ 加载已有记忆: {len(self.memories)} 条[/green]")
            except Exception as e:
                console.print(f"[yellow]警告: 加载记忆失败: {e}[/yellow]")


class SemanticMemory:
    """语义记忆（长期记忆/知识图谱）"""

    def __init__(self, storage_path: str = "./data/knowledge_graph"):
        """
        初始化语义记忆

        Args:
            storage_path: 存储路径
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # 简单的三元组存储 (subject, relation, object)
        self.triples: List[Tuple[str, str, str]] = []

        # 实体索引
        self.entity_relations: Dict[str, List[Tuple[str, str]]] = {}

        # 加载已有知识
        self._load()

    def add_knowledge(self, subject: str, relation: str, obj: str):
        """
        添加知识三元组

        Args:
            subject: 主语
            relation: 关系
            obj: 宾语
        """
        triple = (subject, relation, obj)
        if triple not in self.triples:
            self.triples.append(triple)

            # 更新索引
            if subject not in self.entity_relations:
                self.entity_relations[subject] = []
            self.entity_relations[subject].append((relation, obj))

    def query(self, entity: str, max_hops: int = 2) -> List[Tuple[str, str, str]]:
        """
        查询实体相关知识

        Args:
            entity: 实体名称
            max_hops: 最大跳数

        Returns:
            相关三元组列表
        """
        results = []
        visited = set()

        def _search(ent: str, depth: int):
            if depth > max_hops or ent in visited:
                return
            visited.add(ent)

            # 查找以该实体为主语的三元组
            for triple in self.triples:
                if triple[0] == ent:
                    results.append(triple)
                    if depth < max_hops:
                        _search(triple[2], depth + 1)

        _search(entity, 0)
        return results

    def save(self):
        """保存知识图谱"""
        with open(self.storage_path / "kg.pkl", 'wb') as f:
            pickle.dump({
                'triples': self.triples,
                'entity_relations': self.entity_relations
            }, f)
        console.print(f"[green]✓ 知识图谱已保存: {len(self.triples)} 条知识[/green]")

    def _load(self):
        """加载知识图谱"""
        kg_path = self.storage_path / "kg.pkl"
        if kg_path.exists():
            try:
                with open(kg_path, 'rb') as f:
                    data = pickle.load(f)
                    self.triples = data['triples']
                    self.entity_relations = data['entity_relations']
                console.print(f"[green]✓ 加载知识图谱: {len(self.triples)} 条知识[/green]")
            except Exception as e:
                console.print(f"[yellow]警告: 加载知识图谱失败: {e}[/yellow]")


class MemorySystem:
    """整合的记忆系统"""

    def __init__(self, config_path: str = "./config/memory_config.yaml"):
        """
        初始化记忆系统

        Args:
            config_path: 配置文件路径
        """
        # 加载配置
        self.config = self._load_config(config_path)

        # 初始化各层记忆
        console.print("[cyan]初始化记忆系统...[/cyan]")

        # 工作记忆
        wm_config = self.config.get("working_memory", {})
        self.working_memory = WorkingMemory(
            capacity=wm_config.get("capacity", 512)
        )

        # 情景记忆
        em_config = self.config.get("episodic_memory", {})
        self.episodic_memory = EpisodicMemory(
            embedding_model=em_config.get("embedding_model", "BAAI/bge-large-zh-v1.5"),
            dimension=em_config.get("embedding_dimension", 1024)
        )

        # 语义记忆
        self.semantic_memory = SemanticMemory()

        console.print("[green]✓ 记忆系统初始化完成[/green]\n")

    def _load_config(self, config_path: str) -> Dict:
        """加载配置"""
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}

    def store(self, content: str, memory_type: str = "episodic", **kwargs):
        """
        存储记忆

        Args:
            content: 内容
            memory_type: 记忆类型 (working, episodic, semantic)
            **kwargs: 其他参数
        """
        if memory_type == "working":
            self.working_memory.add(content, kwargs.get("importance", 1.0))
        elif memory_type == "episodic":
            self.episodic_memory.store(content, **kwargs)
        elif memory_type == "semantic":
            # 需要三元组格式
            if all(k in kwargs for k in ["subject", "relation", "object"]):
                self.semantic_memory.add_knowledge(
                    kwargs["subject"],
                    kwargs["relation"],
                    kwargs["object"]
                )

    def retrieve(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        检索记忆

        Args:
            query: 查���内容
            top_k: 返回数量

        Returns:
            检索结果字典
        """
        results = {
            "working_memory": self.working_memory.get_context(),
            "episodic_memory": [],
            "semantic_memory": []
        }

        # 情景记忆检索
        episodic_results = self.episodic_memory.retrieve(query, top_k=top_k)
        results["episodic_memory"] = [
            {"content": m.content, "score": score}
            for m, score in episodic_results
        ]

        # 语义记忆检索（简单的关键词匹配）
        # TODO: 更智能的实体识别和查询

        return results

    def save_all(self):
        """保存所有记忆"""
        self.episodic_memory.save()
        self.semantic_memory.save()


if __name__ == "__main__":
    # 测试代码
    console.print("[bold cyan]测试记忆系统[/bold cyan]\n")

    # 初始化
    memory = MemorySystem()

    # 测试工作记忆
    console.print("[bold]测试工作记忆:[/bold]")
    memory.working_memory.add("今天天气很好", importance=0.8)
    memory.working_memory.add("我正在开发AI系统", importance=1.0)
    console.print(memory.working_memory.get_context())

    # 测试情景记忆
    console.print("\n[bold]测试情景记忆:[/bold]")
    memory.episodic_memory.store("Python是一种编程语言", importance=1.0)
    memory.episodic_memory.store("机器学习是AI的一个分支", importance=0.9)

    results = memory.episodic_memory.retrieve("什么是Python", top_k=3)
    for mem, score in results:
        console.print(f"  [{score:.2f}] {mem.content}")

    # 测试语义记忆
    console.print("\n[bold]测试语义记忆:[/bold]")
    memory.semantic_memory.add_knowledge("Python", "是", "编程语言")
    memory.semantic_memory.add_knowledge("Python", "用于", "AI开发")

    kg_results = memory.semantic_memory.query("Python")
    for triple in kg_results:
        console.print(f"  {triple[0]} --[{triple[1]}]--> {triple[2]}")

    # 保存
    console.print("\n[bold]保存记忆...[/bold]")
    memory.save_all()
