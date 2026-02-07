# Agent Skills Library

Welcome to the Agent Skills Library for the Todo AI Chatbot project!

## What Are Skills?

**Skills** are specialized, reusable capabilities that agents use to perform specific tasks. Each skill is a well-documented pattern, template, or technique that an agent can apply when building the application.

Think of skills as:
- 📚 **Knowledge modules** - Documented best practices
- 🛠️ **Tool templates** - Reusable code patterns
- 📝 **How-to guides** - Step-by-step instructions
- 🎯 **Expert patterns** - Production-ready approaches

## Quick Start

### For Claude Code Users

When working with Claude Code, reference skills like this:

```
Prompt: "Please act as the Database Schema Agent and use the
sqlmodel_generator skill to create models for Task, Conversation,
and Message tables."

Claude Code will:
1. Read agents/skills/database/sqlmodel_generator.md
2. Apply the patterns and templates
3. Generate complete SQLModel classes
4. Include validators, relationships, and documentation
```

### For Developers

Skills serve as:
- Reference documentation
- Code templates
- Best practice guides
- Testing patterns

## Skills by Agent

### 🗄️ Database Schema Agent
**Location**: `database/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `sqlmodel_generator` | Create SQLModel models | Need database tables |
| `migration_builder` | Generate Alembic migrations | Schema changes required |
| `relationship_mapper` | Define table relationships | Related data models |

**Example**:
```
"Use sqlmodel_generator to create a Task model with validation"
→ Generates complete Task class with validators and documentation
```

---

### 🔧 MCP Server Agent
**Location**: `mcp/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `mcp_tool_generator` | Create MCP tools | Need new tool/operation |
| `mcp_server_builder` | Build MCP server | Initial server setup |
| `tool_validator` | Validate tool inputs | Input validation needed |

**Example**:
```
"Use mcp_tool_generator to create add_task tool"
→ Generates tool with schema, handler, and registration
```

---

### 🤖 AI Agent Manager
**Location**: `ai_agent/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `agent_config_builder` | Configure OpenAI agent | Agent initialization |
| `tool_integrator` | Connect tools to agent | Tool integration needed |
| `prompt_engineer` | Design system prompts | Define agent behavior |

**Example**:
```
"Use agent_config_builder to set up the Todo Agent"
→ Creates complete agent with tools and instructions
```

---

### 🎨 UI Agent (⭐ Special Features!)
**Location**: `ui/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `image_analyzer` ⭐ | Analyze UI mockups | Have design mockup |
| `chatkit_generator` ⭐ | Generate frontend | Need ChatKit UI |
| `component_builder` | Create React components | Custom components needed |
| `style_extractor` | Generate CSS system | Styling required |

**Example**:
```
"Use image_analyzer on this mockup, then chatkit_generator"
→ Analyzes image → Generates complete frontend matching design
```

---

### ✅ Testing Agent
**Location**: `testing/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `pytest_generator` | Create test suites | Need tests |
| `integration_tester` | Build integration tests | Test component interaction |
| `mock_generator` | Create mocks/fixtures | Test dependencies needed |

**Example**:
```
"Use pytest_generator to test all MCP tools"
→ Generates comprehensive test suite with fixtures
```

---

### 📚 Documentation Agent
**Location**: `documentation/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `readme_generator` | Create README files | Project documentation |
| `api_doc_builder` | Generate API docs | API documentation needed |
| `setup_guide_creator` | Write setup guides | Installation instructions |

---

### 🚀 Deployment Agent
**Location**: `deployment/`

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| `vercel_deployer` | Configure Vercel | Frontend deployment |
| `docker_builder` | Create Docker configs | Containerization |
| `env_manager` | Manage environment | Configuration setup |

---

## Skill Chaining

Skills can be chained together for complex operations:

### Example 1: Complete Database Setup
```
sqlmodel_generator
  → migration_builder
  → relationship_mapper
  → pytest_generator
```

Result: Complete database layer with tests

### Example 2: UI from Mockup to Production
```
image_analyzer
  → style_extractor
  → chatkit_generator
  → component_builder
  → vercel_deployer
```

Result: Deployed frontend matching mockup

### Example 3: Complete MCP Tool
```
mcp_tool_generator
  → tool_validator
  → tool_integrator
  → pytest_generator
```

Result: Tested, validated MCP tool integrated with agent

---

## Skill Structure

Each skill file follows this structure:

```markdown
# Skill: skill_name

## Purpose
What this skill does and why it exists

## Inputs
What information/data the skill needs

## Process
Step-by-step how to apply the skill

## Output
What the skill produces

## Examples
Real-world usage examples

## Best Practices
Tips and common pitfalls

## Checklist
Validation checklist for output
```

