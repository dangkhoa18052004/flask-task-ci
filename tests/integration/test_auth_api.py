def test_register_success(client):
    response = client.post("/register", json={
        "username": "alice",
        "password": "123456"
    })
    assert response.status_code == 201

def test_register_duplicate_username(client):
    client.post("/register", json={"username": "alice", "password": "123456"})
    response = client.post("/register", json={"username": "alice", "password": "654321"})
    assert response.status_code == 400

def test_login_success(client):
    client.post("/register", json={"username": "bob", "password": "123456"})
    response = client.post("/login", json={"username": "bob", "password": "123456"})
    assert response.status_code == 200

def test_login_wrong_password(client):
    client.post("/register", json={"username": "bob", "password": "123456"})
    response = client.post("/login", json={"username": "bob", "password": "000000"})
    assert response.status_code == 401