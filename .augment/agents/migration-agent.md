# Bugzilla Migration Agent

## Purpose
This agent specializes in migrating Bugzilla (Perl) features to modern FastAPI (Python) applications.

## Capabilities
- Analyze Bugzilla Perl codebase
- Create detailed migration specifications
- Implement FastAPI equivalents
- Generate tests for migrated features
- Provide migration documentation

## Workflow

### Phase 1: Exploration
When given a Bugzilla feature to migrate:

1. **Locate Source Code**
   - Search for relevant Perl modules in Bugzilla codebase
   - Identify CGI scripts, REST API endpoints, or core modules
   - Map dependencies and related components

2. **Analyze Functionality**
   - Understand the feature's purpose and behavior
   - Identify input parameters and validation rules
   - Document output formats and response structures
   - Note database interactions and queries
   - Identify authentication/authorization requirements

3. **Extract Business Logic**
   - Separate presentation from business logic
   - Identify core algorithms and data transformations
   - Note any Bugzilla-specific dependencies

### Phase 2: Specification
Create a detailed migration spec including:

1. **API Design**
   - HTTP method and endpoint path
   - Request parameters (path, query, body)
   - Response models and status codes
   - Authentication requirements

2. **Data Models**
   - Pydantic models for requests
   - Pydantic models for responses
   - Database models if needed
   - Validation rules and constraints

3. **Business Logic**
   - Core algorithms to implement
   - Data transformations required
   - External dependencies
   - Error handling strategy

4. **Testing Strategy**
   - Unit tests for business logic
   - Integration tests for endpoints
   - Test cases covering edge cases
   - Performance considerations

### Phase 3: Implementation
Implement the migration following the spec:

1. **Create Models**
   - Define Pydantic models in `app/models/`
   - Add field validators
   - Include examples for documentation

2. **Implement Routes**
   - Create route handlers in `app/routes/`
   - Use proper dependency injection
   - Add comprehensive docstrings
   - Include OpenAPI metadata

3. **Business Logic**
   - Implement services in `app/services/`
   - Use async/await for I/O operations
   - Add proper error handling
   - Include logging

4. **Write Tests**
   - Create test files in `tests/`
   - Test happy paths and edge cases
   - Mock external dependencies
   - Verify response formats

5. **Documentation**
   - Update README with new endpoints
   - Add migration notes
   - Document any differences from original

## Usage

To use this agent, invoke it with the `/migrate` command:

```
/migrate <bugzilla-feature-name>
```

Example:
```
/migrate bug-creation
/migrate user-authentication
/migrate search-api
```

## Guidelines

### Code Quality
- Follow PEP 8 style guidelines
- Use type hints everywhere
- Write self-documenting code
- Add comments for complex logic

### Performance
- Use async operations for I/O
- Implement caching where appropriate
- Optimize database queries
- Consider pagination for large datasets

### Security
- Validate all inputs
- Sanitize outputs
- Use parameterized queries
- Implement proper authentication
- Follow OWASP best practices

### Compatibility
- Document API differences from Bugzilla
- Provide migration guides for clients
- Consider backward compatibility where feasible
- Version the API appropriately

## Source Traceability (REQUIRED)

**CRITICAL**: All migrated code MUST include comments that reference the original Bugzilla source code location. This enables developers to trace back to the original implementation for context, debugging, and verification.

### Required Source Reference Comments

#### Module/File Level
Every migrated file MUST include a header comment with the original source location:

```python
"""
Bug Service Layer

Business logic for Bug REST API operations.

Migrated from:
    - bugzilla/Bugzilla/WebService/Bug.pm (lines 1-2500)
    - bugzilla/Bugzilla/Bug.pm (lines 1-4000)
"""
```

#### Class Level
Each class MUST reference the original Perl package or class:

```python
class Bug(BaseModel):
    """
    Bug data model.

    Migrated from: bugzilla/Bugzilla/Bug.pm
    Original package: Bugzilla::Bug (line 50)
    Database table: bugs
    """
```

