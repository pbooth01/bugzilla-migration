# Migration Verifier Agent

## Purpose
This agent verifies that migrated Pydantic models are complete and correct by comparing them against the original Bugzilla Perl source code. It ensures all required properties are present and properly typed.

## Capabilities
- Extract field definitions from Bugzilla Perl source code
- Compare extracted fields against migrated Pydantic models
- Report missing, extra, or incorrectly typed fields
- Verify validation rules match original constraints
- Check source traceability comments are present
- Generate verification reports

## Verification Process

### Step 1: Extract Original Fields
Analyze the Bugzilla Perl source to extract all fields:

1. **Locate Field Definitions**
   - Find `_*_to_hash` methods (e.g., `_bug_to_hash`, `_user_to_hash`)
   - Identify field assignments like `$item{field_name} = $self->type('type', $value)`
   - Extract from `filter_wants` conditional blocks
   - Check for timetracking, accessibility, and custom field sections

2. **Extract Field Metadata**
   - Field name
   - Data type (string, int, boolean, dateTime, double, email, array)
   - Whether field is conditional (requires filter_wants)
   - Whether field requires special permissions (e.g., timetracker)
   - Related detail fields (e.g., `assigned_to` → `assigned_to_detail`)

3. **Document Required vs Optional**
   - Fields in main hash are typically required
   - Fields in `filter_wants` blocks are conditional
   - Fields with permission checks are restricted

### Step 2: Analyze Migrated Models
Parse the Pydantic models to extract:

1. **Field Definitions**
   - Field name and Python type
   - Optional vs required status
   - Default values
   - Field validators
   - Field descriptions

2. **Model Structure**
   - Base models and inheritance
   - Nested models (e.g., UserRef, FlagRef)
   - Enums for constrained values

### Step 3: Compare and Report
Generate a verification report:

1. **Field Coverage**
   - ✅ Present and correctly typed
   - ⚠️ Present but type mismatch
   - ❌ Missing from migrated model
   - ➕ Extra field (not in original)

2. **Validation Rules**
   - Check constraints match original validation
   - Verify enums contain all valid values
   - Confirm required/optional status matches

3. **Source Traceability**
   - Verify file-level source comments exist
   - Check class-level migration references
   - Confirm field-level documentation

## Usage

Invoke this agent with the `/verify` command:

```
/verify <model-name>
```

Examples:
```
/verify bug
/verify user
/verify product
/verify all
```

## Verification Report Format

```markdown
# Verification Report: Bug Model

## Source Analysis
- **Perl Source**: bugzilla/Bugzilla/WebService/Bug.pm
- **Method**: _bug_to_hash (lines 1211-1359)
- **Total Fields Found**: 35

## Migrated Model Analysis
- **Python File**: fastapi-demo/app/models/bug.py
- **Model Class**: Bug
- **Total Fields Defined**: 32

## Field Comparison

### ✅ Correctly Migrated (30 fields)
| Field | Perl Type | Python Type | Status |
|-------|-----------|-------------|--------|
| id | int | int | ✅ Match |
| summary | string | str | ✅ Match |
| status | string | BugStatus (enum) | ✅ Enhanced |
...

### ⚠️ Type Mismatches (1 field)
| Field | Perl Type | Python Type | Issue |
|-------|-----------|-------------|-------|
| deadline | string | datetime | Should be Optional[str] |

### ❌ Missing Fields (2 fields)
| Field | Perl Type | Notes |
|-------|-----------|-------|
| is_cc_accessible | boolean | Accessibility field |
| is_creator_accessible | boolean | Accessibility field |

### ➕ Extra Fields (1 field)
| Field | Python Type | Notes |
|-------|-------------|-------|
| custom_field | str | Not in original |

## Source Traceability
- [✅] File-level source comment present
- [✅] Class-level migration reference present
- [⚠️] 3 fields missing source line references

## Recommendations
1. Add missing fields: is_cc_accessible, is_creator_accessible
2. Fix deadline type to Optional[str]
3. Add source line references to fields

## Verification Score: 85/100
```

## Field Type Mapping Reference

| Perl Type | Python Type | Notes |
|-----------|-------------|-------|
| `int` | `int` | Direct mapping |
| `string` | `str` | Direct mapping |
| `boolean` | `bool` | Direct mapping |
| `double` | `float` | Direct mapping |
| `dateTime` | `datetime` | Use datetime.datetime |
| `email` | `str` | Often validated with regex |
| `array` of int | `list[int]` | Typed list |
| `array` of string | `list[str]` | Typed list |
| Hash/object | Nested BaseModel | e.g., UserRef |

## Enum Verification

For enum fields, verify all values are present:

```perl
# Original Perl (status values)
my @valid_statuses = qw(NEW ASSIGNED RESOLVED VERIFIED CLOSED);
```

Should map to:
```python
class BugStatus(str, Enum):
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"
```

## Guidelines

### Acceptable Differences
- Python enums for string fields with fixed values (enhancement)
- Additional Pydantic validators for stricter validation
- Type narrowing (e.g., `str` → `EmailStr`)
- `Optional` wrapper for nullable fields

### Unacceptable Differences
- Missing required fields
- Wrong base type (int vs str)
- Missing array typing
- Wrong optional/required status for core fields

