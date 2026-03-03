"""GeminiService のユニットテスト。

API呼び出し自体はモックし、プロンプト生成・レスポンスパースをテストする。
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.models.task import Task
from src.services.gemini_service import GeminiService


@pytest.fixture
def mock_task():
    """テスト用タスク。"""
    return Task(
        title="会議資料の準備",
        description="月曜日の会議に向けてプレゼン資料を作成する",
        id="test-id-123",
    )


@pytest.fixture
def service_with_mock_model():
    """モックモデルを持つGeminiService。"""
    with patch.dict("os.environ", {"GEMINI_API_KEY": "test_key_12345"}):
        with patch("src.services.gemini_service.genai") as mock_genai:
            mock_model = MagicMock()
            mock_genai.GenerativeModel.return_value = mock_model
            service = GeminiService()
            service._model = mock_model
            service._available = True
            return service, mock_model


class TestGeminiServiceInit:
    """初期化テスト。"""

    def test_init_without_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with patch("src.services.gemini_service.load_dotenv"):
                service = GeminiService()
                assert service.is_available is False

    def test_init_with_placeholder_key(self):
        with patch.dict(
            "os.environ", {"GEMINI_API_KEY": "your_api_key_here"}
        ):
            with patch("src.services.gemini_service.load_dotenv"):
                service = GeminiService()
                assert service.is_available is False


class TestParseJsonResponse:
    """JSONレスポンスパーサーのテスト。"""

    def test_parse_valid_json(self, service_with_mock_model):
        service, _ = service_with_mock_model
        result = service._parse_json_response('{"priority": "high", "reason": "重要"}')
        assert result == {"priority": "high", "reason": "重要"}

    def test_parse_json_with_code_block(self, service_with_mock_model):
        service, _ = service_with_mock_model
        text = '```json\n{"priority": "low"}\n```'
        result = service._parse_json_response(text)
        assert result == {"priority": "low"}

    def test_parse_invalid_json(self, service_with_mock_model):
        service, _ = service_with_mock_model
        result = service._parse_json_response("not json at all")
        assert result is None

    def test_parse_none(self, service_with_mock_model):
        service, _ = service_with_mock_model
        result = service._parse_json_response(None)
        assert result is None

    def test_parse_empty_string(self, service_with_mock_model):
        service, _ = service_with_mock_model
        result = service._parse_json_response("")
        assert result is None


class TestSuggestPriority:
    """優先度提案のテスト。"""

    @pytest.mark.asyncio
    async def test_suggest_priority_success(
        self, service_with_mock_model, mock_task
    ):
        service, mock_model = service_with_mock_model
        mock_response = MagicMock()
        mock_response.text = '{"priority": "high", "reason": "会議準備は重要"}'
        mock_model.generate_content.return_value = mock_response

        result = await service.suggest_priority(mock_task)
        assert result["priority"] == "high"
        assert "reason" in result

    @pytest.mark.asyncio
    async def test_suggest_priority_default_on_failure(
        self, service_with_mock_model, mock_task
    ):
        service, mock_model = service_with_mock_model
        mock_model.generate_content.side_effect = Exception("API Error")

        result = await service.suggest_priority(mock_task)
        assert result["priority"] == "medium"
        assert "デフォルト" in result["reason"]


class TestSummarizeTasks:
    """タスク要約のテスト。"""

    @pytest.mark.asyncio
    async def test_summarize_empty(self, service_with_mock_model):
        service, _ = service_with_mock_model
        result = await service.summarize_tasks([])
        assert result == "タスクがありません。"

    @pytest.mark.asyncio
    async def test_summarize_success(
        self, service_with_mock_model, mock_task
    ):
        service, mock_model = service_with_mock_model
        mock_response = MagicMock()
        mock_response.text = "会議資料の準備が最優先です。"
        mock_model.generate_content.return_value = mock_response

        result = await service.summarize_tasks([mock_task])
        assert "会議資料" in result


class TestCategorizTask:
    """カテゴリ推定のテスト。"""

    @pytest.mark.asyncio
    async def test_categorize_success(
        self, service_with_mock_model, mock_task
    ):
        service, mock_model = service_with_mock_model
        mock_response = MagicMock()
        mock_response.text = '{"category": "仕事"}'
        mock_model.generate_content.return_value = mock_response

        result = await service.categorize_task(mock_task)
        assert result["category"] == "仕事"

    @pytest.mark.asyncio
    async def test_categorize_default_on_failure(
        self, service_with_mock_model, mock_task
    ):
        service, mock_model = service_with_mock_model
        mock_model.generate_content.side_effect = Exception("API Error")

        result = await service.categorize_task(mock_task)
        assert result["category"] == "その他"
