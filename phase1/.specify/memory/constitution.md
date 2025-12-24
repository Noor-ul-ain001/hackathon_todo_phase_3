# Agentic Todo Application Constitution

<!--
Sync Impact Report:
- Version change: Initial constitution → 1.0.0
- Initial ratification: 2025-12-23
- Principles defined: 9 core principles covering spec-first development, phase-bound enforcement, agentic workflow, modular architecture, clean Python design, test-driven development, incremental delivery, reusable intelligence, and documentation standards
- Added sections: Project Identity, Phase Model, Feature Specification, Data Model, Technology Stack, Project Structure, Agentic Workflow
- Templates requiring updates: ✅ All templates reviewed and aligned
- Follow-up TODOs: None
-->

## Project Identity

**Project Name**: Agentic Todo Application

**Objective**: Design and implement a Todo application using spec-driven development and the Agentic Dev Stack, progressing from a minimal MVP to an intelligent task management system using Claude Code and Spec-Kit Plus, with reusable agent intelligence.

**Purpose**: Demonstrate spec-driven development principles through a phased approach, building from core CRUD operations to intelligent task management with deterministic automation.

---

## Core Principles

### I. Specification First (NON-NEGOTIABLE)

No code may be written without an approved specification.

**Rules**:
- MUST complete `/sp.specify` before any planning or implementation
- MUST obtain user approval of spec.md before proceeding to plan
- MUST NOT skip or merge specification steps
- MUST NOT implement features not defined in the active phase's specification

**Rationale**: Specifications ensure clear requirements, prevent scope creep, and provide a single source of truth for what should be built. Without approved specs, development becomes reactive and inconsistent with project goals.

---

### II. Phase-Bound Enforcement (NON-NEGOTIABLE)

Only features explicitly allowed by the active phase may be implemented.

**Phase Boundaries**:
- **Phase I (Core Essentials)**: CRUD operations, in-memory storage, CLI interface, basic task fields (id, title, description, completed)
- **Phase II (Organization & Usability)**: Priority, tags, search, filtering, sorting, optional persistence
- **Phase III (Intelligent Features)**: Due dates, recurring tasks, auto-generation, reminders, notifications

**Rules**:
- MUST NOT implement Phase II features during Phase I
- MUST NOT implement Phase III features during Phase I or II
- MUST NOT activate data model fields before their defining phase
- MUST verify phase compliance before code review

**Rationale**: Phase boundaries enforce incremental complexity, ensure working MVPs at each stage, and prevent premature optimization. Each phase must be stable before advancing.

---

### III. Agentic Workflow Only (NON-NEGOTIABLE)

All code MUST be written by Claude Code following the defined workflow. Human reviews, agents execute.

**Mandatory Workflow**:
1. `/sp.specify` - Create specification
2. `/sp.plan` - Develop implementation plan
3. `/sp.tasks` - Generate task breakdown
4. `/sp.implement` - Execute tasks
5. `/sp.review` - Quality review (if needed)

**Rules**:
- MUST NOT skip workflow steps
- MUST NOT merge steps together
- MUST NOT write code manually (human edits prohibited except for emergency fixes)
- MUST use reusable subagents (spec_writer, planner_agent, task_designer, python_implementer, quality_reviewer)

**Rationale**: Structured workflow ensures consistency, traceability, and quality. Reusable agents build institutional knowledge and improve with each iteration.

---

### IV. Modular Architecture

System MUST maintain clear separation of concerns with well-defined module boundaries.

