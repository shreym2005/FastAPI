async def test_create_company_success(client, auth_headers_recruiter):

    payload = {
        "name": "TestCo",
        "description": "A sample company",
        "website": "https://example.com",
        "owner_id": 1  
    }

    response = client.post("/company/", json=payload, headers=auth_headers_recruiter)
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["name"] == "TestCo"
    assert data["owner_id"] == 1


async def test_create_company_owner_not_found(client, auth_headers_recruiter):
    payload = {
        "name": "GhostCo",
        "description": "No owner",
        "website": "https://x.com",
        "owner_id": 999  
    }

    res = client.post("/company/", json=payload, headers=auth_headers_recruiter)
    assert res.status_code == 404
    


async def test_create_company_non_recruiter_forbidden(client, auth_headers_user):
 
    payload = {
        "name": "UserCompany",
        "description": "Should not be allowed",
        "website": "https://example.com",
        "owner_id": 1  # user is not recruiter
    }

    res = client.post("/company/", json=payload, headers=auth_headers_user)
    assert res.status_code == 403


async def test_get_company_success(client, auth_headers_recruiter):
    # Create a company first
    payload = {
        "name": "GetCo",
        "description": "read test",
        "website": "https://example.com",
        "owner_id": 1
    }
    response = client.post("/company/", json=payload, headers=auth_headers_recruiter).json()
    created=response["data"]
    res = client.get(f"/company/{created['id']}")
    assert res.status_code == 200
    assert res.json()["name"] == "GetCo"


async def test_get_company_not_found(client):
    res = client.get("/company/999")
    assert res.status_code == 404


async def test_update_company_success(client, auth_headers_recruiter):
    # Create
    payload = {
        "name": "OldCo",
        "description": "old",
        "website": "https://example.com",
        "owner_id": 1
    }
    response = client.post("/company/", json=payload, headers=auth_headers_recruiter).json()
    created=response["data"]
    # Update
    update_data = {"name": "UpdatedCo"}

    res = client.put(f"/company/{created['id']}", json=update_data, headers=auth_headers_recruiter)
    assert res.status_code == 200
    assert res.json()["name"] == "UpdatedCo"


async def test_update_company_forbidden(client, auth_headers_recruiter, auth_headers_user):
    payload = {
        "name": "OwnedCo",
        "description": "owned",
        "website": "https://example.com",
        "owner_id": 1
    }
    response = client.post("/company/", json=payload, headers=auth_headers_recruiter).json()
    created=response["data"]
    # Normal user tries updating — should fail
    res = client.put(f"/company/{created['id']}", json={"name": "HackChange"}, headers=auth_headers_user)
    assert res.status_code == 403


async def test_delete_company_success(client, auth_headers_recruiter):
    payload = {
        "name": "DeleteCo",
        "description": "remove me",
        "website": "https://example.com",
        "owner_id": 1
    }
    response = client.post("/company/", json=payload, headers=auth_headers_recruiter).json()
    created=response["data"]
    res = client.delete(f"/company/{created['id']}", headers=auth_headers_recruiter)
    assert res.status_code == 204


async def test_delete_company_not_found(client, auth_headers_recruiter):
    res = client.delete("/company/999", headers=auth_headers_recruiter)
    assert res.status_code == 404


async def test_delete_company_forbidden(client, auth_headers_recruiter, auth_headers_user):
    # Create using recruiter (owner_id = 1)
    payload = {
        "name": "FailDelete",
        "description": "cant delete",
        "website": "https://example.com",
        "owner_id": 1
    }
    created = client.post("/company/", json=payload, headers=auth_headers_recruiter).json()

    # Normal user tries deleting
    res = client.delete(f"/company/{created['id']}", headers=auth_headers_user)
    assert res.status_code == 403