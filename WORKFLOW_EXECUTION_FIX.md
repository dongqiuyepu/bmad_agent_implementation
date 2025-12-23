# Workflow Execution Fix

## Problem
The BMAD agent was **not following workflows correctly**. When a user selected a workflow:

1. ✅ Agent read the workflow.md file
2. ❌ Agent stopped and waited for user input
3. ❌ Should continue executing workflow steps automatically

## Root Cause
The `chat()` method only executed tool calls **once**, then returned to the user. This broke the workflow execution flow because:

- Workflows require **multiple sequential tool calls** (read config, read steps, read templates, etc.)
- The LLM needs to **continue processing** until it reaches a point where it needs user input
- Each tool call should trigger the **next step** in the workflow

## Solution
Added a **tool execution loop** in the `chat()` method:

```python
# Tool execution loop - keep executing until no more tool calls
max_iterations = 10  # Prevent infinite loops
iteration = 0

while iteration < max_iterations:
    # Parse and execute any tool calls
    tool_results = self._parse_and_execute_tools(response)
    
    # If no tool calls, we're done
    if not tool_results:
        break
    
    iteration += 1
    print(f"\n🔄 Iteration {iteration}: Processing tool results and continuing...")
    
    # Get next response with tool results
    tool_message = f"Tool execution results:\n{tool_results}\n\nContinue executing the workflow..."
    conversation_with_tools = conversation + "\n\nAssistant: [Processing workflow...]\n\nSystem: " + tool_message
    response = self.llm_provider(system_prompt, conversation_with_tools)
```

## How It Works Now

### Before (Broken):
```
User: "Execute workflow 3"
  ↓
LLM: <tool_call>read_file workflow.md</tool_call>
  ↓
System: Executes tool, returns result
  ↓
Agent: Shows result to user and STOPS ❌
```

### After (Fixed):
```
User: "Execute workflow 3"
  ↓
LLM: <tool_call>read_file workflow.md</tool_call>
  ↓
System: Executes tool, returns result
  ↓
🔄 Iteration 1: Processing tool results and continuing...
  ↓
LLM: <tool_call>read_file config.yaml</tool_call>
  ↓
System: Executes tool, returns result
  ↓
🔄 Iteration 2: Processing tool results and continuing...
  ↓
LLM: <tool_call>read_file step-01.md</tool_call>
  ↓
System: Executes tool, returns result
  ↓
🔄 Iteration 3: Processing tool results and continuing...
  ↓
LLM: "I've loaded the workflow. Let me ask you: What is the project name?"
  ↓
Agent: Shows question to user ✅
```

## Expected Behavior

When you select a workflow now:

1. **Agent reads workflow file** (iteration 1)
2. **Agent reads config file** (iteration 2)
3. **Agent reads step files** (iteration 3-N)
4. **Agent processes instructions**
5. **Agent asks user questions** or **generates content**
6. **Agent saves output files**
7. **Agent asks user to continue** or shows completion

## Testing

Run the example again:

```bash
python example_llm_driven.py
# Select option 1 (OpenAI)
# Then select option 3 (Create PRD)
```

You should now see:
- ✅ Multiple tool calls being executed automatically
- ✅ "🔄 Iteration X: Processing tool results..." messages
- ✅ Agent following workflow steps
- ✅ Agent asking questions when needed
- ✅ Agent generating and saving content

## Benefits

1. **Follows BMAD design** - Workflows execute as intended
2. **Automatic progression** - No manual intervention needed
3. **Proper tool chaining** - Multiple file reads/writes in sequence
4. **User interaction at right time** - Only stops when user input needed
5. **Prevents hanging** - Max iterations prevents infinite loops

## Notes

- Max iterations set to 10 to prevent infinite loops
- Each iteration shows progress with 🔄 indicator
- Tool results are passed to next LLM call
- Conversation context optimized to save tokens
