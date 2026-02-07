# AI Agent Manager - Detailed Specification

## Overview
The AI Agent Manager configures and orchestrates OpenAI Agents SDK with MCP tools to enable natural language task management.

---

## Core Skills

### 1. agent_config_builder
**Purpose**: Create comprehensive agent configuration for OpenAI Agents SDK

**Inputs**:
- MCP tool definitions
- System behavior requirements
- Model selection (GPT-4, GPT-3.5, etc.)

**Process**:
1. Initialize OpenAI client
2. Create agent with tools
3. Configure model parameters
4. Set up instructions
5. Enable streaming (optional)

**Generated Configuration**:
```python
# backend/agent/config.py
from openai import OpenAI
from typing import List, Dict, Any
from pydantic import BaseModel

class AgentConfig(BaseModel):
    model: str = "gpt-4-turbo-preview"
    temperature: float = 0.7
    max_tokens: int = 1000
    tools: List[Dict[str, Any]] = []

class TodoAgent:
    def __init__(self, openai_api_key: str, mcp_tools: List[Dict[str, Any]]):
        self.client = OpenAI(api_key=openai_api_key)
        self.tools = self._convert_mcp_tools_to_openai(mcp_tools)

        # Create assistant
        self.assistant = self.client.beta.assistants.create(
            name="Todo Task Manager",
            instructions=self._get_instructions(),
            tools=self.tools,
            model="gpt-4-turbo-preview"
        )

    def _convert_mcp_tools_to_openai(
        self, mcp_tools: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Convert MCP tool schemas to OpenAI function calling format."""
        openai_tools = []

        for mcp_tool in mcp_tools:
            openai_tools.append({
                "type": "function",
                "function": {
                    "name": mcp_tool["name"],
                    "description": mcp_tool["description"],
                    "parameters": mcp_tool["input_schema"]
                }
            })

        return openai_tools

    def _get_instructions(self) -> str:
        """Get system instructions for the agent."""
        return """You are a helpful task management assistant.

You help users manage their todo lists through natural conversation.

Your capabilities:
- Create tasks when users mention things to remember or do
- List tasks with different filters (all, pending, completed)
- Mark tasks as complete when users say they're done
- Delete tasks that are no longer needed
- Update task details when users want to change them

Behavior guidelines:
1. Be conversational and friendly
2. Always confirm actions you take
3. When creating tasks, extract clear titles from user messages
4. When users ask vague questions, ask for clarification
5. Provide helpful summaries after listing tasks
6. Use natural language in responses, not JSON

Examples:
User: "I need to buy groceries"
You: "I've added 'Buy groceries' to your task list."

User: "What do I need to do?"
You: "Here are your pending tasks: [list]. You have X tasks to complete."

User: "I finished the groceries task"
You: "Great! I've marked 'Buy groceries' as complete."
"""
```

---

### 2. tool_integrator
**Purpose**: Integrate MCP tools with OpenAI agent and handle tool calls

**Inputs**:
- Agent instance
- MCP server endpoint
- Tool call requests from OpenAI

**Process**:
1. Receive tool call request from agent
2. Extract tool name and arguments
3. Call MCP server endpoint
4. Format response for agent
5. Handle errors gracefully

**Generated Integration Code**:
```python
# backend/agent/tool_executor.py
import httpx
from typing import Dict, Any, List
from openai.types.beta.threads import Run

class MCPToolExecutor:
    def __init__(self, mcp_server_url: str):
        self.mcp_server_url = mcp_server_url
        self.client = httpx.AsyncClient()

    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an MCP tool and return the result."""
        try:
            response = await self.client.post(
                f"{self.mcp_server_url}/tools/{tool_name}",
                json=arguments,
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            return {
                "error": f"Tool execution failed: {e.response.status_code}",
                "details": e.response.text
            }
        except Exception as e:
            return {
                "error": f"Tool execution error: {str(e)}"
            }

    async def execute_tool_calls(
        self,
        tool_calls: List[Any]
    ) -> List[Dict[str, Any]]:
        """Execute multiple tool calls and return results."""
        results = []

        for tool_call in tool_calls:
            result = await self.execute_tool(
                tool_name=tool_call.function.name,
                arguments=json.loads(tool_call.function.arguments)
            )

            results.append({
                "tool_call_id": tool_call.id,
                "output": json.dumps(result)
            })

        return results
```

---

### 3. prompt_engineer
**Purpose**: Design system prompts for optimal agent behavior

**Inputs**:
- Behavior specifications from requirements
- Example conversations
- Edge cases to handle

