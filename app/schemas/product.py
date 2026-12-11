from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict


class ProductCreate(BaseModel):
    name: str = Field(min_length=1,max_length=100)
    brand: str = Field(min_length=1,max_length=100)
    price: float= Field(gt=0)
    promotion_price: float | None = Field(default=None,gt=0)
    category: str = "其他"
    sales: float= Field(gt=0)
    stock: float= Field(ge=0)
    description: str | None = None
    is_active: bool = Field(default=True)
    @field_validator("name")
    @classmethod
    def valid_name(cls, value:str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("商品名称不能为空")
        return value
    @model_validator(mode="after")
    def validate_promotion_price(self):
        if (
            self.promotion_price is not None
            and self.promotion_price > self.price
        ):
            raise ValueError("促销价不能高于商品原价")
        return self

class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    description: str | None = None

class ProductResponse(BaseModel):
    id: int = Field(ge=0)
    name: str = Field(min_length=1,max_length=100)
    price: float = Field(gt=0)
    description: str | None = None

    model_config = ConfigDict(from_attributes = True)

class ProductListResponse(BaseModel):
    total: int
    page: int = 1
    page_size: int = 10
    items: list[ProductResponse]