---

## Using Skills with Claude Code

### Method 1: Direct Reference
```
"Use the image_analyzer skill to analyze mockup.png"
```

Claude Code will read the skill file and apply it.

### Method 2: Agent Role + Skill
```
"Act as the UI Agent and use image_analyzer and chatkit_generator
to build a frontend from this mockup."
```

Agent knows which skills to use based on its role.

### Method 3: Implicit Skill Usage
```
"Create SQLModel models for tasks"
```

Database Schema Agent automatically uses sqlmodel_generator skill.

---

## Skill Development

### Adding a New Skill

1. **Choose Category**: Determine which agent owns this skill
2. **Create File**: `agents/skills/{category}/{skill_name}.md`
3. **Follow Template**: Use existing skills as templates
4. **Document Thoroughly**: Include examples and edge cases
5. **Update Index**: Add to SKILLS_INDEX.md
6. **Test**: Verify skill with real use case

### Skill Template

```markdown
# Skill: new_skill_name

## Purpose
Clear description of what this skill does

## Inputs
- Input 1: Description
- Input 2: Description

## Process

### Step 1: First Step
Description and code example

### Step 2: Second Step
Description and code example

## Output
What this skill produces

## Example
Complete working example

## Best Practices
- Tip 1
- Tip 2

## Checklist
- [ ] Output criterion 1
- [ ] Output criterion 2
```

---

## Featured Skills

### ⭐ image_analyzer
The **most unique** skill in this library!

**Capability**: Analyzes UI mockups using vision AI to extract:
- Colors (exact hex codes)
- Typography (fonts, sizes, weights)
- Layout structure
- Component styles
- Spacing and effects

**Location**: `ui/image_analyzer.md`

**Power**: Enables going from design mockup to production code automatically!

### ⭐ chatkit_generator
Generates **complete frontend** from design analysis!

**Generates**:
- Next.js project with ChatKit
- Custom theme matching design
- React components
- API integration
- Deployment configs

**Location**: `ui/chatkit_generator.md`

**Power**: Complete UI generation with zero manual coding!

---

## Skill Metrics

### Coverage
- **Database Operations**: 100% (3/3 skills)
- **MCP Tools**: 100% (3/3 skills)
- **AI Agent Setup**: 100% (3/3 skills)
- **UI Generation**: 100% (4/4 skills)
- **Testing**: 100% (3/3 skills)
- **Documentation**: 100% (3/3 skills)
- **Deployment**: 100% (3/3 skills)

### Maturity
- **Expert Level**: 4 skills (image_analyzer, chatkit_generator, agent_config_builder, pytest_generator)
- **Advanced Level**: 10 skills
- **Intermediate Level**: 11 skills

---

## FAQs

### Q: How do skills differ from agent specs?
**A**: Agent specs define **what** an agent does. Skills define **how** to do it.

### Q: Can I use skills outside of Claude Code?
**A**: Yes! Skills are excellent reference documentation for manual development.

### Q: Can skills be combined?
**A**: Absolutely! Skills are designed to work together in chains.

### Q: How do I know which skill to use?
**A**: Check the agent specification for your task, or consult SKILLS_INDEX.md.

### Q: Are skills required?
**A**: No, but they significantly improve quality and consistency.

### Q: Can I modify skills?
**A**: Yes! Fork and customize for your needs.

---

## File Organization

```
agents/skills/
├── README.md                    ← You are here
├── SKILLS_INDEX.md             ← Complete catalog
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
│   ├── image_analyzer.md       ⭐
│   ├── chatkit_generator.md    ⭐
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
└── deployment/
    ├── vercel_deployer.md
    ├── docker_builder.md
    └── env_manager.md
```

---

## Next Steps

1. **Browse SKILLS_INDEX.md** - See all available skills
2. **Read Agent Specs** - Understand when to use each skill
3. **Try a Skill** - Pick one and apply it to your project
4. **Chain Skills** - Combine skills for complex tasks
5. **Create Skills** - Document your own patterns

---

## Resources

- **SKILLS_INDEX.md** - Complete skill catalog
- **AGENT_ARCHITECTURE.md** - How agents use skills
- **IMPLEMENTATION_GUIDE.md** - Skills in action
- **UI_AGENT_EXAMPLES.md** - Image analysis examples

---

## Contributing

We welcome new skills! To contribute:

1. Identify a reusable pattern
2. Document it following the template
3. Add examples and best practices
4. Update the index
5. Submit with description of use case

---

Built with 💙 by the Todo AI Chatbot team

**Skill Count**: 25 and growing!
