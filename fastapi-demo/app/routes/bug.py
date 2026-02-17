"""
Bug Route Handlers

REST API endpoints for bug operations.

Migrated from:
    - bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 1-180)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.models.bug import (
    BugCreate,
    BugUpdate,
    BugResponse,
    BugStatus,
    BugSearchParams,
    BugSearchResponse,
    BugCreateResponse,
    BugUpdateResponse,
    CommentCreate,
    CommentResponse,
    CommentCreateResponse,
    BugCommentsResponse,
)
from app.services.bug_service import bug_service


router = APIRouter(
    prefix="/api/v1/bugs",
    tags=["bugs"],
    responses={
        404: {"description": "Bug not found"},
        422: {"description": "Validation error"},
    },
)


@router.get(
    "/{bug_id}",
    response_model=BugResponse,
    summary="Get bug by ID",
    description="Retrieve a bug by its ID.",
)
async def get_bug(bug_id: int) -> BugResponse:
    """
    Get bug details by ID.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 30-44)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)

    Original endpoint: GET /rest/bug/{id}

    Args:
        bug_id: The bug ID to retrieve

    Returns:
        BugResponse with full bug details

    Raises:
        HTTPException: 404 if bug not found
    """
    return await bug_service.get_bug(bug_id)


@router.post(
    "",
    response_model=BugCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new bug",
    description="Create a new bug with the provided details.",
)
async def create_bug(bug_data: BugCreate) -> BugCreateResponse:
    """
    Create a new bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 23-27)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)

    Original endpoint: POST /rest/bug (returns 201 Created)

    Args:
        bug_data: Bug creation data

    Returns:
        BugCreateResponse with the created bug ID
    """
    # In a real implementation, creator would come from authentication
    creator = "api-user@example.com"
    bug_id = await bug_service.create_bug(bug_data, creator)
    return BugCreateResponse(id=bug_id)


@router.put(
    "/{bug_id}",
    response_model=BugUpdateResponse,
    summary="Update a bug",
    description="Update an existing bug with the provided fields.",
)
async def update_bug(bug_id: int, bug_data: BugUpdate) -> BugUpdateResponse:
    """
    Update an existing bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 38-43)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)

    Original endpoint: PUT /rest/bug/{id}

    Args:
        bug_id: The bug ID to update
        bug_data: Fields to update (only provided fields are changed)

    Returns:
        BugUpdateResponse with bug ID, timestamp, and changes

    Raises:
        HTTPException: 404 if bug not found
    """
    updater = "api-user@example.com"
    bug, changes = await bug_service.update_bug(bug_id, bug_data, updater)
    return BugUpdateResponse(
        id=bug.id,
        last_change_time=bug.last_change_time,
        changes=changes
    )


@router.get(
    "",
    response_model=BugSearchResponse,
    summary="Search bugs",
    description="Search for bugs matching the provided criteria.",
)
async def search_bugs(
    summary: Optional[str] = Query(None, description="Search in summary"),
    product: Optional[str] = Query(None, description="Filter by product"),
    component: Optional[str] = Query(None, description="Filter by component"),
    status: Optional[BugStatus] = Query(None, description="Filter by status"),
    assigned_to: Optional[str] = Query(None, description="Filter by assignee"),
    creator: Optional[str] = Query(None, description="Filter by reporter"),
    limit: int = Query(20, ge=1, le=1000, description="Max results"),
    offset: int = Query(0, ge=0, description="Result offset"),
) -> BugSearchResponse:
    """
    Search for bugs.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 23-25)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)

    Original endpoint: GET /rest/bug

    Args:
        summary: Search term for bug summary
        product: Filter by product name
        component: Filter by component name
        status: Filter by bug status
        assigned_to: Filter by assignee email
        creator: Filter by reporter email
        limit: Maximum number of results (default 20)
        offset: Offset for pagination (default 0)

    Returns:
        BugSearchResponse with matching bugs and total count
    """
    params = BugSearchParams(
        summary=summary,
        product=product,
        component=component,
        status=status,
        assigned_to=assigned_to,
        creator=creator,
        limit=limit,
        offset=offset,
    )
    bugs, total_count = await bug_service.search_bugs(params)
    return BugSearchResponse(bugs=bugs, total_count=total_count)


# ============================================================================
# Bug Comments Endpoints
# ============================================================================

@router.get(
    "/{bug_id}/comments",
    response_model=BugCommentsResponse,
    summary="Get bug comments",
    description="Get all comments for a bug.",
)
async def get_bug_comments(bug_id: int) -> BugCommentsResponse:
    """
    Get comments for a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 45-52)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)

    Original endpoint: GET /rest/bug/{id}/comment

    Args:
        bug_id: The bug ID

    Returns:
        BugCommentsResponse with bug ID and list of comments

    Raises:
        HTTPException: 404 if bug not found
    """
    comments = await bug_service.get_comments(bug_id)
    return BugCommentsResponse(bug_id=bug_id, comments=comments)


@router.post(
    "/{bug_id}/comments",
    response_model=CommentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a comment",
    description="Add a new comment to a bug.",
)
async def add_bug_comment(bug_id: int, comment_data: CommentCreate) -> CommentCreateResponse:
    """
    Add a comment to a bug.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (lines 53-59)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)

    Original endpoint: POST /rest/bug/{id}/comment (returns 201 Created)

    Args:
        bug_id: The bug ID
        comment_data: Comment text and privacy setting

    Returns:
        CommentCreateResponse with the created comment ID

    Raises:
        HTTPException: 404 if bug not found
    """
    # In a real implementation, creator would come from authentication
    creator = "api-user@example.com"
    comment_id = await bug_service.add_comment(bug_id, comment_data, creator)
    return CommentCreateResponse(id=comment_id)

