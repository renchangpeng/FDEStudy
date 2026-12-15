from pydantic import ValidationError

from app.clients.deepseek import call_deepseek
from app.schemas.review_analysis import ReviewAnalysisResponse

def validate_result(json_text: str) -> ReviewAnalysisResponse:
    return ReviewAnalysisResponse.model_validate_json(json_text)


def analyze_reviews(prompt: str) -> ReviewAnalysisResponse:
    deepseek_result = call_deepseek(prompt)

    try:
        result = validate_result(deepseek_result)
        return result

    except ValidationError as e:
        error_message = str(e)
        # 在这里进行第二次调用
        prompt += f"""
                上一次生成的数据未通过校验，请修正以下错误后重新生成：

                {error_message}
                """
        deepseek_result = call_deepseek(prompt)
        result = validate_result(deepseek_result)
        return result