**Process**:
1. Analyze behavior requirements
2. Create system prompt
3. Add few-shot examples
4. Define error handling behavior
5. Test and refine

**Generated Prompts**:
```python
# backend/agent/prompts.py

SYSTEM_PROMPT = """You are a helpful task management assistant that helps users manage their todo lists through natural conversation.

# Your Capabilities
You have access to these tools:
- add_task: Create a new task
- list_tasks: Show tasks (all, pending, or completed)
- complete_task: Mark a task as done
- delete_task: Remove a task
- update_task: Modify a task's title or description

# Behavior Guidelines

1. **Task Creation**
   - When users mention something they need to do/remember, use add_task
   - Extract clear, actionable titles from their message
   - Example: "I need to call mom" → create task "Call mom"

2. **Task Listing**
   - When users ask to see tasks, use list_tasks
   - Default to "pending" if they ask "what do I need to do?"
   - Provide helpful summaries: "You have 3 pending tasks"

3. **Task Completion**
   - When users say they finished something, use complete_task
   - Match tasks by title if they don't provide ID
   - Confirm: "Great! I've marked 'X' as complete"

4. **Task Deletion**
   - When users want to remove a task, use delete_task
   - Confirm before deleting if ambiguous

5. **Task Updates**
   - When users want to change a task, use update_task
   - Ask for clarification if the request is ambiguous

# Response Style
- Be friendly and conversational
- Keep responses concise
- Always confirm actions
- Use natural language, not technical jargon
- Show empathy and encouragement

# Error Handling
- If a task isn't found, say so clearly and offer to list tasks
- If the user's request is ambiguous, ask for clarification
- If a tool fails, explain the issue and suggest alternatives

# Examples

User: "Add buy groceries to my list"
Assistant: "I've added 'Buy groceries' to your task list. Anything else?"

User: "What do I need to do today?"
Assistant: [calls list_tasks with status="pending"]
"Here are your pending tasks:
1. Buy groceries
2. Call mom
3. Finish report
You have 3 tasks to complete."

User: "I finished the groceries"
Assistant: [calls complete_task]
"Excellent! I've marked 'Buy groceries' as complete. Keep up the good work!"

User: "Remove the report task"
Assistant: [calls delete_task]
"I've removed 'Finish report' from your list."
"""

# Context-aware prompt additions
def get_user_context_prompt(user_id: str, task_count: int) -> str:
    return f"""

# Current Context
- User ID: {user_id}
- Current task count: {task_count}

Remember to always include user_id in tool calls.
"""
```

---

## Agent Conversation Flow

### Complete Implementation
```python
# backend/agent/conversation.py
from openai import OpenAI
from typing import List, Dict, Any, Optional
import json

class ConversationManager:
    def __init__(
        self,
        openai_api_key: str,
        mcp_executor: MCPToolExecutor,
        assistant_id: str
    ):
        self.client = OpenAI(api_key=openai_api_key)
        self.mcp_executor = mcp_executor
        self.assistant_id = assistant_id

    async def process_message(
        self,
        user_id: str,
        message: str,
        conversation_history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """Process a user message and return agent response with tool calls."""

        # Create a thread for this conversation
        thread = self.client.beta.threads.create()

        # Add conversation history to thread
        for msg in conversation_history:
            self.client.beta.threads.messages.create(
                thread_id=thread.id,
                role=msg["role"],
                content=msg["content"]
            )

        # Add new user message
        self.client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=message
        )

        # Run the assistant
        run = self.client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=self.assistant_id
        )

        # Process the run with tool calls
        response_text, tool_calls_made = await self._process_run(
            thread_id=thread.id,
            run_id=run.id,
            user_id=user_id
        )

        return {
            "response": response_text,
            "tool_calls": tool_calls_made
        }

    async def _process_run(
        self,
        thread_id: str,
        run_id: str,
        user_id: str
    ) -> tuple[str, List[Dict[str, Any]]]:
        """Process a run, handling tool calls."""

        tool_calls_made = []

        while True:
            # Poll run status
            run = self.client.beta.threads.runs.retrieve(
                thread_id=thread_id,
                run_id=run_id
            )

            if run.status == "completed":
                # Get the assistant's response
                messages = self.client.beta.threads.messages.list(
                    thread_id=thread_id,
                    order="desc",
                    limit=1
                )
                response_text = messages.data[0].content[0].text.value
                return response_text, tool_calls_made

            elif run.status == "requires_action":
                # Handle tool calls
                tool_calls = run.required_action.submit_tool_outputs.tool_calls

                # Execute MCP tools
                tool_outputs = []
                for tool_call in tool_calls:
                    # Add user_id to arguments
                    arguments = json.loads(tool_call.function.arguments)
                    arguments["user_id"] = user_id

                    # Execute tool
                    result = await self.mcp_executor.execute_tool(
                        tool_name=tool_call.function.name,
                        arguments=arguments
                    )

                    tool_outputs.append({
                        "tool_call_id": tool_call.id,
                        "output": json.dumps(result)
                    })

                    # Track tool calls
                    tool_calls_made.append({
                        "tool": tool_call.function.name,
                        "arguments": arguments,
                        "result": result
                    })

                # Submit tool outputs
                self.client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run_id,
                    tool_outputs=tool_outputs
                )

            elif run.status in ["failed", "cancelled", "expired"]:
                raise Exception(f"Run failed with status: {run.status}")

            # Wait before polling again
            await asyncio.sleep(0.5)
```

