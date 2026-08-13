from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from .user_schemas import UserResponse

class BlogBase(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    content: str = Field(min_length=1, max_length=500)

class BlogCreate(BlogBase):
    user_id: int


class BlogUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    content: str | None = Field(default=None, min_length=1, max_length=500)

class BlogResponse(BlogBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    date_posted: datetime
    author: UserResponse | None