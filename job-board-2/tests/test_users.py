
user_payload={
        
    "username": "testuser",
    "password": "testpassword",
    "email":"testuser@gmail.com",
    "role":"jobseeker"
    
    }
recruiter_payload={
    "username":"testrecruiter",
        "email":"testrecruiter@gmail.com",
        "password":"testpassword",
        "role":"recruiter"
}

login_payload_user={"email":"testuser@gmail.com",
        "password":"testpassword"}
login_payload_recruiter={"email":"testrecruiter@gmail.com",
        "password":"testpassword"}

#helper functions
async def register_user(client):
    response= await client.post("/users/",json=user_payload)
    return response

async def register_recruiter(client):
    response=await client.post("/users/",json=recruiter_payload)
    return response

async def login_user(client):
    response=await client.post("/auth/login",json=login_payload_user)
    return response

async def login_recruiter(client):
    response=await client.post("/auth/login",json=login_payload_recruiter)
    return response

#Create user test cases
async def test_create_user_success(client):
    response=await register_user(client)
    assert response.status_code==201
    body=response.json()["data"]
    assert body["username"]=="testuser"
    assert body["email"]=="testuser@gmail.com"

async def test_create_recruiter_success(client):
    response= await register_recruiter(client)
    assert response.status_code==201
    body=response.json()["data"]
    assert body["username"]=="testrecruiter"
    assert body["email"]=="testrecruiter@gmail.com"
    assert body["is_recruiter"]==True

async def test_create_user_existng_email(client):
    register_user(client)
    response=await register_user(client)
    assert response.status_code==400


#User login test cases

async def test_login_user_success(client):
    register_user(client)
    response=await login_user(client)
    assert response.status_code==200
    body=response.json()
    assert "access_token" in body

async def test_login_recruiter_success(client):
    register_recruiter(client)
    response=await login_recruiter(client)
    assert response.status_code==200
    body=response.json()
    assert "access_token" in body


async def test_login_user_incorrect_username_or_password(client):
    response=await login_user(client)
    assert response.status_code==400
    body=response.json()
    




