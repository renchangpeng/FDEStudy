import time

from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
    InternalServerError
)

from app.config.settings import settings


MAX_RETRIES = 2
RETRY_DELAY = 2

#创建客户端
client = OpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
    max_retries=0,
)

def call_deepseek(prompt: str) -> str:
    for attempt in range(MAX_RETRIES + 1):
        try:
            # 调用大模型
            response = client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                timeout=30.0
            )
        except AuthenticationError as e:
            raise RuntimeError("DeepSeek API 认证失败，请检查 API Key") from e
        except APITimeoutError as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                continue
            else:
                raise RuntimeError("DeepSeek API 连接超时，请稍后重试") from e
        except APIConnectionError as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                continue
            else:
                raise RuntimeError("DeepSeek API 连接失败，请稍后重试") from e
        except RateLimitError as e:
            retry_after = e.response.headers.get("retry-after")
            try:
                retry_after = int(retry_after) if retry_after else RETRY_DELAY
            except ValueError:
                retry_after = RETRY_DELAY
            if attempt < MAX_RETRIES:
                time.sleep(retry_after)
                continue
            else:
                raise RuntimeError("DeepSeek API 请求频率超限，请稍等重试") from e
        except InternalServerError as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                continue
            else:
                raise RuntimeError("DeepSeek API 服务内部错误，请稍后重试") from e

        json_text = response.choices[0].message.content
        if not json_text:
            raise ValueError("DeepSeek 未返回有效内容")
        else:
            return json_text