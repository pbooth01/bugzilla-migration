"""
Bug API Tests

Tests for Bug REST API endpoints.

Migrated from:
    - Tests for bugzilla/Bugzilla/WebService/Bug.pm endpoints
"""

import pytest
from fastapi.testclient import TestClient

from main import app
from app.services.bug_service import bug_service


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_service():
    """Reset bug service state before each test."""
    # Store original state
    original_bugs = dict(bug_service._bugs)
    original_comments = dict(bug_service._comments)
    original_next_bug_id = bug_service._next_bug_id
    original_next_comment_id = bug_service._next_comment_id

    yield

    # Restore original state
    bug_service._bugs = original_bugs
    bug_service._comments = original_comments
    bug_service._next_bug_id = original_next_bug_id
    bug_service._next_comment_id = original_next_comment_id


# ============================================================================
# GET /api/v1/bugs/{bug_id} Tests
# ============================================================================

def test_get_bug_success(client):
    """
    Test getting an existing bug returns 200 with bug data.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)
    """
    response = client.get("/api/v1/bugs/1")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == 1
    assert data["summary"] == "Sample bug for testing"
    assert data["status"] == "NEW"
    assert data["product"] == "TestProduct"
    assert data["component"] == "General"
    assert data["version"] == "1.0"
    assert "creation_time" in data
    assert "last_change_time" in data


def test_get_bug_not_found(client):
    """
    Test getting a non-existent bug returns 404.

    Migrated from: bugzilla/Bugzilla/Bug.pm::check - ThrowUserError("bug_id_does_not_exist")
    """
    response = client.get("/api/v1/bugs/99999")
    assert response.status_code == 404
    assert "does not exist" in response.json()["detail"]


# ============================================================================
# POST /api/v1/bugs Tests
# ============================================================================

def test_create_bug_success(client):
    """
    Test creating a valid bug returns 201 with bug ID.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)
    """
    bug_data = {
        "product": "TestProduct",
        "component": "General",
        "summary": "New test bug",
        "version": "1.0",
        "description": "This is a test bug description",
        "severity": "normal",
        "priority": "P3"
    }

    response = client.post("/api/v1/bugs", json=bug_data)
    assert response.status_code == 201

    data = response.json()
    assert "id" in data
    assert data["id"] > 0


def test_create_bug_validation_error(client):
    """
    Test creating a bug with missing required fields returns 422.

    Migrated from: bugzilla/Bugzilla/Bug.pm::create validation
    """
    # Missing required fields (product, component, summary, version)
    bug_data = {
        "severity": "normal"
    }

    response = client.post("/api/v1/bugs", json=bug_data)
    assert response.status_code == 422


def test_create_bug_empty_summary(client):
    """
    Test creating a bug with empty summary returns 422.

    Migrated from: bugzilla/Bugzilla/Bug.pm::_check_short_desc
    """
    bug_data = {
        "product": "TestProduct",
        "component": "General",
        "summary": "   ",  # Whitespace only
        "version": "1.0"
    }

    response = client.post("/api/v1/bugs", json=bug_data)
    assert response.status_code == 422


# ============================================================================
# PUT /api/v1/bugs/{bug_id} Tests
# ============================================================================

