import json
from unittest.mock import patch

import pytest
from pydantic import ValidationError

from app.schemas.review_analysis import ReviewAnalysisResponse
from app.services.review_analysis import analyze_reviews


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

def test_pydantic_validate():
    result = ReviewAnalysisResponse.model_validate_json(valid_json)

    print("Pydantic 直接校验结果：", result)

    assert result.total_reviews == 2
    assert len(result.main_issues) == 1

def test_first_call_success():
    with patch(
        "app.services.review_analysis.call_deepseek",
        return_value=valid_json
    ) as mock_call:
        result = analyze_reviews("分析商品评论")
        assert result.total_reviews == 2
        assert mock_call.call_count == 1


def test_retry_success():
    with patch(
        "app.services.review_analysis.call_deepseek",
        side_effect=[invalid_json, valid_json]
    ) as mock_call:
        result = analyze_reviews("分析商品评论")

        assert result.total_reviews == 2
        assert mock_call.call_count == 2

def test_retry_failed():
    with patch(
        "app.services.review_analysis.call_deepseek",
        side_effect=[invalid_json, invalid_json]
    ) as mock_call:

        with pytest.raises(ValidationError):
            analyze_reviews("分析商品评论")

        assert mock_call.call_count == 2