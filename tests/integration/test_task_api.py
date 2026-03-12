def test_create_task_success(client):
    response = client.post("/tasks", json={
        "title": "Learn CI",
        "description": "GitHub Actions"
    })
    assert response.status_code == 201

def test_create_task_empty_title(client):
    response = client.post("/tasks", json={
        "title": "",
        "description": "invalid"
    })
    assert response.status_code == 400

def test_get_task_not_found(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404

def test_create_and_list_tasks(client):
    client.post("/tasks", json={"title": "Task 1", "description": "A"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.get_json()) >= 1

def test_complete_task(client):
    created = client.post("/tasks", json={"title": "Task 2", "description": "B"})
    task_id = created.get_json()["id"]

    response = client.patch(f"/tasks/{task_id}/complete")
    assert response.status_code == 200
    assert response.get_json()["completed"] is True

def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Task 3", "description": "C"})
    task_id = created.get_json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 200