from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import ProductCreate, ProductResponse, ProductListResponse, ProductUpdate
from app.services.product import ProductService

router = APIRouter(
    prefix="/products",
    tags=["商品管理"],
)

product_service = ProductService()

@router.get("/test-error")
def test_error():
    raise RuntimeError("数据库连接密码等敏感信息")

@router.post("", response_model=ProductResponse)
def create_product(product_data: ProductCreate, db: Session = Depends(get_db)):
    product = product_service.create_product(db,product_data)
    return ProductResponse.model_validate(product)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = product_service.get_product(db,product_id)
    return ProductResponse.model_validate(product)

@router.get("")
def get_products(
        page: int = Query(default=1,ge=1),
        page_size: int = Query(default=10,ge=1,le=100),
        keyword: str | None = Query(default=None,min_length=1,max_length=100),
        min_price: float | None = Query(default=None,ge=0),
        max_price: float | None = Query(default=None,ge=0),
        sort_by: str | None = Query(default="id"),
        order: str = Query(default="asc"),
        db: Session = Depends(get_db)
):
    result = product_service.get_products(db,page,page_size,keyword,min_price,max_price,sort_by,order)
    return ProductListResponse(
        total= result["total"],
        page = page,
        page_size = page_size,
        items = result["items"],
    )

@router.put("/{product_id}")
def update_product(product_id: int, product_data: ProductUpdate, db: Session = Depends(get_db)):
    product = product_service.update_product(db,product_id,product_data)
    return ProductResponse.model_validate(product)

@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product_service.delete_product(db,product_id)
    return {"code":0,"message":"删除成功"}

