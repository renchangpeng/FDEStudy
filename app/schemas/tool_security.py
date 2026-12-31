from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class UpdateProductPriceRequest(BaseModel):
    product_id: int = Field(gt=0)
    new_price: float = Field(gt=0,le=999999)
    @field_validator('new_price')
    @classmethod
    def validate_price(cls, value: float) -> float:
        if (value * 100).is_integer() is False:
            raise ValueError("new_price 最多保留两位小数")
        return value


class PendingOperation(BaseModel):
    operation_id: str
    user_id: int
    tool_name: str
    arguments: dict
    status: str
    created_at: datetime
    expires_at: datetime
    result: dict | None = None
    error: str | None = None


class ConfirmRequest(BaseModel):
    operation_id: str


if __name__ == "__main__":
    result = UpdateProductPriceRequest(
        product_id=1001,
        new_price=99.99
    )

    print(result.model_dump())