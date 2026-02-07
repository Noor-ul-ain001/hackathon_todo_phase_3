# Agent Skills Index

Complete reference of all skills available to agents in the Todo AI Chatbot project.

---

## Overview

This index catalogs all **agent skills** - specialized capabilities that agents use to perform their tasks. Each skill is a well-documented, reusable pattern that agents can apply when building the application.

### Skill Categories

| Category | Agent | Number of Skills |
|----------|-------|------------------|
| Database | Database Schema Agent | 3 |
| MCP Tools | MCP Server Agent | 3 |
| AI Agent | AI Agent Manager | 3 |
| API Backend | API Backend Agent | 3 |
| UI Generation | UI Agent | 4 |
| Testing | Testing Agent | 3 |
| Documentation | Documentation Agent | 3 |
| Deployment | Deployment Agent | 3 |

**Total Skills: 25**

---

## Database Schema Agent Skills

### 1. sqlmodel_generator
**File**: `agents/skills/database/sqlmodel_generator.md`

**Purpose**: Generate SQLModel model classes from table specifications

**Inputs**:
- Table name and description
- Field specifications (name, type, constraints)
- Relationship definitions
- Index requirements

**Outputs**:
- Complete SQLModel class
- Field validators
- Relationships with proper cascade
- Config with examples

**Key Features**:
- Type mapping (int, str, datetime, etc.)
- Constraint generation (max_length, nullable, unique)
- Automatic index creation
- Pydantic validators
- Documentation generation

**Example Usage**:
```python
# Input spec
{"table": "tasks", "fields": [...]}

# Output
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, max_length=255)
    ...
```

---

### 2. migration_builder
**File**: `agents/skills/database/migration_builder.md`

**Purpose**: Generate Alembic database migration scripts

**Inputs**:
- SQLModel models
- Migration description
- Change type (create/alter/drop)

**Outputs**:
- Alembic migration file
- upgrade() function
- downgrade() function
- Index and constraint definitions

**Key Features**:
- Automatic schema generation
- Reversible migrations
- Foreign key management
- Index creation
- Data migration support

**Commands Generated**:
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
alembic downgrade -1
```

---

### 3. relationship_mapper
**File**: `agents/skills/database/relationship_mapper.md`

**Purpose**: Define and manage relationships between tables

**Relationship Types**:
- One-to-Many (e.g., Conversation → Messages)
- Many-to-One (e.g., Tasks → User)
- Many-to-Many (e.g., Tasks ↔ Tags)
- Self-Referential (e.g., Task → Subtasks)

**Key Features**:
- Bidirectional relationships
- Cascade operations (delete, update)
- Lazy loading strategies
- Back-population
- Orphan handling

---

## MCP Server Agent Skills

### 1. mcp_tool_generator
**File**: `agents/skills/mcp/mcp_tool_generator.md`

**Purpose**: Generate MCP tool definitions with schemas and handlers

**Tool Structure**:
1. Input Schema (Pydantic model)
2. Output Schema (Pydantic model)
3. Handler Function (async)
4. Tool Registration

**Features**:
- JSON Schema generation
- Input validation
- Error handling
- Database integration
- Clear descriptions for AI

**Example Output**:
```python
class AddTaskInput(BaseModel):
    user_id: str = Field(...)
    title: str = Field(..., max_length=500)

async def add_task_handler(input: AddTaskInput):
    # Implementation
    ...

