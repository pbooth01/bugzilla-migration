"""
Bug Models - Pydantic models for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
    - bugzilla/Bugzilla/Comment.pm (lines 1-647)
    - bugzilla/Bugzilla/Attachment.pm (lines 1-1056)
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# =============================================================================
# Enums
# Migrated from: bugzilla/Bugzilla/Status.pm, bugzilla/Bugzilla/Bug.pm
# =============================================================================

class BugStatus(str, Enum):
    """
    Bug status values.

    Migrated from: bugzilla/Bugzilla/Status.pm
    Original: Bugzilla::Status constants
    """
    UNCONFIRMED = "UNCONFIRMED"
    CONFIRMED = "CONFIRMED"
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"


class Resolution(str, Enum):
    """
    Bug resolution values.

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 130: _check_resolution)
    """
    NONE = ""
    FIXED = "FIXED"
    INVALID = "INVALID"
    WONTFIX = "WONTFIX"
    DUPLICATE = "DUPLICATE"
    WORKSFORME = "WORKSFORME"
    INCOMPLETE = "INCOMPLETE"


class Priority(str, Enum):
    """
    Bug priority values.

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 125: _check_priority)
    """
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"


class Severity(str, Enum):
    """
    Bug severity values.

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 111: _check_select_field for bug_severity)
    """
    BLOCKER = "blocker"
    CRITICAL = "critical"
    MAJOR = "major"
    NORMAL = "normal"
    MINOR = "minor"
    TRIVIAL = "trivial"
    ENHANCEMENT = "enhancement"


# =============================================================================
# User Model (simplified)
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::_user_to_hash (lines 1361-1372)
# =============================================================================

class UserRef(BaseModel):
    """
    User reference model for bug-related user fields.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: _user_to_hash (lines 1361-1372)
    """
    id: int = Field(..., description="User ID")
    name: str = Field(..., description="User login/email")
    real_name: str = Field("", description="User's real name")
    email: str = Field(..., description="User email address")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "name": "user@example.com",
                "real_name": "John Doe",
                "email": "user@example.com"
            }]
        }
    }


# =============================================================================
# Bug Models
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::_bug_to_hash (lines 1211-1359)
# =============================================================================

class Bug(BaseModel):
    """
    Bug data model representing a complete bug record.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    Original package: Bugzilla::Bug (line 8)
    Database table: bugs (line 50: DB_TABLE)
    """
    # Core fields - Migrated from: Bug.pm DB_COLUMNS (lines 69-97)
    id: int = Field(..., gt=0, description="Bug ID (bugs.bug_id)")
    summary: str = Field(..., min_length=1, max_length=255,
                         description="Bug summary (bugs.short_desc)")
    status: BugStatus = Field(..., description="Bug status (bugs.bug_status)")
    resolution: Resolution = Field(Resolution.NONE,
                                    description="Resolution (bugs.resolution)")

    # Product/Component - Migrated from: Bug.pm lines 85-86
    product: str = Field(..., description="Product name")
    component: str = Field(..., description="Component name")
    version: str = Field(..., description="Product version")
    target_milestone: str = Field("---", description="Target milestone")

    # Classification fields - Migrated from: Bug.pm lines 74-75, 82-84
    severity: Severity = Field(Severity.NORMAL,
                               description="Severity (bugs.bug_severity)")
    priority: Priority = Field(Priority.P3, description="Priority")
    platform: str = Field("All", description="Platform (bugs.rep_platform)")
    op_sys: str = Field("All", description="Operating system")

    # User fields - Migrated from: Bug.pm lines 71, 86-87, 95
    creator: str = Field(..., description="Reporter email")
    assigned_to: str = Field(..., description="Assignee email")
    qa_contact: Optional[str] = Field(None, description="QA contact email")
    cc: list[str] = Field(default_factory=list, description="CC list")

    # Timestamps - Migrated from: Bug.pm lines 78-79, 96
    creation_time: datetime = Field(..., description="Creation timestamp")
    last_change_time: datetime = Field(..., description="Last modification")
    deadline: Optional[str] = Field(None, description="Deadline date")

    # Additional fields - Migrated from: Bug.pm lines 72-73, 88-93
    url: str = Field("", description="Bug URL (bugs.bug_file_loc)")
    whiteboard: str = Field("", description="Status whiteboard")
    keywords: list[str] = Field(default_factory=list, description="Keywords")
    blocks: list[int] = Field(default_factory=list, description="Bugs blocked")
    depends_on: list[int] = Field(default_factory=list, description="Dependencies")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    groups: list[str] = Field(default_factory=list, description="Group restrictions")
    see_also: list[str] = Field(default_factory=list, description="Related URLs")

    # Boolean flags - Migrated from: Bug.pm lines 76-77, 89
    is_open: bool = Field(True, description="Is bug in open state")
    is_confirmed: bool = Field(False, description="Is bug confirmed")
    is_cc_accessible: bool = Field(True, description="CC list can access")
    is_creator_accessible: bool = Field(True, description="Creator can access")

    # Duplicate tracking - Migrated from: Bug.pm line 119
    dupe_of: Optional[int] = Field(None, description="Duplicate of bug ID")

    # User detail fields - Added for compatibility with WebService/Bug.pm
    creator_detail: Optional[UserRef] = Field(None, description="Creator details")
    assigned_to_detail: Optional[UserRef] = Field(None, description="Assignee details")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "summary": "Login button not working",
                "status": "NEW",
                "resolution": "",
                "product": "WebApp",
                "component": "Authentication",
                "version": "1.0",
                "target_milestone": "1.1",
                "severity": "normal",
                "priority": "P2",
                "platform": "All",
                "op_sys": "All",
                "creator": "reporter@example.com",
                "assigned_to": "dev@example.com",
                "qa_contact": None,
                "cc": ["team@example.com"],
                "creation_time": "2024-01-15T10:30:00Z",
                "last_change_time": "2024-01-16T14:20:00Z",
                "deadline": None,
                "url": "",
                "whiteboard": "",
                "keywords": ["regression"],
                "blocks": [],
                "depends_on": [100],
                "alias": ["LOGIN-BUG"],
                "groups": [],
                "see_also": [],
                "is_open": True,
                "is_confirmed": True,
                "is_cc_accessible": True,
                "is_creator_accessible": True,
                "dupe_of": None
            }]
        }
    }


# =============================================================================
# Bug Create/Update Request Models
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)
# =============================================================================

class BugCreate(BaseModel):
    """
    Bug creation request model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: create (lines 730-758)
    Validation: bugzilla/Bugzilla/Bug.pm::run_create_validators (lines 848-890)
    """
    # Required fields - Migrated from: Bug.pm lines 675-686
    product: str = Field(..., min_length=1, description="Product name")
    component: str = Field(..., min_length=1, description="Component name")
    summary: str = Field(..., min_length=1, max_length=255, description="Bug summary")
    version: str = Field(..., min_length=1, description="Product version")

    # Optional fields with defaults - Migrated from: Bug.pm lines 711-718
    status: Optional[BugStatus] = Field(None, description="Initial status")
    severity: Severity = Field(Severity.NORMAL, description="Severity")
    priority: Priority = Field(Priority.P3, description="Priority")
    platform: str = Field("All", description="Platform")
    op_sys: str = Field("All", description="Operating system")
    target_milestone: Optional[str] = Field(None, description="Target milestone")

    # User fields
    assigned_to: Optional[str] = Field(None, description="Assignee email")
    qa_contact: Optional[str] = Field(None, description="QA contact email")
    cc: list[str] = Field(default_factory=list, description="CC list emails")

    # Additional fields
    url: str = Field("", description="Bug URL")
    whiteboard: str = Field("", description="Status whiteboard")
    keywords: list[str] = Field(default_factory=list, description="Keywords")
    blocks: list[int] = Field(default_factory=list, description="Bugs to block")
    depends_on: list[int] = Field(default_factory=list, description="Dependencies")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    groups: list[str] = Field(default_factory=list, description="Groups")

    # Initial comment - Migrated from: Bug.pm line 721
    description: str = Field("", description="Initial bug description (comment 0)")

    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v: str) -> str:
        """
        Validate summary is not empty or whitespace.
        Migrated from: bugzilla/Bugzilla/Bug.pm::_check_short_desc (line 131)
        """
        if not v.strip():
            raise ValueError('Summary cannot be empty or whitespace only')
        return v.strip()

    @field_validator('alias')
    @classmethod
    def validate_alias(cls, v: list[str]) -> list[str]:
        """
        Validate aliases.
        Migrated from: bugzilla/Bugzilla/Bug.pm::_check_alias (lines 1404-1438)
        """
        validated = []
        for alias in v:
            alias = alias.strip()
            if not alias:
                continue
            if len(alias) > 40:
                raise ValueError(f'Alias "{alias}" is too long (max 40 chars)')
            if alias.isdigit():
                raise ValueError(f'Alias "{alias}" cannot be numeric only')
            if ',' in alias or ' ' in alias:
                raise ValueError(f'Alias "{alias}" cannot contain commas or spaces')
            validated.append(alias)
        return validated

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "product": "WebApp",
                "component": "Authentication",
                "summary": "Login button not working",
                "version": "1.0",
                "description": "When clicking login, nothing happens.",
                "severity": "normal",
                "priority": "P2"
            }]
        }
    }


class BugUpdate(BaseModel):
    """
    Bug update request model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 630-728)
    """
    # Fields that can be updated
    summary: Optional[str] = Field(None, max_length=255, description="Bug summary")
    status: Optional[BugStatus] = Field(None, description="Bug status")
    resolution: Optional[Resolution] = Field(None, description="Resolution")
    severity: Optional[Severity] = Field(None, description="Severity")
    priority: Optional[Priority] = Field(None, description="Priority")
    assigned_to: Optional[str] = Field(None, description="Assignee email")
    qa_contact: Optional[str] = Field(None, description="QA contact email")
    target_milestone: Optional[str] = Field(None, description="Target milestone")
    url: Optional[str] = Field(None, description="Bug URL")
    whiteboard: Optional[str] = Field(None, description="Status whiteboard")
    platform: Optional[str] = Field(None, description="Platform")
    op_sys: Optional[str] = Field(None, description="Operating system")
    deadline: Optional[str] = Field(None, description="Deadline")

    # List field modifications
    cc_add: list[str] = Field(default_factory=list, description="Add to CC")
    cc_remove: list[str] = Field(default_factory=list, description="Remove from CC")
    keywords_add: list[str] = Field(default_factory=list, description="Add keywords")
    keywords_remove: list[str] = Field(default_factory=list, description="Remove keywords")
    blocks_add: list[int] = Field(default_factory=list, description="Add blocks")
    blocks_remove: list[int] = Field(default_factory=list, description="Remove blocks")
    depends_on_add: list[int] = Field(default_factory=list, description="Add dependencies")
    depends_on_remove: list[int] = Field(default_factory=list, description="Remove deps")
    groups_add: list[str] = Field(default_factory=list, description="Add groups")
    groups_remove: list[str] = Field(default_factory=list, description="Remove groups")

    # Alias operations - Migrated from WebService/Bug.pm lines 659-666
    alias_add: list[str] = Field(default_factory=list, description="Add aliases")
    alias_remove: list[str] = Field(default_factory=list, description="Remove aliases")

    # Duplicate - Migrated from Bug.pm line 119
    dupe_of: Optional[int] = Field(None, description="Mark as duplicate of")

    # Comment with update - Migrated from WebService/Bug.pm lines 649-651
    comment: Optional[str] = Field(None, description="Comment to add with update")
    comment_is_private: bool = Field(False, description="Is comment private")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "status": "ASSIGNED",
                "assigned_to": "dev@example.com",
                "comment": "Taking this bug"
            }]
        }
    }


# =============================================================================
# Bug Response Models
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)
# =============================================================================

class BugGetResponse(BaseModel):
    """
    Response model for GET /bugs/{id}.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: get (lines 390-431)
    """
    bugs: list[Bug] = Field(..., description="List of bugs")
    faults: list[dict] = Field(default_factory=list, description="Errors for invalid IDs")


class BugSearchResponse(BaseModel):
    """
    Response model for GET /bugs (search).

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: search (lines 491-601)
    """
    bugs: list[Bug] = Field(..., description="List of matching bugs")


class BugCreateResponse(BaseModel):
    """
    Response model for POST /bugs.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: create (lines 730-758)
    """
    id: int = Field(..., gt=0, description="Created bug ID")


class BugChange(BaseModel):
    """
    Model for a single field change.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original: update return format (lines 709-722)
    """
    removed: str = Field(..., description="Old value")
    added: str = Field(..., description="New value")


class BugUpdateResult(BaseModel):
    """
    Model for a single bug's update result.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 695-725)
    """
    id: int = Field(..., description="Bug ID")
    last_change_time: datetime = Field(..., description="Update timestamp")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    changes: dict[str, BugChange] = Field(default_factory=dict, description="Changes made")


class BugUpdateResponse(BaseModel):
    """
    Response model for PUT /bugs/{id}.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 630-728)
    """
    bugs: list[BugUpdateResult] = Field(..., description="Updated bugs")


# =============================================================================
# Comment Models
# Migrated from: bugzilla/Bugzilla/Comment.pm, WebService/Bug.pm::comments
# =============================================================================

class Comment(BaseModel):
    """
    Bug comment model.

    Migrated from: bugzilla/Bugzilla/Comment.pm
    Original package: Bugzilla::Comment (line 8)
    Database table: longdescs (line 54: DB_TABLE)
    """
    # Core fields - Migrated from: Comment.pm DB_COLUMNS (lines 35-46)
    id: int = Field(..., gt=0, description="Comment ID (longdescs.comment_id)")
    bug_id: int = Field(..., gt=0, description="Bug ID (longdescs.bug_id)")
    creator: str = Field(..., description="Author email")
    creation_time: datetime = Field(..., description="Creation timestamp (bug_when)")
    time: datetime = Field(..., description="Alias for creation_time")
    text: str = Field(..., description="Comment body (longdescs.thetext)")
    is_private: bool = Field(False, description="Is private (longdescs.isprivate)")
    count: int = Field(..., ge=0, description="Comment number (0-based)")

    # Optional fields
    attachment_id: Optional[int] = Field(None, description="Related attachment ID")
    tags: list[str] = Field(default_factory=list, description="Comment tags")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "bug_id": 123,
                "creator": "user@example.com",
                "creation_time": "2024-01-15T10:30:00Z",
                "time": "2024-01-15T10:30:00Z",
                "text": "This is the initial bug description.",
                "is_private": False,
                "count": 0,
                "attachment_id": None,
                "tags": []
            }]
        }
    }


class CommentCreate(BaseModel):
    """
    Comment creation request model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: add_comment (lines 985-1015)
    """
    comment: str = Field(..., min_length=1, description="Comment text")
    is_private: bool = Field(False, description="Is comment private")
    work_time: Optional[float] = Field(None, ge=0, description="Work time in hours")

    @field_validator('comment')
    @classmethod
    def validate_comment(cls, v: str) -> str:
        """Validate comment is not empty."""
        if not v.strip():
            raise ValueError('Comment cannot be empty or whitespace only')
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "comment": "This is a new comment on the bug.",
                "is_private": False
            }]
        }
    }


class CommentListResponse(BaseModel):
    """
    Response model for GET /bugs/{id}/comments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: comments (lines 287-344)
    """
    bugs: dict[int, dict[str, list[Comment]]] = Field(
        ..., description="Comments keyed by bug ID"
    )
    comments: dict[int, Comment] = Field(
        default_factory=dict, description="Comments by comment ID"
    )


class CommentCreateResponse(BaseModel):
    """
    Response model for POST /bugs/{id}/comments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: add_comment (lines 985-1015)
    """
    id: int = Field(..., gt=0, description="Created comment ID")


# =============================================================================
# History Models
# Migrated from: bugzilla/Bugzilla/Bug.pm::get_activity (lines 4245-4400)
# =============================================================================

class HistoryChange(BaseModel):
    """
    Single field change in history.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    Original sub: get_activity (lines 4245-4400)
    """
    field_name: str = Field(..., description="Name of changed field")
    removed: str = Field(..., description="Old value")
    added: str = Field(..., description="New value")
    attachment_id: Optional[int] = Field(None, description="Related attachment ID")


class HistoryEntry(BaseModel):
    """
    Single history entry (changeset).

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 436-489)
    """
    when: datetime = Field(..., description="When change occurred")
    who: str = Field(..., description="Who made the change (email)")
    changes: list[HistoryChange] = Field(..., description="Changes in this entry")


class BugHistory(BaseModel):
    """
    Bug history container.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 436-489)
    """
    id: int = Field(..., description="Bug ID")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    history: list[HistoryEntry] = Field(..., description="History entries")


class HistoryResponse(BaseModel):
    """
    Response model for GET /bugs/{id}/history.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 436-489)
    """
    bugs: list[BugHistory] = Field(..., description="Bug histories")


# =============================================================================
# Attachment Models
# Migrated from: bugzilla/Bugzilla/Attachment.pm, WebService/Bug.pm::attachments
# =============================================================================

class Attachment(BaseModel):
    """
    Bug attachment model.

    Migrated from: bugzilla/Bugzilla/Attachment.pm
    Original package: Bugzilla::Attachment (line 8)
    Database table: attachments (line 57: DB_TABLE)
    """
    # Core fields - Migrated from: Attachment.pm DB_COLUMNS (lines 65-77)
    id: int = Field(..., gt=0, description="Attachment ID (attach_id)")
    bug_id: int = Field(..., gt=0, description="Bug ID")
    file_name: str = Field(..., description="File name")
    summary: str = Field(..., description="Attachment description")
    content_type: str = Field(..., description="MIME type")
    creator: str = Field(..., description="Submitter email")

    # Timestamps
    creation_time: datetime = Field(..., description="Upload time")
    last_change_time: datetime = Field(..., description="Last modification")

    # Flags - Migrated from: Attachment.pm lines 82-89
    is_private: bool = Field(False, description="Is private")
    is_obsolete: bool = Field(False, description="Is obsolete")
    is_patch: bool = Field(False, description="Is a patch")

    # Data fields
    size: Optional[int] = Field(None, ge=0, description="File size in bytes")
    data: Optional[str] = Field(None, description="Base64 encoded data")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "bug_id": 123,
                "file_name": "fix.patch",
                "summary": "Patch to fix login issue",
                "content_type": "text/plain",
                "creator": "dev@example.com",
                "creation_time": "2024-01-15T10:30:00Z",
                "last_change_time": "2024-01-15T10:30:00Z",
                "is_private": False,
                "is_obsolete": False,
                "is_patch": True,
                "size": 1234
            }]
        }
    }


class AttachmentListResponse(BaseModel):
    """
    Response model for GET /bugs/{id}/attachments.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: attachments (lines 1060-1093)
    """
    bugs: dict[int, list[Attachment]] = Field(
        ..., description="Attachments keyed by bug ID"
    )
    attachments: dict[int, Attachment] = Field(
        default_factory=dict, description="Attachments by attachment ID"
    )


# =============================================================================
# Search Parameters Model
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)
# =============================================================================

class BugSearchParams(BaseModel):
    """
    Search parameters for bug queries.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: search (lines 491-601)
    """
    # Product/component filters
    product: Optional[list[str]] = Field(None, description="Product names")
    component: Optional[list[str]] = Field(None, description="Component names")
    version: Optional[list[str]] = Field(None, description="Versions")

    # Status filters
    status: Optional[list[BugStatus]] = Field(None, description="Bug statuses")
    resolution: Optional[list[Resolution]] = Field(None, description="Resolutions")

    # User filters
    creator: Optional[str] = Field(None, description="Reporter email")
    assigned_to: Optional[str] = Field(None, description="Assignee email")
    qa_contact: Optional[str] = Field(None, description="QA contact email")

    # Text search
    summary: Optional[str] = Field(None, description="Summary text search")
    quicksearch: Optional[str] = Field(None, description="Quick search query")

    # Date filters
    creation_time: Optional[datetime] = Field(None, description="Created after")
    last_change_time: Optional[datetime] = Field(None, description="Changed after")

    # Classification filters
    severity: Optional[list[Severity]] = Field(None, description="Severities")
    priority: Optional[list[Priority]] = Field(None, description="Priorities")

    # Pagination
    limit: Optional[int] = Field(None, ge=0, le=1000, description="Max results")
    offset: Optional[int] = Field(None, ge=0, description="Result offset")

    # Sorting
    order: Optional[str] = Field(None, description="Sort order")

