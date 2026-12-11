from sqlalchemy.orm import Session

from app.exceptions.business import BusinessException
from app.repositories.product import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self):
        self.product_repository = ProductRepository()

    def create_product(self, db: Session,product_data: ProductCreate):
        return self.product_repository.create(db,product_data)

    def get_product(self, db: Session, product_id: int):
        # 后面会在这里调用Repository
        product = self.product_repository.get_by_id(db,product_id)
        if product is None:
            raise BusinessException("商品不存在",404)
        return product

    def get_products(
            self,
            db: Session,
            page: int,
            page_size: int,
            keyword: str | None = None,
            min_price: float | None = None,
            max_price: float | None = None,
            sort_by: str = "id",
            order: str = "asc"
    ):
        return self.product_repository.get_paginated(db,page,page_size,keyword,min_price,max_price,sort_by,order)

    def update_product(self, db: Session, product_id: int,product_data: ProductUpdate):
        product = self.get_product(db,product_id)
        return self.product_repository.update(db,product,product_data)

    def delete_product(self, db: Session, product_id: int):
        product = self.product_repository.get_by_id(db,product_id)

        if product is None:
            raise BusinessException("商品不存在",404)

        return self.product_repository.delete(db,product)