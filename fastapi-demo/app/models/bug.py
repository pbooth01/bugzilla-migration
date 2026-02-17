"""
Bug Pydantic Models

Models for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
    - bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 1-180)
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class BugStatus(str, Enum):
    """
    Bug status values.

    Migrated from: bugzilla/Bugzilla/Status.pm
    Original: Bugzilla::Status valid statuses
    DB column: bugs.bug_status
    """
    UNCONFIRMED = "UNCONFIRMED"
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    REOPENED = "REOPENED"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"


class BugResolution(str, Enum):
    """
    Bug resolution values (used when status is RESOLVED/VERIFIED/CLOSED).

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 130, _check_resolution)
    DB column: bugs.resolution
    """
    NONE = ""
    FIXED = "FIXED"
    INVALID = "INVALID"
    WONTFIX = "WONTFIX"
    DUPLICATE = "DUPLICATE"
    WORKSFORME = "WORKSFORME"
    INCOMPLETE = "INCOMPLETE"


class BugPriority(str, Enum):
    """
    Bug priority values.

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 125, _check_priority)
    DB column: bugs.priority
    """
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"


class BugSeverity(str, Enum):
    """
    Bug severity values.

    Migrated from: bugzilla/Bugzilla/Bug.pm (line 111, _check_select_field for bug_severity)
    DB column: bugs.bug_severity
    """
    BLOCKER = "blocker"
    CRITICAL = "critical"
    MAJOR = "major"
    NORMAL = "normal"
    MINOR = "minor"
    TRIVIAL = "trivial"
    ENHANCEMENT = "enhancement"


# ============================================================================
# User Info Model
# ============================================================================

class UserInfo(BaseModel):
    """
    User information returned in bug responses.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm::_user_to_hash (lines 1361-1371)
    """
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1365
    id: int = Field(..., description="User ID")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1366
    real_name: str = Field(..., description="User's real name")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1367
    name: str = Field(..., description="User's login name")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1368
    email: str = Field(..., description="User's email address")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "real_name": "John Doe",
                "name": "jdoe@example.com",
                "email": "jdoe@example.com"
            }]
        }
    }


# ============================================================================
# Bug Create Request Model
# ============================================================================

class BugCreate(BaseModel):
    """
    Request model for creating a new bug.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)
        - bugzilla/Bugzilla/Bug.pm::create (lines 704-846)

    Required fields match Bugzilla's EXTRA_REQUIRED_FIELDS (Bug.pm line 297)
    """
    # Migrated from: bugzilla/Bugzilla/Bug.pm line 675 - Required
    product: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Product name (required)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 677 - Required
    component: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Component name (required)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 682 - Required
    # DB column: bugs.short_desc
    summary: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Bug summary (required)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 686 - Required
    # DB column: bugs.version
    version: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Product version (required)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 721 - Optional initial comment
    description: Optional[str] = Field(
        None,
        description="Initial bug description/comment"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 711
    # DB column: bugs.bug_severity
    severity: BugSeverity = Field(
        default=BugSeverity.NORMAL,
        description="Bug severity level"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 713
    # DB column: bugs.priority
    priority: BugPriority = Field(
        default=BugPriority.P3,
        description="Bug priority"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 694
    # DB column: bugs.assigned_to (references profiles.userid)
    assigned_to: Optional[str] = Field(
        None,
        description="Assignee email address"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 729
    # DB table: cc
    cc: list[str] = Field(
        default_factory=list,
        description="CC list (email addresses)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 715
    # DB column: bugs.op_sys
    op_sys: str = Field(
        default="All",
        description="Operating system"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 717
    # DB column: bugs.rep_platform
    platform: str = Field(
        default="All",
        description="Hardware platform"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 689
    # DB column: bugs.target_milestone
    target_milestone: Optional[str] = Field(
        None,
        description="Target milestone"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 692
    # DB column: bugs.bug_file_loc
    url: Optional[str] = Field(
        None,
        max_length=255,
        description="URL with more information"
    )

    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v: str) -> str:
        """
        Validate summary is not empty or whitespace.

        Migrated from: bugzilla/Bugzilla/Bug.pm::_check_short_desc
        """
        if not v.strip():
            raise ValueError('Summary cannot be empty or whitespace only')
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "product": "TestProduct",
                "component": "General",
                "summary": "Example bug summary",
                "version": "1.0",
                "description": "Detailed description of the issue",
                "severity": "normal",
                "priority": "P3",
                "assigned_to": "developer@example.com",
                "cc": ["manager@example.com"],
                "op_sys": "All",
                "platform": "All"
            }]
        }
    }


# ============================================================================
# Bug Update Request Model
# ============================================================================

class BugUpdate(BaseModel):
    """
    Request model for updating a bug.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)
        - bugzilla/Bugzilla/Bug.pm::update (lines 892-1000)

    All fields are optional - only provided fields are updated.
    """
    # Migrated from: bugzilla/Bugzilla/Bug.pm line 229
    # DB column: bugs.short_desc
    summary: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Bug summary"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 214
    # DB column: bugs.bug_status
    status: Optional[BugStatus] = Field(
        None,
        description="Bug status"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 227
    # DB column: bugs.resolution
    resolution: Optional[BugResolution] = Field(
        None,
        description="Bug resolution (required when status is RESOLVED)"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 222
    # DB column: bugs.priority
    priority: Optional[BugPriority] = Field(
        None,
        description="Bug priority"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 213
    # DB column: bugs.bug_severity
    severity: Optional[BugSeverity] = Field(
        None,
        description="Bug severity"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 211
    # DB column: bugs.assigned_to
    assigned_to: Optional[str] = Field(
        None,
        description="Assignee email address"
    )

    # DB table: cc
    cc: Optional[list[str]] = Field(
        None,
        description="CC list (email addresses) - replaces existing"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 230
    # DB column: bugs.status_whiteboard
    whiteboard: Optional[str] = Field(
        None,
        max_length=255,
        description="Status whiteboard"
    )

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 231
    # DB column: bugs.target_milestone
    target_milestone: Optional[str] = Field(
        None,
        description="Target milestone"
    )

    # For adding a comment during update
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 649
    comment: Optional[str] = Field(
        None,
        description="Comment to add with this update"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "status": "ASSIGNED",
                "assigned_to": "developer@example.com",
                "comment": "Taking this bug"
            }]
        }
    }


# ============================================================================
# Bug Response Model
# ============================================================================

class BugResponse(BaseModel):
    """
    Response model for bug data.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::_bug_to_hash (lines 1211-1358)
        - bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)
    """
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1222
    # DB column: bugs.bug_id
    id: int = Field(..., description="Bug ID")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1230
    # DB column: bugs.short_desc
    summary: str = Field(..., description="Bug summary")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1229
    # DB column: bugs.bug_status
    status: BugStatus = Field(..., description="Bug status")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1227
    # DB column: bugs.resolution
    resolution: Optional[str] = Field(None, description="Bug resolution")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1294
    # DB column: products.name via bugs.product_id
    product: str = Field(..., description="Product name")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1256
    # DB column: components.name via bugs.component_id
    component: str = Field(..., description="Component name")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1233
    # DB column: bugs.version
    version: str = Field(..., description="Product version")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1226
    # DB column: bugs.priority
    priority: BugPriority = Field(..., description="Bug priority")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1228
    # DB column: bugs.bug_severity
    severity: BugSeverity = Field(..., description="Bug severity")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1225
    # DB column: bugs.rep_platform
    platform: str = Field(..., description="Hardware platform")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1224
    # DB column: bugs.op_sys
    op_sys: str = Field(..., description="Operating system")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1244
    # DB column: bugs.assigned_to -> profiles.login_name
    assigned_to: str = Field(..., description="Assignee email")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1268
    # DB column: bugs.reporter -> profiles.login_name
    creator: str = Field(..., description="Reporter email")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1265
    # DB column: bugs.creation_ts
    creation_time: datetime = Field(..., description="Creation timestamp")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1291
    # DB column: bugs.delta_ts
    last_change_time: datetime = Field(..., description="Last change timestamp")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1223
    # DB column: bugs.everconfirmed
    is_confirmed: bool = Field(..., description="Has been confirmed")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1284
    is_open: bool = Field(..., description="Bug is still open")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1259
    # DB table: cc
    cc: list[str] = Field(default_factory=list, description="CC list")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1287
    # DB table: keywords
    keywords: list[str] = Field(default_factory=list, description="Keywords")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1248
    # DB table: dependencies (blocked column)
    blocks: list[int] = Field(default_factory=list, description="Bugs blocked by this")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1273
    # DB table: dependencies (dependson column)
    depends_on: list[int] = Field(default_factory=list, description="Dependencies")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1241
    # DB table: bugs_aliases
    alias: list[str] = Field(default_factory=list, description="Bug aliases")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1234
    # DB column: bugs.status_whiteboard
    whiteboard: str = Field(default="", description="Status whiteboard")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1231
    # DB column: bugs.target_milestone
    target_milestone: Optional[str] = Field(None, description="Target milestone")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1232
    # DB column: bugs.bug_file_loc
    url: str = Field(default="", description="URL field")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "summary": "Example bug summary",
                "status": "NEW",
                "resolution": None,
                "product": "TestProduct",
                "component": "General",
                "version": "1.0",
                "priority": "P3",
                "severity": "normal",
                "platform": "All",
                "op_sys": "All",
                "assigned_to": "developer@example.com",
                "creator": "reporter@example.com",
                "creation_time": "2024-01-15T10:30:00Z",
                "last_change_time": "2024-01-15T10:30:00Z",
                "is_confirmed": True,
                "is_open": True,
                "cc": ["manager@example.com"],
                "keywords": [],
                "blocks": [],
                "depends_on": [],
                "alias": [],
                "whiteboard": "",
                "target_milestone": "1.1",
                "url": ""
            }]
        }
    }


# ============================================================================
# Comment Models
# ============================================================================

class CommentCreate(BaseModel):
    """
    Request model for adding a comment to a bug.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)
    """
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 993
    comment: str = Field(
        ...,
        min_length=1,
        description="Comment text (required)"
    )

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1001
    is_private: bool = Field(
        default=False,
        description="Whether comment is private (insider only)"
    )

    @field_validator('comment')
    @classmethod
    def validate_comment(cls, v: str) -> str:
        """Validate comment is not empty or whitespace."""
        if not v.strip():
            raise ValueError('Comment cannot be empty or whitespace only')
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "comment": "This is a comment on the bug.",
                "is_private": False
            }]
        }
    }


class CommentResponse(BaseModel):
    """
    Response model for a bug comment.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::_translate_comment (lines 366-388)
    """
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 371
    # DB column: longdescs.comment_id
    id: int = Field(..., description="Comment ID")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 372
    # DB column: longdescs.bug_id
    bug_id: int = Field(..., description="Bug ID")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 373
    # DB column: longdescs.who -> profiles.login_name
    creator: str = Field(..., description="Comment author email")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 375
    # DB column: longdescs.bug_when
    creation_time: datetime = Field(..., description="Comment timestamp")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 377
    # DB column: longdescs.thetext
    text: str = Field(..., description="Comment text")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 376
    # DB column: longdescs.isprivate
    is_private: bool = Field(..., description="Is private comment")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 379
    count: int = Field(..., description="Comment number (0-indexed)")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 378
    attachment_id: Optional[int] = Field(None, description="Related attachment ID")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 456,
                "bug_id": 123,
                "creator": "commenter@example.com",
                "creation_time": "2024-01-15T10:30:00Z",
                "text": "This is a comment.",
                "is_private": False,
                "count": 0,
                "attachment_id": None
            }]
        }
    }


# ============================================================================
# Bug Search Models
# ============================================================================

class BugSearchParams(BaseModel):
    """
    Query parameters for bug search.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)
    """
    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 548
    summary: Optional[str] = Field(None, description="Search in summary")

    # Filter by product
    product: Optional[str] = Field(None, description="Filter by product")

    # Filter by component
    component: Optional[str] = Field(None, description="Filter by component")

    # Filter by status
    status: Optional[BugStatus] = Field(None, description="Filter by status")

    # Filter by assignee
    assigned_to: Optional[str] = Field(None, description="Filter by assignee email")

    # Filter by reporter
    creator: Optional[str] = Field(None, description="Filter by reporter email")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 515
    limit: int = Field(default=20, ge=1, le=1000, description="Max results")

    # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 509
    offset: int = Field(default=0, ge=0, description="Result offset")


class BugSearchResponse(BaseModel):
    """
    Response model for bug search results.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::search return (line 600)
    """
    bugs: list[BugResponse] = Field(..., description="List of matching bugs")
    total_count: int = Field(..., description="Total number of matching bugs")


# ============================================================================
# Bug Create/Update Response Models
# ============================================================================

class BugCreateResponse(BaseModel):
    """
    Response model for bug creation.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::create (line 757)
    """
    id: int = Field(..., description="Created bug ID")

    model_config = {
        "json_schema_extra": {
            "examples": [{"id": 123}]
        }
    }


class FieldChange(BaseModel):
    """Model for a single field change in bug update response."""
    removed: str = Field(..., description="Previous value")
    added: str = Field(..., description="New value")


class BugUpdateResponse(BaseModel):
    """
    Response model for bug update.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::update (lines 696-727)
    """
    id: int = Field(..., description="Bug ID")
    last_change_time: datetime = Field(..., description="Update timestamp")
    changes: dict[str, FieldChange] = Field(
        default_factory=dict,
        description="Fields that changed"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "last_change_time": "2024-01-16T14:20:00Z",
                "changes": {
                    "status": {"removed": "NEW", "added": "ASSIGNED"},
                    "assigned_to": {"removed": "", "added": "dev@example.com"}
                }
            }]
        }
    }


class CommentCreateResponse(BaseModel):
    """
    Response model for comment creation.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::add_comment (line 1014)
    """
    id: int = Field(..., description="Created comment ID")

    model_config = {
        "json_schema_extra": {
            "examples": [{"id": 456}]
        }
    }


class BugCommentsResponse(BaseModel):
    """
    Response model for getting bug comments.

    Migrated from:
        - bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)
    """
    bug_id: int = Field(..., description="Bug ID")
    comments: list[CommentResponse] = Field(..., description="List of comments")

