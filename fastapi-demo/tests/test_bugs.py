"""
Bug API Tests - Unit tests for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/WebService/Bug.pm (test coverage for all handlers)

Tests the following endpoints:
    - GET /api/v1/bugs/{bug_id}
    - GET /api/v1/bugs
    - POST /api/v1/bugs
    - PUT /api/v1/bugs/{bug_id}
    - GET /api/v1/bugs/{bug_id}/comments
    - POST /api/v1/bugs/{bug_id}/comments
    - GET /api/v1/bugs/{bug_id}/history
    - GET /api/v1/bugs/{bug_id}/attachments
"""

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestGetBug:
    """
    Tests for GET /api/v1/bugs/{bug_id}.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)
    """

    def test_get_existing_bug(self, client: TestClient):
        """Test retrieving an existing bug."""
        response = client.get("/api/v1/bugs/1")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert len(data["bugs"]) == 1

        bug = data["bugs"][0]
        assert bug["id"] == 1
        assert "summary" in bug
        assert "status" in bug
        assert "product" in bug
        assert "component" in bug

    def test_get_nonexistent_bug(self, client: TestClient):
        """Test retrieving a non-existent bug returns 404."""
        response = client.get("/api/v1/bugs/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestSearchBugs:
    """
    Tests for GET /api/v1/bugs.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)
    """

    def test_search_all_bugs(self, client: TestClient):
        """Test searching all bugs without filters."""
        response = client.get("/api/v1/bugs")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert isinstance(data["bugs"], list)

    def test_search_by_product(self, client: TestClient):
        """Test searching bugs by product."""
        response = client.get("/api/v1/bugs?product=TestProduct")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data

    def test_search_by_status(self, client: TestClient):
        """Test searching bugs by status."""
        response = client.get("/api/v1/bugs?status=NEW")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data

    def test_search_with_pagination(self, client: TestClient):
        """Test searching bugs with pagination."""
        response = client.get("/api/v1/bugs?limit=10&offset=0")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data


class TestCreateBug:
    """
    Tests for POST /api/v1/bugs.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)
    """

    def test_create_bug_success(self, client: TestClient):
        """Test creating a bug with valid data."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Test bug created by unit test",
            "version": "1.0",
            "description": "This is a test bug description.",
            "severity": "normal",
            "priority": "P3"
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 201

        data = response.json()
        assert "id" in data
        assert data["id"] > 0

    def test_create_bug_missing_required_fields(self, client: TestClient):
        """Test creating a bug with missing required fields."""
        bug_data = {
            "product": "TestProduct"
            # Missing component, summary, version
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422  # Validation error

    def test_create_bug_empty_summary(self, client: TestClient):
        """Test creating a bug with empty summary."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "   ",  # Whitespace only
            "version": "1.0"
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422  # Validation error

    def test_create_bug_invalid_alias(self, client: TestClient):
        """Test creating a bug with invalid alias."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Test bug",
            "version": "1.0",
            "alias": ["invalid alias with spaces"]  # Invalid
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422  # Validation error


class TestUpdateBug:
    """
    Tests for PUT /api/v1/bugs/{bug_id}.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)
    """

    def test_update_bug_status(self, client: TestClient):
        """Test updating bug status."""
        update_data = {
            "status": "ASSIGNED",
            "comment": "Taking this bug"
        }
        response = client.put("/api/v1/bugs/1", json=update_data)
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert len(data["bugs"]) == 1
        assert data["bugs"][0]["id"] == 1

    def test_update_nonexistent_bug(self, client: TestClient):
        """Test updating a non-existent bug returns 404."""
        update_data = {"status": "ASSIGNED"}
        response = client.put("/api/v1/bugs/99999", json=update_data)
        assert response.status_code == 404

    def test_update_bug_assignee(self, client: TestClient):
        """Test updating bug assignee."""
        update_data = {
            "assigned_to": "newdev@example.com"
        }
        response = client.put("/api/v1/bugs/1", json=update_data)
        assert response.status_code == 200


class TestGetComments:
    """
    Tests for GET /api/v1/bugs/{bug_id}/comments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)
    """

    def test_get_comments_success(self, client: TestClient):
        """Test getting comments for a bug."""
        response = client.get("/api/v1/bugs/1/comments")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert "comments" in data

    def test_get_comments_nonexistent_bug(self, client: TestClient):
        """Test getting comments for non-existent bug."""
        response = client.get("/api/v1/bugs/99999/comments")
        assert response.status_code == 404


class TestAddComment:
    """
    Tests for POST /api/v1/bugs/{bug_id}/comments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)
    """

    def test_add_comment_success(self, client: TestClient):
        """Test adding a comment to a bug."""
        comment_data = {
            "comment": "This is a test comment."
        }
        response = client.post("/api/v1/bugs/1/comments", json=comment_data)
        assert response.status_code == 201

        data = response.json()
        assert "id" in data
        assert data["id"] > 0

    def test_add_comment_empty(self, client: TestClient):
        """Test adding empty comment fails."""
        comment_data = {
            "comment": "   "  # Whitespace only
        }
        response = client.post("/api/v1/bugs/1/comments", json=comment_data)
        assert response.status_code == 422

    def test_add_comment_nonexistent_bug(self, client: TestClient):
        """Test adding comment to non-existent bug."""
        comment_data = {"comment": "Test comment"}
        response = client.post("/api/v1/bugs/99999/comments", json=comment_data)
        assert response.status_code == 404

    def test_add_private_comment(self, client: TestClient):
        """Test adding a private comment."""
        comment_data = {
            "comment": "This is a private comment.",
            "is_private": True
        }
        response = client.post("/api/v1/bugs/1/comments", json=comment_data)
        assert response.status_code == 201


class TestGetHistory:
    """
    Tests for GET /api/v1/bugs/{bug_id}/history.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::history (lines 436-489)
    """

    def test_get_history_success(self, client: TestClient):
        """Test getting history for a bug."""
        response = client.get("/api/v1/bugs/1/history")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert len(data["bugs"]) == 1
        assert "history" in data["bugs"][0]

    def test_get_history_nonexistent_bug(self, client: TestClient):
        """Test getting history for non-existent bug."""
        response = client.get("/api/v1/bugs/99999/history")
        assert response.status_code == 404


class TestGetAttachments:
    """
    Tests for GET /api/v1/bugs/{bug_id}/attachments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::attachments (lines 1060-1093)
    """

    def test_get_attachments_success(self, client: TestClient):
        """Test getting attachments for a bug."""
        response = client.get("/api/v1/bugs/1/attachments")
        assert response.status_code == 200

        data = response.json()
        assert "bugs" in data
        assert "attachments" in data

    def test_get_attachments_nonexistent_bug(self, client: TestClient):
        """Test getting attachments for non-existent bug."""
        response = client.get("/api/v1/bugs/99999/attachments")
        assert response.status_code == 404


class TestPydanticModels:
    """
    Tests for Pydantic model validation.

    Migrated from: bugzilla/Bugzilla/Bug.pm validators
    """

    def test_alias_too_long(self, client: TestClient):
        """Test alias max length validation (40 chars)."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Test bug",
            "version": "1.0",
            "alias": ["a" * 41]  # Too long
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422

    def test_alias_numeric_only(self, client: TestClient):
        """Test alias cannot be numeric only."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Test bug",
            "version": "1.0",
            "alias": ["12345"]  # Numeric only
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422

    def test_valid_alias(self, client: TestClient):
        """Test valid alias passes validation."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Test bug with alias",
            "version": "1.0",
            "alias": ["BUG-123"]  # Valid
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 201

