"""
Bug Service Layer

Business logic for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
"""

from datetime import datetime, timezone
from typing import Optional


def _utcnow() -> datetime:
    """Return current UTC time as timezone-aware datetime."""
    return datetime.now(timezone.utc)

from fastapi import HTTPException, status

from app.models.bug import (
    Bug,
    BugCreate,
    BugSummary,
    BugUpdate,
    ChangeDetail,
    Comment,
    HistoryChange,
    HistoryEntry,
)


# -----------------------------------------------------------------------------
# In-memory storage for demo purposes
# In production, this would be replaced with database operations
# -----------------------------------------------------------------------------

_bugs_db: dict[int, dict] = {}
_comments_db: dict[int, list[dict]] = {}
_history_db: dict[int, list[dict]] = {}
_next_bug_id = 1
_next_comment_id = 1


def _init_demo_data() -> None:
    """Initialize demo data for testing."""
    global _next_bug_id, _next_comment_id
    
    if _bugs_db:
        return
    
    # Create a sample bug
    _bugs_db[1] = {
        "id": 1,
        "summary": "Sample bug for testing",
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
        "cc": [],
        "creation_time": datetime(2024, 1, 15, 10, 0, 0),
        "last_change_time": datetime(2024, 1, 15, 10, 0, 0),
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
        "is_creator_accessible": True,
    }
    
    _comments_db[1] = [{
        "id": 1,
        "bug_id": 1,
        "creator": "reporter@example.com",
        "creation_time": datetime(2024, 1, 15, 10, 0, 0),
        "text": "This is the initial bug description.",
        "is_private": False,
        "count": 0,
        "attachment_id": None,
        "tags": [],
    }]
    
    _history_db[1] = []
    _next_bug_id = 2
    _next_comment_id = 2


# Initialize demo data
_init_demo_data()


# -----------------------------------------------------------------------------
# Service Functions
# -----------------------------------------------------------------------------

async def get_bug(bug_id: int) -> Bug:
    """
    Get a single bug by ID.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: get (lines 390-431)

    Args:
        bug_id: The bug ID to retrieve

    Returns:
        Bug object with full details

    Raises:
        HTTPException: 404 if bug not found
    """
    if bug_id not in _bugs_db:
        # Source: bugzilla/Bugzilla/Bug.pm:391-393
        # Original: ThrowUserError("bug_id_does_not_exist", {bug_id => $id})
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bug {bug_id} does not exist"
        )
    
    return Bug(**_bugs_db[bug_id])


