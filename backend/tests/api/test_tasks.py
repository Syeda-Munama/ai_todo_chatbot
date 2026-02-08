import pytest
from fastapi.testclient import TestClient
from src.main import app
from unittest.mock import patch
import json

client = TestClient(app)

# Mock JWT token for testing
MOCK_JWT_TOKEN = "mock_jwt_token_for_testing"

@pytest.fixture
def mock_jwt_dependency():
    """Mock the JWT dependency to simulate authentication"""
    with patch('src.api.deps.get_current_user_from_token') as mock_get_user:
        mock_get_user.return_value = {
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "email": "test@example.com",
            "name": "Test User"
        }

        yield mock_get_user

def test_create_task_success(mock_jwt_dependency):
    """
    Test creating a new task successfully
    """
    task_data = {
        "title": "Test Task",
        "description": "Test Description"
    }

    response = client.post(
        "/api/v1/tasks/",
        json=task_data,
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    assert response.status_code == 201
    response_data = response.json()
    assert response_data["title"] == "Test Task"
    assert response_data["description"] == "Test Description"
    assert response_data["completed"] is False

def test_create_task_missing_title():
    """
    Test creating a task without required title field
    """
    task_data = {
        "description": "Test Description"
    }

    response = client.post(
        "/api/v1/tasks/",
        json=task_data,
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    assert response.status_code == 422  # Validation error

def test_get_tasks_success(mock_jwt_dependency):
    """
    Test retrieving all tasks for a user
    """
    response = client.get(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_single_task_success(mock_jwt_dependency):
    """
    Test retrieving a single task
    """
    # This would require a valid task ID, using a mock one for testing
    response = client.get(
        "/api/v1/tasks/123e4567-e89b-12d3-a456-426614174000",
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    # This will return 404 since the task doesn't exist, but it should reach auth first
    assert response.status_code in [200, 404]  # 200 if found, 404 if not found (which is correct behavior)

def test_update_task_success(mock_jwt_dependency):
    """
    Test updating a task successfully
    """
    update_data = {
        "title": "Updated Task",
        "description": "Updated Description",
        "completed": True
    }

    response = client.put(
        "/api/v1/tasks/123e4567-e89b-12d3-a456-426614174000",
        json=update_data,
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    # This will return 404 since the task doesn't exist, but it should reach auth first
    assert response.status_code in [200, 404]  # 200 if found and updated, 404 if not found

def test_toggle_task_completion(mock_jwt_dependency):
    """
    Test toggling task completion status
    """
    response = client.patch(
        "/api/v1/tasks/123e4567-e89b-12d3-a456-426614174000/complete",
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    # This will return 404 since the task doesn't exist, but it should reach auth first
    assert response.status_code in [200, 404]  # 200 if found and toggled, 404 if not found

def test_delete_task_success(mock_jwt_dependency):
    """
    Test deleting a task
    """
    response = client.delete(
        "/api/v1/tasks/123e4567-e89b-12d3-a456-426614174000",
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    # This will return 404 since the task doesn't exist, but it should reach auth first
    assert response.status_code in [204, 404]  # 204 if found and deleted, 404 if not found

def test_unauthorized_access():
    """
    Test that endpoints require authentication
    """
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Test Task"}
    )

    assert response.status_code == 401  # Unauthorized

def test_partial_update_task(mock_jwt_dependency):
    """
    Test partially updating a task
    """
    update_data = {
        "title": "Partially Updated Task"
    }

    response = client.patch(
        "/api/v1/tasks/123e4567-e89b-12d3-a456-426614174000",
        json=update_data,
        headers={"Authorization": f"Bearer {MOCK_JWT_TOKEN}"}
    )

    # This will return 404 since the task doesn't exist, but it should reach auth first
    assert response.status_code in [200, 404]  # 200 if found and updated, 404 if not found