# Bugzilla to FastAPI Migration Rules

## Perl to Python Conversion Guidelines

### Data Types
- Perl scalars (`$var`) → Python variables (`var`)
- Perl arrays (`@array`) → Python lists (`array: list`)
- Perl hashes (`%hash`) → Python dictionaries (`hash: dict`)
- Perl references (`\@array`, `\%hash`) → Python objects (no special syntax needed)

### String Operations
- Perl: `$str =~ s/pattern/replacement/g` → Python: `str = re.sub(r'pattern', 'replacement', str)`
- Perl: `$str =~ /pattern/` → Python: `re.search(r'pattern', str)`
- Perl: `split(/,/, $str)` → Python: `str.split(',')`
- Perl: `join(',', @array)` → Python: `','.join(array)`

### Control Structures
- Perl: `if ($condition) { }` → Python: `if condition:`
- Perl: `foreach my $item (@array) { }` → Python: `for item in array:`
- Perl: `while ($condition) { }` → Python: `while condition:`
- Perl: `unless ($condition) { }` → Python: `if not condition:`

### Object-Oriented Programming
- Perl: `package MyClass;` → Python: `class MyClass:`
- Perl: `sub new { my $class = shift; }` → Python: `def __init__(self):`
- Perl: `$self->{attribute}` → Python: `self.attribute`
- Perl: `$object->method()` → Python: `object.method()`

### Database Operations (DBI to SQLAlchemy/Pydantic)
- Perl DBI: `$dbh->prepare()` → SQLAlchemy: `session.execute()`
- Perl: `$sth->fetchrow_hashref()` → Pydantic models with ORM
- Use async database operations where possible

### Error Handling
- Perl: `die "error"` → Python: `raise Exception("error")`
- Perl: `eval { }` → Python: `try: ... except:`
- Perl: `warn "warning"` → Python: `logging.warning("warning")`

### File Operations
- Perl: `open(FH, '<', $file)` → Python: `with open(file, 'r') as fh:`
- Perl: `close(FH)` → Python: context manager handles closing

## Bugzilla to FastAPI Mapping

### API Endpoints
- Bugzilla CGI scripts → FastAPI route handlers
- Bugzilla REST API methods → FastAPI path operations
- Use proper HTTP methods (GET, POST, PUT, DELETE, PATCH)

### Authentication & Authorization
- Bugzilla API keys → FastAPI OAuth2/JWT tokens
- Bugzilla user sessions → FastAPI dependency injection for auth
- Use `fastapi.security` for authentication schemes

### Data Models
- Bugzilla database schema → Pydantic models
- Bugzilla::Bug → Bug Pydantic model with validation
- Bugzilla::User → User Pydantic model
- Use SQLAlchemy for ORM if needed

### Response Formats
- Bugzilla returns mixed formats → Standardize on JSON
- Use Pydantic response models for type safety
- Include proper HTTP status codes

### Validation
- Bugzilla parameter validation → Pydantic field validators
- Use `Field()` for constraints (min, max, regex, etc.)
- Leverage FastAPI automatic validation

## Pydantic Usage Guidelines

### Basic Model Definition

**Bugzilla Perl Hash**:
```perl
my %bug_data = (
    bug_id => 123,
    summary => "Bug title",
    status => "NEW",
    priority => "P1"
);
```

**FastAPI Pydantic Model**:
```python
from pydantic import BaseModel, Field

class Bug(BaseModel):
    """Bug data model"""
    bug_id: int = Field(..., gt=0, description="Bug ID")
    summary: str = Field(..., min_length=1, max_length=255, description="Bug summary")
    status: str = Field(..., description="Bug status")
    priority: str = Field(..., description="Bug priority")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "bug_id": 123,
                "summary": "Bug title",
                "status": "NEW",
                "priority": "P1"
            }]
        }
    }
```

### Field Validation

**Bugzilla Validation**:
```perl
ThrowUserError('invalid_bug_id') unless $bug_id =~ /^\d+$/;
ThrowUserError('summary_required') unless $summary;
ThrowUserError('summary_too_long') if length($summary) > 255;
```

**Pydantic Validation**:
```python
from pydantic import BaseModel, Field, field_validator

class BugCreate(BaseModel):
    bug_id: int = Field(..., gt=0, description="Bug ID must be positive")
    summary: str = Field(..., min_length=1, max_length=255, description="Bug summary")

    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Summary cannot be empty or whitespace')
        return v.strip()
```

### Optional Fields

**Bugzilla**:
```perl
my $assignee = $params{assignee} || undef;
my $cc_list = $params{cc} || [];
```

**Pydantic**:
```python
from typing import Optional

class BugUpdate(BaseModel):
    assignee: Optional[str] = Field(None, description="Assignee email")
    cc: list[str] = Field(default_factory=list, description="CC list")
```

### Nested Models

**Bugzilla**:
```perl
my %bug = (
    bug_id => 123,
    creator => {
        id => 1,
        email => 'user@example.com',
        real_name => 'John Doe'
    }
);
```

