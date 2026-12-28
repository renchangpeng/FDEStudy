import json

from pydantic import BaseModel, Field, model_validator, ValidationError, field_validator


class ReviewIssue(BaseModel):
    issue: str = Field(description="问题类别")
    count: int = Field(ge=0,description="出现次数")
    percentage: float = Field(ge=0,le=100,description="问题占比")
    evidence: list[str] = Field(description="原始评论证据")

class ReviewAnalysisRequest(BaseModel):
    product_name: str = Field(description="商品名称")
    reviews: list[str] = Field(min_length=1,description="商品评论列表")
    analysis_context: str = "全面分析评论中出现的问题，不预设固定分类。"
    prompt_version: str = Field(
        default="current",
        description="Prompt版本，可选 current、v1 或 v2"
    )
    @field_validator("product_name")
    @classmethod
    def product_name_validator(cls, value) -> str:
        value = value.strip()
        if not value:
            raise ValueError("商品名称不能为空")
        return value

    @field_validator("reviews")
    @classmethod
    def reviews_validator(cls, value) -> list[str]:
        reviews = [
            review.strip()
            for review in value
            if review.strip()
        ]
        if not reviews:
            raise ValueError("商品评论内容不能为空")
        return reviews
    @field_validator("analysis_context")
    @classmethod
    def analysis_context_validator(cls, value) -> str:
        value = value.strip()
        if not value:
            raise ValueError("分析内容不能为空")
        return value

    @field_validator("prompt_version")
    @classmethod
    def validate_prompt_version(cls, value: str) -> str:
        value = value.strip()
        allowed_versions = {"current", "v1", "v2"}

        if value not in allowed_versions:
            raise ValueError("不支持的Prompt版本")

        return value

class ReviewAnalysisResponse(BaseModel):
    total_reviews: int = Field(ge=0,description="评论总数")
    main_issues: list[ReviewIssue] = Field(description="问题分类列表")

    @model_validator(mode="after")
    def validate_analysis(self):
        if self.total_reviews == 0 and self.main_issues:
            raise ValueError("评论总数为0时，问题分类列表必须为空")

        for review_issue in self.main_issues:
            if review_issue.count > self.total_reviews:
                raise ValueError("问题类型次数超过评论总数")

        return self
