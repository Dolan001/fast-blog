
from typing import Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    messages: str = "Success"
    errors: str | None = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=0, ge=0)
    has_more: bool = False
    data: T | None = None
