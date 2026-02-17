# /migration-status Command

**Purpose**: Show migration progress and statistics

**Usage**: `/migration-status [options]`

## Description

Displays comprehensive information about the Bugzilla to FastAPI migration progress, including:
- Completed migrations
- In-progress migrations
- Planned migrations
- Overall statistics
- Coverage metrics

## Process

1. **Scan Migration Tracking**
   - Read `.augment/migration-tracking.md`
   - Scan `docs/migrations/` for spec files
   - Check `fastapi-demo/app/` for implemented features

2. **Calculate Statistics**
   - Count completed migrations
   - Count in-progress migrations
   - Calculate coverage percentage
   - Identify blockers

3. **Generate Report**
   - Summary dashboard
   - Detailed feature list
   - Timeline (if available)
   - Recommendations

## Output

### 1. Summary Dashboard

```
╔══════════════════════════════════════════════════════════╗
║        Bugzilla to FastAPI Migration Status              ║
╠══════════════════════════════════════════════════════════╣
║  Total Features:        25                               ║
║  ✅ Completed:          5  (20%)                         ║
║  🔄 In Progress:        3  (12%)                         ║
║  📋 Planned:           17  (68%)                         ║
║  ❌ Blocked:            0  (0%)                          ║
╠══════════════════════════════════════════════════════════╣
║  Overall Progress:  ████████░░░░░░░░░░░░░░░░  32%       ║
╚══════════════════════════════════════════════════════════╝
```

### 2. Completed Migrations

```
✅ Completed (5)
├── product-management (2024-02-15)
│   ├── Spec: docs/migrations/product-management-spec.md
│   ├── Code: fastapi-demo/app/routes/products.py
│   └── Tests: ✅ 15/15 passing
├── user-authentication (2024-02-14)
│   ├── Spec: docs/migrations/user-auth-spec.md
│   ├── Code: fastapi-demo/app/routes/auth.py
│   └── Tests: ✅ 12/12 passing
...
```

### 3. In Progress

```
🔄 In Progress (3)
├── search-api (Started: 2024-02-16)
│   ├── Phase: Implementation
│   ├── Spec: ✅ Complete
│   ├── Code: 🔄 60% complete
│   └── Tests: ❌ Not started
├── attachment-upload (Started: 2024-02-15)
│   ├── Phase: Specification
│   ├── Spec: 🔄 Draft
│   └── Blocked by: File storage design decision
...
```

### 4. Planned Migrations

```
📋 Planned (17)
High Priority:
├── comment-management
├── component-management
└── advanced-search

Medium Priority:
├── email-notifications
├── custom-fields
└── user-preferences

Low Priority:
├── reports
├── dashboards
└── ...
```

### 5. Statistics by Category

```
Category Breakdown:
├── Core API:        ████████████░░░░░░░░  60% (6/10)
├── Authentication:  ████████████████████  100% (2/2)
├── Search:          ████░░░░░░░░░░░░░░░░  20% (1/5)
├── Attachments:     ░░░░░░░░░░░░░░░░░░░░  0% (0/3)
└── Admin:           ░░░░░░░░░░░░░░░░░░░░  0% (0/5)
```

### 6. Recent Activity

```
Recent Activity (Last 7 days):
├── 2024-02-16: Started search-api migration
├── 2024-02-15: Completed product-management migration
├── 2024-02-15: Started attachment-upload migration
├── 2024-02-14: Completed user-authentication migration
└── 2024-02-13: Started product-management migration
```

### 7. Recommendations

```
📌 Recommendations:
1. Complete search-api migration (60% done)
2. Resolve file storage decision for attachment-upload
3. Start comment-management (high priority, no blockers)
4. Review and update migration tracking document
```

## Options

```bash
# Show full status
/migration-status

# Show only completed
/migration-status --completed

# Show only in-progress
/migration-status --in-progress

# Show detailed statistics
/migration-status --detailed

# Export to file
/migration-status --export
```

## Output Files

When using `--export`, generates:
```
docs/migration-status-YYYY-MM-DD.md
```

## Use Cases

1. **Project Management**: Track overall progress
2. **Planning**: Identify next migrations to tackle
3. **Reporting**: Generate status reports for stakeholders
4. **Prioritization**: See what's blocked or needs attention

## Data Sources

The command aggregates data from:
- `.augment/migration-tracking.md` - Manual tracking
- `docs/migrations/*.md` - Migration specs
- `fastapi-demo/app/` - Implemented code
- `fastapi-demo/tests/` - Test coverage
- Git history - Timeline and activity

## Related Commands

- `/migrate <feature>` - Start a new migration
- `/compare <feature>` - Compare implementations
- `/analyze-perl <file>` - Analyze Perl code

