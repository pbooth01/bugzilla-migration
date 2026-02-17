# Bugzilla Bugs Migration Specification

## Phase 2: Detailed Migration Spec

### API Design

#### 1. GET /bugs/{bug_id} - Get Single Bug

**Request:**
```
GET /bugs/{bug_id}
```

**Path Parameters:**
- `bug_id` (int): Bug ID

**Response Model: BugResponse**
```python
class BugResponse(BaseModel):
    id: int
    summary: str
    status: str
    resolution: Optional[str]
    severity: str
    priority: str
    product: str
    component: str
    version: str
    assigned_to: str
    creator: str
    creation_time: datetime
    last_change_time: datetime
    # ... additional fields
```

**Status Codes:**
- 200: Success
- 404: Bug not found
- 403: Access denied

---

#### 2. GET /bugs - Search/List Bugs

**Request:**
```
GET /bugs?product=TestProduct&status=NEW&limit=10&offset=0
```

**Query Parameters:**
- `product` (str, optional): Filter by product
- `component` (str, optional): Filter by component  
- `status` (str, optional): Filter by status
- `severity` (str, optional): Filter by severity
- `priority` (str, optional): Filter by priority
- `assigned_to` (str, optional): Filter by assignee
- `creator` (str, optional): Filter by creator
- `quicksearch` (str, optional): Quick search string
- `limit` (int, default=100): Max results
- `offset` (int, default=0): Pagination offset

**Response Model: BugListResponse**
```python
class BugListResponse(BaseModel):
    bugs: List[BugSummary]
    total: int
```

---

#### 3. POST /bugs - Create Bug

**Request Body: BugCreate**
```python
class BugCreate(BaseModel):
    product: str = Field(..., min_length=1)
    component: str = Field(..., min_length=1)
    summary: str = Field(..., min_length=1, max_length=255)
    version: str = Field(..., min_length=1)
    severity: Optional[str] = "normal"
    priority: Optional[str] = "P3"
    op_sys: Optional[str] = "All"
    platform: Optional[str] = "All"
    assigned_to: Optional[str] = None
    cc: Optional[List[str]] = []
    description: Optional[str] = ""
    # ... additional optional fields
```

**Response Model: BugCreateResponse**
```python
class BugCreateResponse(BaseModel):
    id: int
```

**Status Codes:**
- 201: Created
- 400: Validation error
- 403: Permission denied

---

#### 4. PUT /bugs/{bug_id} - Update Bug

**Request Body: BugUpdate**
```python
class BugUpdate(BaseModel):
    summary: Optional[str] = None
    status: Optional[str] = None
    resolution: Optional[str] = None
    severity: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    cc_add: Optional[List[str]] = None
    cc_remove: Optional[List[str]] = None
    comment: Optional[str] = None
    # ... additional optional fields
```

**Response Model: BugUpdateResponse**
```python
class BugUpdateResponse(BaseModel):
    id: int
    last_change_time: datetime
    changes: Dict[str, ChangeDetail]
```

---

#### 5. POST /bugs/{bug_id}/comments - Add Comment

**Request Body: CommentCreate**
```python
class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1)
    is_private: bool = False
```

**Response Model: CommentCreateResponse**
```python
class CommentCreateResponse(BaseModel):
    id: int
```

---

#### 6. GET /bugs/{bug_id}/comments - Get Comments

**Response Model: CommentListResponse**
```python
class CommentListResponse(BaseModel):
    comments: List[Comment]
```

---

#### 7. GET /bugs/{bug_id}/history - Get History

**Query Parameters:**
- `new_since` (datetime, optional): Filter changes after date

**Response Model: HistoryResponse**
```python
class HistoryResponse(BaseModel):
    bug_id: int
    history: List[HistoryEntry]
```

---

### Pydantic Models Summary

#### Core Models
- `Bug` - Full bug details
- `BugSummary` - Minimal bug info for lists
- `BugCreate` - Bug creation request
- `BugUpdate` - Bug update request
- `BugResponse` - Single bug response
- `BugListResponse` - Bug list response
- `BugCreateResponse` - Creation response
- `BugUpdateResponse` - Update response

#### Comment Models
- `Comment` - Full comment details
- `CommentCreate` - Comment creation request
- `CommentListResponse` - Comments list response
- `CommentCreateResponse` - Comment creation response

#### History Models
- `HistoryEntry` - Single history entry
- `HistoryChange` - Field change detail
- `HistoryResponse` - History response

#### Supporting Models
- `UserRef` - User reference (id, name, email)
- `ChangeDetail` - Change with removed/added values

---

### Business Logic Requirements

#### Bug Creation
1. Validate product exists and user has access
2. Validate component exists in product
3. Validate version exists in product
4. Set default values for optional fields
5. Create initial comment from description
6. Set reporter to current user
7. Apply mandatory group restrictions

#### Bug Updates
1. Verify user has edit permission for product
2. Validate status transitions
3. Require resolution when closing bug
4. Clear resolution when reopening bug
5. Log all changes in activity table
6. Update last_change_time

#### Comments
1. Verify user can access bug
2. Require non-empty comment text
3. Support private comments (insider group)
4. Auto-set author and timestamp

#### Status Transitions
Allowed transitions based on Bugzilla workflow:
- UNCONFIRMED → CONFIRMED, IN_PROGRESS, RESOLVED
- CONFIRMED → IN_PROGRESS, RESOLVED
- IN_PROGRESS → RESOLVED
- RESOLVED → VERIFIED, REOPENED
- VERIFIED → CLOSED, REOPENED
- REOPENED → (same as CONFIRMED)

---

### Testing Strategy

#### Unit Tests
1. **Model Validation Tests**
   - Test required field validation
   - Test field constraints (min/max length, patterns)
   - Test enum validation for status, severity, priority
   - Test optional fields with None values

2. **Service Layer Tests**
   - Mock database interactions
   - Test business logic (status transitions, etc.)
   - Test error handling

#### Integration Tests
1. **API Endpoint Tests**
   - Test each endpoint with valid data
   - Test error responses (404, 400, 403)
   - Test pagination and filtering

2. **Test Cases**
   - Create bug with minimum fields
   - Create bug with all fields
   - Get bug by ID
   - Get non-existent bug (404)
   - Search bugs with filters
   - Update bug fields
   - Add comment to bug
   - Get bug comments
   - Get bug history

---

### Implementation Checklist

- [ ] Create bug Pydantic models (`app/models/bug.py`)
- [ ] Create bug service layer (`app/services/bug_service.py`)
- [ ] Create bug route handlers (`app/routes/bugs.py`)
- [ ] Register routes in main app
- [ ] Write unit tests for models
- [ ] Write integration tests for endpoints
- [ ] Test all endpoints manually
- [ ] Update documentation