add_task_tool = Tool(
    name="add_task",
    description="Create a new task",
    input_schema=AddTaskInput.model_json_schema(),
    handler=add_task_handler
)
```

---

### 2. mcp_server_builder
**Purpose**: Create FastAPI server with MCP integration

**Features**:
- FastAPI application setup
- MCP server initialization
- Tool registration
- CORS configuration
- Error handling middleware
- Health check endpoints

---

### 3. tool_validator
**Purpose**: Validate tool inputs/outputs

**Features**:
- JSON Schema validation
- Pydantic model validation
- Custom validators
- Error message formatting
- Type checking

---

## AI Agent Manager Skills

### 1. agent_config_builder
**File**: `agents/skills/ai_agent/agent_config_builder.md`

**Purpose**: Configure OpenAI Agents SDK with MCP tools

**Components**:
1. OpenAI client initialization
2. Assistant creation
3. Tool schema conversion (MCP → OpenAI)
4. System instructions
5. Model configuration

**Key Features**:
- Convert MCP tools to OpenAI format
- Comprehensive system prompts
- Model selection (GPT-4, GPT-3.5)
- Temperature and parameter tuning
- Assistant reuse

**Configuration**:
```python
agent = TodoAgent(
    openai_api_key="sk-...",
    mcp_tools=[...],
    config=AgentConfig(
        model="gpt-4-turbo-preview",
        temperature=0.7
    )
)
```

---

### 2. tool_integrator
**Purpose**: Integrate MCP tools with OpenAI agent

**Features**:
- Tool call execution
- MCP server communication
- Response formatting
- Error handling
- Tool output processing

---

### 3. prompt_engineer
**Purpose**: Design system prompts for agent behavior

**Includes**:
- Personality definition
- Tool usage guidelines
- Example interactions
- Error handling instructions
- Response formatting rules

---

## API Backend Agent Skills

### 1. fastapi_endpoint_builder
**Purpose**: Create FastAPI REST endpoints

**Features**:
- Endpoint definition
- Request/response models
- Dependency injection
- Error handling
- OpenAPI documentation

---

### 2. stateless_handler
**Purpose**: Implement stateless request handlers

**Features**:
- Database state persistence
- No in-memory state
- Session management
- Transaction handling
- Horizontal scalability

---

### 3. error_handler
**Purpose**: Generate error handling middleware

**Features**:
- Exception catching
- Error response formatting
- Logging
- Status code mapping
- User-friendly messages

---

## UI Agent Skills

### 1. image_analyzer
**File**: `agents/skills/ui/image_analyzer.md`

**Purpose**: Analyze UI mockups to extract design elements

**Capabilities**:
- Color palette extraction
- Layout structure detection
- Component identification
- Typography analysis
- Spacing measurement
- Effect recognition (shadows, gradients)

**Uses Claude/GPT-4 Vision API**:
```python
result = analyze_ui_mockup("mockup.png")
# Returns: colors, typography, layout, components, spacing, effects
```

**Output Structure**:
```python
{
  "colors": {"primary": "#3B82F6", ...},
  "typography": {"font_family": "Inter", ...},
  "layout": {"type": "chat-interface", ...},
  "components": {"chat_bubble": {...}, ...},
  "spacing": {"base": "8px", ...}
}
```

---

### 2. chatkit_generator
**File**: `agents/skills/ui/chatkit_generator.md`

**Purpose**: Generate ChatKit-based frontend from design analysis

**Generates**:
1. Next.js project structure
2. ChatKit configuration
3. CSS variables and theme
4. React components
5. API integration
6. Environment files
7. Deployment config

**Project Structure Created**:
```
frontend/
├── package.json
├── pages/
│   └── index.tsx
├── components/
│   └── CustomHeader.tsx
├── styles/
│   ├── variables.css
│   └── theme.css
├── lib/
│   ├── chatkit-config.ts
│   └── api.ts
└── .env.local.example
```

---

### 3. component_builder
**Purpose**: Create custom React components

**Features**:
- TypeScript component generation
- Props interface definition
- Event handler creation
- CSS module generation
- Responsive design

---

### 4. style_extractor
**Purpose**: Extract and generate styling system

**Generates**:
- CSS custom properties (variables)
- Utility classes
- Component-specific styles
- Responsive breakpoints
- Theme variants (light/dark)

---

## Testing Agent Skills

### 1. pytest_generator
**File**: `agents/skills/testing/pytest_generator.md`

**Purpose**: Generate comprehensive pytest test suites

**Test Types**:
- Unit tests
- Integration tests
- API tests
- Database tests
- Tool tests

**Features**:
- Async test support
- Fixtures for common setup
- Mock generation
- Parametrized tests
- Coverage reporting

**Example Generated Test**:
```python
@pytest.mark.asyncio
async def test_add_task_success(clean_database):
    input_data = AddTaskInput(
        user_id="test_user",
        title="Buy groceries"
    )

    result = await add_task_handler(input_data)

    assert result.status == "created"
    assert result.task_id > 0
