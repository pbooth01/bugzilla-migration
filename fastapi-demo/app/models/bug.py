"""
Bug Pydantic Models

Models for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
    - bugzilla/Bugzilla/Comment.pm (lines 1-647)
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# -----------------------------------------------------------------------------
# Enums
# Migrated from: bugzilla/Bugzilla/Bug.pm (lines 257-276) - FIELD_MAP constants
# -----------------------------------------------------------------------------

class BugStatus(str, Enum):
    """
    Bug status values.

    Migrated from: bugzilla/Bugzilla/Status.pm
    Original: Bugzilla default workflow statuses
    """
    UNCONFIRMED = "UNCONFIRMED"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"


class BugResolution(str, Enum):
    """
    Bug resolution values.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    Original: Standard Bugzilla resolutions
    """
    FIXED = "FIXED"
    INVALID = "INVALID"
    WONTFIX = "WONTFIX"
    DUPLICATE = "DUPLICATE"
    WORKSFORME = "WORKSFORME"
    INCOMPLETE = "INCOMPLETE"


class BugSeverity(str, Enum):
    """
    Bug severity values.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    """
    BLOCKER = "blocker"
    CRITICAL = "critical"
    MAJOR = "major"
    NORMAL = "normal"
    MINOR = "minor"
    TRIVIAL = "trivial"
    ENHANCEMENT = "enhancement"


class BugPriority(str, Enum):
    """
    Bug priority values.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    """
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"


# -----------------------------------------------------------------------------
# Supporting Models
# -----------------------------------------------------------------------------

class UserRef(BaseModel):
    """
    User reference model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: _user_to_hash (lines 1361-1372)
    """
    id: int = Field(..., description="User ID")
    name: str = Field(..., description="User login name")
    real_name: Optional[str] = Field(None, description="User's real name")
    email: Optional[str] = Field(None, description="User email")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "name": "admin@example.com",
                "real_name": "Admin User",
                "email": "admin@example.com"
            }]
        }
    }


class ChangeDetail(BaseModel):
    """
    Change detail for update responses.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 708-727)
    """
    removed: str = Field(..., description="Old value")
    added: str = Field(..., description="New value")


# -----------------------------------------------------------------------------
# Comment Models
# Migrated from: bugzilla/Bugzilla/Comment.pm (lines 35-46) - DB_COLUMNS
# -----------------------------------------------------------------------------

class Comment(BaseModel):
    """
    Bug comment model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: _translate_comment (lines 366-388)
    DB table: longdescs
    """
    id: int = Field(..., description="Comment ID (longdescs.comment_id)")
    bug_id: int = Field(..., description="Bug ID (longdescs.bug_id)")
    creator: str = Field(..., description="Comment author login")
    creation_time: datetime = Field(..., description="When comment was created")
    text: str = Field(..., description="Comment body (longdescs.thetext)")
    is_private: bool = Field(False, description="Private comment flag")
    count: int = Field(..., description="Comment number in bug")
    attachment_id: Optional[int] = Field(None, description="Related attachment ID")
    tags: list[str] = Field(default_factory=list, description="Comment tags")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 1,
                "bug_id": 123,
                "creator": "user@example.com",
                "creation_time": "2024-01-15T10:30:00Z",
                "text": "This is a comment on the bug.",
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
    text: str = Field(
        ...,
        min_length=1,
        description="Comment text (required, non-empty)"
    )
    is_private: bool = Field(
        False,
        description="Make comment private (insider group only)"
    )

    @field_validator('text')
    @classmethod
    def validate_text(cls, v: str) -> str:
        """Validate comment text is not empty or whitespace."""
        v = v.strip()
        if not v:
            raise ValueError('Comment text cannot be empty')
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "text": "This is a new comment.",
                "is_private": False
            }]
        }
    }


class CommentCreateResponse(BaseModel):
    """Response for comment creation."""
    id: int = Field(..., description="ID of created comment")


class CommentListResponse(BaseModel):
    """Response containing list of comments."""
    comments: list[Comment] = Field(..., description="List of comments")


# -----------------------------------------------------------------------------
# History Models
# Migrated from: bugzilla/Bugzilla/Bug.pm (lines 4243-4400) - get_activity
# -----------------------------------------------------------------------------

class HistoryChange(BaseModel):
    """
    Single field change in history.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 456-489)
    """
    field_name: str = Field(..., description="Name of changed field")
    removed: str = Field(..., description="Old value")
    added: str = Field(..., description="New value")
    attachment_id: Optional[int] = Field(None, description="Related attachment")


class HistoryEntry(BaseModel):
    """
    Single history entry (one changeset).

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 456-489)
    """
    when: datetime = Field(..., description="When change was made")
    who: str = Field(..., description="Who made the change")
    changes: list[HistoryChange] = Field(..., description="List of field changes")


class HistoryResponse(BaseModel):
    """Response containing bug history."""
    bug_id: int = Field(..., description="Bug ID")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    history: list[HistoryEntry] = Field(..., description="List of history entries")


# -----------------------------------------------------------------------------
# Bug Models
# Migrated from: bugzilla/Bugzilla/Bug.pm (lines 63-102) - DB_COLUMNS
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm (lines 1211-1359) - _bug_to_hash
# -----------------------------------------------------------------------------

class Bug(BaseModel):
    """
    Full bug details model.

    Migrated from:
        - bugzilla/Bugzilla/Bug.pm (lines 63-102) - DB_COLUMNS
        - bugzilla/Bugzilla/WebService/Bug.pm (lines 1211-1359) - _bug_to_hash
    DB table: bugs
    """
    # Core fields
    id: int = Field(..., description="Bug ID (bugs.bug_id)")
    summary: str = Field(..., description="Bug summary (bugs.short_desc)")
    status: str = Field(..., description="Current status (bugs.bug_status)")
    resolution: Optional[str] = Field(None, description="Resolution if closed")
    severity: str = Field(..., description="Severity level (bugs.bug_severity)")
    priority: str = Field(..., description="Priority level (bugs.priority)")

    # Product/component info
    product: str = Field(..., description="Product name")
    component: str = Field(..., description="Component name")
    version: str = Field(..., description="Product version")
    target_milestone: Optional[str] = Field(None, description="Target milestone")

    # Platform info
    op_sys: str = Field(..., description="Operating system")
    platform: str = Field(..., description="Platform/hardware")

    # User fields
    assigned_to: str = Field(..., description="Assignee login")
    creator: str = Field(..., description="Reporter login")
    qa_contact: Optional[str] = Field(None, description="QA contact login")
    cc: list[str] = Field(default_factory=list, description="CC list")

    # Timestamps
    creation_time: datetime = Field(..., description="When bug was created")
    last_change_time: datetime = Field(..., description="When bug was last changed")

    # Relationships
    blocks: list[int] = Field(default_factory=list, description="Bugs blocked by this")
    depends_on: list[int] = Field(default_factory=list, description="Dependencies")
    dupe_of: Optional[int] = Field(None, description="Duplicate of bug ID")

    # Additional fields
    url: Optional[str] = Field(None, description="Related URL")
    whiteboard: Optional[str] = Field(None, description="Status whiteboard")
    keywords: list[str] = Field(default_factory=list, description="Keywords")
    groups: list[str] = Field(default_factory=list, description="Group restrictions")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    see_also: list[str] = Field(default_factory=list, description="See Also URLs")

    # Boolean flags
    is_open: bool = Field(..., description="Is bug in open state")
    is_confirmed: bool = Field(True, description="Has bug been confirmed")
    is_cc_accessible: bool = Field(True, description="CC list can access")
    is_creator_accessible: bool = Field(True, description="Reporter can access")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "id": 123,
                "summary": "Example bug summary",
                "status": "CONFIRMED",
                "resolution": None,
                "severity": "normal",
                "priority": "P3",
                "product": "TestProduct",
                "component": "TestComponent",
                "version": "1.0",
                "target_milestone": "---",
                "op_sys": "All",
                "platform": "All",
                "assigned_to": "dev@example.com",
                "creator": "reporter@example.com",
                "qa_contact": None,
                "cc": ["observer@example.com"],
                "creation_time": "2024-01-15T10:00:00Z",
                "last_change_time": "2024-01-16T14:30:00Z",
                "blocks": [],
                "depends_on": [],
                "dupe_of": None,
                "url": "",
                "whiteboard": "",
                "keywords": [],
                "groups": [],
                "alias": [],
                "see_also": [],
                "is_open": True,
                "is_confirmed": True,
                "is_cc_accessible": True,
                "is_creator_accessible": True
            }]
        }
    }


class BugSummary(BaseModel):
    """
    Minimal bug info for list views.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: _bug_to_hash (lines 1211-1359) - filtered subset
    """
    id: int = Field(..., description="Bug ID")
    summary: str = Field(..., description="Bug summary")
    status: str = Field(..., description="Current status")
    resolution: Optional[str] = Field(None, description="Resolution if closed")
    severity: str = Field(..., description="Severity level")
    priority: str = Field(..., description="Priority level")
    product: str = Field(..., description="Product name")
    component: str = Field(..., description="Component name")
    assigned_to: str = Field(..., description="Assignee login")
    last_change_time: datetime = Field(..., description="Last change timestamp")


# -----------------------------------------------------------------------------
# Request Models
# Migrated from: bugzilla/Bugzilla/WebService/Bug.pm - create, update methods
# -----------------------------------------------------------------------------

class BugCreate(BaseModel):
    """
    Bug creation request model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: create (lines 730-758)
    Required fields from: bugzilla/Bugzilla/Bug.pm (lines 675-686)
    """
    # Required fields
    product: str = Field(..., min_length=1, description="Product name")
    component: str = Field(..., min_length=1, description="Component name")
    summary: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Bug summary"
    )
    version: str = Field(..., min_length=1, description="Product version")

    # Optional fields with defaults
    severity: str = Field("normal", description="Bug severity")
    priority: str = Field("P3", description="Bug priority")
    op_sys: str = Field("All", description="Operating system")
    platform: str = Field("All", description="Platform")

    # Optional user assignments
    assigned_to: Optional[str] = Field(None, description="Assignee email")
    qa_contact: Optional[str] = Field(None, description="QA contact email")
    cc: list[str] = Field(default_factory=list, description="CC list emails")

    # Optional content fields
    description: str = Field("", description="Initial bug description/comment")
    url: Optional[str] = Field(None, description="Related URL")
    whiteboard: Optional[str] = Field(None, description="Status whiteboard")
    keywords: list[str] = Field(default_factory=list, description="Keywords")
    alias: list[str] = Field(default_factory=list, description="Bug aliases")
    target_milestone: Optional[str] = Field(None, description="Target milestone")

    # Optional relationships
    blocks: list[int] = Field(default_factory=list, description="Bugs this blocks")
    depends_on: list[int] = Field(default_factory=list, description="Dependencies")

    # Optional flags
    groups: list[str] = Field(default_factory=list, description="Restriction groups")

    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v: str) -> str:
        """
        Validate summary is not empty or whitespace.

        Migrated from: bugzilla/Bugzilla/Bug.pm
        Original sub: _check_short_desc (line 1963)
        """
        v = v.strip()
        if not v:
            raise ValueError('Summary cannot be empty')
        return v

    @field_validator('alias')
    @classmethod
    def validate_alias(cls, v: list[str]) -> list[str]:
        """
        Validate bug aliases.

        Migrated from: bugzilla/Bugzilla/Bug.pm
        Original sub: _check_alias (lines 1404-1438)
        """
        validated = []
        for alias in v:
            alias = alias.strip()
            if not alias:
                continue
            if len(alias) > 40:
                raise ValueError(f'Alias "{alias}" too long (max 40 chars)')
            if alias.isdigit():
                raise ValueError(f'Alias "{alias}" cannot be numeric')
            if ',' in alias or ' ' in alias:
                raise ValueError(f'Alias "{alias}" cannot contain comma or space')
            validated.append(alias)
        return validated

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "product": "TestProduct",
                "component": "TestComponent",
                "summary": "Example bug summary",
                "version": "1.0",
                "severity": "normal",
                "priority": "P3",
                "description": "Detailed description of the bug."
            }]
        }
    }


class BugUpdate(BaseModel):
    """
    Bug update request model.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 630-728)
    """
    summary: Optional[str] = Field(None, max_length=255, description="New summary")
    status: Optional[str] = Field(None, description="New status")
    resolution: Optional[str] = Field(None, description="Resolution (when closing)")
    severity: Optional[str] = Field(None, description="New severity")
    priority: Optional[str] = Field(None, description="New priority")
    assigned_to: Optional[str] = Field(None, description="New assignee")
    qa_contact: Optional[str] = Field(None, description="New QA contact")
    version: Optional[str] = Field(None, description="New version")
    component: Optional[str] = Field(None, description="New component")
    target_milestone: Optional[str] = Field(None, description="New milestone")
    url: Optional[str] = Field(None, description="New URL")
    whiteboard: Optional[str] = Field(None, description="New whiteboard")
    op_sys: Optional[str] = Field(None, description="New OS")
    platform: Optional[str] = Field(None, description="New platform")

    # List modifications
    cc_add: list[str] = Field(default_factory=list, description="Add to CC")
    cc_remove: list[str] = Field(default_factory=list, description="Remove from CC")
    keywords_add: list[str] = Field(default_factory=list, description="Add keywords")
    keywords_remove: list[str] = Field(default_factory=list, description="Remove keywords")
    groups_add: list[str] = Field(default_factory=list, description="Add groups")
    groups_remove: list[str] = Field(default_factory=list, description="Remove groups")
    blocks_add: list[int] = Field(default_factory=list, description="Add to blocks")
    blocks_remove: list[int] = Field(default_factory=list, description="Remove blocks")
    depends_on_add: list[int] = Field(default_factory=list, description="Add depends")
    depends_on_remove: list[int] = Field(default_factory=list, description="Remove depends")

    # Comment with update
    comment: Optional[str] = Field(None, description="Comment to add with update")
    comment_is_private: bool = Field(False, description="Make comment private")

    # Duplicate handling
    dupe_of: Optional[int] = Field(None, description="Mark as duplicate of")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "status": "RESOLVED",
                "resolution": "FIXED",
                "comment": "Fixed in commit abc123"
            }]
        }
    }


# -----------------------------------------------------------------------------
# Response Models
# -----------------------------------------------------------------------------

class BugResponse(BaseModel):
    """Response containing a single bug."""
    bug: Bug


class BugListResponse(BaseModel):
    """Response containing list of bugs."""
    bugs: list[BugSummary] = Field(..., description="List of bugs")
    total: int = Field(..., description="Total count of matching bugs")


class BugCreateResponse(BaseModel):
    """Response for bug creation."""
    id: int = Field(..., description="ID of created bug")


class BugUpdateResponse(BaseModel):
    """
    Response for bug update.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 695-727)
    """
    id: int = Field(..., description="Bug ID")
    last_change_time: datetime = Field(..., description="New last change time")
    changes: dict[str, ChangeDetail] = Field(
        default_factory=dict,
        description="Dictionary of field changes"
    )
    alias: list[str] = Field(default_factory=list, description="Bug aliases")

