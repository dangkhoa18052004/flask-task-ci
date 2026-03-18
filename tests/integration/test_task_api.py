
def test_create_task_requires_authentication(client):
    response = client.post(
        "/tasks",
        json={"title": "Learn CI", "description": "GitHub Actions"},
    )
    assert response.status_code == 401



def test_create_task_success(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Learn CI",
            "description": "GitHub Actions",
            "priority": "high",
            "due_date": "2030-01-01",
        },
    )
    assert response.status_code == 201
    assert response.get_json()["priority"] == "high"



def test_create_task_empty_title(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "", "description": "invalid"},
    )
    assert response.status_code == 400



def test_create_task_invalid_priority(client, auth_headers):
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task A", "priority": "urgent"},
    )
    assert response.status_code == 400



def test_get_task_not_found(client, auth_headers):
    response = client.get("/tasks/999", headers=auth_headers)
    assert response.status_code == 404



def test_create_and_list_tasks(client, auth_headers):
    client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 1", "description": "A", "priority": "high"},
    )
    client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 2", "description": "B", "priority": "low"},
    )
    response = client.get("/tasks", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 2



def test_get_task_detail_success(client, auth_headers):
    created = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 1", "description": "A"},
    )
    task_id = created.get_json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["id"] == task_id



def test_update_task_success(client, auth_headers):
    created = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 1", "description": "A"},
    )
    task_id = created.get_json()["id"]
    response = client.put(
        f"/tasks/{task_id}",
        headers=auth_headers,
        json={
            "title": "Task 1 updated",
            "description": "Updated",
            "priority": "low",
            "completed": True,
        },
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["title"] == "Task 1 updated"
    assert data["completed"] is True



def test_complete_task(client, auth_headers):
    created = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 2", "description": "B"},
    )
    task_id = created.get_json()["id"]
    response = client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["completed"] is True



def test_delete_task(client, auth_headers):
    created = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Task 3", "description": "C"},
    )
    task_id = created.get_json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["message"] == "Deleted successfully"



def test_user_cannot_access_other_users_task(client, auth_headers, second_auth_headers):
    created = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Private task", "description": "A"},
    )
    task_id = created.get_json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=second_auth_headers)
    assert response.status_code == 403



def test_filter_tasks_by_completed_and_priority(client, auth_headers):
    first = client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Write report", "priority": "high"},
    )
    client.post(
        "/tasks",
        headers=auth_headers,
        json={"title": "Buy food", "priority": "low"},
    )
    task_id = first.get_json()["id"]
    client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)

    completed_response = client.get("/tasks?completed=true", headers=auth_headers)
    priority_response = client.get("/tasks?priority=low", headers=auth_headers)
    search_response = client.get("/tasks?search=report", headers=auth_headers)

    assert len(completed_response.get_json()) == 1
    assert completed_response.get_json()[0]["title"] == "Write report"
    assert len(priority_response.get_json()) == 1
    assert priority_response.get_json()[0]["title"] == "Buy food"
    assert len(search_response.get_json()) == 1
    assert search_response.get_json()[0]["title"] == "Write report"
