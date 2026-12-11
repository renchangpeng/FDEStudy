from pydantic import BaseModel, Field

class Review(BaseModel):
    id: int = Field(gt=0,title="Review ID",description="Review ID")
    product_id: int = Field(gt=0,title="Product ID",description="Product ID")
    user_id: int = Field(gt=0,title="User ID",description="User ID")
    content: str = Field(min_length=1,max_length=1000,title="Review Content",description="Review Content")
    rating: int = Field(gt=0,le=5,title="Review Rating",description="Review Rating")
    sentiment: str|None = None