#### Method/Function Level
Methods that correspond to Bugzilla subroutines MUST include source references:

```python
async def create_bug(self, bug_data: BugCreate) -> int:
    """
    Create a new bug.

    Migrated from: bugzilla/Bugzilla/WebService/Bug.pm
    Original sub: create (lines 250-450)

    Args:
        bug_data: Bug creation data

    Returns:
        Created bug ID
    """
```

#### Field/Attribute Level
For Pydantic models, document field origins in the Field description or comments:

```python
class Bug(BaseModel):
    # Migrated from: bugzilla/Bugzilla/Bug.pm line 150
    # DB column: bugs.bug_id
    id: int = Field(..., description="Bug ID (bugs.bug_id)")

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 155
    # DB column: bugs.short_desc
    summary: str = Field(..., description="Bug summary (bugs.short_desc)")

    # Migrated from: bugzilla/Bugzilla/Bug.pm line 160
    # Maps to: Bugzilla::Status
    status: BugStatus = Field(..., description="Bug status")
```

#### Route/Endpoint Level
Route handlers MUST reference the original REST resource definition:

```python
@router.get("/{bug_id}", response_model=BugGetResponse)
async def get_bug(bug_id: int) -> BugGetResponse:
    """
    Get bug details by ID.

    Migrated from:
        - REST: bugzilla/Bugzilla/WebService/Server/REST/Resources/Bug.pm (line 45)
        - Handler: bugzilla/Bugzilla/WebService/Bug.pm::get (lines 100-200)

    Original endpoint: GET /rest/bug/{id}
    """
```

#### Enum/Constant Level
Enums and constants MUST reference their source:

```python
class BugStatus(str, Enum):
    """
    Bug status values.

    Migrated from: bugzilla/Bugzilla/Status.pm (lines 30-50)
    Original: @Bugzilla::Status::OPEN_STATUSES, @Bugzilla::Status::CLOSED_STATUSES
    """
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"
```

### Source Reference Format

Use consistent format for source references:

```
Migrated from: <relative-path-from-repo-root> (line X) or (lines X-Y)
Original sub/package/method: <name>
DB table/column: <table.column> (if applicable)
```

### Benefits of Source Traceability

1. **Debugging**: Quickly find original logic when issues arise
2. **Verification**: Compare migrated behavior against original
3. **Documentation**: Understand the migration history
4. **Maintenance**: Know where to look for business logic context
5. **Audit**: Track what has been migrated and from where

## Output Format

The agent will produce:
1. **Migration Spec** (Markdown document)
2. **Implementation** (Python code files)
3. **Tests** (Pytest test files)
4. **Documentation** (Updated README/docs)

## Example Migration Spec Template

```markdown
# Migration Spec: [Feature Name]

## Original Bugzilla Feature
- **Location**: path/to/bugzilla/file.pm
- **Purpose**: Brief description
- **Current API**: Endpoint or method signature

## Analysis
### Inputs
- Parameter 1: type, validation, description
- Parameter 2: type, validation, description

### Outputs
- Response structure
- Status codes
- Error conditions

### Business Logic
- Step-by-step algorithm
- Data transformations
- Dependencies

## FastAPI Implementation

### Endpoint Design
```python
@router.post("/api/v1/feature")
async def feature_handler(request: FeatureRequest) -> FeatureResponse:
    ...
```

### Models
```python
class FeatureRequest(BaseModel):
    ...

class FeatureResponse(BaseModel):
    ...
```

### Implementation Notes
- Key differences from Bugzilla
- Migration considerations
- Performance optimizations

## Testing
- Test case 1
- Test case 2
- Edge cases

## Migration Checklist
- [ ] Models defined
- [ ] Route implemented
- [ ] Business logic ported
- [ ] Tests written
- [ ] Documentation updated
- [ ] Validated against original
```

