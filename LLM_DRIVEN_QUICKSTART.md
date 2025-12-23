# BMADAgentLLMDriven - Quick Start Guide

## Installation

```bash
# Install dependencies
pip install openai anthropic pyyaml

# Set your API key
export OPENAI_API_KEY="your-key-here"
export OPENAI_BASE_URL="https://tao.plus7.plus/v1"  # Optional: for custom endpoints
export OPENAI_MODEL="deepseek-chat"  # Optional: default is gpt-4
```

## Basic Usage

### 1. Interactive Mode (Recommended)

```python
from bmad_agent_llm_driven import BMADAgentLLMDriven
from openai import OpenAI

# Create LLM provider
client = OpenAI(api_key="your-key", base_url="https://tao.plus7.plus/v1")

def llm_provider(system_prompt: str, user_prompt: str) -> str:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        max_tokens=4000
    )
    return response.choices[0].message.content

# Create and run agent
agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=llm_provider
)

agent.run()  # Starts interactive session
```

### 2. Programmatic Mode

```python
# Create agent (same as above)
agent = BMADAgentLLMDriven(...)

# Send messages programmatically
response = agent.chat("Show me the menu")
print(response)

response = agent.chat("Execute *workflow-status")
print(response)

response = agent.chat("Continue")
print(response)
```

## Running the Examples

```bash
# Run with OpenAI (or compatible API)
python example_llm_driven.py
# Select option 1

# Or run directly
python -c "from example_llm_driven import example_openai; example_openai()"
```

## How It Works

1. **Agent loads context**:
   - Reads agent.md file (persona, menu, handlers)
   - Reads workflow.xml (execution engine)
   - Reads config.yaml (project settings)

2. **LLM receives full context**:
   - System prompt contains all agent information
   - LLM understands its role and available workflows

3. **LLM interprets and executes**:
   - Follows activation steps from agent.md
   - Shows menu to user
   - Executes workflows by following workflow.xml instructions

4. **LLM uses tools**:
   - Reads files via `<tool_call><tool>read_file</tool>...`
   - Writes files via `<tool_call><tool>write_file</tool>...`
   - Lists directories, runs commands, etc.

## Example Interaction

```
User: "Initialize"
  ↓
LLM: Loads agent.md, shows greeting and menu
  ↓
User: "Execute *create-prd"
  ↓
LLM: Loads workflow.xml, reads prd/workflow.yaml
  ↓
LLM: Follows workflow.xml steps:
     - Loads config
     - Resolves variables
     - Reads instructions
     - Asks user questions
     - Generates content
     - Saves to file
  ↓
LLM: "I've created the PRD. Continue? [c] or [a] Advanced Elicitation"
```

## Tool Calls

The LLM can call tools using XML format:

```xml
<tool_call>
<tool>read_file</tool>
<path>/absolute/path/to/file</path>
</tool_call>

<tool_call>
<tool>write_file</tool>
<path>/absolute/path/to/file</path>
<content>
File content here
</content>
</tool_call>
```

The Python implementation automatically:
1. Parses these tool calls from LLM response
2. Executes the tools
3. Returns results to the LLM
4. Gets final response from LLM

## Supported Agents

Any agent in `.bmad/bmm/agents/`:
- `pm.md` - Product Manager
- `dev.md` - Developer
- `architect.md` - Architect
- `sm.md` - Scrum Master
- `tea.md` - Technical Excellence Agent
- etc.

Just change the `agent_path` parameter:

```python
agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/dev.md",  # Use dev agent
    project_root=".",
    llm_provider=llm_provider
)
```

## Comparison with Code-Driven

| Feature | LLM-Driven | Code-Driven |
|---------|------------|-------------|
| **Execution** | LLM interprets | Python parses |
| **Flexibility** | High | Low |
| **Cost** | Higher (LLM calls) | Lower |
| **Speed** | Slower | Faster |
| **Generality** | Very general | Specific |
| **BMAD Philosophy** | ✅ Aligned | ❌ Diverges |

## Troubleshooting

### "No XML content found in agent markdown file"
- Make sure the agent file has a `\`\`\`xml` code block
- Check that the file is from `.bmad/bmm/agents/`

### "Config source not found"
- Ensure `.bmad/bmm/config.yaml` exists
- Check that `project_root` is set correctly

### "Tool execution failed"
- Check file paths are absolute
- Ensure directories exist before writing files
- Verify permissions

### LLM not following instructions
- Increase `max_tokens` (try 4000-8000)
- Lower `temperature` for more deterministic output
- Try a more capable model (GPT-4, Claude 3.5 Sonnet)

## Advanced Usage

### Custom Tool Implementation

```python
class CustomBMADAgent(BMADAgentLLMDriven):
    def _execute_tool_call(self, tool: str, **kwargs) -> str:
        if tool == "custom_tool":
            # Your custom tool logic
            return "Custom tool result"
        return super()._execute_tool_call(tool, **kwargs)
```

### Adding Memory/Context

```python
agent = BMADAgentLLMDriven(...)

# Add custom context
agent.context.custom_data = "Additional context"

# Modify system prompt
original_prompt = agent._build_system_prompt()
enhanced_prompt = original_prompt + "\n\nAdditional instructions..."
```

## Next Steps

1. **Try interactive mode**: Run `python example_llm_driven.py`
2. **Execute a workflow**: Select a workflow from the menu
3. **Explore agents**: Try different agents (pm, dev, architect)
4. **Read the comparison**: See `IMPLEMENTATION_COMPARISON.md`
5. **Customize**: Modify the LLM provider or add custom tools

## Resources

- `bmad_agent_llm_driven.py` - Main implementation
- `example_llm_driven.py` - Usage examples
- `IMPLEMENTATION_COMPARISON.md` - Detailed comparison
- `.bmad/core/tasks/workflow.xml` - Workflow execution engine
- `.bmad/bmm/agents/*.md` - Agent definitions
