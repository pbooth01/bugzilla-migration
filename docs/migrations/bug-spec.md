# Migration Spec: Bug API

**Date**: 2026-02-17  
**Author**: Augment Agent  
**Status**: In Progress  
**Priority**: High

---

## 1. Overview

### 1.1 Feature Description
Migrate the Bugzilla Bug REST API to FastAPI, providing endpoints for creating, reading, updating, and searching bugs, as well as managing bug comments.

### 1.2 Migration Goals
- Implement core bug CRUD operations
- Implement bug comments functionality
- Maintain API compatibility where practical
- Use modern Python patterns (async/await, type hints)
- Add comprehensive validation using Pydantic

### 1.3 Success Criteria
- [ ] GET /bugs/{id} returns bug details
- [ ] POST /bugs creates a new bug
- [ ] PUT /bugs/{id} updates an existing bug
- [ ] GET /bugs searches/lists bugs
- [ ] GET /bugs/{id}/comments returns bug comments
- [ ] POST /bugs/{id}/comments adds a comment
- [ ] All endpoints have proper validation
- [ ] Tests cover happy path and error cases

---

## 2. Original Bugzilla Implementation

### 2.1 Source Code Location
- **Core Module**: `bugzilla/Bugzilla/Bug.pm`
- **WebService**: `bugzilla/Bugzilla/WebService/Bug.pm`
- **REST Resources**: `bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm`

### 2.2 Current API Contract

See `docs/migrations/bug-analysis.md` for complete analysis.

---

## 3. FastAPI Implementation Design

### 3.1 Endpoint Design

| FastAPI Endpoint | HTTP Method | Description | Status Code |
|------------------|-------------|-------------|-------------|
| `/api/v1/bugs/{bug_id}` | GET | Get bug by ID | 200 |
| `/api/v1/bugs` | POST | Create a new bug | 201 |
| `/api/v1/bugs/{bug_id}` | PUT | Update a bug | 200 |
| `/api/v1/bugs` | GET | Search/list bugs | 200 |
| `/api/v1/bugs/{bug_id}/comments` | GET | Get bug comments | 200 |
| `/api/v1/bugs/{bug_id}/comments` | POST | Add a comment | 201 |

### 3.2 Data Models

#### Enums
```python
class BugStatus(str, Enum):
    UNCONFIRMED = "UNCONFIRMED"
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    REOPENED = "REOPENED"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"

class BugResolution(str, Enum):
    FIXED = "FIXED"
    INVALID = "INVALID"
    WONTFIX = "WONTFIX"
    DUPLICATE = "DUPLICATE"
    WORKSFORME = "WORKSFORME"
    INCOMPLETE = "INCOMPLETE"

class BugPriority(str, Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"

class BugSeverity(str, Enum):
    BLOCKER = "blocker"
    CRITICAL = "critical"
    MAJOR = "major"
    NORMAL = "normal"
    MINOR = "minor"
    TRIVIAL = "trivial"
    ENHANCEMENT = "enhancement"
```

#### Request Models
```python
class BugCreate(BaseModel):
    product: str = Field(..., description="Product name")
    component: str = Field(..., description="Component name")
    summary: str = Field(..., min_length=1, max_length=255)
    version: str = Field(..., description="Product version")
    description: str | None = Field(None, description="Initial description/comment")
    severity: BugSeverity = Field(default=BugSeverity.NORMAL)
    priority: BugPriority = Field(default=BugPriority.P3)
    assigned_to: str | None = Field(None, description="Assignee email")
    cc: list[str] = Field(default_factory=list, description="CC list")
    # ... additional fields

class BugUpdate(BaseModel):
    summary: str | None = Field(None, max_length=255)
    status: BugStatus | None = None
    resolution: BugResolution | None = None
    priority: BugPriority | None = None
    severity: BugSeverity | None = None
    assigned_to: str | None = None
    # ... additional fields

class CommentCreate(BaseModel):
    comment: str = Field(..., min_length=1)
    is_private: bool = Field(default=False)
```

#### Response Models
```python
class UserInfo(BaseModel):
    id: int
    name: str
    email: str

class BugResponse(BaseModel):
    id: int
    summary: str
    status: BugStatus
    resolution: BugResolution | None
    product: str
    component: str
    version: str
    priority: BugPriority
    severity: BugSeverity
    assigned_to: str
    creator: str
    creation_time: datetime
    last_change_time: datetime
    is_confirmed: bool
    is_open: bool
    cc: list[str]
    # ... additional fields

class CommentResponse(BaseModel):
    id: int
    bug_id: int
    creator: str
    creation_time: datetime
    text: str
    is_private: bool
    count: int
```

### 3.3 Service Layer

```python
class BugService:
    async def get_bug(self, bug_id: int) -> BugResponse: ...
    async def create_bug(self, data: BugCreate, user: str) -> int: ...
    async def update_bug(self, bug_id: int, data: BugUpdate) -> BugResponse: ...
    async def search_bugs(self, params: BugSearchParams) -> list[BugResponse]: ...
    async def get_comments(self, bug_id: int) -> list[CommentResponse]: ...
    async def add_comment(self, bug_id: int, data: CommentCreate, user: str) -> int: ...
```

### 3.4 File Structure

```
fastapi-demo/app/
├── models/
│   └── bug.py           # Pydantic models
├── routes/
│   └── bug.py           # Route handlers
└── services/
    └── bug_service.py   # Business logic
```

---

## 4. Migration Considerations

### 4.1 Simplifications
- Use in-memory storage initially (mock database)
- Defer custom fields to future iteration
- Defer attachments, flags, time tracking
- Simplified authentication (mock user)

### 4.2 API Differences from Bugzilla
- Use `/api/v1/bugs` prefix (vs `/rest/bug`)
- Use `bug_id` path parameter (vs accepting both ID and alias)
- Standardized error responses with HTTPException
- Stricter validation via Pydantic

---

## 5. Testing Strategy

### 5.1 Test Cases

| Test Case | Description | Expected Result |
|-----------|-------------|-----------------|
| test_get_bug_success | Get existing bug | 200 + bug data |
| test_get_bug_not_found | Get non-existent bug | 404 |
| test_create_bug_success | Create valid bug | 201 + bug ID |
| test_create_bug_validation_error | Missing required fields | 422 |
| test_update_bug_success | Update bug status | 200 + changes |
| test_search_bugs | Search with filters | 200 + results |
| test_get_comments | Get bug comments | 200 + comments |
| test_add_comment | Add new comment | 201 + comment ID |

---

## 6. Implementation Checklist

- [ ] Pydantic models defined (`app/models/bug.py`)
- [ ] Route handlers implemented (`app/routes/bug.py`)
- [ ] Service layer implemented (`app/services/bug_service.py`)
- [ ] Tests written (`tests/test_bug.py`)
- [ ] Routes registered in main app
- [ ] Source traceability comments added
- [ ] OpenAPI documentation validated

