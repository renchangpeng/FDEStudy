import json
from unittest.mock import patch, Mock

import httpx
import pytest
from openai import APITimeoutError, AuthenticationError, RateLimitError, InternalServerError
from pydantic import ValidationError

from app.schemas.review_analysis import ReviewAnalysisResponse, ReviewAnalysisRequest
from app.services.review_analysis import analyze_reviews
from app.clients.deepseek import call_deepseek, RETRY_DELAY
from app.clients.deepseek import LLMCallResult

# 合法数据
valid_data = {
    "total_reviews": 2,
    "main_issues": [
        {
            "issue": "续航问题",
            "count": 1,
            "percentage": 50,
            "evidence": ["续航时间太短"]
        }
    ]
}

# 非法数据：count超过total_reviews
invalid_data = {
    "total_reviews": 2,
    "main_issues": [
        {
            "issue": "续航问题",
            "count": 5,
            "percentage": 50,
            "evidence": ["续航时间太短"]
        }
    ]
}

valid_json = json.dumps(valid_data, ensure_ascii=False)
invalid_json = json.dumps(invalid_data, ensure_ascii=False)

reviews_data = {
    "product_name": "无线耳机",
    "reviews": [
    "电池不耐用",
    "满电只能用两个小时",
    "戴久了耳朵疼，而且连接不稳定"
    ]
}

def mock_llm_result(content:str, cost:float = 0.001):
    return LLMCallResult(
        content=content,
        prompt_tokens=100,
        completion_tokens=50,
        total_tokens=150,
        cost_usd=cost,
    )

def test_pydantic_validate():
    result = ReviewAnalysisResponse.model_validate_json(valid_json)

    print("Pydantic 直接校验结果：", result)

    assert result.total_reviews == 2
    assert len(result.main_issues) == 1

def test_first_call_success():
    with patch(
        "app.services.review_analysis.call_deepseek",
        return_value=mock_llm_result(valid_json)
    ) as mock_call:
        result = analyze_reviews(reviews_data.get("product_name"),reviews_data.get("reviews"),"test-request-001")
        assert result.total_reviews == 2
        assert mock_call.call_count == 1


def test_retry_success():
    with patch(
        "app.services.review_analysis.call_deepseek",
        side_effect=[
            mock_llm_result(invalid_json,cost=0.001),
            mock_llm_result(valid_json, cost=0.002),
        ]
    ) as mock_call:
        with patch(
            "app.services.review_analysis.log_analysis_cost"
        ) as mock_log:
            result = analyze_reviews(reviews_data.get("product_name"),reviews_data.get("reviews"),"test-request-002")

            assert result.total_reviews == 2
            assert mock_call.call_count == 2

            # 验证累计 Token 和成本
            mock_log.assert_called_once_with(
                "test-request-002",
                200,
                100,
                300,
                0.003
            )

def test_retry_failed():
    with patch(
        "app.services.review_analysis.call_deepseek",
        side_effect=[
            mock_llm_result(invalid_json),
            mock_llm_result(invalid_json, cost=0.002),
        ]
    ) as mock_call:

        with pytest.raises(ValidationError):
            analyze_reviews(reviews_data.get("product_name"),reviews_data.get("reviews"),"test-request-003")

        assert mock_call.call_count == 2

def test_analyze_reviews_with_v2_prompt():
    with patch(
        "app.services.review_analysis.call_deepseek",
        return_value=mock_llm_result(valid_json),
    ), patch(
        "app.services.review_analysis.build_review_prompt",
        return_value="测试Prompt"
    ) as mock_build_prompt:
        result = analyze_reviews(
            product_name=reviews_data.get("product_name"),
            reviews=reviews_data.get("reviews"),
            request_id="test-request-v2",
            prompt_version="v2"
        )

        assert result.total_reviews == 2

        mock_build_prompt.assert_called_once()

        assert mock_build_prompt.call_args.kwargs["prompt_version"] == "v2"


def test_analyze_reviews_default_prompt_version():
    with patch(
        "app.services.review_analysis.call_deepseek",
        return_value=mock_llm_result(valid_json)
    ), patch(
        "app.services.review_analysis.build_review_prompt",
        return_value="测试Prompt"
    ) as mock_build_prompt:

        result = analyze_reviews(
            product_name=reviews_data.get("product_name"),
            reviews=reviews_data.get("reviews"),
            request_id="test-request-current"
        )

        assert result.total_reviews == 2

        mock_build_prompt.assert_called_once()

        assert mock_build_prompt.call_args.kwargs["prompt_version"] == "current"


mock_response = Mock()
mock_message = Mock()
mock_message.content = '{"total_reviews": 2, "main_issues": []}'
mock_choice = Mock()
mock_choice.message = mock_message
mock_response.choices = [mock_choice]
mock_usage = Mock()
mock_usage.prompt_tokens = 100
mock_usage.completion_tokens = 50
mock_usage.total_tokens = 150
mock_response.usage = mock_usage


def test_call_deepseek():
    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        side_effect=[
            APITimeoutError(
                request=httpx.Request(
                    "POST",
                    "https://api.deepseek.com"
                )
            ),
            mock_response,
        ]
    ) as mock_create:
        with patch(
            "app.clients.deepseek.time.sleep",
        ) as mock_sleep:
            result = call_deepseek("测试Prompt","test-request-001")

            # 验证返回结果
            assert result == LLMCallResult(content='{"total_reviews": 2, "main_issues": []}', prompt_tokens=100, completion_tokens=50, total_tokens=150, cost_usd=7.500000000000001e-05)
            # 验证 API 请求了两次
            assert mock_create.call_count == 2
            # 验证 API 等待了一次
            assert mock_sleep.call_count == 1
            # 验证等待时间为 RETRY_DELAY
            mock_sleep.assert_called_once_with(RETRY_DELAY)

