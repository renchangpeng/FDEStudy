from sqlalchemy.orm import Session
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


class ProductRepository:
    def create(self, db:Session, product_data: ProductCreate):
        try:
            product = Product(**product_data.model_dump())
            db.add(product)
            db.commit()
            db.refresh(product)
        except Exception:
            db.rollback()
            raise
        return product

    def get_by_id(self, db:Session, product_id: int):
        return db.get(Product, product_id)

    def get_all(self, db:Session):
        return db.query(Product).all()

    def get_paginated(
            self,
            db:Session,
            page:int,
            page_size:int,
            keyword: str | None = None,
            min_price:float | None = None,
            max_price:float | None = None,
            sort_by: str = "id",
            order: str = "asc"
    ):
        query = db.query(Product)
        if keyword:
            query = query.filter(Product.name.contains(keyword))

        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        sort_columns = {
            "id": Product.id,
            "name": Product.name,
            "price": Product.price,
        }
        column = sort_columns.get(sort_by)
        if column is None:
            raise ValueError("不支持的排序字段")

        if order == "asc":
            query = query.order_by(column.asc())
        elif order == "desc":
            query = query.order_by(column.desc())


        total = query.count()
        items = (
            query.
            offset((page-1)*page_size).
            limit(page_size).
            all()
        )
        return {
            'items': items,
            'total': total
        }

    def update(self, db:Session, product: Product ,product_data: ProductUpdate):
        update_data = product_data.model_dump(exclude_unset=True)
        try:
            for field, value in update_data.items():
                setattr(product, field, value)

            db.commit()
            db.refresh(product)
        except Exception:
            db.rollback()
            raise

        return product
    def delete(self, db:Session, product: Product):
        try:
            db.delete(product)
            db.commit()
        except Exception:
            db.rollback()
            raise
        return True
