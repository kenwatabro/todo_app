"""タスクサービス。

ビジネスロジックを担当。TaskRepositoryとGeminiServiceを統合。
"""

from typing import Optional

from src.models.task import Task
from src.repository.task_repository import TaskRepository
from src.services.gemini_service import GeminiService


class TaskService:
    """タスク管理のビジネスロジックを提供するサービス。"""

    def __init__(
        self,
        repository: Optional[TaskRepository] = None,
        gemini_service: Optional[GeminiService] = None,
    ):
        self._repository = repository or TaskRepository()
        self._gemini = gemini_service or GeminiService()

    @property
    def ai_available(self) -> bool:
        """AI機能が利用可能かどうか。"""
        return self._gemini.is_available

    def create_task(self, title: str, description: str = "") -> Task:
        """新しいタスクを作成して保存する。"""
        task = Task(title=title, description=description)
        return self._repository.add(task)

    def complete_task(self, task_id: str) -> Optional[Task]:
        """タスクを完了状態にする。"""
        task = self._find_task(task_id)
        if task:
            task.completed = True
            return self._repository.update(task)
        return None

    def delete_task(self, task_id: str) -> bool:
        """タスクを削除する。"""
        task = self._find_task(task_id)
        if task:
            return self._repository.delete(task.id)
        return False

    def list_tasks(
        self, filter_completed: Optional[bool] = None
    ) -> list[Task]:
        """タスク一覧を取得する。

        Args:
            filter_completed: Trueで完了のみ、Falseで未完了のみ、Noneで全件。
        """
        tasks = self._repository.get_all()
        if filter_completed is not None:
            tasks = [t for t in tasks if t.completed == filter_completed]
        return tasks

    def get_task(self, task_id: str) -> Optional[Task]:
        """IDでタスクを取得する。"""
        return self._find_task(task_id)

    async def ai_suggest_priority(self, task_id: str) -> Optional[dict]:
        """AIでタスクの優先度を提案し、タスクに反映する。"""
        task = self._find_task(task_id)
        if not task:
            return None

        result = await self._gemini.suggest_priority(task)
        if result and "priority" in result:
            task.priority = result["priority"]
            self._repository.update(task)
        return result

    async def ai_categorize_task(self, task_id: str) -> Optional[dict]:
        """AIでタスクのカテゴリを推定し、タスクに反映する。"""
        task = self._find_task(task_id)
        if not task:
            return None

        result = await self._gemini.categorize_task(task)
        if result and "category" in result:
            task.category = result["category"]
            self._repository.update(task)
        return result

    async def ai_enhance_task(self, task_id: str) -> Optional[Task]:
        """AIで優先度とカテゴリを一括推定し、タスクに反映する。"""
        task = self._find_task(task_id)
        if not task:
            return None

        priority_result = await self._gemini.suggest_priority(task)
        if priority_result and "priority" in priority_result:
            task.priority = priority_result["priority"]

        category_result = await self._gemini.categorize_task(task)
        if category_result and "category" in category_result:
            task.category = category_result["category"]

        self._repository.update(task)
        return task

    async def ai_summarize(self) -> str:
        """全タスクのAI要約を取得する。"""
        tasks = self._repository.get_all()
        return await self._gemini.summarize_tasks(tasks)

    def _find_task(self, task_id: str) -> Optional[Task]:
        """IDまたは短縮IDでタスクを検索する。"""
        task = self._repository.get_by_id(task_id)
        if task:
            return task
        return self._repository.find_by_prefix(task_id)
