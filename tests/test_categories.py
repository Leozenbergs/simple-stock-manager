from http import HTTPStatus

import pytest
from httpx import AsyncClient

BASE_URL = "/api/v1/categories"


@pytest.mark.asyncio
async def test_create_category(client: AsyncClient):
    response = await client.post(BASE_URL, json={"name": "Eletrônicos", "description": "Itens eletrônicos"})
    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["name"] == "Eletrônicos"
    assert data["description"] == "Itens eletrônicos"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_duplicate_category(client: AsyncClient):
    await client.post(BASE_URL, json={"name": "Eletrônicos"})
    response = await client.post(BASE_URL, json={"name": "Eletrônicos"})
    assert response.status_code == HTTPStatus.CONFLICT


@pytest.mark.asyncio
async def test_list_categories(client: AsyncClient):
    await client.post(BASE_URL, json={"name": "Cat 1"})
    await client.post(BASE_URL, json={"name": "Cat 2"})
    response = await client.get(BASE_URL)
    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data["total"] == 2


@pytest.mark.asyncio
async def test_get_category_by_id(client: AsyncClient):
    create_resp = await client.post(BASE_URL, json={"name": "Roupas"})
    category_id = create_resp.json()["id"]
    response = await client.get(f"{BASE_URL}/{category_id}")
    assert response.status_code == HTTPStatus.OK
    assert response.json()["name"] == "Roupas"


@pytest.mark.asyncio
async def test_get_category_not_found(client: AsyncClient):
    response = await client.get(f"{BASE_URL}/00000000-0000-0000-0000-000000000000")
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.asyncio
async def test_update_category(client: AsyncClient):
    create_resp = await client.post(BASE_URL, json={"name": "Antigo"})
    category_id = create_resp.json()["id"]
    response = await client.patch(f"{BASE_URL}/{category_id}", json={"name": "Novo"})
    assert response.status_code == HTTPStatus.OK
    assert response.json()["name"] == "Novo"


@pytest.mark.asyncio
async def test_delete_category(client: AsyncClient):
    create_resp = await client.post(BASE_URL, json={"name": "Deletar"})
    category_id = create_resp.json()["id"]
    response = await client.delete(f"{BASE_URL}/{category_id}")
    assert response.status_code == HTTPStatus.OK
    get_resp = await client.get(f"{BASE_URL}/{category_id}")
    assert get_resp.status_code == HTTPStatus.NOT_FOUND
