"""TaskService のユニットテスト。

GeminiServiceをモックしてビジネスロジックをテストする。
"""

import os
import tempfile
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.models.task import Task
from src.repository.task_repository import TaskRepository
from src.services.task_service import TaskService


@pytest.fixture
def temp_data_dir():
    """テスト用一時データディレクトリ。"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield os.path.join(tmpdir, "tasks.json")


@pytest.fixture
def repository(temp_data_dir):
    """テスト用リポジトリ。"""
    return TaskRepository(data_path=temp_data_dir)


@pytest.fixture
def mock_gemini():
    """GeminiServiceのモック。"""
    mock = MagicMock()
    mock.is_available = True
    mock.suggest_priority = AsyncMock(
        return_value={"priority": "high", "reason": "テスト理由"}
    )
    mock.summarize_tasks = AsyncMock(return_value="テスト要約")
    mock.categorize_task = AsyncMock(return_value={"category": "仕事"})
    return mock


@pytest.fixture
def service(repository, mock_gemini):
    """テスト用TaskService。"""
    return TaskService(repository=repository, gemini_service=mock_gemini)


# ===== CRUD テスト =====


class TestCreateTask:
    """タスク作成のテスト。"""

    def test_create_task_basic(self, service):
        task = service.create_task("テストタスク")
        assert task.title == "テストタスク"
        assert task.completed is False
        assert task.priority == "medium"

    def test_create_task_with_description(self, service):
        task = service.create_task("テストタスク", "詳細説明")
        assert task.title == "テストタスク"
        assert task.description == "詳細説明"

    def test_create_multiple_tasks(self, service):
        service.create_task("タスク1")
        service.create_task("タスク2")
        service.create_task("タスク3")
        tasks = service.list_tasks()
        assert len(tasks) == 3


class TestCompleteTask:
    """タスク完了のテスト。"""

    def test_complete_task(self, service):
        task = service.create_task("テストタスク")
        result = service.complete_task(task.id)
        assert result is not None
        assert result.completed is True

    def test_complete_task_short_id(self, service):
        task = service.create_task("テストタスク")
        result = service.complete_task(task.id[:8])
        assert result is not None
        assert result.completed is True

    def test_complete_nonexistent_task(self, service):
        result = service.complete_task("nonexistent-id")
        assert result is None


class TestDeleteTask:
    """タスク削除のテスト。"""

    def test_delete_task(self, service):
        task = service.create_task("削除タスク")
        result = service.delete_task(task.id)
        assert result is True
        assert len(service.list_tasks()) == 0

    def test_delete_nonexistent_task(self, service):
        result = service.delete_task("nonexistent-id")
        assert result is False


class TestListTasks:
    """タスク一覧のテスト。"""

    def test_list_empty(self, service):
        tasks = service.list_tasks()
        assert len(tasks) == 0

    def test_list_all(self, service):
        service.create_task("タスク1")
        service.create_task("タスク2")
        tasks = service.list_tasks()
        assert len(tasks) == 2

    def test_list_filter_completed(self, service):
        task1 = service.create_task("タスク1")
        service.create_task("タスク2")
        service.complete_task(task1.id)

        completed = service.list_tasks(filter_completed=True)
        assert len(completed) == 1
        assert completed[0].completed is True

        uncompleted = service.list_tasks(filter_completed=False)
        assert len(uncompleted) == 1
        assert uncompleted[0].completed is False


# ===== AI機能テスト =====


class TestAISuggestPriority:
    """AI優先度提案のテスト。"""

    @pytest.mark.asyncio
    async def test_suggest_priority(self, service, mock_gemini):
        task = service.create_task("重要な会議準備")
        result = await service.ai_suggest_priority(task.id)
        assert result is not None
        assert result["priority"] == "high"
        mock_gemini.suggest_priority.assert_called_once()

    @pytest.mark.asyncio
    async def test_suggest_priority_updates_task(self, service):
        task = service.create_task("テスト")
        await service.ai_suggest_priority(task.id)
        updated = service.get_task(task.id)
        assert updated.priority == "high"

    @pytest.mark.asyncio
    async def test_suggest_priority_nonexistent(self, service):
        result = await service.ai_suggest_priority("nonexistent")
        assert result is None


class TestAISummarize:
    """AI要約のテスト。"""

    @pytest.mark.asyncio
    async def test_summarize(self, service, mock_gemini):
        service.create_task("タスク1")
        service.create_task("タスク2")
        result = await service.ai_summarize()
        assert result == "テスト要約"
        mock_gemini.summarize_tasks.assert_called_once()


class TestAIEnhance:
    """AIタスク補強のテスト。"""

    @pytest.mark.asyncio
    async def test_enhance_task(self, service, mock_gemini):
        task = service.create_task("買い物リスト作成")
        result = await service.ai_enhance_task(task.id)
        assert result is not None
        assert result.priority == "high"
        assert result.category == "仕事"

    @pytest.mark.asyncio
    async def test_enhance_nonexistent(self, service):
        result = await service.ai_enhance_task("nonexistent")
        assert result is None