**Module Structure**:
- **models/**: Data entities and business logic
- **services/**: Business operations and orchestration
- **ui/**: Command-line interface and user interaction
- **utils/**: Shared utilities and helpers

**Rules**:
- MUST keep models independent of services
- MUST NOT put UI logic in services or models
- MUST define clear interfaces between modules
- MUST ensure each module has a single, well-defined responsibility

**Rationale**: Modularity enables independent testing, easier maintenance, and phase-safe extensibility. Clear boundaries prevent coupling and enable parallel development.

---

### V. Clean Python Design

All code MUST follow Python best practices and maintain high readability.

**Standards**:
- Python 3.13+ language features
- Type hints for all function signatures
- Descriptive variable and function names
- Docstrings for public APIs
- PEP 8 style compliance
- No magic numbers or hardcoded values

**Rules**:
- MUST use type annotations (typing module)
- MUST handle errors explicitly (no bare except clauses)
- MUST use dataclasses or Pydantic for data models
- MUST NOT use global mutable state
- MUST write self-documenting code (clear names over comments)

**Rationale**: Clean code reduces bugs, improves maintainability, and makes the system easier to extend. Type hints catch errors early and improve IDE support.

---

### VI. Test-Driven Development

Tests MUST be written before implementation and MUST fail before code is written.

**TDD Cycle**:
1. Write test (RED)
2. Verify test fails
3. Implement minimal code (GREEN)
4. Verify test passes
5. Refactor if needed (REFACTOR)

**Test Categories**:
- **Unit tests**: Individual function/class behavior
- **Integration tests**: Module interactions
- **Contract tests**: API/interface contracts
- **End-to-end tests**: Complete user workflows

**Rules**:
- MUST write tests before implementation
- MUST verify tests fail initially
- MUST achieve >80% code coverage for business logic
- MUST keep tests isolated and deterministic

**Rationale**: TDD catches regressions early, documents expected behavior, and ensures code is testable. Failing-first tests prove they actually validate the implementation.

---

### VII. Incremental Delivery

Each phase MUST deliver working, demonstrable functionality before advancing.

**Delivery Checkpoints**:
- **Phase I Checkpoint**: Working CRUD CLI with in-memory storage
- **Phase II Checkpoint**: Enhanced task management with search/filter/sort
- **Phase III Checkpoint**: Intelligent automation with recurring tasks

**Rules**:
- MUST complete all mandatory features for a phase before advancing
- MUST demonstrate working system at each checkpoint
- MUST NOT leave phase in broken state
- MUST validate all acceptance criteria before phase completion

**Rationale**: Incremental delivery provides regular validation points, reduces risk, and ensures each phase adds value. Working checkpoints prevent accumulation of technical debt.

---

### VIII. Reusable Intelligence

Agents and skills MUST be designed for reuse across phases and features.

**Reusable Subagents**:
- spec_writer: Specification creation
- planner_agent: Architecture and planning
- task_designer: Task breakdown
- python_implementer: Code implementation
- quality_reviewer: Code review

**Persistent Skills**:
- spec_driven_development
- cli_app_design
- clean_python_architecture
- incremental_feature_extension
- state_management
- time_based_logic

**Rules**:
- MUST reuse existing agents instead of creating new ones
- MUST document agent capabilities and interfaces
- MUST maintain agent versioning and compatibility
- MUST NOT duplicate agent functionality

**Rationale**: Reusable agents improve with experience, reduce development time, and ensure consistent quality. Agent intelligence compounds across iterations.

---

### IX. Documentation Standards

All documentation MUST be clear, accurate, and maintained throughout the project lifecycle.

**Required Documentation**:
- **README.md**: Project overview, setup, usage, examples
- **CLAUDE.md**: Agent workflow rules, prohibited actions, phase enforcement
- **constitution.md**: This file - project principles and governance
- **specs/**: Phase-specific specifications and plans

**Rules**:
- MUST update documentation with code changes
- MUST include setup instructions for each phase
- MUST provide usage examples for all features
- MUST document phase-specific constraints

**Rationale**: Good documentation enables onboarding, prevents misuse, and serves as a contract between developers and users.

---

## Phase Model

The project progresses through three cumulative phases. Each phase builds on previous phases and must be completed before advancing.

| Phase | Name | Scope | Storage | Features |
|-------|------|-------|---------|----------|
| **Phase I** | Core Essentials | CRUD Todo (Easy) | In-memory only | Add, Delete, Update, View, Complete/Incomplete |
| **Phase II** | Organization & Usability | Productivity features | File-based or in-memory | Priority, Tags, Search, Filter, Sort |
| **Phase III** | Intelligent Features | Smart automation | Persistent | Due dates, Recurring tasks, Reminders |

**Phase Transition Criteria**:
- All mandatory features implemented and tested
- All acceptance criteria met
- System demonstrated and validated
- Documentation updated
- User approval obtained

---

## Feature Specifications

### Phase I - Basic Level (Core Essentials)

**Mandatory Features**:
- Add Task
- Delete Task
- Update Task
- View Task List
- Mark Task Complete/Incomplete

**Task Fields**:
- `id`: auto-increment integer
- `title`: required string
- `description`: optional string
- `completed`: boolean

**Storage**: In-memory only (no persistence)

**Interface**: Command-line interface (CLI)

---

### Phase II - Intermediate Level (Organization & Usability)

**Task Model Enhancements**:
- `priority`: enum (low | medium | high)
- `tags`: list of strings

**New Features**:
- Search tasks by keyword
- Filter tasks by status, priority, or tag
- Sort tasks by due date, priority, or alphabetically

**Persistence**: Optional (file-based or memory) - must be specified in spec

---

### Phase III - Advanced Level (Intelligent Features)

**Advanced Task Capabilities**:
- `due_date`: datetime (date + time)
- `recurring_rule`: string (daily | weekly | custom interval)

**Intelligent Behavior**:
- Auto-generation of next task occurrence
- Reminder scheduling logic
- Notification triggers (CLI or system)

**Constraints**:
- All intelligence MUST be deterministic
- NO external AI APIs unless explicitly specified in spec
- All automation MUST be testable and predictable

---

## Unified Data Model

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Task:
    id: int
    title: str
    description: str
    completed: bool
    priority: Optional[str] = None              # Phase II+
    tags: Optional[list[str]] = None            # Phase II+
    due_date: Optional[datetime] = None         # Phase III+
    recurring_rule: Optional[str] = None        # Phase III+
```

**Field Activation Rules**:
- Phase I: Only `id`, `title`, `description`, `completed` may be used
- Phase II: May activate `priority` and `tags`
- Phase III: May activate `due_date` and `recurring_rule`

⚠️ **CRITICAL**: Fields may only be activated in the phase that introduces them.

---

## Architecture Principles

These principles apply globally across all phases:

1. **Modularity**: Clear separation of concerns
2. **Extensibility**: Phase-safe feature additions
3. **Testability**: All code must be unit-testable
4. **Simplicity**: Smallest viable implementation
5. **State Management**: Explicit, trackable state changes
6. **CLI Output**: Human-readable, well-formatted output

---

## Technology Stack

**Language**: Python 3.13+

**Environment Manager**: UV

**Development Tools**:
- Claude Code (AI coding assistant)
- Spec-Kit Plus (specification framework)

**Testing**: pytest (when tests are implemented)

**Interface**: Console-based CLI

**Constraints**:
- No web frameworks in Phase I or II
- No database systems in Phase I
- No external APIs unless specified in phase requirements

---

## Project Structure

```
.
├── CLAUDE.md                    # Agent workflow rules
├── README.md                    # Project documentation
├── .specify/
│   ├── memory/
│   │   └── constitution.md      # This file
│   ├── templates/               # Spec-Kit Plus templates
│   └── scripts/                 # Automation scripts
├── specs/
│   ├── phase1/                  # Phase I specifications
│   ├── phase2/                  # Phase II specifications
│   └── phase3/                  # Phase III specifications
├── history/
│   ├── prompts/                 # Prompt History Records
│   └── adr/                     # Architecture Decision Records
├── src/
│   ├── main.py                  # Application entry point
│   ├── models/                  # Data models
│   ├── services/                # Business logic
│   ├── ui/                      # CLI interface
│   └── utils/                   # Shared utilities
├── tests/                       # Test suite (when created)
│   ├── unit/
│   ├── integration/
│   └── contract/
└── pyproject.toml               # Python project config
```

---

## Agentic Dev Stack Workflow

The following workflow MUST be followed for all development work:

1. **`/sp.specify`**: Create or update feature specification
2. **`/sp.plan`**: Develop implementation plan and architecture
3. **`/sp.tasks`**: Generate task breakdown with dependencies
4. **`/sp.implement`**: Execute tasks in order
5. **`/sp.review`**: Quality review (optional, when needed)

**Rules**:
- NO step may be skipped
- NO steps may be merged or reordered
- MUST obtain user approval at each major checkpoint
- MUST create PHR (Prompt History Record) for each command

---

## Documentation Requirements

### README.md MUST include:
- Project overview and objectives
- Phase descriptions and current status
- Setup instructions (environment, dependencies)
- Usage examples for each phase
- Command reference

### CLAUDE.md MUST include:
- Agent workflow enforcement rules
- Prohibited actions (manual coding, phase violations)
- Phase-specific constraints
- PHR and ADR creation requirements

### Specification Files MUST include:
- User stories with acceptance criteria
- Functional requirements
- Success criteria
- Data model (when applicable)
- API contracts (when applicable)

---

## Evaluation & Review Criteria

Projects will be evaluated on:

1. **Phase Isolation**: Clear boundaries, no premature features
2. **Spec Quality**: Complete, testable, traceable requirements
3. **Architecture**: Clean, modular, extensible design
4. **Code Quality**: Readable, type-safe, well-tested Python
5. **Documentation**: Complete, accurate, up-to-date
6. **Process Adherence**: Workflow followed, PHRs created, ADRs documented
7. **Functionality**: All features work as specified
8. **Intelligence Reuse**: Agents reused effectively across phases

---

## Governance

### Amendment Process

This constitution may be amended when:
- New phases or requirements are added
- Principles conflict with practical needs
- Technology stack changes significantly
- User feedback indicates principle gaps

**Amendment Procedure**:
1. Propose amendment with rationale
2. Document impact on existing work
3. Update constitution version (semantic versioning)
4. Propagate changes to dependent templates
5. Obtain user approval
6. Create ADR documenting the change
7. Update CLAUDE.md if workflow changes

### Versioning Policy

Constitution versions follow semantic versioning (MAJOR.MINOR.PATCH):
- **MAJOR**: Backward-incompatible principle changes or removals
- **MINOR**: New principles, sections, or material expansions
- **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review

All development work MUST:
- Reference this constitution for guidance
- Validate compliance before phase completion
- Document justification for any exceptions
- Report violations to user for resolution

**Enforcement**:
- Constitution supersedes all other practices
- Plan template includes constitution check gate
- Tasks must align with constitution principles
- Code review verifies compliance

---

**Version**: 1.0.0 | **Ratified**: 2025-12-23 | **Last Amended**: 2025-12-23
