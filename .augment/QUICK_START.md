# Quick Start Guide - Bugzilla Migration

## 🚀 Getting Started

This guide will help you quickly start migrating Bugzilla features to FastAPI.

## Prerequisites

1. **Understand the Project Structure**
   ```
   bugzilla-migration/
   ├── Bugzilla/              # Original Perl codebase
   ├── fastapi-demo/          # New FastAPI application
   └── .augment/              # Migration tools and rules
   ```

2. **Read the Rules**
   - `.augment/rules/rules.md` - Main migration guidelines
   - `.augment/rules/perl-patterns.md` - Perl to Python patterns

## 📋 Migration Workflow

### Step 1: Choose a Feature
Pick a Bugzilla feature to migrate. Start with something simple like:
- Bug retrieval (GET /rest/bug/{id})
- User info (GET /rest/user/{id})
- Simple search

### Step 2: Run the Migration Command
```
/migrate <feature-name>
```

Example:
```
/migrate bug-retrieval
```

### Step 3: What Happens Next

The Migration Agent will:

1. **Explore** (Phase 1)
   - Search Bugzilla codebase for the feature
   - Analyze Perl code
   - Document findings in `docs/migrations/<feature>-analysis.md`

2. **Specify** (Phase 2)
   - Create migration spec in `docs/migrations/<feature>-spec.md`
   - Define API design
   - Plan data models
   - Outline testing strategy

3. **Implement** (Phase 3)
   - Create Pydantic models in `fastapi-demo/app/models/`
   - Implement routes in `fastapi-demo/app/routes/`
   - Write business logic in `fastapi-demo/app/services/`
   - Generate tests in `fastapi-demo/tests/`

### Step 4: Validate
```
/compare <feature-name>
```

This compares the original Bugzilla implementation with your FastAPI version.

### Step 5: Track Progress
```
/migration-status
```

View overall migration progress and statistics.

## 🔧 Useful Commands

### Analyze Perl Code
Before migrating, understand the Perl code:
```
/analyze-perl Bugzilla/Bug.pm
```

### Compare Implementations
After migrating, validate equivalence:
```
/compare bug-retrieval
```

### Check Status
See what's been migrated:
```
/migration-status
```

## 📝 Example Migration Session

```
# 1. Analyze the Perl code first
/analyze-perl Bugzilla/WebService/Bug.pm

# 2. Start the migration
/migrate bug-retrieval

# Agent will:
# - Explore Bugzilla codebase
# - Create specification
# - Implement in FastAPI
# - Write tests

# 3. Validate the migration
/compare bug-retrieval

# 4. Check overall progress
/migration-status
```

## 📂 Where Files Are Created

After running `/migrate bug-retrieval`:

```
docs/migrations/
├── bug-retrieval-analysis.md    # Phase 1: Analysis
├── bug-retrieval-spec.md         # Phase 2: Specification
└── bug-retrieval-notes.md        # Implementation notes

fastapi-demo/app/
├── models/bug.py                 # Pydantic models
├── routes/bugs.py                # Route handlers
└── services/bug_service.py       # Business logic

fastapi-demo/tests/
└── test_bugs.py                  # Tests
```

## 🎯 Best Practices

1. **Start Small**: Begin with simple GET endpoints
2. **Read the Spec**: Review the generated spec before implementation
3. **Test Thoroughly**: Ensure tests cover edge cases
4. **Document Differences**: Note any changes from Bugzilla behavior
5. **Update Tracking**: Keep `.augment/migration-tracking.md` current

## 🔍 Common Patterns

### Bugzilla Object → Pydantic Model
```perl
# Perl
my $bug = Bugzilla::Bug->new($bug_id);
```
```python
# Python
bug = await bug_service.get_bug(bug_id)
```

### Database Query → SQLAlchemy
```perl
# Perl
my $sth = $dbh->prepare("SELECT * FROM bugs WHERE bug_id = ?");
$sth->execute($bug_id);
```
```python
# Python
result = await session.execute(
    select(Bug).where(Bug.id == bug_id)
)
```

### Error Handling → HTTPException
```perl
# Perl
ThrowUserError('bug_access_denied', { bug_id => $bug_id });
```
```python
# Python
raise HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail=f"Access denied to bug {bug_id}"
)
```

## 🆘 Troubleshooting

### Can't Find Perl Code?
Use codebase search:
```
Search for the feature in Bugzilla/ directory
Look for WebService modules in Bugzilla/WebService/
Check CGI scripts in the root directory
```

### Migration Seems Complex?
Use `--spec-only` to create just the specification:
```
/migrate complex-feature --spec-only
```
Review the spec, then implement manually or run full migration.

### Need to Understand Perl Pattern?
Check `.augment/rules/perl-patterns.md` for common conversions.

## 📚 Additional Resources

- **Main Rules**: `.augment/rules/rules.md`
- **Perl Patterns**: `.augment/rules/perl-patterns.md`
- **Migration Agent**: `.augment/agents/migration-agent.md`
- **All Commands**: `.augment/commands/`

## 🎓 Learning Path

1. Read `.augment/rules/rules.md`
2. Review `.augment/rules/perl-patterns.md`
3. Run `/analyze-perl` on a simple Bugzilla module
4. Migrate a simple GET endpoint
5. Compare and validate
6. Move to more complex features

## ✅ Ready to Start?

Pick your first feature and run:
```
/migrate <feature-name>
```

Good luck with your migration! 🚀

