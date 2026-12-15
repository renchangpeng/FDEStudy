import json

from openai import OpenAI

from app.config.settings import settings
from app.schemas.review_analysis import ReviewAnalysisResponse

#创建客户端
client = OpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
)

def call_deepseek(prompt: str) -> str:
    schema = ReviewAnalysisResponse.model_json_schema()

    #调用大模型
    response = client.chat.completions.create(
        model = settings.llm_model,
        messages=[
            {
                "role": "system",
                "content": f"""
        你是一个专业的电商评论分析助手。
    
        请分析用户提供的商品评论，并严格按照下面的 JSON Schema 返回结果：
    
        {json.dumps(schema, ensure_ascii=False)}
    
        只返回 JSON，不要输出 Markdown 代码块或其他解释。
        """
            },
            {
                "role": "user",
                "content": f"""{prompt}"""
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.2
    )
    json_text = response.choices[0].message.content
    if not json_text:
        raise ValueError("DeepSeek 未返回有效内容")

    return json_text