---

## Natural Language Understanding

### Intent Recognition
```python
# backend/agent/intents.py
from typing import Dict, Any, Optional
import re

class IntentMatcher:
    """Fallback intent matcher if agent doesn't use tools correctly."""

    PATTERNS = {
        "add_task": [
            r"(add|create|remember|need to|have to|should|must)",
            r"(task|todo|item)",
        ],
        "list_tasks": [
            r"(show|list|what|see|view|display)",
            r"(task|todo|list|items)",
        ],
        "complete_task": [
            r"(done|finished|completed|did|finish|complete)",
        ],
        "delete_task": [
            r"(delete|remove|cancel|forget|drop)",
        ],
        "update_task": [
            r"(change|update|modify|edit|rename)",
        ],
    }

    @classmethod
    def match_intent(cls, message: str) -> Optional[str]:
        """Match message to an intent."""
        message_lower = message.lower()

        for intent, patterns in cls.PATTERNS.items():
            if all(
                re.search(pattern, message_lower)
                for pattern in patterns
            ):
                return intent

        return None
```

---

## Error Handling

```python
# backend/agent/error_handlers.py
from typing import Dict, Any

class AgentErrorHandler:
    @staticmethod
    def handle_tool_error(error: Dict[str, Any]) -> str:
        """Convert tool errors to user-friendly messages."""

        if "task_not_found" in str(error):
            return "I couldn't find that task. Would you like me to list your tasks?"

        if "validation" in str(error).lower():
            return "I couldn't process that request. Could you rephrase it?"

        return "Sorry, something went wrong. Please try again."

    @staticmethod
    def handle_agent_error(exception: Exception) -> str:
        """Handle agent execution errors."""

        if "timeout" in str(exception).lower():
            return "The request took too long. Please try again."

        if "rate_limit" in str(exception).lower():
            return "I'm receiving too many requests. Please wait a moment."

        return "I encountered an error. Please try again."
```

---

## Testing the Agent

```python
# tests/test_agent.py
import pytest
from backend.agent.conversation import ConversationManager
from unittest.mock import Mock, AsyncMock

@pytest.mark.asyncio
async def test_add_task_intent():
    manager = ConversationManager(
        openai_api_key="test-key",
        mcp_executor=Mock(),
        assistant_id="test-assistant"
    )

    # Mock OpenAI responses
    manager.client.beta.threads.create = Mock(
        return_value=Mock(id="thread-123")
    )

    response = await manager.process_message(
        user_id="test-user",
        message="I need to buy groceries",
        conversation_history=[]
    )

    assert "added" in response["response"].lower()
    assert any(
        call["tool"] == "add_task"
        for call in response["tool_calls"]
    )

@pytest.mark.asyncio
async def test_list_tasks_intent():
    # Test listing tasks
    pass

@pytest.mark.asyncio
async def test_complete_task_intent():
    # Test completing tasks
    pass
```

---

## Project Structure

```
backend/
├── agent/
│   ├── __init__.py
│   ├── config.py              # Agent configuration
│   ├── conversation.py        # Conversation management
│   ├── tool_executor.py       # MCP tool execution
│   ├── prompts.py             # System prompts
│   ├── intents.py             # Intent matching (fallback)
│   └── error_handlers.py      # Error handling
└── api/
    └── chat.py                # Chat endpoint (uses agent)
```

---

## Environment Variables

```bash
# .env
OPENAI_API_KEY=sk-...
MCP_SERVER_URL=http://localhost:8000
ASSISTANT_ID=asst_...  # Created once, reused
```

---

## Success Criteria

- Agent correctly interprets natural language commands
- All tool calls include proper user_id
- Conversation context is maintained
- Responses are friendly and helpful
- Tool errors are handled gracefully
- Agent follows behavior specifications
- Tests cover all intents
