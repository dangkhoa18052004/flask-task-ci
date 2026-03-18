
def test_register_success(client):
    response = client.post(
        "/register",
        json={"username": "alice", "password": "123456"},
    )
    assert response.status_code == 201
    assert response.get_json()["username"] == "alice"



def test_register_duplicate_username(client):
    client.post("/register", json={"username": "alice", "password": "123456"})
    response = client.post("/register", json={"username": "alice", "password": "654321"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "Username already exists"



def test_register_short_password(client):
    response = client.post("/register", json={"username": "alice", "password": "123"})
    assert response.status_code == 400



def test_login_success_returns_token(client):
    client.post("/register", json={"username": "bob", "password": "123456"})
    response = client.post("/login", json={"username": "bob", "password": "123456"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["token"]
    assert data["user"]["username"] == "bob"



def test_login_wrong_password(client):
    client.post("/register", json={"username": "bob", "password": "123456"})
    response = client.post("/login", json={"username": "bob", "password": "000000"})
    assert response.status_code == 401
    assert response.get_json()["error"] == "Wrong password"



def test_login_user_not_found(client):
    response = client.post("/login", json={"username": "ghost", "password": "123456"})
    assert response.status_code == 401
