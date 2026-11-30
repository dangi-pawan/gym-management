
import pytest


@pytest.mark.asyncio
async def test_create_member(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 25},
    )

    assert response.status_code == 201

    data = response.json()
    assert data["success"] is True
    assert data["data"]["name"] == "Rahul"
    assert data["data"]["age"] == 25
    assert data["data"]["gym_id"] == gym_id


@pytest.mark.asyncio
async def test_get_all_members(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 25},
    )
    await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Amit", "age": 26},
    )

    response = await client.get(f"/gyms/{gym_id}/members/")

    assert response.status_code == 200

    data = response.json()
    assert data["data"]["total"] == 2
    assert len(data["data"]["members"]) == 2


@pytest.mark.asyncio
async def test_get_member_by_id(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    member_response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 25},
    )
    member_id = member_response.json()["data"]["id"]

    response = await client.get(
        f"/gyms/{gym_id}/members/{member_id}"
    )

    assert response.status_code == 200
    assert response.json()["data"]["name"] == "Rahul"


@pytest.mark.asyncio
async def test_update_member(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    member_response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 25},
    )
    member_id = member_response.json()["data"]["id"]

    response = await client.put(
        f"/gyms/{gym_id}/members/{member_id}",
        json={"name": "Rahul Kumar", "age": 26},
    )

    assert response.status_code == 200
    assert response.json()["data"]["name"] == "Rahul Kumar"
    assert response.json()["data"]["age"] == 26


@pytest.mark.asyncio
async def test_delete_member(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    member_response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 25},
    )
    member_id = member_response.json()["data"]["id"]

    response = await client.delete(
        f"/gyms/{gym_id}/members/{member_id}"
    )

    assert response.status_code == 200

    get_response = await client.get(
        f"/gyms/{gym_id}/members/{member_id}"
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_member_tenant_isolation(client, create_gym):
    gym1_response = await create_gym("Gym One")
    gym2_response = await create_gym("Gym Two")

    gym1_id = gym1_response.json()["data"]["id"]
    gym2_id = gym2_response.json()["data"]["id"]

    member_response = await client.post(
        f"/gyms/{gym1_id}/members/",
        json={"name": "Rahul", "age": 25},
    )
    member_id = member_response.json()["data"]["id"]

    response = await client.get(
        f"/gyms/{gym2_id}/members/{member_id}"
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_member_for_nonexistent_gym(client, create_gym):
    response = await client.post(
        "/gyms/9999/members/",
        json={"name": "Rahul", "age": 25},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_member_with_short_name(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "A", "age": 25},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_member_with_zero_age(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 0},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_member_with_age_above_limit(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "Rahul", "age": 121},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_member_with_whitespace_name(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={"name": "   ", "age": 25},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_nonexistent_member(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.put(
        f"/gyms/{gym_id}/members/999999",
        json={"name": "Rahul", "age": 25},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_member(client, create_gym):
    gym_response = await create_gym("Test Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.delete(
        f"/gyms/{gym_id}/members/999999"
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_member_create_ignores_client_supplied_privileged_fields(
    client,
    create_gym,
    other_tenant_gym_id,
):
    gym_response = await create_gym("Trusted Route Gym")
    gym_id = gym_response.json()["data"]["id"]

    response = await client.post(
        f"/gyms/{gym_id}/members/",
        json={
            "name": "Mass Assignment Probe",
            "age": 25,
            "gym_id": other_tenant_gym_id,
            "organization_id": 999999,
            "role": "admin",
            "is_admin": True,
        },
    )

    assert response.status_code == 201
    created = response.json()["data"]
    assert created["gym_id"] == gym_id
    assert created["name"] == "Mass Assignment Probe"


@pytest.mark.asyncio
async def test_user_cannot_access_another_organizations_gym(
    client,
    create_gym,
    other_tenant_gym_id,
):
    await create_gym("Current Tenant Gym")
    response = await client.get(f"/gyms/{other_tenant_gym_id}")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_list_members_of_another_organizations_gym(
    client,
    create_gym,
    other_tenant_gym_id,
):
    await create_gym("Current Tenant Gym")
    response = await client.get(
        f"/gyms/{other_tenant_gym_id}/members/"
    )

    assert response.status_code == 404
