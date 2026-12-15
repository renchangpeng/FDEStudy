from fastapi import APIRouter

from app.schemas.review_analysis import ReviewAnalysisRequest, ReviewAnalysisResponse
from app.services import review_analysis

router = APIRouter(
    prefix="/reviews",
    tags=["商品评论管理"],
)


@router.post("/analyze", response_model=ReviewAnalysisResponse)
def analyze_review(data: ReviewAnalysisRequest):
    prompt = f"""
    请分析以下商品的评论。

    商品名称：{data.product_name}

    商品评论：
    {data.reviews}
    """

    return review_analysis.analyze_reviews(prompt)
