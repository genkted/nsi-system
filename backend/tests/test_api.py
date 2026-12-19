import pytest


@pytest.mark.django_db
def test_directory_and_record_api_flow(auth_client):
    directory_response = auth_client.post(
        "/api/directories/",
        {"code": "products", "name": "Продукция", "is_hierarchical": True},
        format="json",
    )
    assert directory_response.status_code == 201, directory_response.data
    directory_id = directory_response.data["id"]

    attribute_response = auth_client.post(
        "/api/attributes/",
        {
            "directory": directory_id,
            "code": "profile",
            "name": "Профиль",
            "data_type": "string",
            "is_required": True,
        },
        format="json",
    )
    assert attribute_response.status_code == 201, attribute_response.data

    record_response = auth_client.post(
        "/api/records/",
        {
            "directory": directory_id,
            "code": "PRD-1",
            "name": "Лист горячекатаный",
            "data": {"profile": "лист"},
        },
        format="json",
    )
    assert record_response.status_code == 201, record_response.data
    record_id = record_response.data["id"]

    approve_response = auth_client.post(f"/api/records/{record_id}/approve/", {}, format="json")
    assert approve_response.status_code == 200, approve_response.data
    assert approve_response.data["status"] == "approved"
    assert approve_response.data["version"] == 1

    history_response = auth_client.get(f"/api/records/{record_id}/history/")
    assert history_response.status_code == 200
    assert len(history_response.data) == 1


@pytest.mark.django_db
def test_required_attribute_validation(auth_client):
    directory_response = auth_client.post(
        "/api/directories/", {"code": "units", "name": "Единицы"}, format="json"
    )
    directory_id = directory_response.data["id"]
    auth_client.post(
        "/api/attributes/",
        {
            "directory": directory_id,
            "code": "symbol",
            "name": "Обозначение",
            "is_required": True,
        },
        format="json",
    )
    response = auth_client.post(
        "/api/records/",
        {"directory": directory_id, "code": "KG", "name": "Килограмм", "data": {}},
        format="json",
    )
    assert response.status_code == 400
    assert "data" in response.data
