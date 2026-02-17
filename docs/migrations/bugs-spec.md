# Migration Spec: Bugs Feature

**Date**: 2026-02-17  
**Author**: Migration Agent  
**Status**: In Progress  
**Priority**: High

---

## 1. Overview

### 1.1 Feature Description
Migration of Bugzilla's core bug management functionality to FastAPI. This includes creating, reading, updating, and searching bugs, along with comments, history, and attachments.

### 1.2 Migration Goals
- Implement RESTful API endpoints for bug operations
- Create type-safe Pydantic models for request/response validation
- Maintain compatibility with existing Bugzilla API contract where possible
- Implement comprehensive error handling

### 1.3 Success Criteria
- [ ] All 8 core bug endpoints implemented
- [ ] Full Pydantic model coverage
- [ ] Unit tests with >80% coverage
- [ ] Source traceability comments in all code

---

## 2. Original Bugzilla Implementation

### 2.1 Source Code Location
- **Main Module**: `bugzilla/Bugzilla/Bug.pm`
- **WebService**: `bugzilla/Bugzilla/WebService/Bug.pm`
- **REST Resources**: `bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm`
- **Comment**: `bugzilla/Bugzilla/Comment.pm`
- **Attachment**: `bugzilla/Bugzilla/Attachment.pm`

### 2.2 Current API Contract

#### GET /bug/{id} - Get Bug
- **Params**: `ids` (array of bug IDs or aliases)
- **Returns**: `{bugs: [Bug], faults: []}`
- **Source**: WebService/Bug.pm:get (lines 390-431)

#### GET /bug - Search Bugs
- **Params**: Various search criteria (product, component, status, etc.)
- **Returns**: `{bugs: [Bug]}`
- **Source**: WebService/Bug.pm:search (lines 491-601)

#### POST /bug - Create Bug
- **Required Params**: product, component, summary, version
- **Optional Params**: status, priority, severity, assigned_to, cc, etc.
- **Returns**: `{id: int}`
- **Source**: WebService/Bug.pm:create (lines 730-758)

#### PUT /bug/{id} - Update Bug
- **Params**: ids, and fields to update
- **Returns**: `{bugs: [{id, last_change_time, changes}]}`
- **Source**: WebService/Bug.pm:update (lines 630-728)

#### GET /bug/{id}/comment - Get Comments
- **Params**: ids or comment_ids, optional new_since
- **Returns**: `{bugs: {id: {comments: []}}, comments: {}}`
- **Source**: WebService/Bug.pm:comments (lines 287-344)

#### POST /bug/{id}/comment - Add Comment
- **Required Params**: id, comment
- **Optional Params**: is_private, work_time
- **Returns**: `{id: int}` (comment id)
- **Source**: WebService/Bug.pm:add_comment (lines 985-1015)

#### GET /bug/{id}/history - Get History
- **Params**: ids, optional new_since
- **Returns**: `{bugs: [{id, alias, history: []}]}`
- **Source**: WebService/Bug.pm:history (lines 436-489)

#### GET /bug/{id}/attachment - Get Attachments
- **Params**: ids or attachment_ids
- **Returns**: `{bugs: {id: []}, attachments: {}}`
- **Source**: WebService/Bug.pm:attachments (lines 1060-1093)

---

## 3. FastAPI Implementation Design

### 3.1 File Structure

```
fastapi-demo/app/
├── models/
│   └── bugs.py          # All bug-related Pydantic models
├── routes/
│   └── bugs.py          # Bug API route handlers
├── services/
│   └── bugs_service.py  # Bug business logic
```

### 3.2 Endpoint Design

| Method | Path | Handler | Response Model |
|--------|------|---------|----------------|
| GET | `/api/v1/bugs/{bug_id}` | `get_bug` | `BugGetResponse` |
| GET | `/api/v1/bugs` | `search_bugs` | `BugSearchResponse` |
| POST | `/api/v1/bugs` | `create_bug` | `BugCreateResponse` |
| PUT | `/api/v1/bugs/{bug_id}` | `update_bug` | `BugUpdateResponse` |
| GET | `/api/v1/bugs/{bug_id}/comments` | `get_comments` | `CommentListResponse` |
| POST | `/api/v1/bugs/{bug_id}/comments` | `add_comment` | `CommentCreateResponse` |
| GET | `/api/v1/bugs/{bug_id}/history` | `get_history` | `HistoryResponse` |
| GET | `/api/v1/bugs/{bug_id}/attachments` | `get_attachments` | `AttachmentListResponse` |

