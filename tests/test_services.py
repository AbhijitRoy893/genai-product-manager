"""
Unit tests for ProductService.

Run with:  pytest -v
Each test gets an isolated, temporary SQLite database via the
`isolated_db` fixture so tests never touch real data or each other.
"""

import importlib

import pytest
from pydantic import ValidationError


@pytest.fixture
def service(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    from app import config, database, services
    importlib.reload(config)
    importlib.reload(database)
    importlib.reload(services)

    return services.ProductService()


def test_add_and_get_product(service):
    p = service.add_product(1, "Laptop", 40000)
    assert p.product_id == 1
    fetched = service.get_product(1)
    assert fetched.name == "Laptop"
    assert fetched.price == 40000


def test_duplicate_product_id_raises(service):
    from app.services import DuplicateProductError
    service.add_product(1, "Laptop", 40000)
    with pytest.raises(DuplicateProductError):
        service.add_product(1, "Another Laptop", 10000)


def test_invalid_price_raises_validation_error(service):
    with pytest.raises(ValidationError):
        service.add_product(1, "Laptop", -100)


def test_update_product(service):
    service.add_product(1, "Laptop", 40000)
    updated = service.update_product(1, "Gaming Laptop", 55000)
    assert updated.name == "Gaming Laptop"
    assert updated.price == 55000


def test_update_missing_product_raises(service):
    from app.services import ProductNotFoundError
    with pytest.raises(ProductNotFoundError):
        service.update_product(999, "Ghost", 100)


def test_delete_product(service):
    from app.services import ProductNotFoundError
    service.add_product(1, "Laptop", 40000)
    service.delete_product(1)
    with pytest.raises(ProductNotFoundError):
        service.get_product(1)


def test_list_products_ordered(service):
    service.add_product(3, "Tablet", 18000)
    service.add_product(1, "Laptop", 40000)
    service.add_product(2, "Smartphone", 22000)
    ids = [p.product_id for p in service.list_products()]
    assert ids == [1, 2, 3]


def test_load_sample_data_populates_catalog(service):
    service.load_sample_data()
    products = service.list_products()
    assert len(products) == 20
