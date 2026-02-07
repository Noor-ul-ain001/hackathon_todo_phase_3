# Todo AI Chatbot - Multi-Agent Architecture

> An AI-powered task management chatbot built using the Agentic Dev Stack with specialized AI agents and Claude Code.

## Overview

This project demonstrates a complete implementation of a conversational AI chatbot for task management, built entirely using **Claude Code** with specialized AI agents. Each agent has specific skills and responsibilities, working together to create a production-ready application.

### Key Features

- 🤖 **Natural Language Task Management** - Add, list, complete, delete, and update tasks through conversation
- 🔧 **MCP Architecture** - Model Context Protocol server with stateless tools
- 🧠 **OpenAI Agents SDK** - Intelligent agent with natural language understanding
- 🎨 **Image-to-UI Conversion** - UI Agent that analyzes mockups and generates code
- 📊 **Stateless Design** - All state persisted to database for horizontal scalability
- 💬 **ChatKit Frontend** - Modern chat interface built with OpenAI ChatKit
- ⚡ **FastAPI Backend** - High-performance async API
- 🗄️ **SQLModel ORM** - Type-safe database operations

---

## Architecture

### Multi-Agent System

This project uses **8 specialized agents** to build the application:

| Agent | Purpose | Key Skills |
|-------|---------|------------|
| **Database Schema Agent** | Design database models and migrations | sqlmodel_generator, migration_builder, relationship_mapper |
| **MCP Server Agent** | Build MCP tools for task operations | mcp_tool_generator, mcp_server_builder, tool_validator |
| **AI Agent Manager** | Configure OpenAI agent with tools | agent_config_builder, tool_integrator, prompt_engineer |
| **API Backend Agent** | Create FastAPI chat endpoint | fastapi_endpoint_builder, stateless_handler, error_handler |
| **UI Agent** | Analyze images and generate frontend | image_analyzer, chatkit_generator, component_builder, style_extractor |
| **Testing Agent** | Generate comprehensive test suites | pytest_generator, integration_tester, mock_generator |
| **Documentation Agent** | Create documentation | readme_generator, api_doc_builder, setup_guide_creator |
| **Deployment Agent** | Handle deployment and infrastructure | vercel_deployer, docker_builder, env_manager |

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                    │
│                      OpenAI ChatKit                          │
│              [Image → UI Agent generates this]               │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│                   POST /api/{user_id}/chat                   │
└────────────┬───────────────────────────┬────────────────────┘
             │                           │
             ▼                           ▼
┌─────────────────────────┐  ┌──────────────────────────────┐
│   OpenAI Agents SDK     │  │    Database (SQLModel)       │
│   - Conversation Mgmt   │  │    - Tasks                   │
│   - Tool Execution      │  │    - Conversations           │
│   - NLP Understanding   │  │    - Messages                │
└────────────┬────────────┘  └──────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                    MCP Server (FastAPI)                      │
│              5 Tools (add, list, complete, delete, update)   │
│                    Stateless + DB Persistence                │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start

See [QUICK_START.md](QUICK_START.md) for a 30-minute setup guide.

### TL;DR

```bash
# 1. Clone and setup
git clone <your-repo>
cd todo-ai-chatbot

# 2. Configure environment
cp .env.example .env
# Edit .env with your OPENAI_API_KEY

# 3. Start backend
pip install -r requirements.txt
alembic upgrade head
uvicorn backend.main:app --reload

# 4. Start frontend (new terminal)
cd frontend
npm install
npm run dev

# 5. Open http://localhost:3000
```

---

## Documentation

### Core Documentation

- **[AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md)** - Complete agent system design
- **[IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)** - Step-by-step implementation with Claude Code
- **[QUICK_START.md](QUICK_START.md)** - 30-minute quick start guide

### Agent Specifications

- **[Database Schema Agent](agents/DATABASE_SCHEMA_AGENT_SPEC.md)** - SQLModel models and migrations
- **[MCP Server Agent](agents/MCP_SERVER_AGENT_SPEC.md)** - MCP tools implementation
- **[AI Agent Manager](agents/AI_AGENT_MANAGER_SPEC.md)** - OpenAI Agents SDK configuration
- **[UI Agent](agents/UI_AGENT_SPEC.md)** - Image-to-UI conversion (Special Feature!)

### Examples

