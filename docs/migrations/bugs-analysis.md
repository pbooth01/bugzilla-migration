# Bugzilla Bugs Feature Analysis

## Phase 1: Exploration

### Overview
This document analyzes the Bugzilla bug functionality for migration to FastAPI. The bugs feature is the core of Bugzilla, providing bug tracking, comments, and history functionality.

### Source Code Locations

| Component | Perl Source File | Lines |
|-----------|------------------|-------|
| Bug Object Model | `bugzilla/Bugzilla/Bug.pm` | 1-5124 |
| Bug REST API | `bugzilla/Bugzilla/WebService/Bug.pm` | 1-4693 |
| Comment Model | `bugzilla/Bugzilla/Comment.pm` | 1-647 |

### REST API Endpoints Identified

From `bugzilla/Bugzilla/WebService/Bug.pm` (lines 64-83), the following public methods are exposed:

| Method | Description | REST Endpoint |
|--------|-------------|---------------|
| `get` | Get bug details | GET /rest/bug/{id} |
| `search` | Search/list bugs | GET /rest/bug |
| `create` | Create a new bug | POST /rest/bug |
| `update` | Update bug(s) | PUT /rest/bug/{id} |
| `comments` | Get bug comments | GET /rest/bug/{id}/comment |
| `add_comment` | Add a comment | POST /rest/bug/{id}/comment |
| `history` | Get bug history | GET /rest/bug/{id}/history |
| `attachments` | Get attachments | GET /rest/bug/{id}/attachment |
| `add_attachment` | Add attachment | POST /rest/bug/{id}/attachment |

### Bug Data Model

#### Database Table: `bugs` (from Bug.pm line 50)
Core fields from `DB_COLUMNS` (lines 63-102):

| Field | Type | Description |
|-------|------|-------------|
| `bug_id` | int | Primary key |
| `short_desc` | string | Bug summary |
| `bug_status` | string | Current status |
| `resolution` | string | Resolution (if closed) |
| `bug_severity` | string | Severity level |
| `priority` | string | Priority level |
| `product_id` | int | Product FK |
| `component_id` | int | Component FK |
| `assigned_to` | int | Assignee user ID |
| `reporter` | int | Reporter user ID |
| `qa_contact` | int | QA contact user ID |
| `version` | string | Product version |
| `target_milestone` | string | Target milestone |
| `op_sys` | string | Operating system |
| `rep_platform` | string | Platform |
| `creation_ts` | datetime | Creation timestamp |
| `delta_ts` | datetime | Last modified timestamp |
| `estimated_time` | decimal | Estimated hours |
| `remaining_time` | decimal | Remaining hours |
| `deadline` | date | Due date |
| `bug_file_loc` | string | URL field |
| `status_whiteboard` | string | Whiteboard |
| `cclist_accessible` | boolean | CC list can see bug |
| `reporter_accessible` | boolean | Reporter can see bug |
| `everconfirmed` | boolean | Was ever confirmed |

#### Field Mappings (Bug.pm lines 257-276)
Bugzilla uses internal names that differ from API names:

| API Name | Internal Name |
|----------|---------------|
| `id` | `bug_id` |
| `summary` | `short_desc` |
| `status` | `bug_status` |
| `severity` | `bug_severity` |
| `platform` | `rep_platform` |
| `creator` | `reporter` |
| `creation_time` | `creation_ts` |
| `last_change_time` | `delta_ts` |
| `url` | `bug_file_loc` |
| `whiteboard` | `status_whiteboard` |
| `blocks` | `blocked` |
| `depends_on` | `dependson` |
| `dupe_of` | `dup_id` |
| `is_confirmed` | `everconfirmed` |

### Comment Data Model

#### Database Table: `longdescs` (from Comment.pm line 54)
Fields from `DB_COLUMNS` (lines 35-46):

| Field | Type | Description |
|-------|------|-------------|
| `comment_id` | int | Primary key |
| `bug_id` | int | Bug FK |
| `who` | int | Author user ID |
| `bug_when` | datetime | Comment timestamp |
| `thetext` | text | Comment body |
| `isprivate` | boolean | Private flag |
| `work_time` | decimal | Time logged |
| `type` | int | Comment type |
| `extra_data` | string | Additional data |
| `already_wrapped` | boolean | Text wrapping flag |

### API Method Analysis

#### 1. GET Bug (`get` method, lines 390-431)
**Input Parameters:**
- `ids` (array) - Bug IDs or aliases (required)
- `permissive` (boolean) - Return errors instead of throwing

