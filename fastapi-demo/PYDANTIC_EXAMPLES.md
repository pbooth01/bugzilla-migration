# Pydantic Usage Examples

This document demonstrates Pydantic usage in the FastAPI demo application.

## Dependencies

The following Pydantic-related packages are installed:

- **pydantic** (2.12.5) - Core validation library
- **pydantic-core** (2.41.5) - Core functionality
- **pydantic-settings** (2.13.0) - Settings management
- **sqlalchemy** (2.0.46) - Database ORM (works with Pydantic)

## Basic Example (main.py)

The main application demonstrates basic Pydantic model usage:

```python
from pydantic import BaseModel, Field

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Health status")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "status": "healthy"
            }]
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint with Pydantic response model"""
    return HealthResponse(status="healthy")
```

## Key Features

### 1. Type Safety
Pydantic provides automatic type validation and conversion.

### 2. Field Validation
Use `Field()` to add constraints:
- `gt`, `ge`, `lt`, `le` - Numeric comparisons
- `min_length`, `max_length` - String length
- `regex` - Pattern matching
- `description` - OpenAPI documentation

### 3. Automatic Documentation
Pydantic models automatically generate OpenAPI/Swagger documentation.

### 4. Examples
Use `model_config` with `json_schema_extra` to provide examples for API docs.

## Running the Application

```bash
# Start the server
poetry run uvicorn main:app --reload

# View API documentation
open http://localhost:8000/docs
```

## Next Steps

See `.augment/rules/rules.md` for comprehensive Pydantic usage patterns including:
- Field validators
- Model validators
- Nested models
- Enums
- Custom validation
- Settings management
- Serialization/deserialization

## Migration from Bugzilla

When migrating from Bugzilla Perl code:
1. Perl hashes → Pydantic models
2. Manual validation → Field validators
3. ThrowUserError → Pydantic ValidationError (automatic)
4. JSON encoding → model_dump_json()
5. JSON decoding → model_validate_json()

