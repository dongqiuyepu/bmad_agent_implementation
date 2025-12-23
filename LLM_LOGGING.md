# LLM Interaction Logging

## Overview

All LLM interactions are automatically logged to a file for debugging and analysis. This includes:
- Complete system prompts
- User prompts (conversation context)
- LLM responses
- Iteration numbers (for tool execution loops)
- Timestamps

## Log File Location

**Default:** `bmad_llm_interactions.log` (in project root)

The log file location is shown when the agent starts:
```
📝 Logging LLM interactions to: bmad_llm_interactions.log
```

## Log File Format

```
================================================================================
BMAD LLM Interaction Log
Started: 2025-12-13T15:24:30.123456
================================================================================

================================================================================
INTERACTION #1
Timestamp: 2025-12-13T15:24:30.234567
Iteration: 0
================================================================================

--------------------------------------------------------------------------------
SYSTEM PROMPT:
--------------------------------------------------------------------------------
[Complete system prompt including agent persona, config, tools, etc.]

--------------------------------------------------------------------------------
USER PROMPT:
--------------------------------------------------------------------------------
[User message and conversation history]

--------------------------------------------------------------------------------
LLM RESPONSE:
--------------------------------------------------------------------------------
[Complete LLM response including tool calls]

[... more interactions ...]

================================================================================
SESSION ENDED: 2025-12-13T15:30:45.678901
Total Interactions: 15
================================================================================
```

## What Gets Logged

### 1. Initial Interaction (Iteration 0)
- System prompt with full context
- User's message
- LLM's first response

### 2. Tool Execution Iterations (Iteration 1+)
- Same system prompt
- Updated conversation with tool results
- LLM's next response

### 3. Every User Message
- Each user input creates a new interaction
- Full conversation history included

## Custom Log File Location

You can specify a custom log file location:

```python
agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=llm_provider,
    log_file="logs/my_session.log"  # Custom location
)
```

## Use Cases

### 1. Debugging
Check what prompts are being sent to the LLM:
```bash
tail -f bmad_llm_interactions.log
```

### 2. Prompt Engineering
Analyze system prompts to improve them:
```bash
grep -A 50 "SYSTEM PROMPT:" bmad_llm_interactions.log
```

### 3. Token Usage Analysis
Count total characters sent:
```bash
wc -c bmad_llm_interactions.log
```

### 4. Workflow Analysis
See how many iterations a workflow took:
```bash
grep "Iteration:" bmad_llm_interactions.log
```

### 5. Response Analysis
Extract all LLM responses:
```bash
grep -A 100 "LLM RESPONSE:" bmad_llm_interactions.log
```

## Privacy & Security

**⚠️ Important:**
- Log files contain **complete prompts and responses**
- May include **sensitive project information**
- May include **API keys** if accidentally included in prompts
- **Do NOT commit log files** to version control (already in .gitignore)
- **Do NOT share log files** publicly

## Log File Management

### Automatic Cleanup
Log files are **overwritten** on each new session (not appended).

### Manual Cleanup
```bash
# Delete log file
rm bmad_llm_interactions.log

# Archive old logs
mv bmad_llm_interactions.log logs/session_$(date +%Y%m%d_%H%M%S).log
```

### Disable Logging
Currently, logging cannot be disabled. If you need this feature, you can:
1. Set log_file to `/dev/null` (Unix/Mac)
2. Set log_file to `NUL` (Windows)

```python
agent = BMADAgentLLMDriven(
    agent_path=".bmad/bmm/agents/pm.md",
    project_root=".",
    llm_provider=llm_provider,
    log_file="/dev/null"  # Disable logging
)
```

## Example Analysis

### Find Long Prompts
```bash
# Find interactions with prompts > 10000 chars
awk '/SYSTEM PROMPT:/{p=1} /USER PROMPT:/{if(p && length>10000) print NR": "length" chars"; p=0}' bmad_llm_interactions.log
```

### Count Tool Calls
```bash
# Count how many times each tool was called
grep -o '<tool>[^<]*</tool>' bmad_llm_interactions.log | sort | uniq -c
```

### Extract Workflow Steps
```bash
# Extract all Step markers from responses
grep -o '\*\*Step [0-9]*:\*\*[^*]*' bmad_llm_interactions.log
```

## Troubleshooting

### Log File Not Created
- Check write permissions in the directory
- Check disk space
- Look for warning messages in console

### Log File Too Large
- Each session overwrites the previous log
- If file is huge, the session had many iterations
- Consider analyzing why so many LLM calls are needed

### Missing Interactions
- Logging happens **after** LLM response
- If agent crashes, last interaction may not be logged
- Check for error messages

## Integration with Verbose Mode

Logging is **independent** of verbose mode:
- **Verbose OFF**: Clean console output, full logging to file
- **Verbose ON**: Debug console output, full logging to file

```bash
# Clean console, full logs
python example_llm_driven.py

# Debug console, full logs
export BMAD_VERBOSE=true
python example_llm_driven.py
```

## Benefits

1. **Complete Audit Trail** - Every LLM interaction is recorded
2. **Debugging** - See exactly what was sent/received
3. **Prompt Engineering** - Analyze and improve prompts
4. **Performance Analysis** - Identify bottlenecks
5. **Reproducibility** - Recreate issues from logs
6. **Learning** - Understand how the agent works

## Notes

- Logs are in **UTF-8 encoding** to support all characters
- Timestamps use **ISO 8601 format**
- File is **line-buffered** for real-time viewing
- Each session **overwrites** the previous log
- Log file path is **relative to working directory**
