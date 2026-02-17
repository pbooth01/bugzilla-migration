# Bug API Analysis

**Date**: 2026-02-17  
**Status**: Completed  
**Source Files Analyzed**:
- `bugzilla/Bugzilla/Bug.pm` (5124 lines)
- `bugzilla/Bugzilla/WebService/Bug.pm` (4693 lines)
- `bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm` (180 lines)

---

## 1. REST API Endpoints

### 1.1 Bug CRUD Operations

| Endpoint | HTTP Method | Bugzilla Method | Description |
|----------|-------------|-----------------|-------------|
| `/rest/bug` | GET | `search` | Search bugs with various criteria |
| `/rest/bug` | POST | `create` | Create a new bug (201 Created) |
| `/rest/bug/{id}` | GET | `get` | Get bug by ID or alias |
| `/rest/bug/{id}` | PUT | `update` | Update an existing bug |

### 1.2 Bug Comments

| Endpoint | HTTP Method | Bugzilla Method | Description |
|----------|-------------|-----------------|-------------|
| `/rest/bug/{id}/comment` | GET | `comments` | Get comments for a bug |
| `/rest/bug/{id}/comment` | POST | `add_comment` | Add a comment (201 Created) |
| `/rest/bug/comment/{id}` | GET | `comments` | Get comment by comment ID |

### 1.3 Bug History & Attachments

| Endpoint | HTTP Method | Bugzilla Method | Description |
|----------|-------------|-----------------|-------------|
| `/rest/bug/{id}/history` | GET | `history` | Get bug change history |
| `/rest/bug/{id}/attachment` | GET | `attachments` | Get attachments for a bug |
| `/rest/bug/{id}/attachment` | POST | `add_attachment` | Add attachment (201 Created) |
| `/rest/bug/attachment/{id}` | GET | `attachments` | Get attachment by ID |
| `/rest/bug/attachment/{id}` | PUT | `update_attachment` | Update attachment |

### 1.4 Field Information

| Endpoint | HTTP Method | Bugzilla Method | Description |
|----------|-------------|-----------------|-------------|
| `/rest/field/bug` | GET | `fields` | Get all bug fields |
| `/rest/field/bug/{id_or_name}` | GET | `fields` | Get specific field info |
| `/rest/field/bug/{field}/values` | GET | `legal_values` | Get legal values for a field |

---

## 2. Database Schema (bugs table)

### 2.1 Core Columns (from Bug.pm lines 69-97)

| Column | Type | Description |
|--------|------|-------------|
| `bug_id` | int | Primary key |
| `assigned_to` | int | User ID of assignee |
| `bug_file_loc` | string | URL field |
| `bug_severity` | string | Bug severity level |
| `bug_status` | string | Current status |
| `cclist_accessible` | boolean | CC list accessibility |
| `component_id` | int | Component reference |
| `creation_ts` | datetime | Creation timestamp |
| `delta_ts` | datetime | Last change timestamp |
| `estimated_time` | decimal | Time tracking |
| `everconfirmed` | boolean | Has been confirmed |
| `lastdiffed` | datetime | Last email notification |
| `op_sys` | string | Operating system |
| `priority` | string | Bug priority |
| `product_id` | int | Product reference |
| `qa_contact` | int | QA contact user ID |
| `remaining_time` | decimal | Remaining time estimate |
| `rep_platform` | string | Platform |
| `reporter` | int | Reporter user ID |
| `reporter_accessible` | boolean | Reporter accessibility |
| `resolution` | string | Resolution (when closed) |
| `short_desc` | string | Bug summary |
| `status_whiteboard` | string | Whiteboard notes |
| `target_milestone` | string | Target milestone |
| `version` | string | Product version |
| `deadline` | date | Deadline (optional) |

### 2.2 Related Tables

- `cc` - CC list (bug_id, who)
- `keywords` - Keywords (bug_id, keywordid)
- `dependencies` - Dependencies (blocked, dependson)
- `bugs_aliases` - Aliases (bug_id, alias)
- `bug_group_map` - Security groups (bug_id, group_id)
- `longdescs` - Comments
- `attachments` - File attachments
- `bugs_activity` - Change history

---

## 3. Field Mapping (API to Database)

From `Bug.pm` FIELD_MAP (lines 257-276):

| API Field | Database Field |
|-----------|----------------|
| `blocks` | `blocked` |
| `creation_time` | `creation_ts` |
| `creator` | `reporter` |
| `description` | `comment` |
| `depends_on` | `dependson` |
| `dupe_of` | `dup_id` |
| `id` | `bug_id` |
| `is_confirmed` | `everconfirmed` |
| `is_cc_accessible` | `cclist_accessible` |
| `is_creator_accessible` | `reporter_accessible` |
| `last_change_time` | `delta_ts` |
| `platform` | `rep_platform` |
| `severity` | `bug_severity` |
| `status` | `bug_status` |
| `summary` | `short_desc` |
| `url` | `bug_file_loc` |
| `whiteboard` | `status_whiteboard` |

---

## 4. Validation Rules

### 4.1 Validators (Bug.pm lines 104-174)

