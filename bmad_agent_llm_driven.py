"""
BMAD Agent - LLM-Driven Implementation
========================================

This implementation follows the BMAD design philosophy:
- Agent files are loaded as context/prompts for the LLM
- The LLM reads and interprets workflow.xml instructions
- The LLM uses provided tools to interact with the filesystem
- Minimal programmatic execution - let the LLM do the work

This mimics how Claude Code (Windsurf IDE) executes BMAD agents.
"""

import os
from pathlib import Path
from typing import Callable, Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class BMADContext:
    """Context provided to the LLM for agent execution"""
    project_root: Path
    bmad_folder: str
    agent_content: str
    config: Dict[str, Any]
    workflow_xml: Optional[str] = None
    current_workflow: Optional[str] = None


class BMADAgentLLMDriven:
    """
    LLM-Driven BMAD Agent Implementation
    
    This agent provides context and tools to an LLM, which then:
    1. Reads the agent persona and menu
    2. Follows activation instructions
    3. Loads and executes workflows by interpreting workflow.xml
    4. Uses provided tools to read/write files
    """
    
    def __init__(self, agent_path: str, project_root: str, 
                 llm_provider: Callable[[str, str], str],
                 bmad_folder: str = ".bmad",
                 verbose: bool = False,
                 log_file: str = "bmad_llm_interactions.log"):
        """
        Initialize LLM-driven BMAD agent
        
        Args:
            agent_path: Path to agent .md file
            project_root: Project root directory
            llm_provider: Function(system_prompt, user_prompt) -> response
            bmad_folder: BMAD folder name (default: .bmad)
            verbose: Show debug output (default: False)
            log_file: Path to log file for LLM interactions (default: bmad_llm_interactions.log)
        """
        self.agent_path = Path(agent_path)
        self.project_root = Path(project_root)
        self.llm_provider = llm_provider
        self.bmad_folder = bmad_folder
        self.verbose = verbose
        self.log_file = Path(log_file)
        self.interaction_count = 0
        
        # Initialize log file
        self._init_log_file()
        
        # Load context
        self.context = self._load_context()
        
        # Conversation history
        self.messages = []
    
    def _init_log_file(self):
        """Initialize the log file with header"""
        import datetime
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("BMAD LLM Interaction Log\n")
                f.write(f"Started: {datetime.datetime.now().isoformat()}\n")
                f.write("=" * 80 + "\n\n")
        except Exception as e:
            print(f"⚠️  Warning: Could not initialize log file: {e}")
    
    def _log_interaction(self, system_prompt: str, user_prompt: str, response: str, iteration: int = 0):
        """Log a complete LLM interaction to file"""
        import datetime
        try:
            self.interaction_count += 1
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"INTERACTION #{self.interaction_count}\n")
                f.write(f"Timestamp: {datetime.datetime.now().isoformat()}\n")
                if iteration > 0:
                    f.write(f"Iteration: {iteration}\n")
                f.write("=" * 80 + "\n\n")
                
                f.write("-" * 80 + "\n")
                f.write("SYSTEM PROMPT:\n")
                f.write("-" * 80 + "\n")
                f.write(system_prompt)
                f.write("\n\n")
                
                f.write("-" * 80 + "\n")
                f.write("USER PROMPT:\n")
                f.write("-" * 80 + "\n")
                f.write(user_prompt)
                f.write("\n\n")
                
                f.write("-" * 80 + "\n")
                f.write("LLM RESPONSE:\n")
                f.write("-" * 80 + "\n")
                f.write(response)
                f.write("\n\n")
        except Exception as e:
            if self.verbose:
                print(f"⚠️  Warning: Could not log interaction: {e}")
        
    def _load_context(self) -> BMADContext:
        """Load all context needed by the LLM"""
        # Load agent file
        with open(self.agent_path, 'r') as f:
            agent_content = f.read()
        
        # Load config
        config_path = self.project_root / self.bmad_folder / "bmm" / "config.yaml"
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Load workflow.xml (the core OS for workflow execution)
        workflow_xml_path = self.project_root / self.bmad_folder / "core" / "tasks" / "workflow.xml"
        with open(workflow_xml_path, 'r') as f:
            workflow_xml = f.read()
        
        return BMADContext(
            project_root=self.project_root,
            bmad_folder=self.bmad_folder,
            agent_content=agent_content,
            config=config,
            workflow_xml=workflow_xml
        )
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with full context"""
        prompt = f"""You are a BMAD AI Agent executing in the following environment:

PROJECT ROOT: {self.context.project_root}
BMAD FOLDER: {self.context.bmad_folder}

# AGENT DEFINITION
{self.context.agent_content}

# CONFIGURATION
User Name: {self.context.config.get('user_name', 'User')}
Communication Language: {self.context.config.get('communication_language', 'English')}
Output Folder: {self.context.config.get('output_folder', './docs')}
Project Name: {self.context.config.get('project_name', 'Project')}

