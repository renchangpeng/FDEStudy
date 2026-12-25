import json

from pydantic import ValidationError

from app.clients.deepseek import call_deepseek
from app.prompts.loader import build_review_prompt
from app.schemas.review_analysis import ReviewAnalysisResponse
from app.core.logger import logger


def validate_result(json_text: str) -> ReviewAnalysisResponse:
    return ReviewAnalysisResponse.model_validate_json(json_text)


def analyze_reviews(
        product_name:str,
        reviews:list[str],
        request_id:str,
        analysis_context: str = "全面分析评论中出现的问题，不预设固定分类。",
        prompt_version: str = "current"
) -> ReviewAnalysisResponse:
    schema = ReviewAnalysisResponse.model_json_schema()
    json_text = json.dumps(schema, ensure_ascii=False)
    prompt = build_review_prompt(
        product_name=product_name,
        reviews=reviews,
        review_analysis_response_json=json_text,
        analysis_context=analysis_context,
        prompt_version=prompt_version
    )

    llm_result = call_deepseek(prompt,request_id)
    total_prompt_tokens = llm_result.prompt_tokens
    total_completion_tokens = llm_result.completion_tokens
    total_tokens = llm_result.total_tokens
    total_cost_usd = llm_result.cost_usd

    try:
        result = validate_result(llm_result.content)

        log_analysis_cost(request_id,total_prompt_tokens,total_completion_tokens,total_tokens,total_cost_usd)

        return result

    except ValidationError as e:
        # 在这里进行第二次调用
        retry_prompt = (
            f"{prompt}\n\n"
            "上一次生成的数据未通过校验，请修正以下错误后重新生成：\n"
            f"{e}"
        )
        llm_result = call_deepseek(retry_prompt,request_id)

        total_prompt_tokens += llm_result.prompt_tokens
        total_completion_tokens += llm_result.completion_tokens
        total_tokens += llm_result.total_tokens
        total_cost_usd += llm_result.cost_usd

        result = validate_result(llm_result.content)

        log_analysis_cost(request_id,total_prompt_tokens,total_completion_tokens,total_tokens,total_cost_usd)

        return result

def log_analysis_cost(
    request_id: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    cost_usd: float,
):
    logger.info(
        "评论分析完成，request_id=%s，prompt_tokens=%s，completion_tokens=%s，total_tokens=%s，total_cost_usd=%.8f",
        request_id,
        prompt_tokens,
        completion_tokens,
        total_tokens,
        cost_usd,
    )


def split_reviews(reviews:list[str], batch_size: int) -> list[list[str]]:
    if batch_size <= 0:
        raise ValueError('batch_size must be > 0')

    reviews_batch = []
    result = []
    for review in reviews:
        reviews_batch.append(review)
        if len(reviews_batch) == batch_size:
            result.append(reviews_batch)
            reviews_batch = []

    if reviews_batch:
        result.append(reviews_batch)

    return result

def merge_analysis_results(batch_results: list[dict]) -> dict:
    total_reviews = 0
    issue_counts = {}
    for batch in batch_results:
        total_reviews += batch['total_reviews']
        for issue in batch['main_issues']:
            issue_name = issue['issue']
            count = issue['count']
            issue_counts[issue_name] = issue_counts.get(issue_name, 0) + count

    main_issues = []
    for issue, count in issue_counts.items():
        percentage = count / total_reviews * 100 if total_reviews > 0 else 0
        main_issues.append({
            "issue": issue,
            "count": count,
            "percentage": percentage
        })

    return {
        "total_reviews": total_reviews,
        "main_issues": main_issues
    }
