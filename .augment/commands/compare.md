# /compare Command

**Purpose**: Compare Bugzilla and FastAPI implementations

**Usage**: `/compare <feature-name>`

## Description

Compares the original Bugzilla implementation with the migrated FastAPI version to ensure:
- Functional equivalence
- API contract compatibility
- Performance characteristics
- Behavioral differences are documented

## Process

1. **Load Implementations**
   - Read original Bugzilla Perl code
   - Read migrated FastAPI Python code
   - Load migration specification

2. **Compare API Contracts**
   - Endpoint paths and methods
   - Request parameters (names, types, validation)
   - Response structures
   - Status codes
   - Error handling

3. **Compare Business Logic**
   - Core algorithms
   - Data transformations
   - Database queries
   - Side effects

4. **Identify Differences**
   - Breaking changes
   - Behavioral changes
   - Performance implications
   - Security improvements

5. **Generate Report**
   - Side-by-side comparison
   - Compatibility matrix
   - Migration notes for API consumers

## Output

### 1. API Contract Comparison

```markdown
## Endpoint Comparison

### Bugzilla
- Method: GET
- Path: /rest/bug/{id}
- Auth: API Key

### FastAPI
- Method: GET
- Path: /api/v1/bugs/{id}
- Auth: JWT Bearer Token

**Difference**: Path changed, authentication method modernized
```

### 2. Request Parameters

| Parameter | Bugzilla Type | FastAPI Type | Compatible | Notes |
|-----------|---------------|--------------|------------|-------|
| id        | int           | int          | ✅         | Same  |
| include_fields | array   | list[str]    | ✅         | Same  |
| api_key   | string        | N/A          | ❌         | Use JWT instead |

### 3. Response Structure

```json
// Bugzilla
{
  "bugs": [{
    "id": 123,
    "summary": "Bug title"
  }]
}

// FastAPI
{
  "id": 123,
  "summary": "Bug title"
}
```

**Difference**: FastAPI returns single object, not wrapped in array

### 4. Behavior Comparison

| Aspect | Bugzilla | FastAPI | Impact |
|--------|----------|---------|--------|
| Validation | Perl regex | Pydantic | ✅ Improved |
| Error messages | Template-based | JSON | ⚠️ Different format |
| Performance | Sync | Async | ✅ Better |

### 5. Breaking Changes

```markdown
1. **Authentication Method**
   - Old: API key in query parameter
   - New: JWT token in Authorization header
   - Migration: Clients must implement OAuth2 flow

2. **Response Format**
   - Old: Wrapped in "bugs" array
   - New: Direct object
   - Migration: Update response parsing
```

### 6. Compatibility Score

```
Overall Compatibility: 85%

✅ Functional Equivalence: 100%
⚠️  API Contract: 70%
✅ Performance: 120% (faster)
⚠️  Response Format: 80%
```

## Examples

```bash
# Compare bug creation
/compare bug-creation

# Compare search functionality
/compare search-bugs

# Compare user authentication
/compare user-authentication
```

## Output Files

Comparison report saved to:
```
docs/comparisons/<feature-name>-comparison.md
```

## Use Cases

1. **Validation**: Ensure migration is complete and correct
2. **Documentation**: Document changes for API consumers
3. **Testing**: Identify test cases to verify equivalence
4. **Migration Planning**: Help clients plan their migration

## Success Criteria

A comparison is successful when:
- [ ] All API endpoints mapped
- [ ] All parameters accounted for
- [ ] Response structures documented
- [ ] Breaking changes identified
- [ ] Migration guide provided
- [ ] Compatibility score calculated

## Related Commands

- `/migrate <feature>` - Perform migration
- `/analyze-perl <file>` - Analyze Perl code
- `/migration-status` - View overall progress

