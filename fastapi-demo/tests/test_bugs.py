"""
Bug API Tests

Tests for Bug REST API endpoints.

Migrated from: bugzilla/t/webservice_bug.t (conceptual)
"""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


class TestGetBug:
    """Tests for GET /api/v1/bugs/{bug_id}"""
    
    def test_get_existing_bug(self):
        """Test getting an existing bug returns 200 and bug details."""
        response = client.get("/api/v1/bugs/1")
        assert response.status_code == 200
        data = response.json()
        assert "bug" in data
        assert data["bug"]["id"] == 1
        assert data["bug"]["summary"] == "Sample bug for testing"
        assert data["bug"]["status"] == "CONFIRMED"
        assert data["bug"]["product"] == "TestProduct"
    
    def test_get_nonexistent_bug(self):
        """Test getting a non-existent bug returns 404."""
        response = client.get("/api/v1/bugs/99999")
        assert response.status_code == 404
        assert "does not exist" in response.json()["detail"]


class TestSearchBugs:
    """Tests for GET /api/v1/bugs"""
    
    def test_search_all_bugs(self):
        """Test searching without filters returns all bugs."""
        response = client.get("/api/v1/bugs")
        assert response.status_code == 200
        data = response.json()
        assert "bugs" in data
        assert "total" in data
        assert data["total"] >= 1
    
    def test_search_by_product(self):
        """Test searching by product filters results."""
        response = client.get("/api/v1/bugs?product=TestProduct")
        assert response.status_code == 200
        data = response.json()
        assert all(bug["product"] == "TestProduct" for bug in data["bugs"])
    
    def test_search_no_results(self):
        """Test searching with no matches returns empty list."""
        response = client.get("/api/v1/bugs?product=NonExistent")
        assert response.status_code == 200
        data = response.json()
        assert data["bugs"] == []
        assert data["total"] == 0


class TestCreateBug:
    """Tests for POST /api/v1/bugs"""
    
    def test_create_bug_minimal(self):
        """Test creating a bug with minimal required fields."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "New test bug",
            "version": "1.0"
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["id"] > 0
    
    def test_create_bug_full(self):
        """Test creating a bug with all fields."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Full test bug",
            "version": "1.0",
            "severity": "major",
            "priority": "P2",
            "description": "Detailed description here",
            "cc": ["user1@example.com", "user2@example.com"]
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 201
    
    def test_create_bug_missing_required(self):
        """Test creating bug without required fields returns 422."""
        bug_data = {"summary": "Missing product"}
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422
    
    def test_create_bug_empty_summary(self):
        """Test creating bug with empty summary fails validation."""
        bug_data = {
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "   ",  # Whitespace only
            "version": "1.0"
        }
        response = client.post("/api/v1/bugs", json=bug_data)
        assert response.status_code == 422


class TestUpdateBug:
    """Tests for PUT /api/v1/bugs/{bug_id}"""
    
    def test_update_bug_status(self):
        """Test updating bug status."""
        # First create a bug
        create_response = client.post("/api/v1/bugs", json={
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Bug to update",
            "version": "1.0"
        })
        bug_id = create_response.json()["id"]
        
        # Update status
        update_data = {"status": "IN_PROGRESS"}
        response = client.put(f"/api/v1/bugs/{bug_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == bug_id
        assert "changes" in data
        assert "status" in data["changes"]
    
    def test_update_nonexistent_bug(self):
        """Test updating non-existent bug returns 404."""
        response = client.put("/api/v1/bugs/99999", json={"summary": "New"})
        assert response.status_code == 404
    
    def test_resolve_bug_with_resolution(self):
        """Test resolving a bug with resolution."""
        # Create a bug
        create_response = client.post("/api/v1/bugs", json={
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Bug to resolve",
            "version": "1.0"
        })
        bug_id = create_response.json()["id"]
        
        # Resolve with comment
        update_data = {
            "status": "RESOLVED",
            "resolution": "FIXED",
            "comment": "Fixed in latest version"
        }
        response = client.put(f"/api/v1/bugs/{bug_id}", json=update_data)
        assert response.status_code == 200


class TestComments:
    """Tests for /api/v1/bugs/{bug_id}/comments endpoints"""

    def test_get_comments(self):
        """Test getting comments for a bug."""
        response = client.get("/api/v1/bugs/1/comments")
        assert response.status_code == 200
        data = response.json()
        assert "comments" in data
        assert len(data["comments"]) >= 1
        assert data["comments"][0]["bug_id"] == 1

    def test_get_comments_nonexistent_bug(self):
        """Test getting comments for non-existent bug returns 404."""
        response = client.get("/api/v1/bugs/99999/comments")
        assert response.status_code == 404

    def test_add_comment(self):
        """Test adding a comment to a bug."""
        comment_data = {"text": "This is a test comment", "is_private": False}
        response = client.post("/api/v1/bugs/1/comments", json=comment_data)
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["id"] > 0

    def test_add_comment_empty_text(self):
        """Test adding comment with empty text fails."""
        comment_data = {"text": "   ", "is_private": False}
        response = client.post("/api/v1/bugs/1/comments", json=comment_data)
        assert response.status_code == 422

    def test_add_comment_nonexistent_bug(self):
        """Test adding comment to non-existent bug returns 404."""
        comment_data = {"text": "Test comment", "is_private": False}
        response = client.post("/api/v1/bugs/99999/comments", json=comment_data)
        assert response.status_code == 404


class TestHistory:
    """Tests for GET /api/v1/bugs/{bug_id}/history"""

    def test_get_history(self):
        """Test getting bug history."""
        response = client.get("/api/v1/bugs/1/history")
        assert response.status_code == 200
        data = response.json()
        assert "bug_id" in data
        assert data["bug_id"] == 1
        assert "history" in data
        assert "alias" in data

    def test_get_history_nonexistent_bug(self):
        """Test getting history for non-existent bug returns 404."""
        response = client.get("/api/v1/bugs/99999/history")
        assert response.status_code == 404

    def test_history_after_update(self):
        """Test that history is recorded after bug update."""
        # Create a bug
        create_response = client.post("/api/v1/bugs", json={
            "product": "TestProduct",
            "component": "TestComponent",
            "summary": "Bug for history test",
            "version": "1.0"
        })
        bug_id = create_response.json()["id"]

        # Update the bug
        client.put(f"/api/v1/bugs/{bug_id}", json={"priority": "P1"})

        # Check history
        response = client.get(f"/api/v1/bugs/{bug_id}/history")
        assert response.status_code == 200
        data = response.json()
        assert len(data["history"]) >= 1
        # Verify the change is recorded
        changes = data["history"][0]["changes"]
        assert any(c["field_name"] == "priority" for c in changes)
