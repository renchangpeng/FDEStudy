from types import SimpleNamespace
from unittest.mock import patch

from app.clients.deepseek import call_deepseek, LLMCallResult


def test_call_deepseek_success():
    mock_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content='{"result": "success"}'
                )
            )
        ],
        usage=SimpleNamespace(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150
        )
    )

    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        return_value=mock_response
    ):
        result = call_deepseek("请返回 JSON 格式的数据", "test-001")

    assert isinstance(result, LLMCallResult)
    assert result.content == '{"result": "success"}'
    assert result.prompt_tokens == 100
    assert result.completion_tokens == 50
    assert result.total_tokens == 150
    assert result.cost_usd >= 0