- **[UI Agent Examples](UI_AGENT_EXAMPLES.md)** - Image analysis and UI generation examples

---

## Special Feature: UI Agent with Image Analysis

The **UI Agent** is a standout feature that can analyze UI mockup images and generate complete, production-ready frontend code.

### How It Works

1. **Provide a mockup image** (screenshot, Figma export, or hand-drawn sketch)
2. **UI Agent analyzes** the image using vision capabilities
3. **Extracts design elements** (colors, layouts, components, typography)
4. **Generates complete code**:
   - ChatKit configuration
   - Custom React components
   - CSS styling
   - Responsive design
   - API integration

### Example Usage

```
User: "Here's my chat UI mockup [uploads image]"

UI Agent:
1. Analyzes image
   - Identifies dark theme with cyan accents
   - Detects gradient header
   - Notes rounded chat bubbles
   - Extracts spacing and typography

2. Generates complete frontend:
   ✓ Next.js project structure
   ✓ Custom theme matching mockup
   ✓ React components for all elements
   ✓ Responsive CSS
   ✓ API integration
   ✓ Deployment configuration

3. Output: Production-ready frontend code
```

See [UI_AGENT_EXAMPLES.md](UI_AGENT_EXAMPLES.md) for detailed examples.

---

## Technology Stack

### Backend

- **FastAPI** - Web framework
- **Python 3.10+** - Programming language
- **SQLModel** - ORM (combines SQLAlchemy + Pydantic)
- **Alembic** - Database migrations
- **OpenAI Agents SDK** - AI agent framework
- **Official MCP SDK** - Model Context Protocol server

### Frontend

- **Next.js** - React framework
- **TypeScript** - Type-safe JavaScript
- **OpenAI ChatKit** - Chat UI components
- **CSS Modules** - Scoped styling

### Database

- **SQLite** (development) or **PostgreSQL** (production)
- **Async SQLAlchemy** - Async database operations

### DevOps

- **Docker** - Containerization
- **Vercel** - Frontend deployment
- **Alembic** - Database versioning

---

## Project Structure

```
todo-ai-chatbot/
├── agents/                          # Agent specifications
│   ├── AI_AGENT_MANAGER_SPEC.md
│   ├── DATABASE_SCHEMA_AGENT_SPEC.md
│   ├── MCP_SERVER_AGENT_SPEC.md
│   └── UI_AGENT_SPEC.md
├── backend/                         # Backend application
│   ├── database/                    # Database layer
│   │   ├── models.py               # SQLModel models
│   │   ├── connection.py           # DB connection
│   │   └── queries.py              # Query utilities
│   ├── agent/                       # AI agent
│   │   ├── config.py               # Agent setup
│   │   ├── conversation.py         # Conversation manager
│   │   ├── prompts.py              # System prompts
│   │   └── tool_executor.py        # MCP tool execution
│   ├── api/                         # API endpoints
│   │   └── chat.py                 # Chat endpoint
│   └── main.py                      # FastAPI app
├── mcp_server/                      # MCP server
│   ├── tools/                       # MCP tools
│   │   ├── add_task.py
│   │   ├── list_tasks.py
│   │   ├── complete_task.py
│   │   ├── delete_task.py
│   │   └── update_task.py
│   ├── main.py                      # FastAPI MCP server
│   └── server.py                    # MCP server setup
├── frontend/                        # Frontend application
│   ├── pages/                       # Next.js pages
│   ├── components/                  # React components
│   ├── styles/                      # CSS styles
│   └── lib/                         # Utilities
├── tests/                           # Test suites
├── alembic/                         # Database migrations
│   └── versions/
├── .env.example                     # Environment template
├── requirements.txt                 # Python dependencies
├── AGENT_ARCHITECTURE.md            # Agent system design
├── IMPLEMENTATION_GUIDE.md          # Implementation steps
├── QUICK_START.md                   # Quick start guide
└── README.md                        # This file
```

---

## API Reference

### Chat Endpoint

**POST** `/api/{user_id}/chat`

Send a message and get AI response with task management.

**Request:**
```json
{
  "conversation_id": 1,     // Optional, creates new if not provided
  "message": "Add buy groceries to my list"
}
```

