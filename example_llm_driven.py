#!/usr/bin/env python3
"""
Example: Running BMADAgentLLMDriven
====================================

This shows how to use the LLM-driven BMAD agent implementation.
"""

import os
from pathlib import Path
from bmad_agent_llm_driven import BMADAgentLLMDriven


# ============================================================================
# Example 1: With OpenAI
# ============================================================================

def example_openai():
    """Run agent with OpenAI"""
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    verbose = os.getenv("BMAD_VERBOSE", "false").lower() == "true"
    
    if not api_key:
        print("❌ OPENAI_API_KEY not set")
        return
    
    # Create LLM provider function
    from openai import OpenAI
    
    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    
    client = OpenAI(**client_kwargs)
    
    def llm_provider(system_prompt: str, user_prompt: str) -> str:
        """OpenAI LLM provider"""
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "deepseek-chat"),
            # model=os.getenv("OPENAI_MODEL", "gpt-4o"),

            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        
        return response.choices[0].message.content
    
    # Create and run agent
    if verbose:
        print("\n🔍 Verbose mode enabled (set BMAD_VERBOSE=false to disable)\n")
    
    agent = BMADAgentLLMDriven(
        agent_path=".bmad/core/agents/bmad-master.md",
        project_root=".",
        llm_provider=llm_provider,
        bmad_folder=".bmad",
        verbose=verbose
    )
    
    agent.run()


# ============================================================================
# Example 2: With Anthropic Claude
# ============================================================================

def example_anthropic():
    """Run agent with Anthropic Claude"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        print("❌ ANTHROPIC_API_KEY not set")
        return
    
    # Create LLM provider function
    from anthropic import Anthropic
    
    client = Anthropic(api_key=api_key)
    
    def llm_provider(system_prompt: str, user_prompt: str) -> str:
        """Anthropic LLM provider"""
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )
        return response.content[0].text
    
    # Create and run agent
    agent = BMADAgentLLMDriven(
        agent_path=".bmad/bmm/agents/pm.md",
        project_root=".",
        llm_provider=llm_provider,
        bmad_folder=".bmad"
    )
    
    agent.run()


# ============================================================================
# Example 3: Programmatic Usage (Non-Interactive)
# ============================================================================

def example_programmatic():
    """Use agent programmatically without interactive loop"""
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    
    if not api_key:
        print("❌ OPENAI_API_KEY not set")
        return
    
    from openai import OpenAI
    
    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    
    client = OpenAI(**client_kwargs)
    
    def llm_provider(system_prompt: str, user_prompt: str) -> str:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "deepseek-chat"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        return response.choices[0].message.content
    
    # Create agent
    agent = BMADAgentLLMDriven(
        agent_path=".bmad/bmm/agents/pm.md",
        project_root=".",
        llm_provider=llm_provider,
        bmad_folder=".bmad"
    )
    
    # Send messages programmatically
    print("=" * 60)
    print("Programmatic Agent Usage")
    print("=" * 60)
    
    # Initialize
    response = agent.chat("Initialize and show me the menu")
    print(f"\n🤖 Agent:\n{response}\n")
    
    # Execute a workflow
    response = agent.chat("I want to execute the workflow-status workflow")
    print(f"\n🤖 Agent:\n{response}\n")
    
    # Continue conversation
    response = agent.chat("Yes, let's continue")
    print(f"\n🤖 Agent:\n{response}\n")


# ============================================================================
# Example 4: Custom LLM Provider (e.g., Local Model)
# ============================================================================

def example_custom_llm():
    """Use with a custom LLM provider (e.g., Ollama, LM Studio)"""
    
    def custom_llm_provider(system_prompt: str, user_prompt: str) -> str:
        """
        Custom LLM provider - replace with your own implementation
        
        Examples:
        - Ollama: requests.post("http://localhost:11434/api/generate", ...)
        - LM Studio: requests.post("http://localhost:1234/v1/chat/completions", ...)
        - HuggingFace: pipeline("text-generation", ...)
        """
        import requests
        
        # Example: Ollama
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama2",
                "prompt": f"{system_prompt}\n\nUser: {user_prompt}\n\nAssistant:",
                "stream": False
            }
        )
        
        if response.status_code == 200:
            return response.json()["response"]
        else:
            return f"Error: {response.status_code}"
    
    # Create and run agent
    agent = BMADAgentLLMDriven(
        agent_path=".bmad/bmm/agents/pm.md",
        project_root=".",
        llm_provider=custom_llm_provider,
        bmad_folder=".bmad"
    )
    
    agent.run()


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import sys
    
    print("=" * 60)
    print("BMAD Agent - LLM-Driven Examples")
    print("=" * 60)
    print("\nAvailable examples:")
    print("  1. OpenAI (default)")
    print("  2. Anthropic Claude")
    print("  3. Programmatic Usage")
    print("  4. Custom LLM Provider")
    print("  q. Quit")
    
    choice = input("\nSelect example (1-4): ").strip()
    
    if choice == "1":
        example_openai()
    elif choice == "2":
        example_anthropic()
    elif choice == "3":
        example_programmatic()
    elif choice == "4":
        example_custom_llm()
    else:
        print("Invalid choice")
