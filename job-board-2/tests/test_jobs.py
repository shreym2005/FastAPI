
async def create_company_for_recruiter(client, auth_headers_recruiter):
    company_payload = {
        "name": "RecruiterCo",
        "description": "Testing company",
        "website": "https://company.com",
        "owner_id": 1
    }
    res = client.post("/company/", json=company_payload, headers=auth_headers_recruiter)
    return res.json()



#  CREATE JOB

async def test_create_job_success(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    job_payload = {
        "title": "Backend Developer",
        "description": "Python + FastAPI",
        "location": "Remote",
        "salary": 60000,
        "company_id": company["id"],
        "tags": ["Python", "Remote"]
    }

    res = client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter)
    assert res.status_code == 201
    data = res.json()

    assert data["title"] == "Backend Developer"
    assert len(data["tags"]) == 2


async def test_create_job_not_company_owner_forbidden(client, auth_headers_recruiter, auth_headers_user):
    # Recruiter creates company
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    # Normal user tries to create job
    job_data = {
        "title": "Frontend Dev",
        "description": "React",
        "location": "Remote",
        "salary": 40000,
        "company_id": company["id"],
        "tags": ["React"]
    }

    res = client.post("/jobs/", json=job_data, headers=auth_headers_user)
    assert res.status_code == 403


async def test_create_job_invalid_company_id(client, auth_headers_recruiter):
    payload = {
        "title": "Random Job",
        "description": "test",
        "location": "Hybrid",
        "salary": 10000,
        "company_id": 999,
        "tags": None
    }

    res = client.post("/jobs/", json=payload, headers=auth_headers_recruiter)
    assert res.status_code == 403


#  UPDATE JOB

async def test_update_job_success(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    # Create job
    job_payload = {
        "title": "Junior Dev",
        "description": "entry level",
        "location": "Remote",
        "salary": 30000,
        "company_id": company["id"],
        "tags": []
    }
    created = client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter).json()

    # Update
    update_payload = {"title": "Updated Junior Dev"}

    res = client.put(f"/jobs/{created['id']}", json=update_payload, headers=auth_headers_recruiter)
    assert res.status_code == 200
    assert res.json()["title"] == "Updated Junior Dev"


async def test_update_job_forbidden(client, auth_headers_recruiter, auth_headers_user):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    job_payload = {
        "title": "Locked Job",
        "description": "restricted",
        "location": "Remote",
        "salary": 12345,
        "company_id": company["id"],
        "tags": []
    }
    created = client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter).json()

    # User  updating
    res = client.put(f"/jobs/{created['id']}", json={"title": "Hack!"}, headers=auth_headers_user)
    assert res.status_code == 403


async def test_update_job_not_found(client, auth_headers_recruiter):
    res = client.put("/jobs/999", json={"title": "Nothing"}, headers=auth_headers_recruiter)
    assert res.status_code == 404


#  DELETE JOB

async def test_delete_job_success(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    job_payload = {
        "title": "DeleteMe",
        "description": "x",
        "location": "Remote",
        "salary": 20000,
        "company_id": company["id"],
        "tags": []
    }
    created = client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter).json()

    res = client.delete(f"/jobs/{created['id']}", headers=auth_headers_recruiter)
    assert res.status_code == 204


async def test_delete_job_forbidden(client, auth_headers_recruiter, auth_headers_user):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    job_payload = {
        "title": "DontDelete",
        "description": "test",
        "location": "Remote",
        "salary": 10000,
        "company_id": company["id"],
        "tags": []
    }
    created = client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter).json()

    res = client.delete(f"/jobs/{created['id']}", headers=auth_headers_user)
    assert res.status_code == 403


async def test_delete_job_not_found(client, auth_headers_recruiter):
    res = client.delete("/jobs/999", headers=auth_headers_recruiter)
    assert res.status_code == 404


#  GET JOBS LIST + FILTERS
async def test_get_jobs_list(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    for i in range(3):
        payload = {
            "title": f"Job{i}",
            "description": "desc",
            "location": "Remote",
            "salary": 40000 + i,
            "company_id": company["id"],
            "tags": []
        }
        client.post("/jobs/", json=payload, headers=auth_headers_recruiter)

    res = client.get("/jobs/")
    assert res.status_code == 200
    assert len(res.json()) == 3


async def test_get_jobs_filter_by_salary(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    payload1 = {
        "title": "HighPay",
        "description": "x",
        "location": "Remote",
        "salary": 100000,
        "company_id": company["id"],
        "tags": []
    }
    payload2 = {
        "title": "LowPay",
        "description": "x",
        "location": "Remote",
        "salary": 20000,
        "company_id": company["id"],
        "tags": []
    }

    client.post("/jobs/", json=payload1, headers=auth_headers_recruiter)
    client.post("/jobs/", json=payload2, headers=auth_headers_recruiter)

    res = client.get("/jobs/?salary_min=50000")
    data = res.json()

    assert len(data) == 1
    assert data[0]["title"] == "HighPay"



#  GET JOBS BY TAG

async def test_get_jobs_by_tag(client, auth_headers_recruiter):
    company = create_company_for_recruiter(client, auth_headers_recruiter)

    job_payload = {
        "title": "TaggedJob",
        "description": "x",
        "location": "Remote",
        "salary": 99999,
        "company_id": company["id"],
        "tags": ["Python"]
    }

    client.post("/jobs/", json=job_payload, headers=auth_headers_recruiter)

    res = client.get("/jobs/Python")
    assert res.status_code == 200
    data = res.json()

    assert len(data) == 1

    assert data[0]["title"] == "TaggedJob"
