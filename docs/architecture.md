# アーキテクチャ設計

## 設計方針

- **OOP + SOLID原則**に基づく設計
- Gemini APIへの依存は `GeminiService` に隔離（DIP）
- データアクセスは `Repository` パターンで抽象化

## レイヤー構成

```
┌───────────────────────────────┐
│          main.py (CLI/UI)      │  ← エントリーポイント
└─────────────────┬─────────────┘
                  │
┌─────────────────▼─────────────┐
│       TaskService              │  ← ビジネスロジック
│   ┌──────────────────────┐    │
│   │  GeminiService        │    │  ← AI機能（Gemini API）
│   └──────────────────────┘    │
└─────────────────┬─────────────┘
                  │
┌─────────────────▼─────────────┐
│       TaskRepository           │  ← データ永続化（JSON/DB）
└───────────────────────────────┘
```

## クラス設計

### `Task` モデル（`src/models/task.py`）

```python
@dataclass
class Task:
    id: str
    title: str
    description: str
    priority: str       # "high" / "medium" / "low"
    category: str
    completed: bool
    created_at: datetime
```

### `GeminiService`（`src/services/gemini_service.py`）

| メソッド                       | 説明                      |
|-------------------------------|--------------------------|
| `suggest_priority(task)`      | タスクの優先度をAIが提案    |
| `summarize_tasks(tasks)`      | タスク一覧をAIが要約        |
| `categorize_task(task)`       | タスクのカテゴリをAIが推定  |

### `TaskService`（`src/services/task_service.py`）

| メソッド                        | 説明              |
|-------------------------------|-----------------|
| `create_task(title, desc)`    | タスク作成         |
| `complete_task(id)`           | タスク完了         |
| `delete_task(id)`             | タスク削除         |
| `list_tasks(filter)`          | タスク一覧取得      |
| `ai_enhance_task(task)`       | AI機能で補完       |

## Gemini API利用方針

- モデル: `gemini-2.0-flash`（軽量・高速）
- 呼び出しは非同期（`asyncio`）で実装
- レート制限対策としてリトライ機構を実装
- プロンプトは `docs/api_spec.md` に定義

## データ永続化

初期実装は **JSONファイル**（`data/tasks.json`）を利用。
将来的にはSQLite（`sqlite3` or `SQLAlchemy`）へ移行可能な設計とする。
