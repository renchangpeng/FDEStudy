from fastapi import APIRouter

router = APIRouter(
    prefix="/review",
    tags=["评论管理"],
)

@router.get("/{product_id}")
def get_reviews(product_id: int):
    return {
        "product_id": product_id,
        "message": "商品评论列表"
    }