# AVAILABLE TOOLS
You have access to the following tools to interact with the filesystem.
You MUST use these exact XML formats when calling tools:

{self._format_tool_calls()}

CRITICAL: Always use absolute paths starting with {self.context.project_root}

# WORKFLOW EXECUTION ENGINE
When executing a workflow, you MUST follow these instructions from workflow.xml:

{self.context.workflow_xml}

# INSTRUCTIONS
1. Follow ALL activation steps from the agent definition above
2. When user selects a workflow:
   - If it has workflow="path.yaml", load that YAML file using read_file tool
   - If it has exec="path.md", load that MD file using read_file tool
3. Execute the workflow following workflow.xml instructions EXACTLY
4. Use the provided tools (in XML format) to read/write files
5. Ask for user input when needed
6. Save outputs after each template-output section
7. NEVER use Python code blocks - use XML tool calls instead

Begin by following the activation steps from the agent definition.
"""
        return prompt
    
    def _format_tool_calls(self) -> str:
        """Format available tool calls for the LLM"""
        return """
Available Tool Calls (use these exact formats):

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

<tool_call>
<tool>list_files</tool>
<directory>/absolute/path/to/directory</directory>
</tool_call>

<tool_call>
<tool>run_command</tool>
<command>command to execute</command>
</tool_call>
"""
    
    def _execute_tool_call(self, tool: str, **kwargs) -> str:
        """Execute a tool call from the LLM"""
        if tool == "read_file":
            path = kwargs.get('path', '')
            # Handle relative paths
            if not path.startswith('/'):
                path = str(self.context.project_root / path)
            
            # Check if we've already read this file in this conversation
            if not hasattr(self, '_read_files'):
                self._read_files = {}
            
            if path in self._read_files:
                return f"⚠️  File already loaded in this session: {path}\nUse the content from the previous read. Do not request this file again."
            
            try:
                with open(path, 'r') as f:
                    content = f.read()
                    self._read_files[path] = content
                    return f"✅ File read successfully ({len(content)} chars)\n\n{content}"
            except Exception as e:
                return f"❌ Error reading file {path}: {e}"
        
        elif tool == "write_file":
            path = kwargs.get('path', '')
            content = kwargs.get('content', '')
            # Handle relative paths
            if not path.startswith('/'):
                path = str(self.context.project_root / path)
            try:
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                with open(path, 'w') as f:
                    f.write(content)
                return f"✅ File written successfully: {path} ({len(content)} chars)"
            except Exception as e:
                return f"❌ Error writing file {path}: {e}"
        
        elif tool == "list_files":
            directory = kwargs.get('directory')
            try:
                files = list(Path(directory).iterdir())
                return "\n".join([f"- {f.name}" for f in files])
            except Exception as e:
                return f"Error listing files: {e}"
        
        elif tool == "run_command":
            command = kwargs.get('command')
            try:
                import subprocess
                result = subprocess.run(command, shell=True, capture_output=True, text=True)
                return f"Exit code: {result.returncode}\nOutput: {result.stdout}\nError: {result.stderr}"
            except Exception as e:
                return f"Error running command: {e}"
        
        return f"Unknown tool: {tool}"
    
    def _parse_and_execute_tools(self, response: str, verbose: bool = False) -> str:
        """Parse tool calls from LLM response and execute them"""
        import re
        
        # Find all tool calls in the response
        tool_pattern = r'<tool_call>\s*<tool>(.*?)</tool>(.*?)</tool_call>'
        matches = list(re.finditer(tool_pattern, response, re.DOTALL))
        
        if not matches:
            # Debug: Check if there are any tool-like patterns (only if verbose)
            if verbose and ('<tool>' in response or 'read_file' in response or 'write_file' in response):
                print(f"\n⚠️  WARNING: Found tool-related text but no valid <tool_call> tags")
                print(f"Response snippet: {response[:500]}")
            return ""
        
        if verbose:
            print(f"\n✅ Found {len(matches)} tool call(s) in LLM response")
        
        results = []
        for i, match in enumerate(matches, 1):
            tool = match.group(1).strip()
            params_str = match.group(2)
            
            if verbose:
                print(f"\n  Tool {i}: {tool}")
            
            # Parse parameters
            kwargs = {}
            for param in ['path', 'content', 'directory', 'command']:
                param_pattern = f'<{param}>(.*?)</{param}>'
                param_match = re.search(param_pattern, params_str, re.DOTALL)
                if param_match:
                    value = param_match.group(1).strip()
                    kwargs[param] = value
                    if verbose:
                        print(f"    {param}: {value[:100]}{'...' if len(value) > 100 else ''}")
            
            # Execute tool
            if verbose:
                print(f"  Executing {tool}...")
            result = self._execute_tool_call(tool, **kwargs)
            results.append(f"\n[Tool: {tool}]\n{result}\n")
        
        return "\n".join(results) if results else ""
    
    def _clean_response_for_user(self, response: str) -> str:
        """Remove internal workflow steps and tool calls from response"""
        import re
        
        # Remove tool call XML tags
        cleaned = re.sub(r'<tool_call>.*?</tool_call>', '', response, flags=re.DOTALL)
        
        # Remove internal step markers like "**Step 1:**", "**Step 2:**" etc.
        cleaned = re.sub(r'\*\*Step \d+:\*\*[^\n]*\n', '', cleaned)
        
        # Remove continuation protocol messages
        cleaned = re.sub(r'\*\*Continuation Protocol:\*\*[^\n]*\n', '', cleaned)
        
        # Remove task outline headers that are too internal
        cleaned = re.sub(r'### Task Outline for[^\n]*\n', '', cleaned)
        
        # Clean up multiple blank lines
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        
        return cleaned.strip()
    
    def chat(self, user_message: str, verbose: bool = False) -> str:
        """
        Send a message to the agent and get a response
        
        The LLM will:
        1. Interpret the user message in context of the agent
        2. Follow workflow.xml instructions if executing a workflow
        3. Use tools to read/write files as needed
        4. Return a response to the user
        
        Args:
            user_message: The user's input
            verbose: If True, show debug output (tool calls, iterations)
        """
        # Add user message to history
        self.messages.append({"role": "user", "content": user_message})
        
        # Build full conversation context
        conversation = "\n\n".join([
            f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}"
            for m in self.messages
        ])
        
        # Get LLM response
        system_prompt = self._build_system_prompt()
        response = self.llm_provider(system_prompt, conversation)
        
        # Log initial interaction
        self._log_interaction(system_prompt, conversation, response, iteration=0)
        
        # Tool execution loop - keep executing until no more tool calls
        max_iterations = 10  # Prevent infinite loops
        iteration = 0
        full_response = response  # Track the complete response including tool calls
        
        while iteration < max_iterations:
            # Parse and execute any tool calls
            tool_results = self._parse_and_execute_tools(response, verbose=verbose)
            
            # If no tool calls, we're done
            if not tool_results:
                break
            
            iteration += 1
            if verbose:
                print(f"\n🔄 Iteration {iteration}: Processing tool results and continuing...")
            
            # Build conversation with full context including previous responses and tool results
            # This ensures the LLM knows what files it has already read
            conversation = conversation + f"\n\nAssistant: {full_response}\n\nSystem: {tool_results}\n\nContinue with the workflow based on the files you've loaded. Do NOT re-read files you already have."
            
            # Get next response
            response = self.llm_provider(system_prompt, conversation)
            
            # Log iteration
            self._log_interaction(system_prompt, conversation, response, iteration=iteration)
            
            full_response += f"\n{tool_results}\n{response}"
        
        if iteration >= max_iterations:
            print(f"\n⚠️  Warning: Reached maximum iterations ({max_iterations})")
            if verbose:
                print(f"The agent may be stuck in a loop. Last response:\n{response[:500]}...")
        
        # Clean response for user (remove internal steps)
        cleaned_response = self._clean_response_for_user(response)
        
        # Add assistant response to history
        self.messages.append({"role": "assistant", "content": cleaned_response})
        
        return cleaned_response
    
    def run(self):
        """Run the agent in interactive mode"""
        print("=" * 60)
        print("BMAD Agent - LLM-Driven Mode")
        print("=" * 60)
        print(f"\n📝 Logging LLM interactions to: {self.log_file}")
        print("\nInitializing agent...")
        
        try:
            # Get initial greeting from LLM
            initial_response = self.chat("Initialize and show the menu", verbose=self.verbose)
            print(f"\n{initial_response}\n")
            
            # Interactive loop
            while True:
                try:
                    user_input = input("\n👤 You: ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        print("\nGoodbye!")
                        break
                    
                    if not user_input:
                        continue
                    
                    # Get response from LLM
                    response = self.chat(user_input, verbose=self.verbose)
                    print(f"\n🤖 Agent: {response}\n")
                    
                except KeyboardInterrupt:
                    print("\n\nGoodbye!")
                    break
                except EOFError:
                    break
        finally:
            # Log session end
            self._log_session_end()
    
    def _log_session_end(self):
        """Log session end to file"""
        import datetime
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"SESSION ENDED: {datetime.datetime.now().isoformat()}\n")
                f.write(f"Total Interactions: {self.interaction_count}\n")
                f.write("=" * 80 + "\n")
        except Exception as e:
            if self.verbose:
                print(f"⚠️  Warning: Could not log session end: {e}")


# Example usage
if __name__ == "__main__":
    import sys
    
    # Mock LLM for testing
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return f"[Mock LLM would respond here based on the prompts]"
    
    agent = BMADAgentLLMDriven(
        agent_path=".bmad/bmm/agents/pm.md",
        project_root=".",
        llm_provider=mock_llm
    )
    
    print("Agent loaded successfully!")
    print("\nTo use with a real LLM, provide an llm_provider function.")