def test_third_failure():
    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        side_effect=[
            APITimeoutError(request=httpx.Request("POST", "https://api.deepseek.com")),
            APITimeoutError(request=httpx.Request("POST", "https://api.deepseek.com")),
            APITimeoutError(request=httpx.Request("POST", "https://api.deepseek.com")),
        ]
    ) as mock_create:
        with patch(
                "app.clients.deepseek.time.sleep",
        ) as mock_sleep:
            with pytest.raises(RuntimeError, match="DeepSeek API 连接超时，请稍后重试"):
                call_deepseek("测试Prompt","test-request-002")

            assert mock_create.call_count == 3
            assert mock_sleep.call_count == 2

def test_authentication_failure():
    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        side_effect=[
            AuthenticationError(
                message="Invalid API Key",
                response=httpx.Response(401,request=httpx.Request("POST", "https://api.deepseek.com")),
                body=None
            )
        ]
    ) as mock_create:
        with patch("app.clients.deepseek.time.sleep") as mock_sleep:
            with pytest.raises(RuntimeError, match="认证失败"):
                call_deepseek("测试Prompt","test-request-003")

            assert mock_create.call_count == 1

            assert mock_sleep.call_count == 0

def test_rate_limit_failure():
    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        side_effect=[
            RateLimitError(
                message="Rate limit exceeded",
                response=httpx.Response(
                    429,
                    headers={"retry-after": "3"},
                    request=httpx.Request("POST", "https://api.deepseek.com")
                ),
                body=None
            ),
            mock_response
        ]
    ) as mock_create:
        with patch("app.clients.deepseek.time.sleep") as mock_sleep:
            result = call_deepseek("测试Prompt","test-request-004")

            # 验证返回结果
            assert result == LLMCallResult(content='{"total_reviews": 2, "main_issues": []}', prompt_tokens=100, completion_tokens=50, total_tokens=150, cost_usd=7.500000000000001e-05)
            # 验证 API 请求了两次
            assert mock_create.call_count == 2
            # 验证 API 等待了一次
            assert mock_sleep.call_count == 1
            # 验证等待时间遵循服务端 Retry-After
            mock_sleep.assert_called_once_with(3)

def test_internal_failure():
    with patch(
        "app.clients.deepseek.client.chat.completions.create",
        side_effect=[
            InternalServerError(
                message="Internal server error",
                response=httpx.Response(
                    500,
                    request=httpx.Request("POST", "https://api.deepseek.com")
                ),
                body=None
            ),
            mock_response
        ]
    ) as mock_create:
        with patch("app.clients.deepseek.time.sleep") as mock_sleep:
            result = call_deepseek("测试Prompt","test-request-005")

            # 验证返回结果
            assert result == LLMCallResult(content='{"total_reviews": 2, "main_issues": []}', prompt_tokens=100, completion_tokens=50, total_tokens=150, cost_usd=7.500000000000001e-05)
            # 验证 API 请求了两次
            assert mock_create.call_count == 2
            # 验证 API 等待了一次
            assert mock_sleep.call_count == 1
            # 验证等待时间为 RETRY_DELAY
            mock_sleep.assert_called_once_with(RETRY_DELAY)

def test_build_review_prompt_with_analysis_context():
    from app.prompts.loader import build_review_prompt

    analysis_context = "重点分析耳机的续航、音质和佩戴舒适度"

    prompt = build_review_prompt(
        product_name="无线耳机",
        reviews=["电池不耐用", "音质很好"],
        review_analysis_response_json="{}",
        analysis_context=analysis_context
    )

    assert "无线耳机" in prompt
    assert "电池不耐用" in prompt
    assert "音质很好" in prompt
    assert analysis_context in prompt

def test_empty_reviews():
    """测试评论全部为空"""
    with pytest.raises(ValidationError, match="商品评论内容不能为空"):
        ReviewAnalysisRequest(
            product_name="无线耳机",
            reviews=["", "   ", ""]
        )

def test_empty_product_name():
    """测试商品名称为空"""
    with pytest.raises(ValidationError, match="商品名称不能为空"):
        ReviewAnalysisRequest(
            product_name="   ",
            reviews=["续航时间太短"]
        )

def test_missing_reviews():
    """测试缺少 reviews 字段"""
    with pytest.raises(ValidationError):
        ReviewAnalysisRequest(
            product_name="无线耳机"
        )

def test_mixed_empty_reviews():
    result = ReviewAnalysisRequest(
        product_name="无线蓝牙耳机",
        reviews=[
            "",
            "这款耳机续航时间太短",
            "   ",
            "音质非常清晰",
            "连接很不稳定"
        ]
    )

    assert result.reviews == [
        "这款耳机续航时间太短",
        "音质非常清晰",
        "连接很不稳定"
    ]

    assert len(result.reviews) == 3



def test_prompt_version_default():
    request = ReviewAnalysisRequest(
        product_name="无线蓝牙耳机",
        reviews=["续航太短"]
    )

    assert request.prompt_version == "current"

def test_prompt_version_v2():
    request = ReviewAnalysisRequest(
        product_name="无线蓝牙耳机",
        reviews=["续航太短"],
        prompt_version="v2"
    )

    assert request.prompt_version == "v2"

def test_prompt_version_invalid():
    with pytest.raises(ValidationError):
        ReviewAnalysisRequest(
            product_name="无线蓝牙耳机",
            reviews=["续航太短"],
            prompt_version="v999"
        )


def test_prompt_version_v1():
    request = ReviewAnalysisRequest(
        product_name="无线蓝牙耳机",
        reviews=["续航太短"],
        prompt_version="v1"
    )

    assert request.prompt_version == "v1"