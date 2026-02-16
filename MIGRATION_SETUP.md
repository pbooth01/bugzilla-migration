# Bugzilla to FastAPI Migration Setup

This repository contains tools and configuration for migrating Bugzilla (Perl) features to a modern FastAPI (Python) application.

## 📁 Project Structure

```
bugzilla-migration/
├── Bugzilla/                  # Original Bugzilla Perl codebase
├── fastapi-demo/              # New FastAPI Python application
│   ├── main.py                # FastAPI app entry point
│   ├── app/                   # Application code (to be created)
│   │   ├── models/            # Pydantic models
│   │   ├── routes/            # API endpoints
│   │   ├── services/          # Business logic
│   │   └── db/                # Database models
│   └── tests/                 # Test files
├── docs/                      # Documentation (to be created)
│   └── migrations/            # Migration specifications
└── .augment/                  # Augment AI configuration
    ├── README.md              # Augment config overview
    ├── QUICK_START.md         # Quick start guide
    ├── migration-tracking.md  # Progress tracking
    ├── rules/                 # Migration rules
    │   ├── rules.md           # Main conversion rules
    │   └── perl-patterns.md   # Perl to Python patterns
    ├── commands/              # Custom commands
    │   ├── migrate.md         # /migrate command
    │   ├── analyze-perl.md    # /analyze-perl command
    │   ├── compare.md         # /compare command
    │   └── migration-status.md # /migration-status command
    ├── agents/                # Custom agents
    │   └── migration-agent.md # Migration specialist
    └── templates/             # Document templates
        └── migration-spec-template.md
```

## 🚀 Quick Start

### 1. Read the Documentation
- **Start here**: `.augment/QUICK_START.md`
- **Rules**: `.augment/rules/rules.md`
- **Patterns**: `.augment/rules/perl-patterns.md`

### 2. Use Custom Commands

#### Migrate a Feature
```
/migrate <feature-name>
```
Orchestrates complete migration: exploration → specification → implementation

#### Analyze Perl Code
```
/analyze-perl Bugzilla/Bug.pm
```
Understand Perl code and get Python equivalents

#### Compare Implementations
```
/compare <feature-name>
```
Validate migrated feature against original

#### Check Progress
```
/migration-status
```
View migration statistics and progress

## 🎯 Available Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `/migrate` | Full migration workflow | `/migrate bug-creation` |
| `/analyze-perl` | Analyze Perl file | `/analyze-perl Bugzilla/Bug.pm` |
| `/compare` | Compare implementations | `/compare bug-creation` |
| `/migration-status` | Show progress | `/migration-status` |

## 📋 Migration Workflow

1. **Choose Feature**: Pick a Bugzilla feature to migrate
2. **Analyze**: Use `/analyze-perl` to understand the Perl code
3. **Migrate**: Run `/migrate <feature>` to start migration
4. **Validate**: Use `/compare <feature>` to verify
5. **Track**: Update progress with `/migration-status`

## 🔧 FastAPI Application

The FastAPI demo application is located in `fastapi-demo/`:

### Running the Application
```bash
cd fastapi-demo
poetry install
poetry run uvicorn main:app --reload
```

### Access Points
- **Application**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## 📚 Key Resources

### Migration Rules
- **Main Rules**: `.augment/rules/rules.md`
  - Perl to Python conversion guidelines
  - Bugzilla to FastAPI mapping
  - Code organization best practices

- **Perl Patterns**: `.augment/rules/perl-patterns.md`
  - Common Perl idioms → Python equivalents
  - Bugzilla-specific patterns
  - Database query conversions

### Migration Agent
- **Agent Definition**: `.augment/agents/migration-agent.md`
  - Specialized in Bugzilla migrations
  - Understands Perl and Python
  - Follows FastAPI best practices

### Templates
- **Migration Spec**: `.augment/templates/migration-spec-template.md`
  - Template for creating migration specifications
  - Includes all necessary sections

## 🎓 Learning Path

1. **Read Quick Start**: `.augment/QUICK_START.md`
2. **Understand Rules**: `.augment/rules/rules.md`
3. **Learn Patterns**: `.augment/rules/perl-patterns.md`
4. **Try Analysis**: `/analyze-perl Bugzilla/Bug.pm`
5. **First Migration**: `/migrate bug-retrieval`
6. **Validate**: `/compare bug-retrieval`

## 📊 Tracking Progress

Migration progress is tracked in:
- `.augment/migration-tracking.md` - Manual tracking
- `docs/migrations/` - Individual migration specs
- `/migration-status` command - Real-time status

## 🛠️ Technologies

### Original (Bugzilla)
- **Language**: Perl
- **Framework**: CGI, Template Toolkit
- **Database**: MySQL/MariaDB (DBI)
- **API**: REST (custom), XML-RPC, JSON-RPC

### Target (FastAPI)
- **Language**: Python 3.10+
- **Framework**: FastAPI
- **Validation**: Pydantic
- **Database**: SQLAlchemy (async)
- **API**: REST (OpenAPI/Swagger)

## 🔐 Best Practices

1. **Always create specifications first**
2. **Write comprehensive tests**
3. **Document differences from Bugzilla**
4. **Use async/await for I/O operations**
5. **Follow Pydantic validation patterns**
6. **Maintain API documentation**

## 📝 Example Migration

```bash
# 1. Analyze the Perl code
/analyze-perl Bugzilla/WebService/Bug.pm

# 2. Start migration
/migrate bug-retrieval

# The agent will:
# - Explore Bugzilla codebase
# - Create specification in docs/migrations/
# - Implement in fastapi-demo/app/
# - Write tests in fastapi-demo/tests/
# - Update documentation

# 3. Validate
/compare bug-retrieval

# 4. Check progress
/migration-status
```

## 🆘 Getting Help

1. **Quick Start**: `.augment/QUICK_START.md`
2. **Command Docs**: `.augment/commands/`
3. **Rules**: `.augment/rules/`
4. **Examples**: Check `docs/migrations/` for completed migrations

## 📈 Next Steps

1. Set up FastAPI application structure
2. Choose first feature to migrate
3. Run `/migrate <feature>`
4. Build incrementally
5. Track progress regularly

---

**Ready to start?** Read `.augment/QUICK_START.md` and run your first `/migrate` command!

