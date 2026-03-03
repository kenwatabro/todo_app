"""Gemini APIサービス。

api_spec.mdのプロンプト定義に基づきGemini AIとの連携を担当。
"""

import asyncio
import json
import logging
import os
from typing import Optional

import google.generativeai as genai
from dotenv import load_dotenv

from src.models.task import Task

logger = logging.getLogger(__name__)

# プロンプトテンプレート
PRIORITY_PROMPT = """あなたはタスク管理のエキスパートです。
以下のタスクの優先度を "high", "medium", "low" のいずれかで判定してください。
JSON形式で返してください。

タスク名: {title}
説明: {description}

返答形式:
{{"priority": "high|medium|low", "reason": "理由"}}"""

SUMMARIZE_PROMPT = """以下のタスク一覧を簡潔に日本語で要約してください。
重要なタスクや期限が近いものを優先して言及してください。

タスク一覧:
{tasks_json}"""

CATEGORIZE_PROMPT = """以下のタスクを最も適切なカテゴリに分類してください。
カテゴリ: 仕事, 個人, 買い物, 健康, 学習, その他

タスク名: {title}

返答形式:
{{"category": "カテゴリ名"}}"""


class GeminiService:
    """Gemini APIを利用したAI機能を提供するサービス。"""

    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            self._available = False
            logger.warning(
                "GEMINI_API_KEY が設定されていません。AI機能は無効です。"
            )
            return

        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel("gemini-2.0-flash")
        self._available = True

    @property
    def is_available(self) -> bool:
        """AI機能が利用可能かどうか。"""
        return self._available

    async def _call_api(self, prompt: str, max_retries: int = 3) -> Optional[str]:
        """Gemini APIを呼び出す（エクスポネンシャルバックオフ付きリトライ）。"""
        if not self._available:
            return None

        for attempt in range(max_retries):
            try:
                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        self._model.generate_content, prompt
                    ),
                    timeout=10.0,
                )
                return response.text
            except asyncio.TimeoutError:
                logger.warning(
                    f"API呼び出しタイムアウト（試行 {attempt + 1}/{max_retries}）"
                )
            except Exception as e:
                error_msg = str(e).lower()
                if "authentication" in error_msg or "api key" in error_msg:
                    logger.error(f"認証エラー: {e}")
                    self._available = False
                    return None
                logger.warning(
                    f"APIエラー（試行 {attempt + 1}/{max_retries}）: {e}"
                )

            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                await asyncio.sleep(wait_time)

        logger.error("API呼び出しが最大リトライ回数に達しました。")
        return None

    def _parse_json_response(self, text: str) -> Optional[dict]:
        """APIレスポンスからJSONを抽出・パースする。"""
        if not text:
            return None
        # ```json ... ``` ブロックの除去
        cleaned = text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            lines = lines[1:]  # ```json 行を除去
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines)

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning(f"JSONパース失敗: {text[:100]}")
            return None

    async def suggest_priority(self, task: Task) -> dict:
        """タスクの優先度をAIが提案する。

        Returns:
            {"priority": "high|medium|low", "reason": "理由"}
            失敗時はデフォルト値を返す。
        """
        default = {"priority": "medium", "reason": "AI判定不可（デフォルト）"}

        prompt = PRIORITY_PROMPT.format(
            title=task.title, description=task.description
        )
        response = await self._call_api(prompt)
        result = self._parse_json_response(response)

        if result and "priority" in result:
            if result["priority"] in ("high", "medium", "low"):
                return result
        return default

    async def summarize_tasks(self, tasks: list[Task]) -> str:
        """タスク一覧をAIが要約する。"""
        if not tasks:
            return "タスクがありません。"

        tasks_json = json.dumps(
            [t.to_dict() for t in tasks], ensure_ascii=False, indent=2
        )
        prompt = SUMMARIZE_PROMPT.format(tasks_json=tasks_json)
        response = await self._call_api(prompt)
        return response or "要約を生成できませんでした。"

    async def categorize_task(self, task: Task) -> dict:
        """タスクのカテゴリをAIが推定する。

        Returns:
            {"category": "カテゴリ名"}
            失敗時はデフォルト値を返す。
        """
        default = {"category": "その他"}

        prompt = CATEGORIZE_PROMPT.format(title=task.title)
        response = await self._call_api(prompt)
        result = self._parse_json_response(response)

        if result and "category" in result:
            return result
        return default