def test_update_bug_success(client):
    """
    Test updating a bug returns 200 with changes.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)
    """
    update_data = {
        "status": "ASSIGNED",
        "assigned_to": "newdev@example.com"
    }

    response = client.put("/api/v1/bugs/1", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == 1
    assert "last_change_time" in data
    assert "changes" in data


def test_update_bug_not_found(client):
    """
    Test updating a non-existent bug returns 404.
    """
    update_data = {"status": "ASSIGNED"}

    response = client.put("/api/v1/bugs/99999", json=update_data)
    assert response.status_code == 404


def test_update_bug_with_comment(client):
    """
    Test updating a bug with a comment adds the comment.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 649
    """
    update_data = {
        "status": "ASSIGNED",
        "comment": "Taking this bug"
    }

    response = client.put("/api/v1/bugs/1", json=update_data)
    assert response.status_code == 200

    # Verify comment was added
    comments_response = client.get("/api/v1/bugs/1/comments")
    assert comments_response.status_code == 200
    comments = comments_response.json()["comments"]
    assert len(comments) >= 2  # Original + new comment
    assert any("Taking this bug" in c["text"] for c in comments)


# ============================================================================
# GET /api/v1/bugs Tests (Search)
# ============================================================================

def test_search_bugs(client):
    """
    Test searching bugs returns 200 with results.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)
    """
    response = client.get("/api/v1/bugs")
    assert response.status_code == 200

    data = response.json()
    assert "bugs" in data
    assert "total_count" in data
    assert data["total_count"] >= 1


def test_search_bugs_with_product_filter(client):
    """
    Test searching bugs with product filter returns matching bugs.
    """
    response = client.get("/api/v1/bugs?product=TestProduct")
    assert response.status_code == 200

    data = response.json()
    assert all(bug["product"] == "TestProduct" for bug in data["bugs"])


def test_search_bugs_with_summary_filter(client):
    """
    Test searching bugs with summary filter returns matching bugs.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 552
    """
    response = client.get("/api/v1/bugs?summary=Sample")
    assert response.status_code == 200

    data = response.json()
    assert data["total_count"] >= 1
    assert all("sample" in bug["summary"].lower() for bug in data["bugs"])


def test_search_bugs_pagination(client):
    """
    Test search pagination with limit and offset.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm lines 509-523
    """
    response = client.get("/api/v1/bugs?limit=1&offset=0")
    assert response.status_code == 200

    data = response.json()
    assert len(data["bugs"]) <= 1


# ============================================================================
# GET /api/v1/bugs/{bug_id}/comments Tests
# ============================================================================

def test_get_comments(client):
    """
    Test getting bug comments returns 200 with comments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)
    """
    response = client.get("/api/v1/bugs/1/comments")
    assert response.status_code == 200

    data = response.json()
    assert data["bug_id"] == 1
    assert "comments" in data
    assert len(data["comments"]) >= 1

    comment = data["comments"][0]
    assert "id" in comment
    assert "creator" in comment
    assert "creation_time" in comment
    assert "text" in comment
    assert "is_private" in comment
    assert "count" in comment


def test_get_comments_bug_not_found(client):
    """
    Test getting comments for non-existent bug returns 404.
    """
    response = client.get("/api/v1/bugs/99999/comments")
    assert response.status_code == 404


# ============================================================================
# POST /api/v1/bugs/{bug_id}/comments Tests
# ============================================================================

def test_add_comment(client):
    """
    Test adding a comment returns 201 with comment ID.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)
    """
    comment_data = {
        "comment": "This is a new comment",
        "is_private": False
    }

    response = client.post("/api/v1/bugs/1/comments", json=comment_data)
    assert response.status_code == 201

    data = response.json()
    assert "id" in data
    assert data["id"] > 0


def test_add_comment_bug_not_found(client):
    """
    Test adding a comment to non-existent bug returns 404.
    """
    comment_data = {"comment": "Test comment"}

    response = client.post("/api/v1/bugs/99999/comments", json=comment_data)
    assert response.status_code == 404


def test_add_comment_empty(client):
    """
    Test adding an empty comment returns 422.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 993 validation
    """
    comment_data = {"comment": "   "}  # Whitespace only

    response = client.post("/api/v1/bugs/1/comments", json=comment_data)
    assert response.status_code == 422


def test_add_private_comment(client):
    """
    Test adding a private comment.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1001
    """
    comment_data = {
        "comment": "This is a private comment",
        "is_private": True
    }

    response = client.post("/api/v1/bugs/1/comments", json=comment_data)
    assert response.status_code == 201

    # Verify the comment is private
    comments_response = client.get("/api/v1/bugs/1/comments")
    comments = comments_response.json()["comments"]
    private_comments = [c for c in comments if c["is_private"] and "private comment" in c["text"]]
    assert len(private_comments) >= 1

