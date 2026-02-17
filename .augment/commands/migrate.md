# /migrate Command

**Purpose**: Migrate a Bugzilla feature to FastAPI

**Usage**: `/migrate <feature-name> [options]`

## Description

This command orchestrates the complete migration of a Bugzilla feature to the FastAPI application. It follows a three-phase approach: exploration, specification, and implementation.

## Process

### Phase 1: Exploration

When given a Bugzilla feature to migrate, the agent will:

1. **Locate Source Code**
   - Search the Bugzilla codebase for the specified feature
   - Identify relevant Perl modules (e.g., `Bugzilla::<Feature>`, `Bugzilla::WebService::<Feature>`)
   - Find CGI scripts, REST API endpoints, or core modules
   - Map dependencies and related components

2. **Analyze Functionality**
   - Understand the feature's purpose and behavior
   - Identify input parameters and validation rules
   - Document output formats and response structures
   - Note database interactions and queries
   - Identify authentication/authorization requirements
   - Extract business logic from presentation layer

3. **Document Findings (Very Important)**
   - Create detailed analysis in `docs/migrations/<feature-name>-analysis.md`
   - List all Perl modules involved
   - Document API contracts
   - Note any Bugzilla-specific dependencies

### Phase 2: Specification

Create a detailed migration specification including:

1. **API Design**
   - HTTP method and endpoint path
   - Request parameters (path, query, body)
   - Response models and status codes
   - Authentication requirements
   - OpenAPI documentation

2. **Data Models**
   - Pydantic models for requests
   - Pydantic models for responses
   - Database models if needed (SQLAlchemy)
   - Validation rules and constraints
   - Field descriptions and examples

3. **Business Logic**
   - Core algorithms to implement
   - Data transformations required
   - External dependencies
   - Error handling strategy
   - Async/await patterns

4. **Testing Strategy**
   - Unit tests for business logic
   - Integration tests for endpoints
   - Test cases covering edge cases
   - Performance benchmarks

5. **Output**
   - Create specification document in `docs/migrations/<feature-name>-spec.md`
   - Use the template from `.augment/templates/migration-spec-template.md`

### Phase 3: Implementation

Implement the migration following the spec:

1. **Create Models** (`fastapi-demo/app/models/`)
   - Define Pydantic request models
   - Define Pydantic response models
   - Add field validators using `@field_validator`
   - Include examples for OpenAPI documentation
   - Add comprehensive docstrings

2. **Implement Routes** (`fastapi-demo/app/routes/`)
   - Create route handlers with proper decorators
   - Use dependency injection for auth and database
   - Add comprehensive docstrings
   - Include OpenAPI metadata (tags, summary, description)
   - Handle errors with appropriate HTTP exceptions

3. **Business Logic** (`fastapi-demo/app/services/`)
   - Implement service classes for business logic
   - Use async/await for I/O operations
   - Add proper error handling
   - Include logging
   - Separate concerns (service layer vs route layer)

4. **Database Layer** (`fastapi-demo/app/db/` - if needed)
   - Create SQLAlchemy models
   - Define database queries
   - Implement repository pattern if complex

5. **Write Tests** (`fastapi-demo/tests/`)
   - Create test files matching the module structure
   - Test happy paths and edge cases
   - Mock external dependencies
   - Verify response formats and status codes
   - Test authentication and authorization

6. **Documentation**
   - Update `fastapi-demo/README.md` with new endpoints
   - Add migration notes in `docs/migrations/<feature-name>-notes.md`
   - Document any differences from original Bugzilla behavior
   - Update API changelog

## Options

- `--spec-only`: Only create the migration specification without implementing
- `--no-tests`: Skip test generation (not recommended)
- `--async`: Ensure all I/O operations use async/await (default: true)
- `--with-db`: Include database models and migrations

## Examples

```bash
# Migrate a feature (e.g., product management)
/migrate product

# Create spec only for a feature
/migrate user --spec-only

# Migrate with database models
/migrate classification --with-db
```

## Output Files

After running `/migrate <feature-name>`, the following files will be created:

```
docs/migrations/
├── <feature-name>-analysis.md      # Phase 1 output
├── <feature-name>-spec.md          # Phase 2 output
└── <feature-name>-notes.md         # Implementation notes

fastapi-demo/app/
├── models/<feature-name>.py        # Pydantic models
├── routes/<feature-name>.py        # Route handlers
└── services/<feature-name>_service.py  # Business logic

fastapi-demo/tests/
└── test_<feature-name>.py          # Tests
```

## Agent Behavior

This command MUST use the **Migration Agent** (via `sub-agent-migration-agent`) which:
- Has deep knowledge of Bugzilla architecture
- Understands Perl to Python conversion patterns (see `.augment/rules/perl-patterns.md`)
- Follows FastAPI best practices (see `.augment/rules/rules.md`)
- **Adds source traceability comments** referencing original Perl code locations
- Ensures comprehensive testing
- Maintains migration documentation
- Updates `.augment/migration-tracking.md` with progress

### Invoking the Migration Agent

When processing this command, invoke the migration agent sub-agent:

```
sub-agent-migration-agent with instruction:
"Migrate the Bugzilla <feature-name> to FastAPI following the three-phase approach:
1. Exploration - Analyze the Bugzilla source code
2. Specification - Create migration spec document
3. Implementation - Create models, routes, services, and tests

IMPORTANT: Include source traceability comments in ALL generated code referencing
the original Bugzilla file paths and line numbers. See the Source Traceability
section in .augment/agents/migration-agent.md for required comment formats."
```

## Success Criteria

A migration is considered complete when:
- [ ] All phases completed (exploration, specification, implementation)
- [ ] Pydantic models defined with validation
- [ ] Route handlers implemented with proper error handling
- [ ] Business logic ported and tested
- [ ] Unit tests written and passing
- [ ] Integration tests written and passing
- [ ] Documentation updated
- [ ] OpenAPI schema validated
- [ ] Behavior matches original Bugzilla feature
- [ ] Migration tracking updated

## Related Commands

- `/analyze-perl <file>` - Analyze specific Perl file
- `/compare <feature>` - Compare Bugzilla vs FastAPI implementation
- `/migration-status` - View migration progress

