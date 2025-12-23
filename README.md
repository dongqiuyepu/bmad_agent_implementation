# BMAD LLM-Driven Agent Implementation

A complete LLM-driven AI agent implementation that integrates with BMAD-METHOD workflows.

## Overview

This implementation demonstrates **how an LLM-driven AI agent works with BMAD-METHOD**:

1. **LLM interprets** agent personas and workflows
2. **LLM uses tools** to read/write files via XML tool calls
3. **LLM executes workflows** by following workflow.xml instructions
4. **LLM generates content** and interacts with users
5. **Complete logging** of all LLM interactions for debugging

## Key Philosophy

Unlike traditional code-driven agents, this implementation:
- ✅ **LLM-driven** - The LLM interprets and executes workflows
- ✅ **Tool-based** - LLM uses XML tool calls to interact with filesystem
- ✅ **Context-rich** - Full agent persona, config, and workflow.xml provided to LLM
- ✅ **Mimics Claude Code** - Similar to how Windsurf's Claude Code works

## Quick Start

See [LLM_DRIVEN_QUICKSTART.md](LLM_DRIVEN_QUICKSTART.md) for detailed setup instructions.

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional
export OPENAI_MODEL="gpt-4"  # Optional, default: deepseek-chat
```

### 3. Run the Agent

```bash
python example_llm_driven.py
```

## Architecture

```
bmad_agent_implementation/
├── bmad_agent_llm_driven.py    # LLM-driven agent implementation
├── example_llm_driven.py       # Usage examples
├── requirements.txt            # Dependencies
├── .bmad/                      # BMAD folder structure
│   ├── bmm/
│   │   ├── agents/            # Agent definitions (.md files)
│   │   ├── workflows/         # Workflow definitions
│   │   └── config.yaml        # Configuration
│   └── core/
│       └── tasks/
│           └── workflow.xml   # Workflow execution engine
└── README.md                   # This file
```

## How It Works

### 1. Agent Initialization

```python
from bmad_agent_llm_driven import BMADAgentLLMDriven

agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=your_llm_function,
    verbose=False  # Set to True for debug output
)

agent.run()
```

### 2. LLM Context

The agent provides the LLM with:

**System Prompt includes:**
- Agent persona (from `.md` file)
- Configuration (from `config.yaml`)
- Available tools (read_file, write_file, list_files, run_command)
- Workflow execution engine (from `workflow.xml`)

**User Prompt includes:**
- Conversation history
- User's current message

### 3. Tool Execution

The LLM uses XML tool calls:

```xml
<tool_call>
<tool>read_file</tool>
<path>.bmad/bmm/workflows/2-plan-workflows/prd/workflow.md</path>
</tool_call>
```

The agent:
1. Parses the XML tool call
2. Executes the tool (reads the file)
3. Returns results to the LLM
4. LLM continues with next step

### 4. Workflow Execution

When user selects a workflow:

```
User: "3" (Create PRD)
  ↓
LLM: <tool_call>read_file workflow.md</tool_call>
  ↓
Agent: Executes, returns file content
  ↓
LLM: <tool_call>read_file config.yaml</tool_call>
  ↓
Agent: Executes, returns config
  ↓
LLM: <tool_call>read_file step-01.md</tool_call>
  ↓
Agent: Executes, returns step instructions
  ↓
LLM: "Based on the workflow, I need to ask you: What is the project name?"
  ↓
User: "MyApp"
  ↓
[... continues through workflow steps ...]
```

## Features

### Clean Output Mode (Default)

Users see only relevant output, no internal processing:

```
Hello Dongqiuyepu! I'm John, your Product Manager.

Available Options:
1. [M] Redisplay Menu Options
2. Get workflow status...
...

What would you like to work on today?
```

See [CLEAN_OUTPUT.md](CLEAN_OUTPUT.md) for details.

### Verbose Mode (Debug)

Enable to see all tool calls and iterations:

```bash
export BMAD_VERBOSE=true
python example_llm_driven.py
```

Output includes:
- ✅ Tool call parsing
- ✅ File reads/writes
- ✅ Iteration numbers
- ✅ Debug messages

### Complete LLM Logging

All LLM interactions are logged to `bmad_llm_interactions.log`:

```
INTERACTION #1
Timestamp: 2025-12-13T15:24:30.123456

SYSTEM PROMPT:
[Complete system prompt...]

USER PROMPT:
[Conversation history...]

LLM RESPONSE:
[Complete response...]
```

See [LLM_LOGGING.md](LLM_LOGGING.md) for details.

## Usage Examples

### OpenAI (Default)

```python
from bmad_agent_llm_driven import BMADAgentLLMDriven
from openai import OpenAI

client = OpenAI(api_key="your-key")

def llm_provider(system_prompt: str, user_prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content

agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=llm_provider
)

agent.run()
```

### Anthropic Claude

```python
from anthropic import Anthropic

client = Anthropic(api_key="your-key")

def llm_provider(system_prompt: str, user_prompt: str) -> str:
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=4000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )
    return response.content[0].text

agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=llm_provider
)

agent.run()
```

### Custom LLM Provider

```python
def my_llm_provider(system_prompt: str, user_prompt: str) -> str:
    # Your custom LLM integration
    response = my_api.generate(system_prompt, user_prompt)
    return response

agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=my_llm_provider,
    log_file="logs/my_session.log"  # Custom log location
)

agent.run()
```

## Configuration

### Environment Variables

```bash
# OpenAI
export OPENAI_API_KEY="sk-..."
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional
export OPENAI_MODEL="gpt-4"  # Optional

