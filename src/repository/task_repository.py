"""タスクリポジトリ。

JSONファイルによるデータ永続化を担当。
Repositoryパターンに基づきデータアクセスを抽象化。
"""

import json
import os
import tempfile
from pathlib import Path
from typing import Optional

from src.models.task import Task


class TaskRepository:
    """JSONファイルベースのタスクリポジトリ。"""

    def __init__(self, data_path: str = "data/tasks.json"):
        self._data_path = Path(data_path)
        self._ensure_data_file()

    def _ensure_data_file(self) -> None:
        """データファイルとディレクトリが存在しなければ作成する。"""
        self._data_path.parent.mkdir(parents=True, exist_ok=True)
        if not self._data_path.exists():
            self._save_tasks([])

    def _load_tasks(self) -> list[dict]:
        """JSONファイルからタスク一覧を読み込む。"""
        try:
            with open(self._data_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_tasks(self, tasks: list[dict]) -> None:
        """タスク一覧をJSONファイルにアトミック書き込みする。

        一時ファイルに書き込んでからリネームすることで、
        書き込み途中のデータ破損を防止する。
        """
        self._data_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(
            dir=str(self._data_path.parent), suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, str(self._data_path))
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    def add(self, task: Task) -> Task:
        """タスクを追加する。"""
        tasks = self._load_tasks()
        tasks.append(task.to_dict())
        self._save_tasks(tasks)
        return task

    def get_by_id(self, task_id: str) -> Optional[Task]:
        """IDでタスクを取得する。"""
        tasks = self._load_tasks()
        for task_data in tasks:
            if task_data["id"] == task_id:
                return Task.from_dict(task_data)
        return None

    def get_all(self) -> list[Task]:
        """全タスクを取得する。"""
        tasks = self._load_tasks()
        return [Task.from_dict(t) for t in tasks]

    def update(self, task: Task) -> Optional[Task]:
        """タスクを更新する。"""
        tasks = self._load_tasks()
        for i, task_data in enumerate(tasks):
            if task_data["id"] == task.id:
                tasks[i] = task.to_dict()
                self._save_tasks(tasks)
                return task
        return None

    def delete(self, task_id: str) -> bool:
        """タスクを削除する。成功時True。"""
        tasks = self._load_tasks()
        original_len = len(tasks)
        tasks = [t for t in tasks if t["id"] != task_id]
        if len(tasks) < original_len:
            self._save_tasks(tasks)
            return True
        return False

    def find_by_prefix(self, id_prefix: str) -> Optional[Task]:
        """IDの前方一致でタスクを検索する（短縮ID対応）。"""
        tasks = self._load_tasks()
        matches = [
            t for t in tasks if t["id"].startswith(id_prefix)
        ]
        if len(matches) == 1:
            return Task.from_dict(matches[0])
        return None