**Response Fields** (from `_bug_to_hash`, lines 1211-1359):
- Basic fields: id, summary, status, resolution, severity, priority, etc.
- User fields: assigned_to, creator, qa_contact, cc
- Relationship fields: blocks, depends_on, dupe_of
- Time tracking: estimated_time, remaining_time, actual_time
- Metadata: creation_time, last_change_time, flags, keywords, groups

#### 2. Search Bugs (`search` method, lines 491-601)
**Input Parameters:**
- All bug fields can be search criteria
- `quicksearch` - Quick search string
- `limit` - Max results (default: max_search_results)
- `offset` - Pagination offset

#### 3. Create Bug (`create` method, lines 730-758)
**Required Fields** (from Bug.pm lines 675-686):
- `product`, `component`
- `bug_severity`, `short_desc` (summary)
- `op_sys`, `priority`, `rep_platform`, `version`

**Optional Fields:**
- `alias`, `target_milestone`, `status_whiteboard`
- `bug_status`, `bug_file_loc` (url)
- `assigned_to`, `qa_contact`, `cc`
- `estimated_time`, `deadline`, `comment`

#### 4. Update Bug (`update` method, lines 630-728)
**Input Parameters:**
- `ids` (array) - Bug IDs to update (required)
- Any bug field can be updated
- `comment` - Add comment with update

**Response:**
- Array of changes per bug with `id`, `last_change_time`, `changes`

#### 5. Get Comments (`comments` method, lines 287-344)
**Input Parameters:**
- `ids` (array) - Bug IDs
- `comment_ids` (array) - Specific comment IDs
- `new_since` (datetime) - Filter by date

**Response Fields** (from `_translate_comment`, lines 366-388):
- `id`, `bug_id`, `creator`, `time`, `creation_time`
- `text`, `is_private`, `attachment_id`, `count`, `tags`

#### 6. Add Comment (`add_comment` method, lines 985-1015)
**Input Parameters:**
- `id` (int) - Bug ID (required)
- `comment` (string) - Comment text (required)
- `is_private` (boolean) - Private flag
- `work_time` (decimal) - Time logged

**Response:**
- `id` - New comment ID

#### 7. Get History (`history` method, lines 436-489)
**Input Parameters:**
- `ids` (array) - Bug IDs (required)
- `new_since` (datetime) - Filter by date

**Response:**
- `bugs` array with `id`, `alias`, `history`
- `history` contains: `when`, `who`, `changes`
- `changes` contains: `field_name`, `removed`, `added`, `attachment_id`

### Validation Rules

From Bug.pm `VALIDATORS` (lines 104-174):

| Field | Validation |
|-------|------------|
| `alias` | Max 40 chars, no spaces/commas, unique |
| `short_desc` | Required, trimmed |
| `bug_severity` | Must be valid select value |
| `priority` | Must be valid select value |
| `bug_status` | Must be valid status transition |
| `resolution` | Required when closing bug |
| `deadline` | YYYY-MM-DD format |
| `estimated_time` | Numeric, time tracker only |
| `version` | Must exist in product |
| `target_milestone` | Must exist in product |
| `component` | Must exist in product |

### Error Handling

Common error codes from WebService/Bug.pm:
- 100: Invalid Bug Alias
- 101: Invalid Bug ID
- 102: Access Denied
- 104: Invalid Field Value
- 105: Invalid Component
- 106: Invalid Product
- 107: Invalid Summary (empty)
- 108: Invalid User
- 109: Bug Edit Denied
- 110: Comment Is Private
- 111: Invalid Comment ID
- 115: Permission Denied

### Dependencies

The bug feature depends on:
- `Bugzilla::Product` - Product validation
- `Bugzilla::Component` - Component validation
- `Bugzilla::User` - User validation
- `Bugzilla::Status` - Status transitions
- `Bugzilla::Comment` - Comment handling
- `Bugzilla::Attachment` - Attachment handling
- `Bugzilla::Flag` - Flag handling

### Business Logic Notes

1. **Status Transitions**: Status changes follow configured workflow rules
2. **Resolution**: Required when closing, cleared when reopening
3. **Permissions**: Product-based edit permissions
4. **Group Restrictions**: Bugs can be restricted to groups
5. **Default Values**: Many fields have product/component defaults
6. **Time Tracking**: Optional feature requiring group membership
7. **Email Notifications**: Sent on all changes

