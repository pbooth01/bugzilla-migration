# Bug Feature Analysis

**Date**: 2026-02-17  
**Status**: Complete

---

## 1. Source Code Location

### Core Modules
- **Main Module**: `bugzilla/Bugzilla/Bug.pm` (5124 lines)
- **WebService API**: `bugzilla/Bugzilla/WebService/Bug.pm` (4693 lines)
- **REST Resources**: `bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm` (180 lines)
- **Comment Module**: `bugzilla/Bugzilla/Comment.pm` (647 lines)
- **Attachment Module**: `bugzilla/Bugzilla/Attachment.pm` (1056 lines)

---

## 2. REST API Endpoints

### Bug Endpoints (from Resources/Bug.pm, lines 21-162)

| Method | Path | Handler | Description |
|--------|------|---------|-------------|
| GET | `/bug` | `search` | Search bugs |
| POST | `/bug` | `create` | Create new bug |
| GET | `/bug/{id}` | `get` | Get bug by ID |
| PUT | `/bug/{id}` | `update` | Update bug |
| GET | `/bug/{id}/comment` | `comments` | Get bug comments |
| POST | `/bug/{id}/comment` | `add_comment` | Add comment to bug |
| GET | `/bug/comment/{id}` | `comments` | Get specific comment |
| GET | `/bug/{id}/history` | `history` | Get bug history |
| GET | `/bug/{id}/attachment` | `attachments` | Get bug attachments |
| POST | `/bug/{id}/attachment` | `add_attachment` | Add attachment to bug |
| GET | `/bug/attachment/{id}` | `attachments` | Get specific attachment |
| PUT | `/bug/attachment/{id}` | `update_attachment` | Update attachment |

---

## 3. Database Tables

### Primary Table: `bugs` (Bug.pm, line 50)
Columns (from DB_COLUMNS, lines 63-102):
- `bug_id` (ID_FIELD)
- `assigned_to`, `qa_contact`, `reporter_id`
- `bug_status`, `resolution`, `bug_severity`, `priority`
- `product_id`, `component_id`, `version`, `target_milestone`
- `short_desc` (summary), `bug_file_loc` (url), `status_whiteboard`
- `creation_ts`, `delta_ts`, `deadline`
- `op_sys`, `rep_platform`
- `estimated_time`, `remaining_time`
- `cclist_accessible`, `reporter_accessible`, `everconfirmed`

### Related Tables
- `longdescs` - Comments (Comment.pm, line 54)
- `attachments` - Attachments (Attachment.pm, line 57)
- `bugs_activity` - Activity/History
- `cc` - CC list
- `dependencies` - Bug dependencies (blocked/dependson)
- `bug_group_map` - Group associations
- `keywords` - Keywords
- `bugs_aliases` - Bug aliases

---

## 4. Field Mapping (Bug.pm, lines 256-276)

Bugzilla uses a FIELD_MAP to translate external API names to internal database fields:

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
| `is_cc_accessible` | `cclist_accessible` |
| `is_creator_accessible` | `reporter_accessible` |

---

## 5. Validation Rules (Bug.pm, lines 104-174)

### Core Field Validators
- `alias` - Max 40 chars, not numeric, no commas/spaces
- `assigned_to` - Valid user, default to component owner
- `bug_status` - Valid status transition
- `component` - Valid component for product
- `short_desc` (summary) - Required, non-empty
- `priority`, `bug_severity`, `op_sys`, `rep_platform` - Select fields
- `estimated_time`, `remaining_time` - Time fields
- `deadline` - Date field
- `version`, `target_milestone` - Product-specific

### Validator Dependencies (lines 176-205)
- `component` depends on `product`
- `version` depends on `product`
- `target_milestone` depends on `product`
- `assigned_to` depends on `component`
- `bug_status` depends on `product`, `comment`, `target_milestone`
- `resolution` depends on `bug_status`, `dependson`

---

## 6. Core Business Logic

