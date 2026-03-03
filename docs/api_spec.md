# Gemini API 利用仕様

## 使用モデル

| モデル                | 用途              | 備考              |
|--------------------|-----------------|-----------------|
| `gemini-2.0-flash`  | 全AI機能         | 高速・低コスト      |

## 認証

```python
import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
```

## プロンプト定義

### 1. タスク優先度提案

```
あなたはタスク管理のエキスパートです。
以下のタスクの優先度を "high", "medium", "low" のいずれかで判定してください。
JSON形式で返してください。

タスク名: {title}
説明: {description}

返答形式:
{"priority": "high|medium|low", "reason": "理由"}
```

### 2. タスク一覧の要約

```
以下のタスク一覧を簡潔に日本語で要約してください。
重要なタスクや期限が近いものを優先して言及してください。

タスク一覧:
{tasks_json}
```

### 3. カテゴリ推定

```
以下のタスクを最も適切なカテゴリに分類してください。
カテゴリ: 仕事, 個人, 買い物, 健康, 学習, その他

タスク名: {title}

返答形式:
{"category": "カテゴリ名"}
```

## エラーハンドリング

| エラー種別               | 対応方法                          |
|------------------------|----------------------------------|
| `APIError`（レート制限） | エクスポネンシャルバックオフでリトライ |
| `APIError`（認証失敗）   | ログ出力してアプリ終了              |
| タイムアウト             | 3秒でタイムアウト、デフォルト値で続行 |

## 依存パッケージ

```
google-generativeai>=0.8.0
python-dotenv>=1.0.0
```
