from fastapi import APIRouter

from app.schemas.review_analysis import ReviewAnalysisRequest, ReviewAnalysisResponse
from app.services import review_analysis

router = APIRouter(
    prefix="/reviews",
    tags=["商品评论管理"],
)


@router.post("/analyze", response_model=ReviewAnalysisResponse)
def analyze_review(data: ReviewAnalysisRequest):
    return review_analysis.analyze_reviews(data.product_name,data.reviews)
