# /analyze-perl Command

**Purpose**: Analyze Perl code and provide Python equivalent

**Usage**: `/analyze-perl <file-path>`

## Description

Analyzes a specific Perl file from the Bugzilla codebase and provides:
- Summary of functionality
- Key data structures and their Python equivalents
- Python equivalent code patterns
- Migration complexity assessment
- Dependencies and imports needed

## Process

1. **Read and Parse Perl Code**
   - Load the specified Perl file
   - Identify package/module structure
   - Extract subroutines/methods
   - Identify class hierarchy (if OOP)

2. **Analyze Components**
   - **Data Structures**: Identify scalars, arrays, hashes
   - **Subroutines**: List all functions/methods with signatures
   - **Database Queries**: Extract SQL and DBI usage
   - **Dependencies**: List all `use` and `require` statements
   - **Object-Oriented**: Identify classes, inheritance, attributes

3. **Generate Python Equivalents**
   - Convert Perl patterns to Python using `.augment/rules/perl-patterns.md`
   - Suggest appropriate Python libraries
   - Provide Pydantic model suggestions
   - Show FastAPI route handler patterns (if applicable)

4. **Assess Complexity**
   - **Simple**: Direct translation possible
   - **Moderate**: Some refactoring needed
   - **Complex**: Significant redesign required
   - **Very Complex**: Major architectural changes needed

## Output

The command generates a detailed analysis including:

### 1. File Overview
```
File: Bugzilla/Bug.pm
Type: Object-Oriented Module
Purpose: Bug object representation and manipulation
Lines of Code: ~2000
Complexity: Moderate
```

### 2. Package Structure
```perl
package Bugzilla::Bug;
use base qw(Bugzilla::Object);
```

**Python Equivalent**:
```python
from app.models.base import BaseModel

class Bug(BaseModel):
    """Bug object representation."""
    pass
```

### 3. Key Methods/Subroutines

For each significant method:
```
Method: create($params)
Purpose: Create a new bug
Parameters: hashref with bug fields
Returns: Bugzilla::Bug object
Complexity: Moderate

Python Equivalent:
async def create_bug(bug_data: BugCreate, user: User) -> Bug:
    """Create a new bug."""
    pass
```

### 4. Data Structures

Lists all important data structures with Python equivalents:
```
Perl Hash: %bug_fields
Python: bug_fields: dict[str, Any]
Better: BugFields (Pydantic model)
```

### 5. Database Interactions

```
DBI Query: SELECT * FROM bugs WHERE bug_id = ?
SQLAlchemy: select(Bug).where(Bug.id == bug_id)
```

### 6. Dependencies

```
Perl Dependencies:
- Bugzilla::Object
- Bugzilla::User
- Bugzilla::Error

Python Dependencies:
- pydantic
- sqlalchemy
- fastapi
```

### 7. Migration Recommendations

- Specific patterns to watch for
- Suggested refactoring
- Potential pitfalls
- Testing considerations

## Examples

```bash
# Analyze the Bug module
/analyze-perl Bugzilla/Bug.pm

# Analyze WebService Bug API
/analyze-perl Bugzilla/WebService/Bug.pm

# Analyze a CGI script
/analyze-perl show_bug.cgi

# Analyze utility module
/analyze-perl Bugzilla/Util.pm
```

## Output Format

The analysis is saved to `docs/analysis/<filename>-analysis.md` and displayed in the chat.

## Use Cases

1. **Before Migration**: Understand what needs to be migrated
2. **During Migration**: Reference for implementation details
3. **Code Review**: Verify Python implementation matches Perl behavior
4. **Learning**: Understand Perl to Python conversion patterns

## Related Commands

- `/migrate <feature>` - Full migration workflow
- `/compare <feature>` - Compare implementations
- `/migration-status` - View overall progress