```

---

### 2. integration_tester
**Purpose**: Build integration test suites

**Features**:
- End-to-end flow testing
- Multi-component testing
- API integration tests
- Database transaction tests

---

### 3. mock_generator
**Purpose**: Create test mocks and fixtures

**Features**:
- Database fixtures
- API mock responses
- OpenAI client mocks
- Sample data generation

---

## Documentation Agent Skills

### 1. readme_generator
**Purpose**: Create comprehensive README files

**Sections Generated**:
- Project overview
- Features list
- Installation instructions
- Usage examples
- API documentation
- Contributing guidelines

---

### 2. api_doc_builder
**Purpose**: Generate API documentation

**Features**:
- OpenAPI/Swagger specs
- Endpoint documentation
- Request/response examples
- Authentication docs
- Error codes

---

### 3. setup_guide_creator
**Purpose**: Write setup and deployment guides

**Includes**:
- Environment setup
- Dependency installation
- Configuration steps
- Troubleshooting
- Deployment instructions

---

## Deployment Agent Skills

### 1. vercel_deployer
**Purpose**: Configure Vercel deployment for frontend

**Generates**:
- vercel.json configuration
- Build commands
- Environment variable setup
- Domain configuration
- Preview deployments

---

### 2. docker_builder
**Purpose**: Create Docker configurations

**Generates**:
- Dockerfile for backend
- docker-compose.yml
- Multi-stage builds
- Environment handling
- Volume management

---

### 3. env_manager
**Purpose**: Manage environment configuration

**Features**:
- .env.example generation
- Environment validation
- Secret management docs
- Configuration templates

---

## How to Use Skills

### 1. Direct Application
Agent reads skill documentation and applies the pattern:
```
Agent: "I need to create SQLModel models"
→ Reads: sqlmodel_generator.md
→ Applies: Template and best practices
→ Generates: models.py file
```

### 2. Chained Skills
Skills can be chained together:
```
image_analyzer → style_extractor → chatkit_generator → component_builder
```

### 3. Parallel Skills
Multiple skills used simultaneously:
```
[sqlmodel_generator, migration_builder, relationship_mapper]
→ Complete database layer
```

### 4. Iterative Refinement
Skills applied iteratively:
```
1. pytest_generator creates tests
2. Run tests, identify failures
3. pytest_generator refines tests
4. Repeat until passing
```

---

## Skill Development Guidelines

When creating new skills:

1. **Clear Purpose** - One skill, one responsibility
2. **Comprehensive Documentation** - Include examples
3. **Reusable Patterns** - Templates that work across contexts
4. **Best Practices** - Industry-standard approaches
5. **Error Handling** - Common pitfalls documented
6. **Testing Support** - Include test generation
7. **Integration Points** - How skill connects to others

---

## Skill Maturity Levels

| Level | Description | Example |
|-------|-------------|---------|
| ⭐ Basic | Core functionality only | Simple templates |
| ⭐⭐ Intermediate | Includes variations and options | Configurable patterns |
| ⭐⭐⭐ Advanced | Comprehensive with edge cases | Production-ready code |
| ⭐⭐⭐⭐ Expert | Optimized, tested, documented | Full examples + tests |

### Current Skill Maturity

- **image_analyzer**: ⭐⭐⭐⭐ Expert (Unique, comprehensive)
- **chatkit_generator**: ⭐⭐⭐⭐ Expert (Complete frontend generation)
- **sqlmodel_generator**: ⭐⭐⭐ Advanced
- **migration_builder**: ⭐⭐⭐ Advanced
- **agent_config_builder**: ⭐⭐⭐⭐ Expert
- **pytest_generator**: ⭐⭐⭐ Advanced
- **mcp_tool_generator**: ⭐⭐⭐ Advanced

---

## Skills Directory Structure

```
agents/skills/
├── database/
│   ├── sqlmodel_generator.md
│   ├── migration_builder.md
│   └── relationship_mapper.md
├── mcp/
│   ├── mcp_tool_generator.md
│   ├── mcp_server_builder.md
│   └── tool_validator.md
├── ai_agent/
│   ├── agent_config_builder.md
│   ├── tool_integrator.md
│   └── prompt_engineer.md
├── api/
│   ├── fastapi_endpoint_builder.md
│   ├── stateless_handler.md
│   └── error_handler.md
├── ui/
│   ├── image_analyzer.md          ⭐ UNIQUE FEATURE
│   ├── chatkit_generator.md       ⭐ UNIQUE FEATURE
│   ├── component_builder.md
│   └── style_extractor.md
├── testing/
│   ├── pytest_generator.md
│   ├── integration_tester.md
│   └── mock_generator.md
├── documentation/
│   ├── readme_generator.md
│   ├── api_doc_builder.md
│   └── setup_guide_creator.md
├── deployment/
│   ├── vercel_deployer.md
│   ├── docker_builder.md
│   └── env_manager.md
└── SKILLS_INDEX.md               ⭐ YOU ARE HERE
```

---

## Quick Reference

### Most Used Skills
1. **sqlmodel_generator** - Every database model
2. **mcp_tool_generator** - Every MCP tool
3. **pytest_generator** - Every test file
4. **chatkit_generator** - Frontend generation

### Most Powerful Skills
1. **image_analyzer** - Vision-based UI analysis
2. **chatkit_generator** - Complete frontend from design
3. **agent_config_builder** - AI agent configuration

### Most Complex Skills
1. **image_analyzer** - Multi-modal AI integration
2. **relationship_mapper** - Database relationship patterns
3. **migration_builder** - Schema versioning

---

## Future Skills (Potential Additions)

- **animation_generator** - Generate CSS/Framer Motion animations
- **auth_builder** - Authentication and authorization
- **caching_optimizer** - Redis/cache configuration
- **performance_analyzer** - Performance testing and optimization
- **security_auditor** - Security best practices checker
- **i18n_generator** - Internationalization setup
- **websocket_builder** - Real-time communication setup

---

## Contributing Skills

To add a new skill:

1. Create markdown file in appropriate category
2. Follow skill template structure
3. Include comprehensive examples
4. Add to this index
5. Update agent specifications
6. Test skill with real use case

---

## Summary

This skill system enables:
- **Consistency** - Standardized patterns across codebase
- **Reusability** - Same skills applied multiple times
- **Quality** - Best practices baked in
- **Speed** - Rapid development with proven templates
- **Learning** - Skills serve as educational resources

The **25 skills** documented here form the foundation of the multi-agent development workflow, enabling Claude Code to build complete, production-ready applications with minimal manual intervention.
