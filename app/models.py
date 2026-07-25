"""
Data models with validation.

Using Pydantic instead of raw dicts/try-except blocks gives us automatic,
descriptive validation errors instead of a blanket "Invalid input."
"""

from pydantic import BaseModel, Field, field_validator


class ProductCreate(BaseModel):
    product_id: int = Field(..., gt=0, description="Unique positive integer ID")
    name: str = Field(..., min_length=1, max_length=120)
    price: float = Field(..., gt=0, description="Price must be greater than 0")

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Product name cannot be empty or whitespace.")
        return v


class ProductUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    price: float = Field(..., gt=0)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Product name cannot be empty or whitespace.")
        return v


class Product(BaseModel):
    product_id: int
    name: str
    price: float
