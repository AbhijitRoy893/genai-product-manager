"""
Service layer: all business logic for managing products lives here,
decoupled from both the database driver and the UI framework. This
separation is what makes the code testable (see tests/test_services.py)
and easy to reuse behind a different UI (CLI, REST API, etc.) later.
"""

import logging
from typing import List

from pydantic import ValidationError

from app.database import get_connection, init_db
from app.models import Product, ProductCreate, ProductUpdate

logger = logging.getLogger(__name__)


class ProductError(Exception):
    """Base exception for product-related failures."""


class ProductNotFoundError(ProductError):
    pass


class DuplicateProductError(ProductError):
    pass


class ProductService:
    def __init__(self) -> None:
        init_db()

    def load_sample_data(self) -> str:
        sample = [
            (1, "Laptop", 40000), (2, "Smartphone", 22000), (3, "Tablet", 18000),
            (4, "Smart TV", 55000), (5, "Bluetooth Speaker", 3500),
            (6, "Wireless Headphones", 4500), (7, "Gaming Mouse", 1800),
            (8, "Mechanical Keyboard", 4200), (9, "External Hard Disk", 5200),
            (10, "USB Pen Drive", 850), (11, "Webcam", 2500), (12, "Printer", 8500),
            (13, "WiFi Router", 3000), (14, "Power Bank", 1800), (15, "SSD", 6000),
            (16, "Graphics Card", 45000), (17, "Processor", 28000),
            (18, "Monitor", 16000), (19, "Digital Camera", 52000),
            (20, "Smart Watch", 9000),
        ]
        with get_connection() as conn:
            conn.execute("DELETE FROM products")
            conn.executemany(
                "INSERT INTO products (product_id, name, price) VALUES (?, ?, ?)",
                sample,
            )
        logger.info("Loaded %d sample products", len(sample))
        return f"Loaded {len(sample)} sample products."

    def list_products(self) -> List[Product]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT product_id, name, price FROM products ORDER BY product_id"
            ).fetchall()
        return [Product(**dict(row)) for row in rows]

    def add_product(self, product_id: int, name: str, price: float) -> Product:
        data = ProductCreate(product_id=product_id, name=name, price=price)
        with get_connection() as conn:
            existing = conn.execute(
                "SELECT 1 FROM products WHERE product_id = ?", (data.product_id,)
            ).fetchone()
            if existing:
                raise DuplicateProductError(f"Product ID {data.product_id} already exists.")
            conn.execute(
                "INSERT INTO products (product_id, name, price) VALUES (?, ?, ?)",
                (data.product_id, data.name, data.price),
            )
        logger.info("Added product %s", data.product_id)
        return Product(**data.model_dump())

    def get_product(self, product_id: int) -> Product:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT product_id, name, price FROM products WHERE product_id = ?",
                (product_id,),
            ).fetchone()
        if not row:
            raise ProductNotFoundError(f"Product ID {product_id} not found.")
        return Product(**dict(row))

    def update_product(self, product_id: int, name: str, price: float) -> Product:
        data = ProductUpdate(name=name, price=price)
        with get_connection() as conn:
            existing = conn.execute(
                "SELECT 1 FROM products WHERE product_id = ?", (product_id,)
            ).fetchone()
            if not existing:
                raise ProductNotFoundError(f"Product ID {product_id} not found.")
            conn.execute(
                "UPDATE products SET name = ?, price = ? WHERE product_id = ?",
                (data.name, data.price, product_id),
            )
        logger.info("Updated product %s", product_id)
        return Product(product_id=product_id, name=data.name, price=data.price)

    def delete_product(self, product_id: int) -> None:
        with get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM products WHERE product_id = ?", (product_id,)
            )
            if cursor.rowcount == 0:
                raise ProductNotFoundError(f"Product ID {product_id} not found.")
        logger.info("Deleted product %s", product_id)


def format_validation_error(exc: ValidationError) -> str:
    """Turn a Pydantic ValidationError into a short, user-friendly message."""
    first = exc.errors()[0]
    field = first["loc"][0] if first["loc"] else "input"
    return f"{field}: {first['msg']}"