async def search_bugs(
    product: Optional[str] = None,
    component: Optional[str] = None,
    bug_status: Optional[str] = None,
    severity: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[str] = None,
    creator: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> tuple[list[BugSummary], int]:
    """
    Search for bugs matching criteria.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: search (lines 491-601)

    Returns:
        Tuple of (list of matching bugs, total count)
    """
    results = []

    for bug_data in _bugs_db.values():
        # Apply filters
        if product and bug_data["product"] != product:
            continue
        if component and bug_data["component"] != component:
            continue
        if bug_status and bug_data["status"] != bug_status:
            continue
        if severity and bug_data["severity"] != severity:
            continue
        if priority and bug_data["priority"] != priority:
            continue
        if assigned_to and bug_data["assigned_to"] != assigned_to:
            continue
        if creator and bug_data["creator"] != creator:
            continue

        results.append(BugSummary(
            id=bug_data["id"],
            summary=bug_data["summary"],
            status=bug_data["status"],
            resolution=bug_data["resolution"],
            severity=bug_data["severity"],
            priority=bug_data["priority"],
            product=bug_data["product"],
            component=bug_data["component"],
            assigned_to=bug_data["assigned_to"],
            last_change_time=bug_data["last_change_time"],
        ))

    total = len(results)

    # Apply pagination
    results = results[offset:offset + limit]

    return results, total


async def create_bug(bug_data: BugCreate, creator_email: str = "user@example.com") -> int:
    """
    Create a new bug.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: create (lines 730-758)
    Business logic from: bugzilla/Bugzilla/Bug.pm create (lines 704-846)

    Args:
        bug_data: Bug creation data
        creator_email: Email of the user creating the bug

    Returns:
        ID of created bug
    """
    global _next_bug_id, _next_comment_id

    now = _utcnow()
    bug_id = _next_bug_id
    _next_bug_id += 1

    # Determine if bug is open based on status
    # Source: bugzilla/Bugzilla/Bug.pm:193-194
    is_open = True  # New bugs are always open

    _bugs_db[bug_id] = {
        "id": bug_id,
        "summary": bug_data.summary,
        "status": "UNCONFIRMED",  # Default initial status
        "resolution": None,
        "severity": bug_data.severity,
        "priority": bug_data.priority,
        "product": bug_data.product,
        "component": bug_data.component,
        "version": bug_data.version,
        "target_milestone": bug_data.target_milestone or "---",
        "op_sys": bug_data.op_sys,
        "platform": bug_data.platform,
        "assigned_to": bug_data.assigned_to or "unassigned@example.com",
        "creator": creator_email,
        "qa_contact": bug_data.qa_contact,
        "cc": bug_data.cc,
        "creation_time": now,
        "last_change_time": now,
        "blocks": bug_data.blocks,
        "depends_on": bug_data.depends_on,
        "dupe_of": None,
        "url": bug_data.url or "",
        "whiteboard": bug_data.whiteboard or "",
        "keywords": bug_data.keywords,
        "groups": bug_data.groups,
        "alias": bug_data.alias,
        "see_also": [],
        "is_open": is_open,
        "is_confirmed": False,
        "is_cc_accessible": True,
        "is_creator_accessible": True,
    }

    # Create initial comment from description
    # Source: bugzilla/Bugzilla/Bug.pm:755-760
    comment_id = _next_comment_id
    _next_comment_id += 1

    _comments_db[bug_id] = [{
        "id": comment_id,
        "bug_id": bug_id,
        "creator": creator_email,
        "creation_time": now,
        "text": bug_data.description or "",
        "is_private": False,
        "count": 0,
        "attachment_id": None,
        "tags": [],
    }]

    _history_db[bug_id] = []

    return bug_id


async def update_bug(
    bug_id: int,
    update_data: BugUpdate,
    updater_email: str = "user@example.com"
) -> tuple[datetime, dict[str, ChangeDetail]]:
    """
    Update a bug.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: update (lines 630-728)
    Business logic from: bugzilla/Bugzilla/Bug.pm set_* methods

    Args:
        bug_id: Bug ID to update
        update_data: Update data
        updater_email: Email of user making the update

    Returns:
        Tuple of (last_change_time, changes dict)

    Raises:
        HTTPException: 404 if bug not found
    """
    if bug_id not in _bugs_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bug {bug_id} does not exist"
        )

    bug = _bugs_db[bug_id]
    changes: dict[str, ChangeDetail] = {}
    now = _utcnow()
    history_changes = []

    # Update simple fields
    # Source: bugzilla/Bugzilla/Bug.pm set_* methods (lines 2300-2800)
    simple_fields = [
        "summary", "status", "resolution", "severity", "priority",
        "assigned_to", "qa_contact", "version", "component",
        "target_milestone", "url", "whiteboard", "op_sys", "platform"
    ]

    for field in simple_fields:
        new_value = getattr(update_data, field, None)
        if new_value is not None and bug.get(field) != new_value:
            old_value = bug.get(field) or ""
            bug[field] = new_value
            changes[field] = ChangeDetail(removed=str(old_value), added=str(new_value))
            history_changes.append({
                "field_name": field,
                "removed": str(old_value),
                "added": str(new_value),
                "attachment_id": None,
            })

    # Handle CC list modifications
    # Source: bugzilla/Bugzilla/Bug.pm:2125-2160
    if update_data.cc_add:
        for email in update_data.cc_add:
            if email not in bug["cc"]:
                bug["cc"].append(email)
                changes.setdefault("cc", ChangeDetail(removed="", added=""))
                changes["cc"].added += f"{email}, "

    if update_data.cc_remove:
        for email in update_data.cc_remove:
            if email in bug["cc"]:
                bug["cc"].remove(email)
                changes.setdefault("cc", ChangeDetail(removed="", added=""))
                changes["cc"].removed += f"{email}, "

    # Handle duplicate marking
    # Source: bugzilla/Bugzilla/Bug.pm:2441-2475
    if update_data.dupe_of is not None:
        if update_data.dupe_of not in _bugs_db:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duplicate target bug {update_data.dupe_of} does not exist"
            )
        old_dupe = bug.get("dupe_of")
        bug["dupe_of"] = update_data.dupe_of
        bug["status"] = "RESOLVED"
        bug["resolution"] = "DUPLICATE"
        changes["dupe_of"] = ChangeDetail(
            removed=str(old_dupe) if old_dupe else "",
            added=str(update_data.dupe_of)
        )

    # Update is_open based on status
    if "status" in changes:
        bug["is_open"] = bug["status"] not in ("RESOLVED", "VERIFIED", "CLOSED")

    # Update last_change_time
    bug["last_change_time"] = now

    # Record history
    if history_changes:
        _history_db[bug_id].append({
            "when": now,
            "who": updater_email,
            "changes": history_changes,
        })

    # Add comment if provided
    # Source: bugzilla/Bugzilla/WebService/Bug.pm:685-692
    if update_data.comment:
        await add_comment(
            bug_id,
            update_data.comment,
            update_data.comment_is_private,
            updater_email
        )

    return now, changes


