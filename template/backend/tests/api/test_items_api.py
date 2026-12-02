from uuid import uuid4

from httpx import AsyncClient


async def test_health_is_public(client: AsyncClient) -> None:
    response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_items_require_a_token(client: AsyncClient) -> None:
    assert (await client.get("/api/items")).status_code == 401
    bad = {"Authorization": "Bearer mauvais-token"}
    assert (await client.get("/api/items", headers=bad)).status_code == 401


async def test_crud_flow(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    created = await client.post(
        "/api/items", json={"name": "Clavier", "description": "mécanique"}, headers=auth_headers
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    listed = await client.get("/api/items", headers=auth_headers)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    updated = await client.put(
        f"/api/items/{item_id}", json={"name": "Souris"}, headers=auth_headers
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Souris"
    assert updated.json()["description"] is None

    fetched = await client.get(f"/api/items/{item_id}", headers=auth_headers)
    assert fetched.json()["name"] == "Souris"

    deleted = await client.delete(f"/api/items/{item_id}", headers=auth_headers)
    assert deleted.status_code == 204

    missing = await client.get(f"/api/items/{item_id}", headers=auth_headers)
    assert missing.status_code == 404


async def test_unknown_item_returns_404(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.delete(f"/api/items/{uuid4()}", headers=auth_headers)

    assert response.status_code == 404


async def test_domain_rule_violation_returns_422(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    # Passe la validation Pydantic (longueur >= 1) mais pas la règle métier (nom vide).
    response = await client.post("/api/items", json={"name": "   "}, headers=auth_headers)

    assert response.status_code == 422
