"""
Bug Service Layer

Business logic for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)

Note: This implementation uses in-memory storage for demonstration.
In production, this would be replaced with SQLAlchemy database operations.
"""

from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from app.models.bug import (
    BugCreate,
    BugUpdate,
    BugResponse,
    BugStatus,
    BugSeverity,
    BugPriority,
    BugSearchParams,
    CommentCreate,
    CommentResponse,
    FieldChange,
)


class BugService:
    """
    Service class for bug operations.

    Migrated from:
        - bugzilla/Bugzilla/Bug.pm (core bug operations)
        - bugzilla/Bugzilla/WebService/Bug.pm (API methods)

    This implementation uses in-memory storage for demonstration purposes.
    In a production environment, this would use SQLAlchemy for database operations.
    """

    def __init__(self):
        """Initialize with in-memory storage."""
        # In-memory bug storage
        # Migrated from: bugzilla/Bugzilla/Bug.pm DB_TABLE 'bugs' (line 50)
        self._bugs: dict[int, dict] = {}
        self._next_bug_id = 1

        # In-memory comment storage
        # Migrated from: bugzilla/Bugzilla/Comment.pm DB_TABLE 'longdescs'
        self._comments: dict[int, list[dict]] = {}
        self._next_comment_id = 1

        # Seed with sample data
        self._seed_data()

    def _seed_data(self) -> None:
        """Seed with sample bug data for demonstration."""
        sample_bug = {
            "id": 1,
            "summary": "Sample bug for testing",
            "status": BugStatus.NEW,
            "resolution": None,
            "product": "TestProduct",
            "component": "General",
            "version": "1.0",
            "priority": BugPriority.P3,
            "severity": BugSeverity.NORMAL,
            "platform": "All",
            "op_sys": "All",
            "assigned_to": "developer@example.com",
            "creator": "reporter@example.com",
            "creation_time": datetime.now(),
            "last_change_time": datetime.now(),
            "is_confirmed": True,
            "is_open": True,
            "cc": ["manager@example.com"],
            "keywords": [],
            "blocks": [],
            "depends_on": [],
            "alias": [],
            "whiteboard": "",
            "target_milestone": "1.1",
            "url": "",
        }
        self._bugs[1] = sample_bug
        self._next_bug_id = 2

        # Add sample comment
        sample_comment = {
            "id": 1,
            "bug_id": 1,
            "creator": "reporter@example.com",
            "creation_time": datetime.now(),
            "text": "This is the initial bug description.",
            "is_private": False,
            "count": 0,
            "attachment_id": None,
        }
        self._comments[1] = [sample_comment]
        self._next_comment_id = 2

    async def get_bug(self, bug_id: int) -> BugResponse:
        """
        Get a bug by ID.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::get (lines 390-431)
            - bugzilla/Bugzilla/Bug.pm::check (lines 372-403)

        Args:
            bug_id: The bug ID to retrieve

        Returns:
            BugResponse with bug data

        Raises:
            HTTPException: 404 if bug not found
        """
        if bug_id not in self._bugs:
            # Migrated from: bugzilla/Bugzilla/Bug.pm line 392
            # ThrowUserError("bug_id_does_not_exist", {bug_id => $id})
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} does not exist"
            )

        bug_data = self._bugs[bug_id]
        return BugResponse(**bug_data)

    async def create_bug(
        self,
        data: BugCreate,
        creator: str = "anonymous@example.com"
    ) -> int:
        """
        Create a new bug.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::create (lines 730-758)
            - bugzilla/Bugzilla/Bug.pm::create (lines 704-846)

        Args:
            data: Bug creation data
            creator: Email of the bug creator

        Returns:
            ID of the created bug
        """
        now = datetime.now()
        bug_id = self._next_bug_id
        self._next_bug_id += 1

        # Create bug record
        # Migrated from: bugzilla/Bugzilla/Bug.pm::create (lines 704-846)
        bug_data = {
            "id": bug_id,
            "summary": data.summary,
            "status": BugStatus.NEW,  # Default status for new bugs
            "resolution": None,
            "product": data.product,
            "component": data.component,
            "version": data.version,
            "priority": data.priority,
            "severity": data.severity,
            "platform": data.platform,
            "op_sys": data.op_sys,
            "assigned_to": data.assigned_to or f"default-{data.component}@example.com",
            "creator": creator,
            "creation_time": now,
            "last_change_time": now,
            "is_confirmed": False,  # New bugs start unconfirmed
            "is_open": True,
            "cc": list(data.cc),
            "keywords": [],
            "blocks": [],
            "depends_on": [],
            "alias": [],
            "whiteboard": "",
            "target_milestone": data.target_milestone,
            "url": data.url or "",
        }

        self._bugs[bug_id] = bug_data

        # Create initial comment if description provided
        # Migrated from: bugzilla/Bugzilla/Bug.pm lines 821-828
        if data.description:
            comment_data = {
                "id": self._next_comment_id,
                "bug_id": bug_id,
                "creator": creator,
                "creation_time": now,
                "text": data.description,
                "is_private": False,
                "count": 0,
                "attachment_id": None,
            }
            self._comments[bug_id] = [comment_data]
            self._next_comment_id += 1
        else:
            self._comments[bug_id] = []

        return bug_id

    async def update_bug(
        self,
        bug_id: int,
        data: BugUpdate,
        updater: str = "anonymous@example.com"
    ) -> tuple[BugResponse, dict[str, FieldChange]]:
        """
        Update an existing bug.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::update (lines 630-728)
            - bugzilla/Bugzilla/Bug.pm::update (lines 892-1000)

        Args:
            bug_id: The bug ID to update
            data: Fields to update
            updater: Email of the user making the update

        Returns:
            Tuple of (updated BugResponse, dict of changes)

        Raises:
            HTTPException: 404 if bug not found
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} does not exist"
            )

        bug_data = self._bugs[bug_id]
        changes: dict[str, FieldChange] = {}
        now = datetime.now()

        # Track changes for each updated field
        # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm lines 708-722
        update_fields = data.model_dump(exclude_unset=True, exclude={'comment'})

        for field, new_value in update_fields.items():
            if new_value is not None:
                old_value = bug_data.get(field)
                if old_value != new_value:
                    # Record the change
                    old_str = str(old_value) if old_value is not None else ""
                    new_str = str(new_value.value if hasattr(new_value, 'value') else new_value)
                    changes[field] = FieldChange(removed=old_str, added=new_str)
                    bug_data[field] = new_value

        # Update last_change_time
        bug_data["last_change_time"] = now

        # Update is_open based on status
        # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1284
        if "status" in update_fields:
            bug_data["is_open"] = bug_data["status"] in [
                BugStatus.NEW,
                BugStatus.ASSIGNED,
                BugStatus.REOPENED,
                BugStatus.UNCONFIRMED
            ]

        # Add comment if provided
        # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm lines 649-651
        if data.comment:
            await self.add_comment(
                bug_id,
                CommentCreate(comment=data.comment, is_private=False),
                updater
            )

        self._bugs[bug_id] = bug_data
        return BugResponse(**bug_data), changes

    async def search_bugs(self, params: BugSearchParams) -> tuple[list[BugResponse], int]:
        """
        Search for bugs matching criteria.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::search (lines 491-601)

        Args:
            params: Search parameters

        Returns:
            Tuple of (list of matching bugs, total count)
        """
        results = []

        for bug_data in self._bugs.values():
            # Apply filters
            if params.product and bug_data["product"] != params.product:
                continue
            if params.component and bug_data["component"] != params.component:
                continue
            if params.status and bug_data["status"] != params.status:
                continue
            if params.assigned_to and bug_data["assigned_to"] != params.assigned_to:
                continue
            if params.creator and bug_data["creator"] != params.creator:
                continue
            if params.summary:
                # Substring search in summary
                # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 552
                if params.summary.lower() not in bug_data["summary"].lower():
                    continue

            results.append(bug_data)

        total_count = len(results)

        # Apply pagination
        # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm lines 509-523
        start = params.offset
        end = start + params.limit
        paginated = results[start:end]

        return [BugResponse(**b) for b in paginated], total_count

    async def get_comments(self, bug_id: int) -> list[CommentResponse]:
        """
        Get comments for a bug.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::comments (lines 287-344)

        Args:
            bug_id: The bug ID

        Returns:
            List of comments

        Raises:
            HTTPException: 404 if bug not found
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} does not exist"
            )

        comments = self._comments.get(bug_id, [])
        return [CommentResponse(**c) for c in comments]

    async def add_comment(
        self,
        bug_id: int,
        data: CommentCreate,
        creator: str = "anonymous@example.com"
    ) -> int:
        """
        Add a comment to a bug.

        Migrated from:
            - bugzilla/Bugzilla/WebService/Bug.pm::add_comment (lines 985-1015)

        Args:
            bug_id: The bug ID
            data: Comment data
            creator: Email of the comment author

        Returns:
            ID of the created comment

        Raises:
            HTTPException: 404 if bug not found
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} does not exist"
            )

        # Get current comment count for this bug
        existing_comments = self._comments.get(bug_id, [])
        comment_count = len(existing_comments)

        comment_id = self._next_comment_id
        self._next_comment_id += 1
        now = datetime.now()

        comment_data = {
            "id": comment_id,
            "bug_id": bug_id,
            "creator": creator,
            "creation_time": now,
            "text": data.comment,
            "is_private": data.is_private,
            "count": comment_count,
            "attachment_id": None,
        }

        if bug_id not in self._comments:
            self._comments[bug_id] = []
        self._comments[bug_id].append(comment_data)

        # Update bug's last_change_time
        # Migrated from: bugzilla/Bugzilla/WebService/Bug.pm line 1007
        self._bugs[bug_id]["last_change_time"] = now

        return comment_id


# Global service instance (singleton pattern for in-memory storage)
bug_service = BugService()