| Field | Validator | Notes |
|-------|-----------|-------|
| `alias` | `_check_alias` | Unique identifier |
| `assigned_to` | `_check_assigned_to` | Depends on component |
| `blocked/dependson` | `_check_dependencies` | Circular dependency check |
| `bug_status` | `_check_bug_status` | Valid status transitions |
| `cc` | `_check_cc` | Valid user emails |
| `component` | `_check_component` | Must exist in product |
| `product` | `_check_product` | User must have access |
| `resolution` | `_check_resolution` | Required when resolved |
| `short_desc` | `_check_short_desc` | Required, non-empty |
| `version` | `_check_version` | Must exist in product |

### 4.2 Validator Dependencies (Bug.pm lines 181-196)

- `assigned_to` → depends on `component`
- `bug_status` → depends on `product`, `comment`, `target_milestone`
- `component` → depends on `product`
- `resolution` → depends on `bug_status`, `dependson`
- `version` → depends on `product`

---

## 5. Authentication & Authorization

### 5.1 Required Permissions

| Operation | Required |
|-----------|----------|
| Search bugs | Public (respects group visibility) |
| Get bug | Must have visibility to bug |
| Create bug | `LOGIN_REQUIRED` + can enter product |
| Update bug | `LOGIN_REQUIRED` + `can_edit_product` |
| Add comment | `LOGIN_REQUIRED` + `check_for_edit` |

### 5.2 Visibility Checks

- `check_is_visible` (Bug.pm lines 415-432): Checks user can see bug
- Groups restrict visibility based on membership
- `reporter_accessible` and `cclist_accessible` flags

---

## 6. Response Structures

### 6.1 Bug Response (_bug_to_hash, WebService/Bug.pm lines 1211-1358)

```json
{
  "id": 123,
  "summary": "Bug title",
  "status": "NEW",
  "resolution": "",
  "priority": "P2",
  "severity": "normal",
  "product": "ProductName",
  "component": "ComponentName",
  "version": "1.0",
  "platform": "All",
  "op_sys": "All",
  "assigned_to": "user@example.com",
  "creator": "reporter@example.com",
  "creation_time": "2024-01-15T10:30:00Z",
  "last_change_time": "2024-01-16T14:20:00Z",
  "is_confirmed": true,
  "is_open": true,
  "cc": ["cc1@example.com", "cc2@example.com"],
  "keywords": ["regression", "crash"],
  "blocks": [124, 125],
  "depends_on": [120, 121],
  "alias": ["my-bug-alias"],
  "groups": ["core-security"],
  "whiteboard": "",
  "target_milestone": "1.1",
  "url": ""
}
```

### 6.2 Comment Response (_translate_comment, WebService/Bug.pm lines 366-388)

```json
{
  "id": 456,
  "bug_id": 123,
  "creator": "commenter@example.com",
  "time": "2024-01-15T10:30:00Z",
  "creation_time": "2024-01-15T10:30:00Z",
  "is_private": false,
  "text": "Comment text here",
  "attachment_id": null,
  "count": 0,
  "tags": ["needinfo"]
}
```

### 6.3 Create Bug Response (WebService/Bug.pm line 757)

```json
{
  "id": 123
}
```

### 6.4 Update Bug Response (WebService/Bug.pm lines 696-727)

```json
{
  "bugs": [{
    "id": 123,
    "last_change_time": "2024-01-16T14:20:00Z",
    "alias": ["my-alias"],
    "changes": {
      "status": {"removed": "NEW", "added": "ASSIGNED"},
      "assigned_to": {"removed": "old@example.com", "added": "new@example.com"}
    }
  }]
}
```

---

## 7. Business Logic Summary

### 7.1 Bug Creation (Bug.pm lines 704-846)

1. Set defaults for severity, priority, op_sys, rep_platform
2. Run create validators
3. Insert bug record
4. Add group restrictions
5. Add CC list
6. Add keywords
7. Set up dependencies (blocked/dependson)
8. Insert initial comment
9. Set up aliases
10. Sync fulltext index

### 7.2 Bug Update (Bug.pm lines 892-1000+)

1. Start transaction
2. Call SUPER::update
3. Update CC list (diff old/new)
4. Update aliases
5. Update keywords
6. Update dependencies
7. Log all changes to bugs_activity
8. Commit transaction
9. Send email notifications

### 7.3 Search (WebService/Bug.pm lines 491-601)

1. Handle quicksearch query
2. Validate limit/offset
3. Map field names
4. Handle special search types (substring, date ranges)
5. Execute search via Bugzilla::Search
6. Convert results to hash format

---

## 8. Key Observations for Migration

### 8.1 Priority Endpoints (MVP)

1. **GET /bugs/{id}** - Core functionality
2. **POST /bugs** - Bug creation
3. **PUT /bugs/{id}** - Bug updates
4. **GET /bugs** - Bug search
5. **GET /bugs/{id}/comments** - Comments retrieval
6. **POST /bugs/{id}/comments** - Add comment

### 8.2 Simplifications for FastAPI Version

- Use Pydantic enums for status, resolution, priority, severity
- Implement simpler field validation (product/component existence)
- Mock authentication for initial version
- Focus on JSON response format only
- Defer custom fields, time tracking, flags to future iterations

### 8.3 Required Pydantic Models

- `BugCreate` - Request model for bug creation
- `BugUpdate` - Request model for bug updates
- `BugResponse` - Full bug response
- `BugSearchRequest` - Search parameters
- `BugSearchResponse` - Search results with pagination
- `CommentCreate` - Request model for adding comments
- `CommentResponse` - Comment data
- `BugCommentsResponse` - Comments list for a bug

