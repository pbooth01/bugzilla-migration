# Augment Configuration for Bugzilla Migration

This directory contains Augment AI configuration for migrating Bugzilla (Perl) features to a modern FastAPI (Python) application.

## Directory Structure

```
.augment/
├── README.md                      # This file
├── migration-tracking.md          # Migration progress tracking
├── rules/                         # Conversion rules and patterns
│   ├── rules.md                   # Main migration rules
│   └── perl-patterns.md           # Perl to Python pattern mappings
├── commands/                      # Custom Augment commands
│   ├── migrate.md                 # /migrate command
│   ├── analyze-perl.md            # /analyze-perl command
│   ├── compare.md                 # /compare command
│   └── migration-status.md        # /migration-status command
├── agents/                        # Custom agent definitions
│   └── migration-agent.md         # Migration specialist agent
└── templates/                     # Document templates
    └── migration-spec-template.md # Template for migration specs
```

## Available Commands

### `/migrate <feature-name>`
Orchestrates complete migration of a Bugzilla feature to FastAPI.
- **Phase 1**: Explores Bugzilla codebase
- **Phase 2**: Creates migration specification
- **Phase 3**: Implements in FastAPI

**Example**: `/migrate bug-creation`

### `/analyze-perl <file-path>`
Analyzes a Perl file and provides Python equivalents.

**Example**: `/analyze-perl Bugzilla/Bug.pm`

### `/compare <feature-name>`
Compares Bugzilla and FastAPI implementations.

**Example**: `/compare bug-creation`

### `/migration-status`
Shows overall migration progress and statistics.

**Example**: `/migration-status`

## Rules

### Main Rules (`rules/rules.md`)
- Perl to Python conversion guidelines
- Bugzilla to FastAPI mapping patterns
- Code organization best practices
- Migration strategy

### Perl Patterns (`rules/perl-patterns.md`)
- Common Perl idioms and Python equivalents
- Bugzilla-specific patterns
- Database query conversions
- Error handling patterns

## Migration Agent

The Migration Agent (`agents/migration-agent.md`) is automatically activated when using migration commands. It:
- Understands Bugzilla architecture
- Knows Perl to Python conversion patterns
- Follows FastAPI best practices
- Ensures comprehensive testing
- Maintains documentation

## Workflow

1. **Start Migration**: `/migrate <feature-name>`
   - Agent explores Bugzilla codebase
   - Creates migration specification
   - Implements in FastAPI
   - Writes tests
   - Updates documentation

2. **Track Progress**: `/migration-status`
   - View completed migrations
   - See in-progress work
   - Check overall statistics

3. **Validate**: `/compare <feature-name>`
   - Ensure functional equivalence
   - Document differences
   - Verify API compatibility

## Output Locations

### Migration Specifications
```
docs/migrations/
├── <feature>-analysis.md
├── <feature>-spec.md
└── <feature>-notes.md
```

### FastAPI Implementation
```
fastapi-demo/app/
├── models/<feature>.py
├── routes/<feature>.py
└── services/<feature>_service.py
```

### Tests
```
fastapi-demo/tests/
└── test_<feature>.py
```

## Getting Started

1. **Understand the rules**: Read `rules/rules.md` and `rules/perl-patterns.md`
2. **Choose a feature**: Pick a Bugzilla feature to migrate
3. **Run migration**: Use `/migrate <feature-name>`
4. **Track progress**: Use `/migration-status` to monitor

## Best Practices

- Always create a specification before implementing
- Write tests for all migrated features
- Document differences from original Bugzilla behavior
- Update migration tracking after completing features
- Use the Migration Agent for consistency

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Bugzilla API Documentation](https://bugzilla.readthedocs.io/en/latest/api/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

## Support

For questions or issues with the migration process:
1. Check the rules and patterns documentation
2. Review existing migration specs in `docs/migrations/`
3. Use `/analyze-perl` to understand Perl code
4. Use `/compare` to validate implementations