**Pydantic**:
```python
class User(BaseModel):
    id: int
    email: str
    real_name: str

class Bug(BaseModel):
    bug_id: int
    creator: User
```

### Enums for Status/Priority

**Bugzilla**:
```perl
my @valid_statuses = qw(NEW ASSIGNED RESOLVED VERIFIED CLOSED);
ThrowUserError('invalid_status') unless grep { $_ eq $status } @valid_statuses;
```

**Pydantic**:
```python
from enum import Enum

class BugStatus(str, Enum):
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"

class Bug(BaseModel):
    status: BugStatus
```

### Custom Validators

**Bugzilla**:
```perl
sub _check_email {
    my ($email) = @_;
    ThrowUserError('invalid_email') unless $email =~ /^[\w\.\-]+@[\w\.\-]+$/;
}
```

**Pydantic**:
```python
from pydantic import field_validator
import re

class UserCreate(BaseModel):
    email: str

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not re.match(r'^[\w\.\-]+@[\w\.\-]+$', v):
            raise ValueError('Invalid email format')
        return v.lower()
```

### Model Validators (Multiple Fields)

**Bugzilla**:
```perl
if ($status eq 'RESOLVED' && !$resolution) {
    ThrowUserError('resolution_required');
}
```

**Pydantic**:
```python
from pydantic import model_validator

class BugUpdate(BaseModel):
    status: BugStatus
    resolution: Optional[str] = None

    @model_validator(mode='after')
    def check_resolution(self) -> 'BugUpdate':
        if self.status == BugStatus.RESOLVED and not self.resolution:
            raise ValueError('Resolution required when status is RESOLVED')
        return self
```

### Response Models

**Always use Pydantic models for responses**:
```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/bugs/{bug_id}", response_model=Bug)
async def get_bug(bug_id: int) -> Bug:
    """Get bug by ID with validated response"""
    # Business logic here
    return Bug(bug_id=bug_id, summary="...", status="NEW", priority="P1")
```

### Request Models

**Use Pydantic for request validation**:
```python
@router.post("/bugs", response_model=Bug, status_code=201)
async def create_bug(bug_data: BugCreate) -> Bug:
    """Create new bug with validated input"""
    # bug_data is already validated by Pydantic
    # All fields are guaranteed to meet constraints
    return await bug_service.create(bug_data)
```

### Configuration and Settings

**Bugzilla**:
```perl
use Bugzilla::Config;
my $db_host = Bugzilla->params->{'db_host'};
```

**Pydantic Settings**:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = Field(..., description="Database connection URL")
    secret_key: str = Field(..., description="Secret key for JWT")
    debug: bool = Field(default=False, description="Debug mode")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }

settings = Settings()
```

### Serialization/Deserialization

**Bugzilla**:
```perl
use JSON;
my $json = encode_json(\%bug_data);
my $data = decode_json($json);
```

**Pydantic**:
```python
# Serialize to JSON
bug = Bug(bug_id=123, summary="Test", status="NEW", priority="P1")
json_str = bug.model_dump_json()

# Deserialize from JSON
bug = Bug.model_validate_json(json_str)

# To dict
bug_dict = bug.model_dump()

# From dict
bug = Bug.model_validate(bug_dict)
```

### Pydantic Best Practices

1. **Always use type hints**: Enables automatic validation
2. **Use Field() for metadata**: Add descriptions, examples, constraints
3. **Provide examples**: Use `model_config` with `json_schema_extra`
4. **Use validators**: For complex validation logic
5. **Use Enums**: For fixed sets of values
6. **Nested models**: For complex data structures
7. **Optional fields**: Use `Optional[T]` or `T | None` for nullable fields
8. **Default values**: Use `Field(default=...)` or `Field(default_factory=...)`
9. **Immutability**: Consider `frozen=True` for immutable models
10. **Alias fields**: Use `Field(alias=...)` for different JSON keys

## Code Organization

### Project Structure
```
fastapi-demo/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app instance
│   ├── models/           # Pydantic models
│   ├── routes/           # API endpoints
│   ├── services/         # Business logic
│   ├── db/               # Database models & connection
│   └── utils/            # Utility functions
├── tests/
├── pyproject.toml
└── README.md
```

### Best Practices
- Use async/await for I/O operations
- Implement proper dependency injection
- Add comprehensive type hints
- Write unit tests for all endpoints
- Use environment variables for configuration
- Implement proper logging
- Add API documentation with docstrings
- Use middleware for cross-cutting concerns

## Migration Strategy

1. **Analyze**: Understand the Bugzilla feature/endpoint
2. **Model**: Define Pydantic models for data structures
3. **Route**: Create FastAPI route handler
4. **Logic**: Implement business logic in service layer
5. **Test**: Write tests for the new endpoint
6. **Document**: Add OpenAPI documentation
7. **Validate**: Compare behavior with original Bugzilla feature

