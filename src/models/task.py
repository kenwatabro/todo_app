"""タスクモデル定義。

architecture.mdのクラス設計に基づくTaskデータクラス。
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from uuid import uuid4


@dataclass
class Task:
    """ToDoタスクを表すデータクラス。"""

    title: str
    description: str = ""
    priority: str = "medium"  # "high" / "medium" / "low"
    category: str = "その他"
    completed: bool = False
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(
        default_factory=lambda: datetime.now().isoformat()
    )

    def to_dict(self) -> dict:
        """タスクを辞書形式に変換する。"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """辞書からTaskインスタンスを生成する。"""
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=data.get("priority", "medium"),
            category=data.get("category", "その他"),
            completed=data.get("completed", False),
            id=data.get("id", str(uuid4())),
            created_at=data.get("created_at", datetime.now().isoformat()),
        )

    def __str__(self) -> str:
        status = "✅" if self.completed else "⬜"
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(
            self.priority, "⚪"
        )
        return (
            f"{status} {priority_icon} [{self.category}] "
            f"{self.title} (ID: {self.id[:8]}...)"
        )
