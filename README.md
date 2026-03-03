# Todo App（Gemini AI搭載）

Gemini APIを活用したインテリジェントなToDoアプリケーション。

## 概要

このアプリケーションは、Google Gemini APIをバックエンドとして利用し、タスク管理にAI機能を組み込んだToDoアプリです。

## 機能

- タスクの追加・編集・削除・完了管理
- Gemini AIによるタスクの優先度提案
- Gemini AIによるタスクの要約・整理
- タスクのカテゴリ分類

## 技術スタック

| レイヤー       | 技術                       |
|-------------|--------------------------|
| 言語         | Python 3.11+             |
| AI          | Google Gemini API        |
| 環境変数管理  | python-dotenv            |

## ディレクトリ構成

```
todo_app/
├── .env                  # 環境変数（Gitに含めない）
├── .gitignore
├── README.md
├── requirements.txt
├── docs/
│   ├── architecture.md   # アーキテクチャ設計
│   └── api_spec.md       # Gemini API利用仕様
├── src/
│   ├── __init__.py
│   ├── main.py           # エントリーポイント
│   ├── models/
│   │   └── task.py       # タスクモデル
│   ├── services/
│   │   ├── task_service.py    # タスクCRUD
│   │   └── gemini_service.py  # Gemini API連携
│   └── repository/
│       └── task_repository.py # データ永続化
└── tests/
    ├── test_task_service.py
    └── test_gemini_service.py
```

## セットアップ

```bash
# リポジトリのクローン後
cd todo_app

# 依存関係インストール
pip install -r requirements.txt

# .envファイルにAPIキーを設定
# GEMINI_API_KEY=your_api_key_here

# アプリ起動
python src/main.py
```

## 環境変数

| 変数名            | 説明                         |
|-----------------|----------------------------|
| `GEMINI_API_KEY` | Google Gemini APIキー（必須）  |

## 開発メモ

- `.env` は `.gitignore` に追加済み（APIキー漏洩防止）
- Gemini APIの呼び出しは `src/services/gemini_service.py` に集約する