async def get_comments(bug_id: int) -> list[Comment]:
    """
    Get all comments for a bug.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: comments (lines 287-344)

    Args:
        bug_id: Bug ID to get comments for

    Returns:
        List of comments

    Raises:
        HTTPException: 404 if bug not found
    """
    if bug_id not in _bugs_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bug {bug_id} does not exist"
        )

    comments_data = _comments_db.get(bug_id, [])
    return [Comment(**c) for c in comments_data]


async def add_comment(
    bug_id: int,
    text: str,
    is_private: bool = False,
    creator_email: str = "user@example.com"
) -> int:
    """
    Add a comment to a bug.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: add_comment (lines 985-1015)
    Business logic from: bugzilla/Bugzilla/Bug.pm add_comment (lines 3183-3240)

    Args:
        bug_id: Bug ID to comment on
        text: Comment text
        is_private: Whether comment is private
        creator_email: Email of comment author

    Returns:
        ID of created comment

    Raises:
        HTTPException: 404 if bug not found, 400 if text empty
    """
    global _next_comment_id

    if bug_id not in _bugs_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bug {bug_id} does not exist"
        )

    text = text.strip()
    if not text:
        # Source: bugzilla/Bugzilla/WebService/Bug.pm:993-995
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Comment text cannot be empty"
        )

    now = _utcnow()
    comment_id = _next_comment_id
    _next_comment_id += 1

    # Get the comment count for this bug
    existing_comments = _comments_db.get(bug_id, [])
    count = len(existing_comments)

    new_comment = {
        "id": comment_id,
        "bug_id": bug_id,
        "creator": creator_email,
        "creation_time": now,
        "text": text,
        "is_private": is_private,
        "count": count,
        "attachment_id": None,
        "tags": [],
    }

    if bug_id not in _comments_db:
        _comments_db[bug_id] = []
    _comments_db[bug_id].append(new_comment)

    # Update bug's last_change_time
    _bugs_db[bug_id]["last_change_time"] = now

    return comment_id


async def get_history(
    bug_id: int,
    new_since: Optional[datetime] = None
) -> list[HistoryEntry]:
    """
    Get bug history.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: history (lines 436-489)
    Data from: bugzilla/Bugzilla/Bug.pm get_activity (lines 4243-4400)

    Args:
        bug_id: Bug ID to get history for
        new_since: Optional filter for changes after this time

    Returns:
        List of history entries

    Raises:
        HTTPException: 404 if bug not found
    """
    if bug_id not in _bugs_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bug {bug_id} does not exist"
        )

    history_data = _history_db.get(bug_id, [])

    entries = []
    for entry in history_data:
        # Filter by new_since if provided
        if new_since and entry["when"] <= new_since:
            continue

        changes = [
            HistoryChange(
                field_name=c["field_name"],
                removed=c["removed"],
                added=c["added"],
                attachment_id=c.get("attachment_id"),
            )
            for c in entry["changes"]
        ]

        entries.append(HistoryEntry(
            when=entry["when"],
            who=entry["who"],
            changes=changes,
        ))

    return entries
