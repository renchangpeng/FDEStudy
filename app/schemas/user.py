from pydantic import BaseModel, Field
from pydantic import EmailStr


class User(BaseModel):
    id: int = Field(gt=0, description="User ID")
    username: str = Field(min_length=2,max_length=20,description="User's username")
    email: EmailStr
    is_active: bool = Field(default=True,description="User's active status")