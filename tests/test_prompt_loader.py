import pytest

from app.prompts.loader import load_prompt_template, build_review_prompt


def test_load_current_prompt():
    prompt = load_prompt_template()

    assert prompt
    assert "电商评论分析助手" in prompt

def test_load_v2_prompt():
    prompt = load_prompt_template("v2")

    assert prompt
    assert "电商评论分析助手" in prompt

def test_load_nonexistent_prompt():
    with pytest.raises(FileNotFoundError, match="Prompt 版本不存在"):
        load_prompt_template("v999")


def test_current_and_v2_prompt_are_equal():
    current_prompt = load_prompt_template()
    v2_prompt = load_prompt_template("v2")

    assert current_prompt == v2_prompt


def test_build_review_prompt_with_v2():
    prompt = build_review_prompt(
        product_name="无线蓝牙耳机",
        reviews=["耳机续航时间太短"],
        review_analysis_response_json="{}",
        analysis_context="重点分析续航问题",
        prompt_version="v2"
    )

    assert "无线蓝牙耳机" in prompt
    assert "耳机续航时间太短" in prompt
    assert "重点分析续航问题" in prompt


def test_load_v1_prompt():
    prompt = load_prompt_template("v1")

    assert prompt
    assert "电商评论分析助手" in prompt