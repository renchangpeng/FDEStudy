from fastapi import APIRouter, Request, Header

from app.schemas.review_analysis import ReviewAnalysisRequest, ReviewAnalysisResponse
from app.services import review_analysis

router = APIRouter(
    prefix="/reviews",
    tags=["商品评论管理"],
)


@router.post("/analyze", response_model=ReviewAnalysisResponse)
def analyze_review(
        data: ReviewAnalysisRequest,
        request: Request,
        x_request_id: str | None = Header(default=None),
):
    request_id = request.state.request_id
    return review_analysis.analyze_reviews(
        product_name=data.product_name,
        reviews=data.reviews,
        request_id=request_id
    )
