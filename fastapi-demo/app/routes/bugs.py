"""
Bug Routes - FastAPI route handlers for Bug REST API operations.

Migrated from:
    - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 1-180)
    - Handler: bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)

This module provides REST API endpoints for bug operations matching
the Bugzilla REST API contract where possible.
"""

from fastapi import APIRouter, Depends, Query, status
from typing import Optional

from app.models.bugs import (
    AttachmentListResponse,
    Bug,
    BugCreate,
    BugCreateResponse,
    BugGetResponse,
    BugHistory,
    BugSearchParams,
    BugSearchResponse,
    BugStatus,
    BugUpdate,
    BugUpdateResponse,
    BugUpdateResult,
    Comment,
    CommentCreate,
    CommentCreateResponse,
    CommentListResponse,
    HistoryResponse,
    Priority,
    Resolution,
    Severity,
)
from app.services.bugs_service import bugs_service

router = APIRouter(
    prefix="/api/v1/bugs",
    tags=["bugs"],
    responses={404: {"description": "Bug not found"}},
)


@router.get(
    "/{bug_id}",
    response_model=BugGetResponse,
    summary="Get bug by ID",
    description="Retrieve a bug by its ID.",
)
async def get_bug(bug_id: int) -> BugGetResponse:
    """
    Get bug details by ID.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 30)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)

    Original endpoint: GET /rest/bug/{id}

    Args:
        bug_id: The bug ID to retrieve.

    Returns:
        BugGetResponse: Bug data wrapped in response model.
    """
    bug = await bugs_service.get_bug(bug_id)
    return BugGetResponse(bugs=[bug], faults=[])


@router.get(
    "",
    response_model=BugSearchResponse,
    summary="Search bugs",
    description="Search for bugs with various filter criteria.",
)
async def search_bugs(
    product: Optional[list[str]] = Query(None, description="Product names"),
    component: Optional[list[str]] = Query(None, description="Component names"),
    version: Optional[list[str]] = Query(None, description="Versions"),
    status: Optional[list[BugStatus]] = Query(None, description="Bug statuses"),
    resolution: Optional[list[Resolution]] = Query(None, description="Resolutions"),
    creator: Optional[str] = Query(None, description="Reporter email"),
    assigned_to: Optional[str] = Query(None, description="Assignee email"),
    qa_contact: Optional[str] = Query(None, description="QA contact"),
    summary: Optional[str] = Query(None, description="Summary text search"),
    severity: Optional[list[Severity]] = Query(None, description="Severities"),
    priority: Optional[list[Priority]] = Query(None, description="Priorities"),
    limit: Optional[int] = Query(None, ge=0, le=1000, description="Max results"),
    offset: Optional[int] = Query(None, ge=0, description="Result offset"),
) -> BugSearchResponse:
    """
    Search bugs with filter criteria.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 21)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)

    Original endpoint: GET /rest/bug

    Args:
        product: Filter by product names.
        component: Filter by component names.
        version: Filter by versions.
        status: Filter by bug statuses.
        resolution: Filter by resolutions.
        creator: Filter by creator email.
        assigned_to: Filter by assignee email.
        qa_contact: Filter by QA contact email.
        summary: Text search in summary.
        severity: Filter by severities.
        priority: Filter by priorities.
        limit: Maximum number of results.
        offset: Result offset for pagination.

    Returns:
        BugSearchResponse: List of matching bugs.
    """
    params = BugSearchParams(
        product=product,
        component=component,
        version=version,
        status=status,
        resolution=resolution,
        creator=creator,
        assigned_to=assigned_to,
        qa_contact=qa_contact,
        summary=summary,
        severity=severity,
        priority=priority,
        limit=limit,
        offset=offset,
    )
    bugs = await bugs_service.search_bugs(params)
    return BugSearchResponse(bugs=bugs)


@router.post(
    "",
    response_model=BugCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create bug",
    description="Create a new bug.",
)
async def create_bug(bug_data: BugCreate) -> BugCreateResponse:
    """
    Create a new bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 24)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)

    Original endpoint: POST /rest/bug

    Args:
        bug_data: Bug creation data.

    Returns:
        BugCreateResponse: Created bug ID.
    """
    bug_id = await bugs_service.create_bug(bug_data)
    return BugCreateResponse(id=bug_id)


@router.put(
    "/{bug_id}",
    response_model=BugUpdateResponse,
    summary="Update bug",
    description="Update an existing bug.",
)
async def update_bug(bug_id: int, update_data: BugUpdate) -> BugUpdateResponse:
    """
    Update an existing bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 34)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)

    Original endpoint: PUT /rest/bug/{id}

    Args:
        bug_id: Bug ID to update.
        update_data: Update data.

    Returns:
        BugUpdateResponse: Update result with changes.
    """
    result = await bugs_service.update_bug(bug_id, update_data)
    return BugUpdateResponse(bugs=[result])


@router.get(
    "/{bug_id}/comments",
    response_model=CommentListResponse,
    summary="Get bug comments",
    description="Get all comments for a bug.",
)
async def get_comments(bug_id: int) -> CommentListResponse:
    """
    Get comments for a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 38)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)

    Original endpoint: GET /rest/bug/{id}/comment

    Args:
        bug_id: Bug ID.

    Returns:
        CommentListResponse: Comments for the bug.
    """
    comments = await bugs_service.get_comments(bug_id)
    return CommentListResponse(
        bugs={bug_id: {"comments": comments}},
        comments={c.id: c for c in comments}
    )


@router.post(
    "/{bug_id}/comments",
    response_model=CommentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add comment",
    description="Add a comment to a bug.",
)
async def add_comment(bug_id: int, comment_data: CommentCreate) -> CommentCreateResponse:
    """
    Add a comment to a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 42)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)

    Original endpoint: POST /rest/bug/{id}/comment

    Args:
        bug_id: Bug ID.
        comment_data: Comment data.

    Returns:
        CommentCreateResponse: Created comment ID.
    """
    comment_id = await bugs_service.add_comment(bug_id, comment_data)
    return CommentCreateResponse(id=comment_id)


@router.get(
    "/{bug_id}/history",
    response_model=HistoryResponse,
    summary="Get bug history",
    description="Get change history for a bug.",
)
async def get_history(bug_id: int) -> HistoryResponse:
    """
    Get history for a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 53)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::history (lines 436-489)

    Original endpoint: GET /rest/bug/{id}/history

    Args:
        bug_id: Bug ID.

    Returns:
        HistoryResponse: Bug change history.
    """
    history = await bugs_service.get_history(bug_id)
    return HistoryResponse(bugs=[history])


@router.get(
    "/{bug_id}/attachments",
    response_model=AttachmentListResponse,
    summary="Get bug attachments",
    description="Get all attachments for a bug.",
)
async def get_attachments(bug_id: int) -> AttachmentListResponse:
    """
    Get attachments for a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 58)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::attachments (lines 1060-1093)

    Original endpoint: GET /rest/bug/{id}/attachment

    Args:
        bug_id: Bug ID.

    Returns:
        AttachmentListResponse: Attachments for the bug.
    """
    attachments = await bugs_service.get_attachments(bug_id)
    return AttachmentListResponse(
        bugs={bug_id: attachments},
        attachments={a.id: a for a in attachments}
    )

