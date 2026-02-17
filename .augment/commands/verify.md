# /verify Command

**Purpose**: Verify migrated Pydantic models are complete and correct

**Usage**: `/verify <model-name> [options]`

## Description

This command verifies that migrated Pydantic models contain all required properties from the original Bugzilla Perl source code. It performs a comprehensive comparison and generates a detailed verification report.

## Process

### Step 1: Extract Original Fields
The verifier analyzes the Bugzilla Perl source code to extract:

1. **Field Definitions** from `_*_to_hash` methods
2. **Field Types** (int, string, boolean, dateTime, double, email)
3. **Conditional Fields** (those in `filter_wants` blocks)
4. **Permission-Gated Fields** (e.g., timetracking fields)
5. **Related Detail Fields** (e.g., `creator` → `creator_detail`)

### Step 2: Analyze Migrated Models
Parse the Python Pydantic models to extract:

1. **Field names and Python types**
2. **Optional vs required status**
3. **Field validators and constraints**
4. **Enum values for constrained fields**
5. **Nested model references**

### Step 3: Generate Report
Compare and report:

- ✅ **Correctly Migrated**: Field present with correct type
- ⚠️ **Type Mismatch**: Field present but type differs
- ❌ **Missing**: Field in Perl but not in Python
- ➕ **Extra**: Field in Python but not in Perl
- 📝 **Source Traceability**: Check for migration comments

## Model Mappings

| Model Name | Perl Source | Python File |
|------------|-------------|-------------|
| `bug` | `Bugzilla/WebService/Bug.pm::_bug_to_hash` | `app/models/bug.py::Bug` |
| `comment` | `Bugzilla/WebService/Bug.pm::_translate_comment` | `app/models/bug.py::Comment` |
| `attachment` | `Bugzilla/WebService/Bug.pm::_attachment_to_hash` | `app/models/bug.py::Attachment` |
| `user` | `Bugzilla/WebService/User.pm::_user_to_hash` | `app/models/user.py::User` |
| `product` | `Bugzilla/WebService/Product.pm::_product_to_hash` | `app/models/product.py::Product` |

## Options

- `--strict`: Fail on any missing fields (exit code 1)
- `--ignore-extra`: Don't report extra fields in Python
- `--include-optional`: Include all optional/conditional fields
- `--output <file>`: Write report to file instead of stdout
- `--format <fmt>`: Output format: `markdown` (default), `json`, `table`

## Examples

```bash
# Verify Bug model
/verify bug

# Verify all models
/verify all

# Strict verification (fails on missing fields)
/verify bug --strict

# Generate JSON report
/verify bug --format json --output reports/bug-verification.json
```

## Expected Output

```
# Verification Report: Bug Model

## Summary
- Fields in Perl source: 35
- Fields in Python model: 33
- Coverage: 94%
- Verification Score: 88/100

## Field Status
✅ Correctly Migrated: 31
⚠️ Type Mismatches: 1
❌ Missing Fields: 2
➕ Extra Fields: 1

## Details
[Detailed field-by-field comparison...]

## Recommendations
1. Add missing field: is_cc_accessible (boolean)
2. Add missing field: is_creator_accessible (boolean)
3. Fix type for deadline: should be Optional[str] not datetime
```

## Agent Invocation

This command uses the **Verifier Agent** (via `sub-agent-verifier`):

```
sub-agent-verifier with instruction:
"Verify the <model-name> Pydantic model against the original Bugzilla source.

1. Extract all fields from the Bugzilla Perl source (_*_to_hash methods)
2. Parse the migrated Pydantic model
3. Compare fields: names, types, optional/required status
4. Check source traceability comments
5. Generate a detailed verification report

Report any missing, mismatched, or extra fields."
```

## Verification Checklist

A model passes verification when:
- [ ] All required fields from Perl source are present
- [ ] Field types correctly mapped (see type mapping table)
- [ ] Optional fields properly marked as Optional[T]
- [ ] Enums contain all valid values from Perl
- [ ] Source traceability comments present at file/class level
- [ ] No critical type mismatches

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Verification passed |
| 1 | Missing required fields (with --strict) |
| 2 | Type mismatches found |
| 3 | Model file not found |

## Related Commands

- `/migrate <feature>` - Migrate a Bugzilla feature
- `/compare <feature>` - Compare Bugzilla vs FastAPI behavior
- `/migration-status` - View overall migration progress