# Anthropic
export ANTHROPIC_API_KEY="sk-ant-..."

# Verbose mode
export BMAD_VERBOSE=true  # Show debug output
```

### Agent Configuration

Edit `.bmad/bmm/config.yaml`:

```yaml
bmad_folder: .bmad
user_name: YourName
communication_language: English
output_folder: ./docs
project_name: YourProject
```

## Documentation

- **[LLM_DRIVEN_QUICKSTART.md](LLM_DRIVEN_QUICKSTART.md)** - Quick start guide
- **[LLM_LOGGING.md](LLM_LOGGING.md)** - Complete logging documentation
- **[CLEAN_OUTPUT.md](CLEAN_OUTPUT.md)** - Clean output mode
- **[WORKFLOW_EXECUTION_FIX.md](WORKFLOW_EXECUTION_FIX.md)** - Workflow execution details
- **[INFINITE_LOOP_FIX.md](INFINITE_LOOP_FIX.md)** - Infinite loop prevention
- **[LOGGING_SUMMARY.md](LOGGING_SUMMARY.md)** - Logging feature summary

## Troubleshooting

### Agent Not Following Workflow

**Problem:** Agent reads workflow but doesn't execute steps.

**Solution:** This was fixed in [WORKFLOW_EXECUTION_FIX.md](WORKFLOW_EXECUTION_FIX.md). The agent now uses a tool execution loop to automatically continue processing until ready to interact with user.

### Infinite Loop

**Problem:** Agent keeps reading the same files repeatedly.

**Solution:** This was fixed in [INFINITE_LOOP_FIX.md](INFINITE_LOOP_FIX.md). The agent now:
- Maintains full conversation context
- Tracks which files have been read
- Warns LLM not to re-read files

### Too Much Debug Output

**Problem:** Console shows internal workflow steps.

**Solution:** This is now the default behavior (clean output). Internal steps are automatically filtered. See [CLEAN_OUTPUT.md](CLEAN_OUTPUT.md).

To enable debug output:
```bash
export BMAD_VERBOSE=true
```

### Want to See LLM Prompts

**Problem:** Need to debug what's being sent to LLM.

**Solution:** Check the log file `bmad_llm_interactions.log`. All interactions are automatically logged. See [LLM_LOGGING.md](LLM_LOGGING.md).

## Key Technical Insights

### 1. Why LLM-Driven?

**Traditional approach (code-driven):**
```python
# Code parses workflow and executes steps
for step in workflow.steps:
    execute_step(step)
```

**LLM-driven approach:**
```python
# LLM interprets workflow and decides what to do
system_prompt = build_context(agent, config, tools, workflow_xml)
response = llm(system_prompt, user_message)
execute_tools(response)
```

**Benefits:**
- ✅ More flexible - LLM can adapt to context
- ✅ Natural language - Can handle ambiguity
- ✅ Self-correcting - Can recover from errors
- ✅ Extensible - Easy to add new capabilities

### 2. Why XML Tool Calls?

```xml
<tool_call>
<tool>read_file</tool>
<path>./docs/prd.md</path>
</tool_call>
```

**Benefits:**
- ✅ Structured - Easy to parse reliably
- ✅ Clear - LLM understands the format
- ✅ Extensible - Easy to add new tools
- ✅ Debuggable - Can see exactly what was called

### 3. Why workflow.xml?

Instead of hardcoding workflow execution logic, we provide `workflow.xml` to the LLM as instructions:

```xml
<workflow-execution-engine>
  <step n="1">Load workflow file</step>
  <step n="2">Load configuration</step>
  <step n="3">Load step files</step>
  <step n="4">Execute steps</step>
  <step n="5">Generate output</step>
</workflow-execution-engine>
```

**Benefits:**
- ✅ LLM follows proven methodology
- ✅ Consistent execution across workflows
- ✅ Easy to update execution logic
- ✅ Self-documenting

## Extending the Implementation

### Add New Tools

```python
def _execute_tool_call(self, tool: str, **kwargs) -> str:
    if tool == "my_custom_tool":
        param = kwargs.get('param')
        result = my_custom_logic(param)
        return f"✅ Custom tool executed: {result}"
    
    # ... existing tools ...
```

Update system prompt to include new tool format:

```python
def _format_tool_calls(self) -> str:
    return """
<tool_call>
<tool>my_custom_tool</tool>
<param>value</param>
</tool_call>
"""
```

### Add Custom Agents

Create a new agent file in `.bmad/bmm/agents/`:

```markdown
# My Custom Agent

<persona>
<role>Data Analyst</role>
<identity>Expert in data analysis and visualization</identity>
</persona>

<menu>
<item cmd="*analyze-data" exec="{project-root}/.bmad/bmm/workflows/analyze/workflow.md">
Analyze Data
</item>
</menu>
```

### Add Custom Workflows

Create workflow files in `.bmad/bmm/workflows/`:

```markdown
---
name: My Workflow
description: Custom workflow
---

# Step 1: Initialize
...
```

## License

This implementation is provided as an example for understanding BMAD-METHOD integration.

## Questions?

This implementation demonstrates the **LLM-driven approach** to BMAD-METHOD integration. Study the code to understand:

1. How LLMs interpret agent personas and workflows
2. How tool calls enable LLM-filesystem interaction
3. How workflow.xml guides LLM execution
4. How logging captures all LLM interactions
5. How clean output mode improves UX

The key insight: **The LLM is the execution engine, not just a content generator**.
