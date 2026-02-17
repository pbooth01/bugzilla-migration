"""
Bug Service Layer - Business logic for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/Bug.pm (lines 1-5124)
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-4693)
    - bugzilla/Bugzilla/Comment.pm (lines 1-647)
    - bugzilla/Bugzilla/Attachment.pm (lines 1-1056)

This service provides a mock implementation for demonstration purposes.
In a production environment, this would connect to a database.
"""

from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status

from app.models.bugs import (
    Attachment,
    Bug,
    BugChange,
    BugCreate,
    BugHistory,
    BugSearchParams,
    BugStatus,
    BugUpdate,
    BugUpdateResult,
    Comment,
    CommentCreate,
    HistoryChange,
    HistoryEntry,
    Priority,
    Resolution,
    Severity,
)


class BugsService:
    """
    Bug service for handling bug-related business logic.

    Migrated from:
        - bugzilla/Bugzilla/Bug.pm
        - bugzilla/Bugzilla/WebService/Bug.pm

    This is a mock implementation storing data in memory.
    Production implementation would use SQLAlchemy with async database access.
    """

    def __init__(self) -> None:
        """Initialize service with mock data."""
        self._bugs: dict[int, Bug] = {}
        self._comments: dict[int, list[Comment]] = {}
        self._attachments: dict[int, list[Attachment]] = {}
        self._next_bug_id = 1
        self._next_comment_id = 1
        self._next_attachment_id = 1
        self._seed_mock_data()

    def _seed_mock_data(self) -> None:
        """
        Seed initial mock data for testing.

        Migrated from: bugzilla/Bugzilla/Bug.pm::create (lines 704-846)
        """
        now = datetime.now()
        bug = Bug(
            id=1,
            summary="Sample bug for testing",
            status=BugStatus.NEW,
            resolution=Resolution.NONE,
            product="TestProduct",
            component="TestComponent",
            version="1.0",
            target_milestone="1.1",
            severity=Severity.NORMAL,
            priority=Priority.P3,
            platform="All",
            op_sys="All",
            creator="admin@example.com",
            assigned_to="dev@example.com",
            qa_contact=None,
            cc=["team@example.com"],
            creation_time=now,
            last_change_time=now,
            deadline=None,
            url="",
            whiteboard="",
            keywords=[],
            blocks=[],
            depends_on=[],
            alias=["TEST-1"],
            groups=[],
            see_also=[],
            is_open=True,
            is_confirmed=False,
            is_cc_accessible=True,
            is_creator_accessible=True,
            dupe_of=None,
        )
        self._bugs[1] = bug
        self._next_bug_id = 2

        # Add initial comment (comment #0)
        comment = Comment(
            id=1,
            bug_id=1,
            creator="admin@example.com",
            creation_time=now,
            time=now,
            text="This is the initial bug description.",
            is_private=False,
            count=0,
            attachment_id=None,
            tags=[],
        )
        self._comments[1] = [comment]
        self._next_comment_id = 2

    async def get_bug(self, bug_id: int) -> Bug:
        """
        Get a bug by ID.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: get (lines 390-431)

        Args:
            bug_id: The bug ID to retrieve.

        Returns:
            Bug: The bug data.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )
        return self._bugs[bug_id]

    async def search_bugs(self, params: BugSearchParams) -> list[Bug]:
        """
        Search bugs with filters.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: search (lines 491-601)

        Args:
            params: Search parameters.

        Returns:
            list[Bug]: List of matching bugs.
        """
        results = list(self._bugs.values())

        # Apply filters
        if params.product:
            results = [b for b in results if b.product in params.product]
        if params.component:
            results = [b for b in results if b.component in params.component]
        if params.status:
            results = [b for b in results if b.status in params.status]
        if params.creator:
            results = [b for b in results if b.creator == params.creator]
        if params.assigned_to:
            results = [b for b in results if b.assigned_to == params.assigned_to]
        if params.summary:
            results = [b for b in results
                       if params.summary.lower() in b.summary.lower()]
        if params.severity:
            results = [b for b in results if b.severity in params.severity]
        if params.priority:
            results = [b for b in results if b.priority in params.priority]

        # Apply pagination
        if params.offset:
            results = results[params.offset:]
        if params.limit:
            results = results[:params.limit]

        return results

    async def create_bug(self, bug_data: BugCreate) -> int:
        """
        Create a new bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: create (lines 730-758)
        Business logic: bugzilla/Bugzilla/Bug.pm::create (lines 704-846)

        Args:
            bug_data: Bug creation data.

        Returns:
            int: Created bug ID.
        """
        now = datetime.now()
        bug_id = self._next_bug_id
        self._next_bug_id += 1

        # Determine initial status
        initial_status = bug_data.status or BugStatus.NEW

        bug = Bug(
            id=bug_id,
            summary=bug_data.summary,
            status=initial_status,
            resolution=Resolution.NONE,
            product=bug_data.product,
            component=bug_data.component,
            version=bug_data.version,
            target_milestone=bug_data.target_milestone or "---",
            severity=bug_data.severity,
            priority=bug_data.priority,
            platform=bug_data.platform,
            op_sys=bug_data.op_sys,
            creator="current_user@example.com",  # Would come from auth
            assigned_to=bug_data.assigned_to or "default@example.com",
            qa_contact=bug_data.qa_contact,
            cc=bug_data.cc,
            creation_time=now,
            last_change_time=now,
            deadline=None,
            url=bug_data.url,
            whiteboard=bug_data.whiteboard,
            keywords=bug_data.keywords,
            blocks=bug_data.blocks,
            depends_on=bug_data.depends_on,
            alias=bug_data.alias,
            groups=bug_data.groups,
            see_also=[],
            is_open=True,
            is_confirmed=initial_status != BugStatus.UNCONFIRMED,
            is_cc_accessible=True,
            is_creator_accessible=True,
            dupe_of=None,
        )
        self._bugs[bug_id] = bug

        # Create initial comment (comment #0) if description provided
        if bug_data.description:
            comment = Comment(
                id=self._next_comment_id,
                bug_id=bug_id,
                creator="current_user@example.com",
                creation_time=now,
                time=now,
                text=bug_data.description,
                is_private=False,
                count=0,
                attachment_id=None,
                tags=[],
            )
            self._comments[bug_id] = [comment]
            self._next_comment_id += 1
        else:
            self._comments[bug_id] = []

        self._attachments[bug_id] = []

        return bug_id

    async def update_bug(self, bug_id: int, update_data: BugUpdate) -> BugUpdateResult:
        """
        Update an existing bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: update (lines 630-728)
        Business logic: bugzilla/Bugzilla/Bug.pm::update (lines 892-1227)

        Args:
            bug_id: Bug ID to update.
            update_data: Update data.

        Returns:
            BugUpdateResult: Update result with changes.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )

        bug = self._bugs[bug_id]
        now = datetime.now()
        changes: dict[str, dict[str, str]] = {}

        # Update simple fields
        update_fields = [
            ('summary', 'summary'), ('status', 'status'),
            ('resolution', 'resolution'), ('severity', 'severity'),
            ('priority', 'priority'), ('assigned_to', 'assigned_to'),
            ('qa_contact', 'qa_contact'), ('target_milestone', 'target_milestone'),
            ('url', 'url'), ('whiteboard', 'whiteboard'),
            ('platform', 'platform'), ('op_sys', 'op_sys'),
            ('deadline', 'deadline'),
        ]

        for update_field, bug_field in update_fields:
            new_val = getattr(update_data, update_field)
            if new_val is not None:
                old_val = getattr(bug, bug_field)
                if new_val != old_val:
                    old_str = str(old_val.value) if hasattr(old_val, 'value') else str(old_val)
                    new_str = str(new_val.value) if hasattr(new_val, 'value') else str(new_val)
                    changes[bug_field] = {"removed": old_str, "added": new_str}
                    # Create updated bug with new value
                    bug = bug.model_copy(update={bug_field: new_val, "last_change_time": now})

        # Handle list additions/removals
        if update_data.cc_add or update_data.cc_remove:
            old_cc = set(bug.cc)
            new_cc = (old_cc | set(update_data.cc_add)) - set(update_data.cc_remove)
            if new_cc != old_cc:
                changes["cc"] = {
                    "removed": ", ".join(update_data.cc_remove),
                    "added": ", ".join(update_data.cc_add)
                }
                bug = bug.model_copy(update={"cc": list(new_cc), "last_change_time": now})

        # Handle alias changes
        if update_data.alias_add or update_data.alias_remove:
            old_alias = set(bug.alias)
            new_alias = (old_alias | set(update_data.alias_add)) - set(update_data.alias_remove)
            if new_alias != old_alias:
                changes["alias"] = {
                    "removed": ", ".join(update_data.alias_remove),
                    "added": ", ".join(update_data.alias_add)
                }
                bug = bug.model_copy(update={"alias": list(new_alias), "last_change_time": now})

        # Update is_open based on status
        if bug.status in [BugStatus.RESOLVED, BugStatus.VERIFIED, BugStatus.CLOSED]:
            bug = bug.model_copy(update={"is_open": False})
        else:
            bug = bug.model_copy(update={"is_open": True})

        # Handle dupe_of
        if update_data.dupe_of is not None:
            if update_data.dupe_of != bug.dupe_of:
                changes["dupe_of"] = {
                    "removed": str(bug.dupe_of) if bug.dupe_of else "",
                    "added": str(update_data.dupe_of)
                }
                bug = bug.model_copy(update={
                    "dupe_of": update_data.dupe_of,
                    "status": BugStatus.RESOLVED,
                    "resolution": Resolution.DUPLICATE,
                    "last_change_time": now
                })

        self._bugs[bug_id] = bug

        # Add comment if provided
        if update_data.comment:
            await self.add_comment(
                bug_id,
                CommentCreate(
                    comment=update_data.comment,
                    is_private=update_data.comment_is_private
                )
            )

        return BugUpdateResult(
            id=bug_id,
            last_change_time=bug.last_change_time,
            alias=list(bug.alias),
            changes={k: BugChange(removed=v["removed"], added=v["added"])
                     for k, v in changes.items()}
        )

    async def get_comments(self, bug_id: int) -> list[Comment]:
        """
        Get comments for a bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: comments (lines 287-344)

        Args:
            bug_id: Bug ID.

        Returns:
            list[Comment]: List of comments.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )
        return self._comments.get(bug_id, [])

    async def add_comment(self, bug_id: int, comment_data: CommentCreate) -> int:
        """
        Add a comment to a bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: add_comment (lines 985-1015)

        Args:
            bug_id: Bug ID.
            comment_data: Comment data.

        Returns:
            int: Created comment ID.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )

        now = datetime.now()
        comment_id = self._next_comment_id
        self._next_comment_id += 1

        existing = self._comments.get(bug_id, [])
        comment = Comment(
            id=comment_id,
            bug_id=bug_id,
            creator="current_user@example.com",  # Would come from auth
            creation_time=now,
            time=now,
            text=comment_data.comment,
            is_private=comment_data.is_private,
            count=len(existing),
            attachment_id=None,
            tags=[],
        )
        self._comments.setdefault(bug_id, []).append(comment)

        # Update bug's last_change_time
        bug = self._bugs[bug_id]
        self._bugs[bug_id] = bug.model_copy(update={"last_change_time": now})

        return comment_id

    async def get_history(self, bug_id: int) -> BugHistory:
        """
        Get history for a bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: history (lines 436-489)
        Business logic: bugzilla/Bugzilla/Bug.pm::get_activity (lines 4245-4400)

        Args:
            bug_id: Bug ID.

        Returns:
            BugHistory: Bug history.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )

        bug = self._bugs[bug_id]

        # Mock history entry showing creation
        history = BugHistory(
            id=bug_id,
            alias=list(bug.alias),
            history=[
                HistoryEntry(
                    when=bug.creation_time,
                    who=bug.creator,
                    changes=[
                        HistoryChange(
                            field_name="bug_id",
                            removed="",
                            added=str(bug_id),
                            attachment_id=None
                        )
                    ]
                )
            ]
        )
        return history

    async def get_attachments(self, bug_id: int) -> list[Attachment]:
        """
        Get attachments for a bug.

        Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
        Original sub: attachments (lines 1060-1093)

        Args:
            bug_id: Bug ID.

        Returns:
            list[Attachment]: List of attachments.

        Raises:
            HTTPException: If bug not found (404).
        """
        if bug_id not in self._bugs:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Bug {bug_id} not found"
            )
        return self._attachments.get(bug_id, [])


# Global service instance
bugs_service = BugsService()

