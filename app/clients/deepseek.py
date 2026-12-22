import time
from dataclasses import dataclass

from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
    InternalServerError
)

from app.config.settings import settings
from app.core.cost import calculate_cost
from app.core.logger import logger


MAX_RETRIES = 2
RETRY_DELAY = 2

#创建客户端
client = OpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
    max_retries=0,
)

@dataclass
class LLMCallResult:
    content: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_usd: float

def call_deepseek(prompt: str,request_id:str) -> LLMCallResult:
    start_time = time.perf_counter()
    retry_count = 0
    for attempt in range(MAX_RETRIES + 1):
        request_start_time = time.perf_counter()
        try:
            if attempt == 0:
                logger.info(f"LLM请求开始，request_id={request_id}，model={settings.llm_model}")
            # 调用大模型
            response = client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {
                        "role": "system",
                        "content": "请严格按照要求返回 JSON 格式的数据，不要输出其他内容。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                timeout=30.0
            )
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            request_duration = time.perf_counter() - request_start_time
            logger.info(f"LLM第{attempt + 1}次请求，request_id={request_id}，耗时{request_duration:.2f}s")
        except AuthenticationError as e:
            request_duration = time.perf_counter() - request_start_time
            total_duration = time.perf_counter() - start_time
            logger.warning(
                f"LLM请求失败，"
                f"error=AuthenticationError，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"request_duration={request_duration:.2f}s，"
                f"total_duration={total_duration:.2f}s"
            )
            raise RuntimeError("DeepSeek API 认证失败，请检查 API Key") from e
        except APITimeoutError as e:
            request_duration = time.perf_counter() - request_start_time
            logger.warning(
                f"LLM请求失败，"
                f"error=APITimeoutError，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"request_duration={request_duration:.2f}s"
            )
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                retry_count += 1
                continue
            else:
                total_duration = time.perf_counter() - start_time
                logger.error(
                    "DeepSeek API 连接超时，请稍后重试，"
                    f"request_id={request_id}，"
                    f"retry_count={retry_count}，"
                    f"total_duration={total_duration:.2f}s"
                )
                raise RuntimeError("DeepSeek API 连接超时，请稍后重试") from e
        except APIConnectionError as e:
            request_duration = time.perf_counter() - request_start_time
            logger.warning(
                f"LLM请求失败，"
                f"error=APIConnectionError，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"request_duration={request_duration:.2f}s"
            )
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                retry_count += 1
                continue
            else:
                total_duration = time.perf_counter() - start_time
                logger.error(
                    "DeepSeek API 连接失败，请稍后重试，"
                    f"request_id={request_id}，"
                    f"retry_count={retry_count}，"
                    f"total_duration={total_duration:.2f}s"
                )
                raise RuntimeError("DeepSeek API 连接失败，请稍后重试") from e
        except RateLimitError as e:
            request_duration = time.perf_counter() - request_start_time
            retry_after = e.response.headers.get("retry-after")
            logger.warning(
                f"LLM请求失败，"
                f"error=RateLimitError，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"retry_after={retry_after}, "
                f"request_duration={request_duration:.2f}s"
            )
            try:
                retry_after = int(retry_after) if retry_after else RETRY_DELAY
            except ValueError:
                retry_after = RETRY_DELAY
            if attempt < MAX_RETRIES:
                time.sleep(retry_after)
                retry_count += 1
                continue
            else:
                total_duration = time.perf_counter() - start_time
                logger.error(
                    "DeepSeek API 请求频率超限，请稍等重试，"
                    f"request_id={request_id}，"
                    f"retry_count={retry_count}，"
                    f"total_duration={total_duration:.2f}s"
                )
                raise RuntimeError("DeepSeek API 请求频率超限，请稍等重试") from e
        except InternalServerError as e:
            request_duration = time.perf_counter() - request_start_time
            logger.warning(
                f"LLM请求失败，"
                f"error=InternalServerError，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"request_duration={request_duration:.2f}s"
            )
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
                retry_count += 1
                continue
            else:
                total_duration = time.perf_counter() - start_time
                logger.error(
                    "DeepSeek API 服务内部错误，请稍后重试，"
                    f"request_id={request_id}，"
                    f"retry_count={retry_count}，"
                    f"total_duration={total_duration:.2f}s"
                )
                raise RuntimeError("DeepSeek API 服务内部错误，请稍后重试") from e

        json_text = response.choices[0].message.content
        if not json_text:
            total_duration = time.perf_counter() - start_time
            logger.warning(
                "LLM返回内容为空，"
                f"request_id={request_id}，"
                f"attempt={attempt + 1}，"
                f"retry_count={retry_count}，"
                f"total_duration={total_duration:.2f}s"
            )
            raise ValueError("DeepSeek 未返回有效内容")

        total_duration = time.perf_counter() - start_time
        cost_usd = calculate_cost(prompt_tokens, completion_tokens, 0.25,1)
        logger.info(
            "LLM请求成功，request_id=%s，request_duration=%.2fs，total_duration=%.2fs，retry_count=%s，prompt_tokens=%s，completion_tokens=%s，total_tokens=%s，cost_usd=%s",
            request_id,
            request_duration,
            total_duration,
            retry_count,
            prompt_tokens,
            completion_tokens,
            total_tokens,
            cost_usd,
        )

        return LLMCallResult(
            content=json_text,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost_usd=cost_usd,
        )