"""
Bug API Routes

REST API endpoints for Bug operations.

Migrated from:
    - bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query, status

from app.models.bug import (
    Bug,
    BugCreate,
    BugCreateResponse,
    BugListResponse,
    BugResponse,
    BugUpdate,
    BugUpdateResponse,
    CommentCreate,
    CommentCreateResponse,
    CommentListResponse,
    HistoryResponse,
)
from app.services import bug_service

router = APIRouter(prefix="/bugs", tags=["bugs"])


@router.get("/{bug_id}", response_model=BugResponse)
async def get_bug(bug_id: int) -> BugResponse:
    """
    Get a single bug by ID.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 25)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)

    Original endpoint: GET /rest/bug/{id}

    Args:
        bug_id: The bug ID to retrieve

    Returns:
        Bug details
    """
    bug = await bug_service.get_bug(bug_id)
    return BugResponse(bug=bug)


@router.get("", response_model=BugListResponse)
async def search_bugs(
    product: Optional[str] = Query(None, description="Filter by product"),
    component: Optional[str] = Query(None, description="Filter by component"),
    status: Optional[str] = Query(None, alias="bug_status", description="Filter by status"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    assigned_to: Optional[str] = Query(None, description="Filter by assignee"),
    creator: Optional[str] = Query(None, description="Filter by reporter"),
    limit: int = Query(100, ge=1, le=1000, description="Max results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
) -> BugListResponse:
    """
    Search for bugs matching criteria.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 20)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)

    Original endpoint: GET /rest/bug

    Returns:
        List of matching bugs with total count
    """
    bugs, total = await bug_service.search_bugs(
        product=product,
        component=component,
        bug_status=status,
        severity=severity,
        priority=priority,
        assigned_to=assigned_to,
        creator=creator,
        limit=limit,
        offset=offset,
    )
    return BugListResponse(bugs=bugs, total=total)


@router.post("", response_model=BugCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_bug(bug_data: BugCreate) -> BugCreateResponse:
    """
    Create a new bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 30)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)

    Original endpoint: POST /rest/bug

    Args:
        bug_data: Bug creation data

    Returns:
        ID of created bug
    """
    bug_id = await bug_service.create_bug(bug_data)
    return BugCreateResponse(id=bug_id)


@router.put("/{bug_id}", response_model=BugUpdateResponse)
async def update_bug(bug_id: int, update_data: BugUpdate) -> BugUpdateResponse:
    """
    Update a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 35)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)

    Original endpoint: PUT /rest/bug/{id}

    Args:
        bug_id: Bug ID to update
        update_data: Fields to update

    Returns:
        Update result with changes
    """
    bug = await bug_service.get_bug(bug_id)  # Validate bug exists
    last_change_time, changes = await bug_service.update_bug(bug_id, update_data)
    return BugUpdateResponse(
        id=bug_id,
        last_change_time=last_change_time,
        changes=changes,
        alias=bug.alias,
    )


@router.get("/{bug_id}/comments", response_model=CommentListResponse)
async def get_comments(bug_id: int) -> CommentListResponse:
    """
    Get comments for a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 45)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)

    Original endpoint: GET /rest/bug/{id}/comment

    Args:
        bug_id: Bug ID to get comments for

    Returns:
        List of comments
    """
    comments = await bug_service.get_comments(bug_id)
    return CommentListResponse(comments=comments)


@router.post(
    "/{bug_id}/comments",
    response_model=CommentCreateResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_comment(bug_id: int, comment_data: CommentCreate) -> CommentCreateResponse:
    """
    Add a comment to a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 50)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)

    Original endpoint: POST /rest/bug/{id}/comment

    Args:
        bug_id: Bug ID to comment on
        comment_data: Comment data

    Returns:
        ID of created comment
    """
    comment_id = await bug_service.add_comment(
        bug_id,
        comment_data.text,
        comment_data.is_private,
    )
    return CommentCreateResponse(id=comment_id)


@router.get("/{bug_id}/history", response_model=HistoryResponse)
async def get_history(
    bug_id: int,
    new_since: Optional[datetime] = Query(None, description="Filter changes after date")
) -> HistoryResponse:
    """
    Get bug history.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 55)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::history (lines 436-489)

    Original endpoint: GET /rest/bug/{id}/history

    Args:
        bug_id: Bug ID to get history for
        new_since: Optional filter for changes after this time

    Returns:
        Bug history with list of changes
    """
    # Get bug to verify it exists and get alias
    bug = await bug_service.get_bug(bug_id)
    history = await bug_service.get_history(bug_id, new_since)
    return HistoryResponse(
        bug_id=bug_id,
        alias=bug.alias,
        history=history,
    )