### Bug Creation (Bug.pm, lines 704-846)
1. Set default values for severity, priority, op_sys, rep_platform
2. Validate all required fields
3. Insert bug record
4. Add group restrictions
5. Add CC list
6. Add keywords
7. Set up dependencies (blocked/dependson)
8. Insert multiselect values
9. Insert see_also values
10. Create initial comment (Comment #0)
11. Set up aliases
12. Sync fulltext index

### Bug Update (Bug.pm, lines 892-1227)
1. Start transaction
2. Update core bug fields
3. Handle CC changes
4. Handle alias changes
5. Handle keyword changes
6. Handle dependency changes
7. Handle group changes
8. Insert new comments
9. Handle comment privacy changes
10. Update multiselect fields
11. Handle see_also changes
12. Update flags
13. Log activity
14. Handle duplicates
15. Commit transaction

---

## 7. Comment Structure (Comment.pm)

### DB Columns (lines 35-46)
- `comment_id`, `bug_id`, `who`, `bug_when`
- `thetext`, `isprivate`, `work_time`
- `already_wrapped`, `type`, `extra_data`

### Comment Types
- `CMT_NORMAL` - Regular comment
- `CMT_HAS_DUPE` - Bug has been duplicated
- `CMT_DUPE_OF` - Bug is a duplicate of another
- `CMT_ATTACHMENT_CREATED` - Attachment added
- `CMT_ATTACHMENT_UPDATED` - Attachment modified

---

## 8. WebService Response Formats

### Bug Response (WebService/Bug.pm, _bug_to_hash, lines 1211-1359)
```json
{
  "id": 123,
  "summary": "Bug title",
  "status": "NEW",
  "resolution": "",
  "severity": "normal",
  "priority": "P1",
  "product": "ProductName",
  "component": "ComponentName",
  "version": "1.0",
  "target_milestone": "---",
  "platform": "PC",
  "op_sys": "Linux",
  "creation_time": "2024-01-01T00:00:00Z",
  "last_change_time": "2024-01-02T00:00:00Z",
  "creator": "user@example.com",
  "assigned_to": "assignee@example.com",
  "cc": ["cc1@example.com"],
  "blocks": [124, 125],
  "depends_on": [100, 101],
  "is_open": true,
  "is_confirmed": true,
  "alias": ["BUG_ALIAS"],
  "url": "http://example.com",
  "whiteboard": ""
}
```

### Comment Response (WebService/Bug.pm, _translate_comment, lines 366-388)
```json
{
  "id": 1,
  "bug_id": 123,
  "creator": "user@example.com",
  "creation_time": "2024-01-01T00:00:00Z",
  "text": "Comment text",
  "is_private": false,
  "attachment_id": null,
  "count": 0,
  "tags": []
}
```

### History Response (WebService/Bug.pm, history, lines 436-489)
```json
{
  "bugs": [{
    "id": 123,
    "alias": ["BUG_ALIAS"],
    "history": [{
      "when": "2024-01-01T00:00:00Z",
      "who": "user@example.com",
      "changes": [{
        "field_name": "status",
        "removed": "NEW",
        "added": "ASSIGNED",
        "attachment_id": null
      }]
    }]
  }]
}
```

### Attachment Response (WebService/Bug.pm, _attachment_to_hash, lines 1374-1411)
```json
{
  "id": 1,
  "bug_id": 123,
  "file_name": "patch.txt",
  "summary": "Attachment description",
  "content_type": "text/plain",
  "is_private": false,
  "is_obsolete": false,
  "is_patch": true,
  "creation_time": "2024-01-01T00:00:00Z",
  "last_change_time": "2024-01-01T00:00:00Z",
  "creator": "user@example.com",
  "size": 1234,
  "data": "base64_encoded_data",
  "flags": []
}
```

---

## 9. Authentication & Authorization

### Permission Checks (Bug.pm)
- `can_see_bug` - User can view bug (groups, reporter_accessible, cclist_accessible)
- `can_edit_product` - User can edit bugs in product
- `is_insider` - User can see private comments/attachments
- `is_timetracker` - User can see/set time tracking fields

### Error Handling (WebService/Bug.pm)
- `ThrowUserError('bug_access_denied')` - Bug not accessible
- `ThrowUserError('bug_id_does_not_exist')` - Bug not found
- `ThrowCodeError('param_required')` - Missing required parameter
- `ThrowUserError('illegal_bug_status_transition')` - Invalid status change

---

## 10. Key Features to Migrate

1. **Get Bug** - Retrieve bug details by ID
2. **Search Bugs** - Search with various criteria
3. **Create Bug** - Create new bug with all fields
4. **Update Bug** - Modify bug fields
5. **Get Comments** - Retrieve bug comments
6. **Add Comment** - Add new comment to bug
7. **Get History** - Retrieve bug change history
8. **Get Attachments** - Retrieve bug attachments

---

## 11. Migration Priorities

### High Priority
- Get bug by ID
- Search bugs
- Create bug
- Update bug
- Add comment

### Medium Priority
- Get comments
- Get history
- Get attachments

### Lower Priority
- Add attachment
- Update attachment
- Comment tags
- See also links