### 3.3 Data Models

#### Core Enums
```python
class BugStatus(str, Enum):
    """Bug status values. Migrated from: bugzilla/Bugzilla/Status.pm"""
    UNCONFIRMED = "UNCONFIRMED"
    CONFIRMED = "CONFIRMED"
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"

class Resolution(str, Enum):
    """Bug resolution values. Migrated from: bugzilla/Bugzilla/Bug.pm"""
    NONE = ""
    FIXED = "FIXED"
    INVALID = "INVALID"
    WONTFIX = "WONTFIX"
    DUPLICATE = "DUPLICATE"
    WORKSFORME = "WORKSFORME"

class Priority(str, Enum):
    """Bug priority values."""
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"

class Severity(str, Enum):
    """Bug severity values."""
    BLOCKER = "blocker"
    CRITICAL = "critical"
    MAJOR = "major"
    NORMAL = "normal"
    MINOR = "minor"
    TRIVIAL = "trivial"
    ENHANCEMENT = "enhancement"
```

#### Bug Model
```python
class Bug(BaseModel):
    """
    Bug data model.
    Migrated from: bugzilla/Bugzilla/Bug.pm
    DB table: bugs
    """
    id: int = Field(..., description="Bug ID (bugs.bug_id)")
    summary: str = Field(..., description="Bug summary (bugs.short_desc)")
    status: BugStatus = Field(..., description="Bug status")
    resolution: Resolution = Field(Resolution.NONE, description="Resolution")
    product: str = Field(..., description="Product name")
    component: str = Field(..., description="Component name")
    version: str = Field(..., description="Version")
    severity: Severity = Field(Severity.NORMAL, description="Severity")
    priority: Priority = Field(Priority.P3, description="Priority")
    creator: str = Field(..., description="Reporter email")
    assigned_to: str = Field(..., description="Assignee email")
    creation_time: datetime = Field(..., description="Creation timestamp")
    last_change_time: datetime = Field(..., description="Last modification")
    # ... additional fields
```

#### Request/Response Models
See implementation in `fastapi-demo/app/models/bugs.py`

---

## 4. Migration Considerations

### 4.1 Field Name Mappings
Following Bugzilla's FIELD_MAP pattern:
- `summary` → `short_desc`
- `status` → `bug_status`
- `severity` → `bug_severity`
- `platform` → `rep_platform`
- `creator` → `reporter`
- `creation_time` → `creation_ts`
- `last_change_time` → `delta_ts`

### 4.2 Breaking Changes
- None - API maintains same contract

### 4.3 Security Considerations
- Authentication required for create/update operations
- Authorization checks for bug visibility
- Private comment/attachment filtering

---

## 5. Testing Strategy

### 5.1 Unit Tests
- Test all Pydantic model validations
- Test service layer business logic
- Test error handling

### 5.2 Integration Tests
- Test full endpoint flows
- Test authentication/authorization
- Test edge cases

### 5.3 Test Cases
| Test Case | Description | Status |
|-----------|-------------|--------|
| TC1 | Get existing bug | ❌ |
| TC2 | Get non-existent bug (404) | ❌ |
| TC3 | Search bugs with filters | ❌ |
| TC4 | Create bug with valid data | ❌ |
| TC5 | Create bug missing required fields | ❌ |
| TC6 | Update bug fields | ❌ |
| TC7 | Get bug comments | ❌ |
| TC8 | Add comment to bug | ❌ |
| TC9 | Get bug history | ❌ |
| TC10 | Get bug attachments | ❌ |

---

## 6. Implementation Checklist

- [ ] Pydantic models defined
- [ ] Route handlers implemented
- [ ] Service layer implemented
- [ ] Unit tests written
- [ ] Integration tests written
- [ ] Documentation updated
- [ ] OpenAPI schema validated
- [ ] Source traceability comments added
- [ ] Code review completed