**Response:**
```json
{
  "conversation_id": 1,
  "response": "I've added 'Buy groceries' to your task list.",
  "tool_calls": [
    {
      "tool": "add_task",
      "arguments": {
        "user_id": "user123",
        "title": "Buy groceries"
      },
      "result": {
        "task_id": 5,
        "status": "created",
        "title": "Buy groceries"
      }
    }
  ]
}
```

### MCP Tools

All tools available via MCP server:

1. **add_task** - Create new task
2. **list_tasks** - Get tasks (all/pending/completed)
3. **complete_task** - Mark task as done
4. **delete_task** - Remove task
5. **update_task** - Modify task

See [MCP_SERVER_AGENT_SPEC.md](agents/MCP_SERVER_AGENT_SPEC.md) for detailed tool documentation.

---

## Development

### Running Tests

```bash
# Backend tests
pytest tests/ -v

# Frontend tests
cd frontend && npm test

# Coverage report
pytest --cov=backend --cov-report=html
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Debugging

```bash
# Backend logs
uvicorn backend.main:app --reload --log-level debug

# Check database
sqlite3 todo.db
> SELECT * FROM tasks;

# Test MCP tools
curl http://localhost:8000/tools
```

---

## Deployment

### Backend Deployment

**Option 1: Docker**
```bash
docker build -t todo-backend .
docker run -p 8000:8000 --env-file .env todo-backend
```

**Option 2: Railway/Render**
- Connect GitHub repo
- Set environment variables
- Deploy automatically

### Frontend Deployment

**Vercel (Recommended)**
```bash
cd frontend
vercel deploy

# Configure environment variables in Vercel dashboard
```

**Important:** Add your deployment domain to OpenAI allowlist:
https://platform.openai.com/settings/organization/security/domain-allowlist

---

## Environment Variables

### Backend (.env)
```bash
DATABASE_URL=sqlite+aiosqlite:///./todo.db
OPENAI_API_KEY=sk-your-key-here
MCP_SERVER_URL=http://localhost:8000
CORS_ORIGINS=["http://localhost:3000"]
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key
```

---

## Natural Language Examples

The chatbot understands these types of commands:

### Task Creation
- "Add buy groceries to my list"
- "I need to remember to call mom"
- "Create a task for finishing the report"

### Task Listing
- "What do I need to do?"
- "Show me all my tasks"
- "What's pending?"
- "What have I completed?"

### Task Completion
- "Mark task 3 as complete"
- "I finished the groceries"
- "Done with calling mom"

### Task Deletion
- "Delete the meeting task"
- "Remove task 5"
- "Cancel the report task"

### Task Updates
- "Change task 1 to 'Call mom tonight'"
- "Update the groceries task to include milk and eggs"

---

## Contributing

This project was built using the **Agentic Dev Stack** workflow:

1. Write specification
2. Generate plan with agents
3. Break into tasks
4. Implement via Claude Code
5. No manual coding

To add features:
1. Update specifications in `agents/` directory
2. Use Claude Code to implement
3. Let agents generate code
4. Review and test

---

## License

MIT License - See LICENSE file for details

---

## Acknowledgments

- **OpenAI** - Agents SDK and ChatKit
- **Model Context Protocol** - MCP specification
- **FastAPI** - Web framework
- **SQLModel** - ORM
- **Anthropic** - Claude Code and AI agents

---

## Support

For issues, questions, or feedback:

1. Check [QUICK_START.md](QUICK_START.md) for common issues
2. Review [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)
3. Consult agent specifications in `agents/` directory
4. Open an issue in the repository

---

## What Makes This Project Unique?

1. **Zero Manual Coding** - Entire project built by AI agents via Claude Code
2. **Image-to-UI Conversion** - UI Agent analyzes mockups and generates production code
3. **Multi-Agent Architecture** - 8 specialized agents with specific skills
4. **Stateless Design** - Horizontally scalable architecture
5. **MCP Integration** - Modern protocol for AI tool communication
6. **Production Ready** - Not a prototype, full production-quality code

---

## Future Enhancements

- [ ] Task due dates and reminders
- [ ] Task priorities and categories
- [ ] Multi-user support with authentication
- [ ] Voice input support
- [ ] Mobile app (React Native)
- [ ] Calendar integration
- [ ] Email notifications
- [ ] Analytics dashboard

---

Built with ❤️ using Claude Code and the Agentic Dev Stack
