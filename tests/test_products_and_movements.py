from http import HTTPStatus

import pytest
from httpx import AsyncClient

CATEGORIES_URL = "/api/v1/categories"
PRODUCTS_URL = "/api/v1/products"
MOVEMENTS_URL = "/api/v1/movements"


async def _create_category(client: AsyncClient) -> str:
    resp = await client.post(CATEGORIES_URL, json={"name": "Test Category"})
    return resp.json()["id"]


async def _create_product(client: AsyncClient, category_id: str) -> dict:
    payload = {
        "name": "Produto Teste",
        "sku": "SKU-001",
        "price": 99.90,
        "quantity": 50,
        "min_quantity": 10,
        "category_id": category_id,
    }
    resp = await client.post(PRODUCTS_URL, json=payload)
    return resp.json()


@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
    category_id = await _create_category(client)
    payload = {
        "name": "Notebook",
        "sku": "NB-001",
        "price": 3500.00,
        "quantity": 10,
        "min_quantity": 2,
        "category_id": category_id,
    }
    response = await client.post(PRODUCTS_URL, json=payload)
    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["name"] == "Notebook"
    assert data["sku"] == "NB-001"


@pytest.mark.asyncio
async def test_create_duplicate_sku(client: AsyncClient):
    category_id = await _create_category(client)
    payload = {"name": "P1", "sku": "DUP-001", "price": 10, "category_id": category_id}
    await client.post(PRODUCTS_URL, json=payload)
    response = await client.post(PRODUCTS_URL, json=payload)
    assert response.status_code == HTTPStatus.CONFLICT


@pytest.mark.asyncio
async def test_list_low_stock(client: AsyncClient):
    category_id = await _create_category(client)
    payload = {
        "name": "Low Stock Item",
        "sku": "LOW-001",
        "price": 10,
        "quantity": 2,
        "min_quantity": 5,
        "category_id": category_id,
    }
    await client.post(PRODUCTS_URL, json=payload)
    response = await client.get(f"{PRODUCTS_URL}/low-stock")
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_stock_inbound_movement(client: AsyncClient):
    category_id = await _create_category(client)
    product = await _create_product(client, category_id)
    payload = {
        "product_id": product["id"],
        "movement_type": "inbound",
        "quantity": 20,
        "reason": "Reposição",
    }
    response = await client.post(MOVEMENTS_URL, json=payload)
    assert response.status_code == HTTPStatus.CREATED

    product_resp = await client.get(f"{PRODUCTS_URL}/{product['id']}")
    assert product_resp.json()["quantity"] == 70


@pytest.mark.asyncio
async def test_stock_outbound_movement(client: AsyncClient):
    category_id = await _create_category(client)
    product = await _create_product(client, category_id)
    payload = {
        "product_id": product["id"],
        "movement_type": "outbound",
        "quantity": 10,
        "reason": "Venda",
    }
    response = await client.post(MOVEMENTS_URL, json=payload)
    assert response.status_code == HTTPStatus.CREATED

    product_resp = await client.get(f"{PRODUCTS_URL}/{product['id']}")
    assert product_resp.json()["quantity"] == 40


@pytest.mark.asyncio
async def test_stock_outbound_insufficient(client: AsyncClient):
    category_id = await _create_category(client)
    product = await _create_product(client, category_id)
    payload = {
        "product_id": product["id"],
        "movement_type": "outbound",
        "quantity": 999,
    }
    response = await client.post(MOVEMENTS_URL, json=payload)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_stock_adjustment_movement(client: AsyncClient):
    category_id = await _create_category(client)
    product = await _create_product(client, category_id)
    payload = {
        "product_id": product["id"],
        "movement_type": "adjustment",
        "quantity": 100,
        "reason": "Inventário",
    }
    response = await client.post(MOVEMENTS_URL, json=payload)
    assert response.status_code == HTTPStatus.CREATED

    product_resp = await client.get(f"{PRODUCTS_URL}/{product['id']}")
    assert product_resp.json()["quantity"] == 100


@pytest.mark.asyncio
async def test_list_movements_by_product(client: AsyncClient):
    category_id = await _create_category(client)
    product = await _create_product(client, category_id)
    await client.post(
        MOVEMENTS_URL,
        json={"product_id": product["id"], "movement_type": "inbound", "quantity": 5},
    )
    await client.post(
        MOVEMENTS_URL,
        json={"product_id": product["id"], "movement_type": "outbound", "quantity": 2},
    )
    response = await client.get(f"{MOVEMENTS_URL}/product/{product['id']}")
    assert response.status_code == HTTPStatus.OK
    assert len(response.json()) == 2
